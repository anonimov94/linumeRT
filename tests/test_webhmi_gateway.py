"""Testy bramy web-hmi bez LinuxCNC: deadman jogu, polecenia, limit, schemat.

SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Claude
"""

import json

import pytest
from linumert.cnc import FakeMachine, Mode
from linumert_webhmi import Command, FakeBackend, Gateway, snapshot_to_dict
from linumert_webhmi.backend import CommandError
from linumert_webhmi.gateway import RateLimiter
from pydantic import ValidationError


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def make(mode=Mode.MANUAL, **kwargs):
    machine = FakeMachine(limits={"X": (-50.0, 50.0)})
    machine.estop_reset()
    machine.power_on()
    machine.home()
    machine.run_until_idle()
    machine.set_mode(mode)
    clock = Clock()
    gateway = Gateway(FakeBackend(machine, clock=clock), clock=clock, **kwargs)
    return gateway, machine, clock


def run(gateway, clock, seconds, step=0.02):
    for _ in range(round(seconds / step)):
        clock.t += step
        gateway.step()


def x(gateway):
    return gateway.snapshot()[1]["axes"][0]["position"]


def test_state_schema_is_json_serialisable_and_finite():
    gateway, _, _ = make()
    state = gateway.snapshot()[1]
    text = json.dumps(state, allow_nan=False)  # bez inf/nan
    assert '"schema": 1' in text
    assert state["task_state"] == "on" and state["mode"] == "manual"
    assert [a["name"] for a in state["axes"]] == ["X", "Y", "Z"]
    assert state["axes"][0]["soft_min"] == -50.0
    assert state["axes"][1]["soft_min"] == -1000.0


def test_snapshot_to_dict_maps_infinite_limits_to_null():
    from linumert.cnc.model import AxisSnapshot, MachineSnapshot

    snap = MachineSnapshot(timestamp=0.0, axes=(AxisSnapshot(name="X"),))
    state = snapshot_to_dict(snap)
    assert state["axes"][0]["soft_min"] is None and state["axes"][0]["soft_max"] is None
    json.dumps(state, allow_nan=False)


def test_jog_refresh_keeps_moving_and_deadman_stops_it():
    gateway, _, clock = make(jog_hold_s=0.4)
    jog = Command(cmd="jog", axis="X", speed=5.0)
    for _ in range(10):  # klient odświeża co 100 ms przez 1 s
        gateway.execute(jog)
        run(gateway, clock, 0.1)
    moved = x(gateway)
    assert moved == pytest.approx(5.0, abs=0.7)
    assert gateway.snapshot()[1]["jog_active"] == ["X"]
    run(gateway, clock, 1.0)  # klient znika: bez odświeżeń jog gaśnie po 0,4 s
    stopped = x(gateway)
    assert stopped - moved <= 5.0 * 0.5
    run(gateway, clock, 1.0)
    assert x(gateway) == pytest.approx(stopped)
    assert gateway.snapshot()[1]["jog_active"] == []


def test_losing_last_client_stops_jog_immediately():
    gateway, _, clock = make()
    gateway.client_connected()
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    run(gateway, clock, 0.1)
    gateway.client_disconnected()
    after = x(gateway)
    run(gateway, clock, 0.3)  # jeszcze w oknie deadmana, ale jog już zdjęty
    assert x(gateway) == pytest.approx(after)


def test_estop_and_stop_cancel_jog_and_estop_leaves_machine_off():
    gateway, _, clock = make()
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    run(gateway, clock, 0.1)
    gateway.execute(Command(cmd="estop"))
    held = x(gateway)
    run(gateway, clock, 0.3)
    assert x(gateway) == pytest.approx(held)
    assert gateway.snapshot()[1]["task_state"] == "estop"


