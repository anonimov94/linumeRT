# SPDX-License-Identifier: GPL-2.0-or-later
"""Utrata łączności z falownikiem: prawdziwy hy_vfd, emulator Plant i alarm E-4100 w WebHMI.

Model-Author: Claude · sesja 035. Kryterium ``vfd_comm_loss``. NIEZWERYFIKOWANE NA SPRZĘCIE.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import sys
import time
from pathlib import Path

import pytest
import yaml
from rip_support import (
    installed_modules,
    plant_server,
    rip_root,
    rip_run,
    start_linuxcnc,
    stop_linuxcnc,
)

pytestmark = pytest.mark.linuxcnc

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config" / "plant" / "linumert_plant_xyz"
PORT = 47795
PANEL_PORT = 47796

DRIVER = r'''
import json, time
from pathlib import Path
import httpx, linuxcnc
from linumert_webhmi import Gateway
from linumert_webhmi.backend import LinuxCNCBackend
from linumert_webhmi.hal_link import open_hal

def codes():
    return [a["code"] for a in gateway.snapshot()[1]["alarms"]]

def wait(cond, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if cond():
            return True
        time.sleep(0.05)
    return False

pins, component = open_hal(time.monotonic())
backend = LinuxCNCBackend(module=linuxcnc, programs_dir=Path.cwd())
gateway = Gateway(backend, hal_pins=pins)
gateway.start()
out = {}
try:
    # hy_vfd milczy do włączenia maszyny: przed tym nie wolno zgłosić E-4100.
    time.sleep(5.0)
    out["off"] = codes()
    cnc, stat = linuxcnc.command(), linuxcnc.stat()
    for state in (linuxcnc.STATE_ESTOP_RESET, linuxcnc.STATE_ON):
        cnc.state(state)
        cnc.wait_complete()
        assert wait(lambda: stat.poll() or stat.task_state == state, 10), state
    out["linked"] = wait(lambda: backend.vfd_comm_ok() is True, 20)
    time.sleep(5.0)
    out["before"] = codes()
    with httpx.Client(base_url=f"http://127.0.0.1:{PANEL_PORT}", trust_env=False) as plant:
        plant.post("/api/faults/vfd_loss", json={}).raise_for_status()
        out["alarm"] = wait(lambda: "E-4100" in codes(), 20)
        plant.post("/api/faults/vfd_loss/clear", json={}).raise_for_status()
    out["restored"] = wait(lambda: backend.vfd_comm_ok() is True, 20)
finally:
    gateway.stop()
print("RESULT " + json.dumps(out), flush=True)
'''


def test_webhmi_reports_vfd_comm_loss(tmp_path):
    root = rip_root()
    cfg = tmp_path / "cfg"
    shutil.copytree(CFG, cfg, symlinks=True)
    device = tmp_path / "hy_vfd"
    ini = cfg / "linumert_plant_xyz_vfd.ini"
    text = ini.read_text(encoding="utf-8")
    text = text.replace("DISPLAY = qtvcp linumert", "DISPLAY = linumert_bez_ekranu")
    # Grzyb i sygnał życia (D35) nie są tu badane: jawne obejście tylko w tym teście.
    text = text.replace("HMI_ESTOP_BYPASS = 0", "HMI_ESTOP_BYPASS = 1")
    text = text.replace("HALFILE = ../../hal/", f"HALFILE = {CFG.parent.parent / 'hal'}/")
    text = "\n".join(x for x in text.splitlines() if not x.startswith("POSTGUI_HALFILE")) + "\n"
    text = text.replace("PORT = 47700", f"PORT = {PORT}")
    text = text.replace("DEVICE = /tmp/linumert-hy_vfd", f"DEVICE = {device}")
    text = text.replace("PROGRAM_PREFIX = ../../sim/nc_files",
                        f"PROGRAM_PREFIX = {ROOT / 'config/sim/nc_files'}")
    text = text.replace("TOOL_TABLE = ../../sim/linumert_xyz/tool.tbl",
                        f"TOOL_TABLE = {ROOT / 'config/sim/linumert_xyz/tool.tbl'}")
    ini.write_text(text, encoding="utf-8")
    script = cfg / "linumert_bez_ekranu"
    script.write_text("#!/bin/sh\nexec sleep 3600\n")
    script.chmod(0o755)
    plant = yaml.safe_load((CFG / "plant_vfd.yaml").read_text(encoding="utf-8"))
    plant["machine"] = str((CFG / plant["machine"]).resolve())
    plant["vfd"] = {"device": str(device)}
    plant_yaml = tmp_path / "plant.yaml"
    plant_yaml.write_text(yaml.safe_dump(plant), encoding="utf-8")
    (tmp_path / "driver.py").write_text(f"PANEL_PORT = {PANEL_PORT}\n" + DRIVER, encoding="utf-8")
    path = os.pathsep.join((str(ROOT / "core"), str(ROOT / "webhmi/server"),
                            os.environ.get("PYTHONPATH", "")))
    with installed_modules(root, tmp_path, ("lrt_net", "lrt_cia402", "lrt_estop2")), \
            plant_server(plant_yaml, PORT, "--panel", str(PANEL_PORT),
                         "--state-dir", str(tmp_path)):
        env = {**os.environ, "PYTHONPATH": path,
               "PATH": f"{cfg}:{os.environ.get('PATH', '')}"}
        cnc = start_linuxcnc(root, ini, env)
        try:
            ready = False
            for _ in range(60):
                time.sleep(0.5)
                if cnc.poll() is not None:
                    break
                probe = rip_run(root, "halcmd getp lrt-net.0.connected", cfg, env=env)
                if probe.stdout.strip() == "TRUE":
                    ready = True
                    break
            assert ready, (cnc.stdout.read() if cnc.poll() is not None else "brak połączenia")
            # Interpreter testów (venv z httpx i fastapi); `linuxcnc` daje rip-environment.
            python = shlex.quote(sys.executable)
            run = rip_run(root, f"{python} {shlex.quote(str(tmp_path / 'driver.py'))}", cfg,
                          timeout=120, env=env)
        finally:
            stop_linuxcnc(cnc, root, cfg)
    line = next((x for x in run.stdout.splitlines() if x.startswith("RESULT ")), None)
    assert line, run.stdout + run.stderr
    result = json.loads(line[len("RESULT "):])
    assert "E-4100" not in result["off"], result
    assert result["linked"] and "E-4100" not in result["before"], result
    assert result["alarm"] and result["restored"], result
