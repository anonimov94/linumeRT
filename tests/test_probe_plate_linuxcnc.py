# SPDX-License-Identifier: GPL-2.0-or-later
"""Sesja 033: sonda płytkowa (probe.type plate) na LinuxCNC + Plant.

Model-Author: Claude. Oczekiwane położenie styku pochodzi z `probe.target` i `probe.tip_length`
w machine.yaml. NIEZWERYFIKOWANE NA SPRZĘCIE.
"""

from pathlib import Path

import pytest
import yaml
from plant_session import run_generated_plant

ROOT = Path(__file__).resolve().parents[1]
MACHINE = ROOT / "config/machines/router_gantry_steppers.yaml"

DRIVER = r"""
mdi("G21 G90 G49 G54 G10 L2 P1 X0 Y0 Z0 R0")
def down():
    mdi("G91 G38.2 Z-100 F100")
    mdi("G91 G1 Z2 F300")
    values = []
    for _ in range(2):
        mdi("G91 G38.2 Z-4 F10")
        s.poll()
        values.append((s.probed_position[2], s.probe_tripped))
        mdi("G91 G1 Z2 F300")
    mdi("G90")
    return values
mdi("G53 G0 Z-5")
mdi("G53 G0 X130 Y130")
inside = down()
mdi("G53 G0 Z-5")
mdi("G53 G0 X200 Y200")            # poza obrysem płytki
mdi("G53 G0 Z-80")
mdi("G91 G38.3 Z-10 F100")         # bez styku: G38.3 nie zgłasza błędu
s.poll()
outside = s.probe_tripped
mdi("G90")
print("RESULT " + json.dumps({"on": on, "homed": homed, "inside": inside,
                              "outside": outside, "estop": s.estop}))
"""


# REQ-QA-02
@pytest.mark.linuxcnc
def test_plate_probe_touches_only_over_the_plate(tmp_path):
    result, _, _ = run_generated_plant(tmp_path, MACHINE, DRIVER, port=47853, timeout=600)
    assert result["on"] and result["homed"] and not result["estop"], result
    probe = yaml.safe_load(MACHINE.read_text(encoding="utf-8"))["probe"]
    expected = probe["target"]["max"][2] + probe["tip_length"]
    values = [value for value, _ in result["inside"]]
    assert all(tripped for _, tripped in result["inside"]), result
    assert not result["outside"], result
    assert abs(values[0] - values[1]) <= 0.002, values
    assert all(abs(value - expected) <= 0.02 for value in values), (expected, values)