def test_alarm_snapshot_contains_both_languages_and_preserves_cnc_message():
    gateway, machine, clock = make()
    gateway.execute(Command(cmd="estop"))
    assert not machine.power_on()
    run(gateway, clock, 0.02)
    alarms = {a["code"]: a for a in gateway.snapshot()[1]["alarms"]}
    assert alarms["E-1100"]["text"] == "Stan awaryjny (E-stop) jest aktywny."
    assert alarms["E-1100"]["text_en"] == "Emergency stop (E-stop) is active."
    raw = "zasilanie: wymagany reset E-stop"
    assert alarms["E-1000"]["text"] == f"Komunikat LinuxCNC: {raw}"
    assert alarms["E-1000"]["text_en"] == f"LinuxCNC message: {raw}"


def test_gateway_has_no_estop_reset_command():
    with pytest.raises(ValidationError):
        Command(cmd="estop_reset")
    gateway, _, _ = make()
    gateway.execute(Command(cmd="estop"))
    with pytest.raises(CommandError, match="reset E-stop|wlaczona|wymagany"):
        gateway.execute(Command(cmd="power_on"))  # bez resetu poza bramą


def test_machine_refusals_become_polish_command_errors():
    gateway, _, _ = make(Mode.MDI)
    with pytest.raises(CommandError, match="MANUAL"):
        gateway.execute(Command(cmd="jog", axis="X", speed=1.0))
    gateway.execute(Command(cmd="mdi", text="G0 X10"))


def test_command_validation_rejects_bad_input():
    for bad in (
        {"cmd": "jog", "axis": "X", "speed": 51.0},
        {"cmd": "jog", "axis": "X", "speed": float("inf")},
        {"cmd": "jog", "axis": "Q", "speed": 1.0},
        {"cmd": "mdi", "text": "G0 X1\nM30"},
        {"cmd": "mdi", "text": "   "},
        {"cmd": "mdi", "text": "G" * 201},
        {"cmd": "override", "feed": 2.5},
        {"cmd": "run", "from_line": 0},
        {"cmd": "format_disk"},
    ):
        with pytest.raises(ValidationError):
            Command.model_validate(bad)


def test_missing_arguments_are_rejected_by_gateway():
    gateway, _, _ = make()
    for cmd in (Command(cmd="jog", axis="X"), Command(cmd="mdi"), Command(cmd="mode"),
                Command(cmd="override")):
        with pytest.raises(CommandError):
            gateway.execute(cmd)


def test_rate_limiter_refills_over_time():
    clock = Clock()
    limiter = RateLimiter(rate=10.0, burst=3.0, clock=clock)
    assert [limiter.allow() for _ in range(4)] == [True, True, True, False]
    clock.t += 0.2  # +2 tokeny
    assert [limiter.allow() for _ in range(3)] == [True, True, False]


def test_gateway_rate_limit_blocks_command_flood():
    gateway, _, _ = make(command_rate=5.0)
    with pytest.raises(CommandError, match="zbyt wiele"):
        for _ in range(50):
            gateway.execute(Command(cmd="override", feed=1.0))


def test_heartbeat_reflects_recent_client_activity():
    gateway, _, clock = make()
    assert gateway.snapshot()[1]["heartbeat"] is False
    gateway.client_connected()
    run(gateway, clock, 0.1)
    assert gateway.snapshot()[1]["heartbeat"] is True
    run(gateway, clock, 2.0)  # klient milczy dłużej niż HEARTBEAT_S
    assert gateway.snapshot()[1]["heartbeat"] is False
    gateway.touch()
    run(gateway, clock, 0.1)
    assert gateway.snapshot()[1]["heartbeat"] is True


def test_stop_commands_are_not_rate_limited():
    gateway, _, _ = make(command_rate=2.0)
    for _ in range(2):
        gateway.execute(Command(cmd="override", feed=1.0))
    with pytest.raises(CommandError, match="zbyt wiele"):
        gateway.execute(Command(cmd="override", feed=1.0))
    for stop in ("estop", "stop", "pause", "jog_stop", "power_off"):
        try:
            gateway.execute(Command(cmd=stop))
        except CommandError as error:  # odmowa maszyny jest dozwolona, limiter nie
            assert "zbyt wiele" not in str(error)


