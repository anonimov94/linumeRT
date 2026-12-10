"""Testy aplikacji web-hmi (REST + WebSocket) bez LinuxCNC.

SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Claude
"""

from threading import Event

import pytest
from linumert.access import MAX_FAILURES, AccessStore
from linumert.cnc import FakeMachine, Mode
from linumert_webhmi import FakeBackend, Gateway, create_app
from linumert_webhmi.app import MAX_CLIENTS, MAX_MESSAGE_BYTES
from linumert_webhmi.roles import WebRoles
from starlette.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

TOKEN = "t" * 24
HEADERS = {"x-linumert-token": TOKEN}
BASE = "http://127.0.0.1:8765"


@pytest.fixture
def gateway():
    machine = FakeMachine()
    machine.estop_reset()
    machine.power_on()
    machine.home()
    machine.run_until_idle()
    machine.set_mode(Mode.MANUAL)
    return Gateway(FakeBackend(machine))


@pytest.fixture
def client(gateway):
    return TestClient(create_app(gateway, TOKEN), base_url=BASE)


def connect(client, **headers):
    """TestClient WebSocket zawsze wysyła Host: testserver, więc ustawiamy go jak przeglądarka."""
    return client.websocket_connect("/ws", headers={"host": "127.0.0.1:8765", **headers})


def hello(ws, token=TOKEN):
    ws.send_json({"auth": token})
    return ws.receive_json()


def test_token_must_be_long_enough(gateway):
    with pytest.raises(ValueError):
        create_app(gateway, "krotki")


def test_health_is_open_state_and_command_need_token(client):
    assert client.get("/api/health").json()["ok"] is True
    assert client.get("/api/state").status_code == 401
    assert client.get("/api/state", headers={"x-linumert-token": "zly" * 8}).status_code == 401
    assert client.post("/api/command", json={"cmd": "estop"}).status_code == 401
    state = client.get("/api/state", headers=HEADERS).json()["state"]
    assert state["task_state"] == "on" and state["schema"] == 1


def test_foreign_host_header_is_rejected(gateway):
    app = create_app(gateway, TOKEN)
    rebinding = TestClient(app, base_url="http://evil.example:8765")
    assert rebinding.get("/api/health").status_code == 403
    assert TestClient(app, base_url="http://localhost:8765").get("/api/health").status_code == 200


def test_rest_command_ok_conflict_and_validation(client):
    ok = client.post("/api/command", headers=HEADERS, json={"cmd": "jog", "axis": "X",
                                                            "speed": 1.0})
    assert ok.status_code == 200
    client.post("/api/command", headers=HEADERS, json={"cmd": "estop"})
    refused = client.post("/api/command", headers=HEADERS, json={"cmd": "jog", "axis": "X",
                                                                 "speed": 1.0})
    assert refused.status_code == 409 and "wlaczona" in refused.json()["detail"]
    bad = client.post("/api/command", headers=HEADERS, json={"cmd": "jog", "axis": "X",
                                                             "speed": 999})
    assert bad.status_code == 422


def test_websocket_auth_state_and_command(client, gateway):
    with connect(client) as ws:
        first = hello(ws)
        assert first["type"] == "state" and first["state"]["task_state"] == "on"
        ws.send_json({"id": 7, "cmd": "jog", "axis": "X", "speed": 2.0})
        seen = []
        for _ in range(20):
            message = ws.receive_json()
            seen.append(message)
            if message["type"] == "ack":
                break
        assert {"type": "ack", "id": 7} in seen
        ws.send_json({"id": 8, "cmd": "estop"})
        ws.send_json({"id": 9, "cmd": "jog", "axis": "X", "speed": 2.0})
        replies = {}
        while 9 not in replies:
            message = ws.receive_json()
            if message["type"] in ("ack", "error"):
                replies[message["id"]] = message
        assert replies[9]["type"] == "error" and "wlaczona" in replies[9]["message"]


def test_websocket_wrong_token_and_no_auth_are_closed(client):
    with connect(client) as ws:
        ws.send_json({"auth": "zly" * 8})
        with pytest.raises(WebSocketDisconnect) as info:
            ws.receive_json()
        assert info.value.code == 4401
    with connect(client) as ws:
        ws.send_text("to nie jest json")
        with pytest.raises(WebSocketDisconnect) as info:
            ws.receive_json()
        assert info.value.code == 4401


def test_websocket_foreign_origin_is_rejected(client):
    with pytest.raises(WebSocketDisconnect) as info:
        with connect(client, origin="http://evil.example"):
            pass
    assert info.value.code == 4403
    with connect(client, origin=BASE) as ws:
        assert hello(ws)["type"] == "state"


def test_websocket_foreign_host_is_rejected(client):
    with pytest.raises(WebSocketDisconnect) as info:
        with connect(client, host="evil.example:8765"):
            pass
    assert info.value.code == 4403


