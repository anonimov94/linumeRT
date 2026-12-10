# Model-Author: Claude. Sesja 037: kompletność PL/EN klienta WebHMI.
import re
from html.parser import HTMLParser
from pathlib import Path

STATIC = Path(__file__).parents[1] / "webhmi/server/linumert_webhmi/static"
# Napisy identyczne w obu językach (nazwy, jednostki, symbole).
NEUTRAL = {
    "linumeRT | Cyberdeck", "L", "R", "LINUMERT // OPERATOR INTERFACE", "CYBERDECK", "PoC",
    "Język / Language", "Polski", "English", "mm", "Limit", "FERR", "JOG ±", "LIMIT 30 FPS",
    "X — · Y — · Z —", "SCHEMA —", "Interpreter", "MANUAL", "MDI", "AUTO", "RUN", "PAUSE",
    "RESUME", "STOP", "Reset", "PIN", "Operator", "X = 0", "Y = 0", "Z = 0", "XYZ = 0",
    "X", "Y", "Z", "Program .lnx", "X [mm]", "Y [mm]", "Z [mm]", "G54", "G55", "G56", "G57",
    "G58", "G59", "LinuxCNC + Plant", "LinuxCNC sim", "10.0 mm/s",
    "linumeRT // CYBERDECK / PROOF OF CONCEPT",
}
ATTRIBUTES = ("aria-label", "placeholder", "title")
VOID = {"meta", "link", "input", "br", "img", "hr"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.missing = [], []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for name in ATTRIBUTES:
            value = attrs.get(name) or ""
            if re.search("[A-Za-z]{3}", value) and f"data-en-{name}" not in attrs \
                    and value not in NEUTRAL:
                self.missing.append(f"{name}={value}")
        if tag not in VOID:
            self.stack.append([tag, "data-en" in attrs, True])

    def handle_endtag(self, tag):
        if tag not in VOID:
            self.stack.pop()
        if self.stack:
            self.stack[-1][2] = False  # tylko pierwszy węzeł tekstu przełącza język

    def handle_data(self, data):
        text = data.strip()
        if not text or not re.search("[^\\W\\d_]", text) or text in NEUTRAL:
            return
        _, marked, first = self.stack[-1]
        if not (marked and first):
            self.missing.append(text)


def test_static_page_has_english_for_every_label():
    page = Page()
    page.feed((STATIC / "index.html").read_text(encoding="utf-8"))
    assert page.missing == []


def _outside_translations(source: str) -> str:
    """Usuwa komentarze, pary ["pl", "en"] i argumenty wywołań text()/render()/t()."""
    source = re.sub(r"/\*.*?\*/|(?<![:\"'])//[^\n]*", "", source, flags=re.S)
    string = r"\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'"
    source = re.sub(rf"\[\s*(?:{string})\s*,\s*(?:{string})\s*\]", "[]", source)
    out, index = [], 0
    calls = "text|render|translate|publish|status|result|banner|pair|t"
    for match in re.finditer(rf"(?<![\w$])(?:{calls})\(", source):
        if match.start() < index:
            continue
        depth, position, quote = 1, match.end(), None
        while depth and position < len(source):
            char = source[position]
            if quote:
                if char == "\\":
                    position += 1
                elif char == quote:
                    quote = None
            elif char in "\"'`":
                quote = char
            else:
                depth += {"(": 1, ")": -1}.get(char, 0)
            position += 1
        out.append(source[index:match.end()])
        index = position
    out.append(source[index:])
    return "".join(out)


def test_scripts_have_no_untranslated_polish_literals():
    # Heurystyka: literał z polskim znakiem musi być w parze PL/EN.
    found = []
    for path in sorted((STATIC / "js").glob("*.js")):
        for literal in re.findall(r"\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'",
                                  _outside_translations(path.read_text(encoding="utf-8"))):
            if re.search("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]", literal):
                found.append(f"{path.name}: {literal}")
    assert found == []