def test_jog_belongs_to_one_session_and_dies_with_it():
    gateway, _, clock = make()
    gateway.client_connected("a")
    gateway.client_connected("b")
    jog = Command(cmd="jog", axis="X", speed=5.0)
    gateway.execute(jog, "a")
    with pytest.raises(CommandError, match="innej sesji"):
        gateway.execute(jog, "b")  # drugi klient nie przejmuje ani nie odświeża cudzego jogu
    run(gateway, clock, 0.1)
    gateway.client_disconnected("a")  # b jeszcze żyje, ale jog należał do a
    held = x(gateway)
    run(gateway, clock, 0.3)
    assert x(gateway) == pytest.approx(held)
    assert gateway.snapshot()[1]["jog_active"] == []
    gateway.execute(jog, "b")  # po zwolnieniu b może zacząć własny jog


def test_failed_jog_stop_is_retried_until_it_succeeds():
    gateway, machine, clock = make(jog_hold_s=0.2)
    backend = gateway.backend
    real_stop, failures = backend.jog_stop, {"left": 3}

    def flaky(axis):
        if failures["left"] > 0:
            failures["left"] -= 1
            raise RuntimeError("LinuxCNC nie odpowiada")
        real_stop(axis)

    backend.jog_stop = flaky
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    run(gateway, clock, 0.5)  # termin mija, stop zawodzi 3 razy, potem się udaje
    assert not machine._jog
    assert gateway.snapshot()[1]["jog_active"] == []


def test_deadman_runs_even_when_snapshot_fails():
    gateway, machine, clock = make(jog_hold_s=0.2)
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    gateway.backend.snapshot = lambda: (_ for _ in ()).throw(RuntimeError("odczyt"))
    clock.t += 0.5
    with pytest.raises(RuntimeError):
        gateway.step()
    assert not machine._jog  # wygaszenie jogu jest przed odczytem stanu


def test_poll_loop_error_stops_active_jog():
    gateway, machine, clock = make()
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    assert machine._jog

    def broken():
        raise RuntimeError("odczyt padł")

    class OneTurn:
        """Zdarzenie zatrzymania, które pozwala pętli wykonać dokładnie jeden obieg."""

        def __init__(self):
            self.turns = 0

        def wait(self, _period):
            self.turns += 1
            return self.turns > 1

        def set(self):
            self.turns = 99

    gateway.step = broken
    gateway._stop = OneTurn()
    gateway._loop()
    assert not machine._jog  # bez wiarygodnego odczytu jog nie trwa
    assert "odczyt padł" in gateway.snapshot()[1]["gateway_error"]


def _flaky_stop(gateway, failures):
    backend = gateway.backend
    real = backend.jog_stop
    left = {"n": failures}

    def stop(axis):
        if left["n"] > 0:
            left["n"] -= 1
            raise RuntimeError("LinuxCNC nie odpowiada")
        real(axis)

    backend.jog_stop = stop
    return left


def test_new_jog_is_blocked_until_failed_stop_is_confirmed():
    gateway, machine, clock = make()
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    left = _flaky_stop(gateway, failures=50)
    with pytest.raises(CommandError, match="niepotwierdzone"):
        gateway.execute(Command(cmd="jog_stop", axis="X"))  # nie udaje "ack"
    gateway.step()  # ponowienie nadal zawodzi, oś zostaje oczekująca
    assert gateway.snapshot()[1]["jog_stop_pending"] == ["X"]
    with pytest.raises(CommandError, match="zablokowany"):
        gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    left["n"] = 0  # LinuxCNC wraca
    run(gateway, clock, 0.05)
    assert gateway.snapshot()[1]["jog_stop_pending"] == []
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))  # teraz wolno
    run(gateway, clock, 0.05)
    assert gateway.snapshot()[1]["jog_active"] == ["X"]  # stary stop nie zabił nowego jogu


def test_pending_stop_all_does_not_cancel_a_later_jog():
    gateway, machine, clock = make()
    gateway.execute(Command(cmd="jog", axis="X", speed=5.0))
    left = _flaky_stop(gateway, failures=1)
    with pytest.raises(CommandError, match="niepotwierdzone"):
        gateway.execute(Command(cmd="estop"))
    run(gateway, clock, 0.05)  # ponowienie udaje się
    assert gateway.snapshot()[1]["jog_stop_pending"] == []
    assert left["n"] == 0