def test_websocket_oversized_and_invalid_messages_get_errors(client):
    with connect(client) as ws:
        hello(ws)
        ws.send_text("x" * (MAX_MESSAGE_BYTES + 1))
        ws.send_json({"id": 1, "cmd": "format_disk"})
        errors = []
        while len(errors) < 2:
            message = ws.receive_json()
            if message["type"] == "error":
                errors.append(message)
        assert "za duża" in errors[0]["message"]
        assert errors[1]["id"] == 1 and "niepoprawne" in errors[1]["message"]


def test_websocket_disconnect_stops_jog(client, gateway):
    with connect(client) as ws:
        hello(ws)
        ws.send_json({"id": 1, "cmd": "jog", "axis": "X", "speed": 2.0})
        while ws.receive_json().get("type") != "ack":
            pass
        assert gateway.backend.machine._jog  # jog trwa
    assert not gateway.backend.machine._jog  # rozłączenie ostatniego klienta zdjęło jog


def test_client_limit(client):
    sockets = []
    try:
        for _ in range(MAX_CLIENTS):
            ws = connect(client).__enter__()
            hello(ws)
            sockets.append(ws)
        with pytest.raises(WebSocketDisconnect) as info:
            with connect(client) as extra:
                extra.receive_json()
        assert info.value.code == 4429
    finally:
        for ws in sockets:
            ws.__exit__(None, None, None)


def test_websocket_non_string_token_is_closed_cleanly(client):
    with connect(client) as ws:
        ws.send_json({"auth": 123})
        with pytest.raises(WebSocketDisconnect) as info:
            ws.receive_json()
        assert info.value.code == 4401


def test_two_websocket_sessions_cannot_share_a_jog(client):
    with connect(client) as first, connect(client) as second:
        hello(first)
        hello(second)
        first.send_json({"id": 1, "cmd": "jog", "axis": "X", "speed": 2.0})
        while first.receive_json().get("type") != "ack":
            pass
        second.send_json({"id": 2, "cmd": "jog", "axis": "X", "speed": 2.0})
        while True:
            message = second.receive_json()
            if message["type"] in ("ack", "error"):
                break
        assert message["type"] == "error" and "innej sesji" in message["message"]


@pytest.mark.parametrize("origin", [
    "http://evil.example", "null", "http://127.0.0.1:8765@evil.example",
    "http://user@127.0.0.1:8765", "http://127.0.0.1:8765/path", "ftp://127.0.0.1",
    "http://127.0.0.1:99999", "http://127.0.0.1.evil.example", "javascript:alert(1)",
])
def test_odd_origins_are_rejected(client, origin):
    with pytest.raises(WebSocketDisconnect) as info:
        with connect(client, origin=origin):
            pass
    assert info.value.code == 4403


@pytest.mark.parametrize("origin", ["http://127.0.0.1:8765", "http://localhost:8765",
                                    "http://[::1]:8765", "https://localhost"])
def test_loopback_origins_are_accepted(client, origin):
    with connect(client, origin=origin) as ws:
        assert hello(ws)["type"] == "state"


def test_websocket_alive_message_refreshes_session_without_reply(client, gateway):  # REQ-QA-03
    """``{"alive":1}`` z karty (co 250 ms) odświeża sesję dla ``heartbeat``; brak ack i błędu."""
    calls = []
    original = gateway.touch
    gateway.touch = lambda session="local": (calls.append(session), original(session))
    with connect(client) as ws:
        hello(ws)
        ws.send_text('{"alive":1}')
        ws.send_text('{"alive":1}')
        ws.send_json({"id": 3, "cmd": "jog_stop"})
        replies = []
        while not any(m.get("id") == 3 for m in replies):
            message = ws.receive_json()
            if message["type"] in ("ack", "error"):
                replies.append(message)
    assert [m["id"] for m in replies] == [3]  # alive bez odpowiedzi
    assert len(calls) >= 3 and calls[0] == calls[1] != "local"


def test_static_files_are_revalidated(client):  # REQ-QA-03
    """Bez pamięci podręcznej bez sprawdzenia: stary JS bez sygnału życia dałby E-STOP."""
    response = client.get("/js/connection.js")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-cache"


def role_command(socket, command):
    socket.send_json({"id": 11, **command})
    for _ in range(20):
        reply = socket.receive_json()
        if reply["type"] == "role":
            assert reply["id"] == 11
            return reply["role"], reply["code"]
    pytest.fail("Brak odpowiedzi na zmianę roli")


def test_webhmi_role_isolated_and_resets_on_disconnect(gateway, tmp_path):
    path = tmp_path / "access.sqlite"
    store = AccessStore(path)
    store.set_pin("technolog", "5029")
    store.set_pin("serwis", "6073")
    client = TestClient(create_app(gateway, TOKEN, access_db=path), base_url=BASE)
    with connect(client) as first, connect(client) as second:
        assert hello(first)["access"]["role"] == hello(second)["access"]["role"] == "operator"
        assert role_command(first, {"cmd": "role_login", "role": "technolog",
                                    "pin": "5029"}) == ("technolog", "ok")
        assert role_command(second, {"cmd": "role_logout"}) == ("operator", "ok")
        assert role_command(first, {"cmd": "role_logout"}) == ("operator", "ok")
        assert role_command(first, {"cmd": "role_login", "role": "serwis",
                                    "pin": "6073"}) == ("serwis", "ok")
    with connect(client) as reconnected:
        assert hello(reconnected)["access"]["role"] == "operator"
    assert store.history(action="login")[0][1:3] == ("serwis", "login")
    assert store.history(action="logout")[0][1:3] == ("technolog", "logout")
    store.close()


