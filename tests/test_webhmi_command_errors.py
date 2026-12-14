# SPDX-License-Identifier: GPL-2.0-or-later
"""Odmowy poleceń WebHMI w obu językach. Model-Author: Claude · sesja 037."""

import ast
from pathlib import Path

import pytest
from linumert_webhmi import create_app
from linumert_webhmi.__main__ import _demo_machine
from linumert_webhmi.backend import CommandError, FakeBackend
from linumert_webhmi.gateway import Gateway
from starlette.testclient import TestClient

SERVER = Path(__file__).resolve().parents[1] / "webhmi/server/linumert_webhmi"
HOST = "127.0.0.1:8765"
TOKEN = "local-test-command-errors"


def _refusals():
    for path in sorted(SERVER.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "CommandError":
                yield f"{path.name}:{node.lineno}", node


def test_every_command_refusal_has_an_english_text():
    calls = list(_refusals())
    assert len(calls) > 50
    assert [where for where, node in calls if len(node.args) != 2] == []


@pytest.mark.parametrize(("command", "english"), [
    ({"cmd": "mdi"}, "MDI: missing text"),
    ({"cmd": "tool_confirm"}, "Manual tool change is unavailable"),
])
def test_websocket_refusal_carries_both_languages(command, english):
    gateway = Gateway(FakeBackend(_demo_machine()))
    client = TestClient(create_app(gateway, TOKEN), base_url=f"http://{HOST}")
    with client, client.websocket_connect("/ws", headers={"host": HOST}) as ws:
        ws.send_json({"auth": TOKEN})
        ws.receive_json()
        ws.send_json({"id": 1, **command})
        while (reply := ws.receive_json()).get("id") != 1:
            pass
    assert reply["type"] == "error"
    assert reply["message_en"] == english and reply["message"] != english


def test_refusal_keeps_the_polish_text_as_its_string():
    error = CommandError("po polsku", "in English")
    assert str(error) == "po polsku" and error.message_en == "in English"