def test_rest_commands_do_not_create_a_permanent_session():
    gateway, _, clock = make()
    gateway.execute(Command(cmd="override", feed=1.0))  # sesja "local" (REST)
    run(gateway, clock, 2.0)
    assert gateway.snapshot()[1]["heartbeat"] is False  # REST nie udaje żywego ekranu
    gateway.client_connected("ws1")
    gateway.client_disconnected("ws1")
    assert not gateway.backend.machine._jog


def test_increment_held_does_not_repeat_and_requires_release_before_restart():
    gateway, _, clock = make()
    gateway.execute(Command(cmd="jog_increment", axis="X", speed=1, distance=1), "a")
    for _ in range(20):
        gateway.execute(Command(cmd="jog_keepalive", axis="X"), "a")
        run(gateway, clock, 0.1)
    assert x(gateway) == pytest.approx(1)
    with pytest.raises(CommandError, match="poprzedni"):
        gateway.execute(Command(cmd="jog_increment", axis="X", speed=1, distance=1), "a")
    with pytest.raises(CommandError, match="poprzedni"):
        gateway.execute(Command(cmd="jog", axis="X", speed=1), "a")
    gateway.execute(Command(cmd="jog_stop", axis="X"), "a")
    gateway.execute(Command(cmd="jog_increment", axis="X", speed=-5, distance=0.1), "a")
    run(gateway, clock, 0.1)
    assert x(gateway) == pytest.approx(0.9)


def test_increment_keepalive_is_owner_only_and_deadman_stops_slow_move():
    gateway, _, clock = make(jog_hold_s=0.2)
    gateway.client_connected("a")
    gateway.client_connected("b")
    gateway.execute(Command(cmd="jog_increment", axis="X", speed=0.1, distance=1), "a")
    with pytest.raises(CommandError, match="innej sesji"):
        gateway.execute(Command(cmd="jog_keepalive", axis="X"), "b")
    run(gateway, clock, 0.5)
    held = x(gateway)
    assert 0 < held < 0.03
    run(gateway, clock, 1)
    assert x(gateway) == held
    with pytest.raises(CommandError, match="brak aktywnego"):
        gateway.execute(Command(cmd="jog_keepalive", axis="X"), "a")


def test_increment_disconnect_and_global_stop_cancel_remaining_distance():
    for stopping in ("disconnect", "stop", "estop", "power_off"):
        gateway, _, clock = make()
        gateway.client_connected("a")
        gateway.execute(Command(cmd="jog_increment", axis="X", speed=0.1, distance=1), "a")
        run(gateway, clock, 0.1)
        if stopping == "disconnect":
            gateway.client_disconnected("a")
        else:
            gateway.execute(Command(cmd=stopping), "a")
        held = x(gateway)
        run(gateway, clock, 1)
        assert x(gateway) == held
        assert gateway.snapshot()[1]["jog_active"] == []


@pytest.mark.parametrize("distance", [0, -1, 1.01, float("nan"), float("inf")])
def test_increment_distance_rejects_unbounded_or_invalid_values(distance):
    with pytest.raises(ValidationError):
        Command(cmd="jog_increment", axis="X", speed=1, distance=distance)


def test_increment_preflight_refuses_unhomed_limit_and_wrong_mode():
    gateway, machine, _ = make(mode=Mode.MDI)
    with pytest.raises(CommandError, match="MANUAL"):
        gateway.execute(Command(cmd="jog_increment", axis="X", speed=1, distance=1))
    machine.set_mode(Mode.MANUAL)
    machine._pos["X"] = 49.5
    with pytest.raises(CommandError, match="limit"):
        gateway.execute(Command(cmd="jog_increment", axis="X", speed=1, distance=1))
    assert not machine._jog


