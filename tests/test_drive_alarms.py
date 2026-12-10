# Model-Author: Claude. Sesja 035: kod 603Fh napędu na alarm z katalogu.
import pytest
from linumert.alarms import catalog as alarms
from linumert.diag.cia402 import DRIVE_ALARMS, drive_alarm


@pytest.mark.parametrize("code", sorted(DRIVE_ALARMS))
def test_every_mapped_code_formats_in_both_languages(code):
    name, params = drive_alarm(code, "X")
    for lang in ("pl", "en"):
        text = alarms.load_catalog().format(name, lang, **params)
        assert "{" not in text


def test_overcurrent_and_unknown_codes():
    assert drive_alarm(0x2310, "Y") == ("E-4203", {"axis": "Y"})
    assert drive_alarm(0, "X") == ("E-4200", {"axis": "X", "error_code": "—"})
    assert drive_alarm(0x1234, "X") == ("E-4200", {"axis": "X", "error_code": "0x1234"})
