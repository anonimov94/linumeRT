"""WebHMI PIN verification using the common access store.

SPDX-License-Identifier: GPL-2.0-or-later
Model-Author: Codex
"""

import sqlite3
from contextlib import closing
from pathlib import Path
from threading import Lock

from linumert.access import (
    PIN_MAX,
    PIN_MIN,
    ROLES,
    AccessError,
    AccessStore,
    Session,
    rank,
    required_role,
)

OFFSET_ROLE_REQUIRED = "Zmiana offsetu detalu wymaga roli technologa."


def offset_role_required(command: str, role: str) -> bool:
    return command in ("work_zero", "probe") and rank(role) < rank(required_role("offsets.edit"))


class WebRoles:
    """One attempt budget for the gateway; elevated roles belong to individual sockets."""

    def __init__(self, path: Path):
        self._path = path
        self._lock = Lock()
        self._failures = 0
        self._locked_until = 0.0

    def change(self, current: str, request: dict) -> tuple[str, str]:
        command = request.get("cmd")
        role, pin = request.get("role"), request.get("pin")
        fallback_role = "operator" if command == "role_logout" else current
        if command == "role_login" and (
            role not in ROLES[1:] or not isinstance(pin, str)
            or not PIN_MIN <= len(pin) <= PIN_MAX or not pin.isdigit()
        ):
            return current, "denied"
        if not self._lock.acquire(blocking=False):
            return fallback_role, "busy"
        try:
            if not self._path.is_file():
                return fallback_role, "unavailable"
            with closing(AccessStore(self._path)) as store:
                session = Session(store, login_role=current, failures=self._failures,
                                  locked_until=self._locked_until)
                try:
                    if command == "role_logout":
                        session.logout()
                    else:
                        session.login(role, pin)
                    return session.role, "ok"
                except AccessError:
                    return current, "denied"
                finally:
                    self._failures = session.failures
                    self._locked_until = session.locked_until
        except (OSError, sqlite3.Error, ValueError):
            return fallback_role, "unavailable"
        finally:
            self._lock.release()
