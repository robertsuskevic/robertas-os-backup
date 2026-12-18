import importlib.util
from datetime import date
from pathlib import Path

spec = importlib.util.spec_from_file_location("ea", Path(__file__).resolve().parents[1] / "tools" / "exec_archyvuoti.py")
ea = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ea)

T = """# x

| ID | Užduotis | Sritis | Tikslas | Terminas | Prioritetas | Deleguota kam | Būsena |
|---|---|---|---|---|---|---|---|
| T-002 | B | VFA | 01 | 2026-12-20 | 🟠 PLAN | – | Atvira |
| T-001 | A | VFA | 01 | – | ✅ DONE | – | Atlikta 12-08: ok |
| T-003 | C | VFA | 01 | – | ✅ DONE | – | Atlikta 12-10: šiandien |
| T-004 | D | VFA | 01 | 2026-12-11 | 🔴 DO | – | Atvira |
"""


def test_archives_only_past_done_and_sorts(tmp_path):
    p = tmp_path / "tasks.md"
    p.write_text(T, encoding="utf-8")
    new, moved, header = ea.process(p, date(2026, 12, 10), True)
    assert [m.split("|")[1].strip() for m in moved] == ["T-001"]
    ids = [l.split("|")[1].strip() for l in new.splitlines() if l.startswith("| T-")]
    assert ids == ["T-004", "T-002", "T-003"]


def test_year_rollover():
    h = ["ID", "Prioritetas", "Būsena"]
    assert ea.done_on(["T-1", "✅ DONE", "Atlikta 12-30"], h, date(2027, 1, 2)) == date(2026, 12, 30)