def test_increment_failed_stop_is_retried_and_blocks_restart():
    gateway, _, clock = make()
    real_stop = gateway.backend.jog_stop
    failures = [3]

    def flaky(axis):
        if failures[0]:
            failures[0] -= 1
            raise RuntimeError("test stop failure")
        real_stop(axis)

    gateway.execute(Command(cmd="jog_increment", axis="X", speed=0.1, distance=1))
    gateway.backend.jog_stop = flaky
    with pytest.raises(CommandError, match="niepotwierdzone"):
        gateway.execute(Command(cmd="jog_stop", axis="X"))
    with pytest.raises(CommandError, match="niepotwierdzone"):
        gateway.execute(Command(cmd="jog_increment", axis="X", speed=1, distance=1))
    run(gateway, clock, 0.2)
    held = x(gateway)
    run(gateway, clock, 1)
    assert x(gateway) == held
    assert gateway.snapshot()[1]["jog_stop_pending"] == []


def test_drive_fault_uses_the_alarm_of_its_603f_code(monkeypatch):
    # Model-Author: Claude. Sesja 035.
    from linumert_webhmi.__main__ import _demo_machine
    from linumert_webhmi.backend import FakeBackend
    from linumert_webhmi.gateway import Gateway
    from linumert_webhmi.hal_link import HalPins

    backend = FakeBackend(_demo_machine())
    backend.drive_fault_axes = lambda: ("X",)
    backend.drive_error_codes = lambda axes: {"X": 0x2310}
    gateway = Gateway(backend, hal_pins=HalPins(lambda *a: None, 0))
    gateway.step()
    codes = [a["code"] for a in gateway.snapshot()[1]["alarms"]]
    assert "E-4203" in codes and "E-4200" not in codes

    # Kod potrafi wrócić do zera przy trwającej awarii: bez drugiego, ogólnego alarmu.
    backend.drive_error_codes = lambda axes: {"X": 0}
    gateway.step()
    assert "E-4200" not in [a["code"] for a in gateway.snapshot()[1]["alarms"]]


def test_vfd_comm_loss_raises_e4100_after_debounce():  # Model-Author: Claude
    from linumert_webhmi.__main__ import _demo_machine
    from linumert_webhmi.gateway import VFD_LOSS_S
    from linumert_webhmi.hal_link import HalPins

    now = [100.0]
    link = [True]
    backend = FakeBackend(_demo_machine())
    backend.vfd_comm_ok = lambda: link[0]
    gateway = Gateway(backend, clock=lambda: now[0], hal_pins=HalPins(lambda *a: None, 0))

    def rows():
        gateway.step()
        return [a for a in gateway.snapshot()[1]["alarms"] if a["code"] == "E-4100"]

    assert rows() == []
    link[0] = False
    assert rows() == []
    link[0], now[0] = True, now[0] + VFD_LOSS_S / 2  # krótka przerwa zeruje odliczanie
    assert rows() == []
    link[0] = False
    assert rows() == []
    now[0] += VFD_LOSS_S
    assert len(rows()) == 1
    now[0] += 1
    assert [a["count"] for a in rows()] == [1]


@pytest.mark.parametrize("ok", [None, True])
def test_no_vfd_alarm_without_vfd_or_with_healthy_link(ok):
    from linumert_webhmi.__main__ import _demo_machine
    from linumert_webhmi.hal_link import HalPins

    now = [0.0]
    backend = FakeBackend(_demo_machine())
    backend.vfd_comm_ok = lambda: ok
    gateway = Gateway(backend, clock=lambda: now[0], hal_pins=HalPins(lambda *a: None, 0))
    for _ in range(3):
        gateway.step()
        now[0] += 10
    assert "E-4100" not in [a["code"] for a in gateway.snapshot()[1]["alarms"]]


@pytest.mark.parametrize(("enable", "ok", "expected"), [
    (False, False, None), (True, False, False), (True, True, True)])
def test_vfd_link_is_judged_only_while_hy_vfd_is_enabled(monkeypatch, enable, ok, expected):
    import sys
    from types import SimpleNamespace

    from linumert_webhmi.backend import LinuxCNCBackend

    pins = {"vfd.enable": enable, "vfd.hycomm-ok": ok}
    monkeypatch.setitem(sys.modules, "hal", SimpleNamespace(get_value=pins.__getitem__))
    assert LinuxCNCBackend.vfd_comm_ok(None) is expected