def test_webhmi_pin_budget_cannot_reset_on_reconnect(gateway, tmp_path):
    path = tmp_path / "access.sqlite"
    store = AccessStore(path)
    store.set_pin("technolog", "5029")
    client = TestClient(create_app(gateway, TOKEN, access_db=path), base_url=BASE)
    for _ in range(MAX_FAILURES):
        with connect(client) as ws:
            hello(ws)
            assert role_command(ws, {"cmd": "role_login", "role": "technolog",
                                     "pin": "0000"}) == ("operator", "denied")
    with connect(client) as ws:
        hello(ws)
        assert role_command(ws, {"cmd": "role_login", "role": "technolog",
                                 "pin": "5029"}) == ("operator", "denied")
    assert len(store.history(action="login.failed")) == MAX_FAILURES
    assert store.history(action="login.locked")
    store.close()


def test_default_webhmi_has_no_pin_ui(client):
    with connect(client) as ws:
        assert "access" not in hello(ws)
        assert role_command(ws, {"cmd": "role_login", "role": "serwis",
                                 "pin": "6073"}) == ("operator", "unavailable")



def test_webhmi_stop_while_pin_is_checked(gateway, tmp_path, monkeypatch):
    started, release = Event(), Event()

    def slow_pin(_self, role, _request):
        started.set()
        assert release.wait(5)
        return role, "denied"

    monkeypatch.setattr(WebRoles, "change", slow_pin)
    client = TestClient(create_app(gateway, TOKEN, access_db=tmp_path / "access.sqlite"),
                        base_url=BASE)
    with connect(client) as ws:
        hello(ws)
        ws.send_json({"id": 11, "cmd": "role_login", "role": "technolog", "pin": "5029"})
        try:
            assert started.wait(2)
            ws.send_json({"id": 12, "cmd": "stop"})
            for _ in range(20):
                reply = ws.receive_json()
                if reply["type"] != "state":
                    break
            assert reply == {"type": "ack", "id": 12}
        finally:
            release.set()


def test_webhmi_offset_commands_require_technologist(gateway, tmp_path, monkeypatch):
    path = tmp_path / "access.sqlite"
    store = AccessStore(path)
    store.set_pin("technolog", "5029")
    store.close()
    dispatched = []

    def capture(command, session="local"):
        dispatched.append((command.cmd, session))

    monkeypatch.setattr(gateway, "execute", capture)
    client = TestClient(create_app(gateway, TOKEN, access_db=path), base_url=BASE)
    zero = {"cmd": "work_zero", "axis": "X"}
    probe = {"cmd": "probe", "axis": "Z", "direction": -1, "probe_distance": 1, "probe_value": 0}

    def reply(ws, command):
        ws.send_json({"id": 12, **command})
        for _ in range(20):
            message = ws.receive_json()
            if message["type"] in ("ack", "error"):
                assert message["id"] == 12
                return message
        pytest.fail("Brak odpowiedzi na polecenie offsetu")

    mdi = {"cmd": "mdi", "text": "G10 L20 P1 X0"}  # to samo co zerowanie, przez MDI
    for command in (zero, probe, mdi):
        assert client.post("/api/command", headers=HEADERS, json=command).status_code == 403
    with connect(client) as first, connect(client) as second:
        hello(first)
        hello(second)
        for command in (zero, probe, mdi):
            denied = reply(first, command)
            assert denied["type"] == "error" and "technologa" in denied["message"]
        assert role_command(first, {"cmd": "role_login", "role": "technolog",
                                    "pin": "5029"}) == ("technolog", "ok")
        assert reply(first, zero)["type"] == "ack"
        assert reply(second, probe)["type"] == "error"
        assert role_command(first, {"cmd": "role_logout"}) == ("operator", "ok")
        assert reply(first, zero)["type"] == "error"
    assert [command for command, _ in dispatched] == ["work_zero"]


def test_webhmi_logout_drops_role_if_audit_is_unavailable(gateway, tmp_path):
    path = tmp_path / "access.sqlite"
    store = AccessStore(path)
    store.set_pin("technolog", "5029")
    store.close()
    client = TestClient(create_app(gateway, TOKEN, access_db=path), base_url=BASE)
    with connect(client) as ws:
        hello(ws)
        assert role_command(ws, {"cmd": "role_login", "role": "technolog",
                                 "pin": "5029"}) == ("technolog", "ok")
        path.rename(tmp_path / "access.offline")
        assert role_command(ws, {"cmd": "role_logout"}) == ("operator", "unavailable")
