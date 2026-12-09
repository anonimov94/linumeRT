# Model-Author: Claude. Sesja 034: typ, D, L i opis narzędzia w dialogu ręcznego M6.
import pytest
from linumert.tools.db import Tool, ToolDB
from linumert_webhmi.tool_info import ToolInfo


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "tools.db"
    with ToolDB(path) as db:
        db.add(Tool(2, 2, type="flat", description="Frez zgrubny",
                    params={"d": 6.0, "d_wear": -0.02, "l": 40.0, "flute_length": 15.0},
                    offsets={"Z": 41.5}))
        db.add(Tool(3, 3))
    return path


def test_reads_type_diameter_length_and_description(database):
    assert ToolInfo(database)(2) == {"status": "ok", "type": "flat", "d": 5.98,
                                     "l": 41.5, "description": "Frez zgrubny"}


def test_missing_values_stay_unknown(database):
    assert ToolInfo(database)(3) == {"status": "ok", "type": None, "d": None,
                                     "l": None, "description": ""}


def test_unknown_tool_and_unreadable_database_are_reported(database, tmp_path):
    assert ToolInfo(database)(9) == {"status": "missing"}
    assert ToolInfo(tmp_path / "none.db")(2) == {"status": "error"}
    (tmp_path / "bad.db").write_text("to nie jest baza")
    assert ToolInfo(tmp_path / "bad.db")(2) == {"status": "error"}
    assert not (tmp_path / "none.db").exists()


def test_gateway_adds_tool_data_once_per_request(database):
    from linumert_webhmi.__main__ import _demo_machine
    from linumert_webhmi.backend import FakeBackend
    from linumert_webhmi.gateway import Gateway
    from linumert_webhmi.hal_link import TOOL_NUMBER, TOOL_REQUEST, HalPins, ManualToolChange

    pins = {TOOL_REQUEST: True, TOOL_NUMBER: 2}
    hal = HalPins(pins.__setitem__, 0)
    hal.manual_toolchange = ManualToolChange(pins.__getitem__, pins.__setitem__)
    lookups = []

    def lookup(number):
        lookups.append(number)
        return ToolInfo(database)(number)

    backend = FakeBackend(_demo_machine())
    backend.machine.estop_reset()
    backend.machine.power_on()
    gateway = Gateway(backend, hal_pins=hal, tool_info=lookup)
    gateway.client_connected()
    gateway.step()
    gateway.step()
    assert gateway.snapshot()[1]["manual_m6"]["info"]["type"] == "flat"
    assert lookups == [2]

    pins[TOOL_NUMBER] = 0
    gateway.step()
    assert "info" not in gateway.snapshot()[1]["manual_m6"]
    assert lookups == [2]
