# Model-Author: Claude. Sesje 036/038: MDI nie omija roli wymaganej dla offsetów i sondy.
import pytest
from linumert_webhmi.roles import offset_role_required


@pytest.mark.parametrize("text", [
    "G10 L20 P1 X0", "g10l2p1x0", "G 1 0 L20 P1 X0", "G010 L2 P1 X0", "G92 X0", "G92.1",
    "G28.1", "G30.1", "G38.2 Z-10 F50", "M61 Q3", "G43.1 Z5", "#5221=10", "G[5+5] L2 P1 X0",
    "o<lrt_probe> call", "(komentarz) G10 L20 P1 X0",
])
def test_operator_mdi_cannot_change_offsets_or_probe(text):
    assert offset_role_required("mdi", "operator", text)
    assert not offset_role_required("mdi", "technolog", text)


@pytest.mark.parametrize("text", [
    "G0 X10", "G1 X10 F100", "G21 G90", "G54", "M3 S1000", "T2 M6", "G43 H2", "G100",
    "G0 X1 (potem G10)", "G0 X1 ; G92",
])
def test_operator_keeps_ordinary_mdi(text):
    assert not offset_role_required("mdi", "operator", text)
