"""Readiness of the Plant subprocess in RIP tests.

SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Codex
"""

import io
from pathlib import Path
from unittest.mock import Mock

import pytest
import rip_support as rip


def test_plant_waits_for_marker_from_the_spawned_process(monkeypatch):
    proc = Mock()
    proc.poll.return_value = None
    marker = None

    def start(argv, **_kwargs):
        nonlocal marker
        marker = Path(argv[argv.index("--ready-file") + 1])
        return proc

    def announce(_seconds):
        assert marker is not None and not marker.exists()
        marker.touch()

    monkeypatch.setattr(rip.subprocess, "Popen", start)
    monkeypatch.setattr(rip.time, "sleep", announce)
    with rip.plant_server(Path("machine.yaml"), 19521) as actual:
        assert actual is proc and marker.is_file()
    proc.terminate.assert_called_once()
    proc.wait.assert_called_once_with(timeout=10)
    assert not marker.exists()


def test_plant_without_readiness_marker_does_not_yield(monkeypatch):
    proc = Mock()
    proc.poll.return_value = None
    monkeypatch.setattr(rip.subprocess, "Popen", Mock(return_value=proc))
    monkeypatch.setattr(rip.time, "monotonic", Mock(side_effect=(0, 21)))
    with pytest.raises(pytest.fail.Exception, match="nie zgłosił gotowości"):
        with rip.plant_server(Path("machine.yaml"), 19521):
            pytest.fail("Test rozpoczął się bez potwierdzenia gotowości Plant")
    proc.terminate.assert_called_once()


def test_plant_exit_before_ready_reports_process_output(monkeypatch):
    proc = Mock(returncode=1, stdout=io.StringIO("gniazdo UDP zajęte"))
    proc.poll.return_value = 1
    monkeypatch.setattr(rip.subprocess, "Popen", Mock(return_value=proc))
    with pytest.raises(pytest.fail.Exception, match="gniazdo UDP zajęte"):
        with rip.plant_server(Path("machine.yaml"), 19521):
            pytest.fail("Test rozpoczął się bez procesu Plant")
    proc.terminate.assert_not_called()
