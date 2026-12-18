import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("inv", Path(__file__).resolve().parents[1] / "tools" / "inventory.py")
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)

HDR = "| ID | Užduotis | Sritis | Tikslas | Terminas | Prioritetas | Deleguota kam | Būsena |\n|---|---|---|---|---|---|---|---|\n"


def _ws(tmp_path, rows, finds=("a", "b")):
    r = tmp_path / "R"
    (r / "01_EXECUTIVE_OFFICE" / "archyvas").mkdir(parents=True)
    (r / "07_AUTOMATIONS").mkdir()
    (r / "08_EVALUATIONS").mkdir()
    (r / "01_EXECUTIVE_OFFICE" / "tasks.md").write_text(HDR + rows, encoding="utf-8")
    (r / "01_EXECUTIVE_OFFICE" / "goals.md").write_text("## 01 · A\n## 05 · B\n", encoding="utf-8")
    (r / "07_AUTOMATIONS" / "schedules.json").write_text(json.dumps({"workflows": {"W1": {}}}), encoding="utf-8")
    (r / "08_EVALUATIONS" / "findings.jsonl").write_text("".join(json.dumps({"fingerprint": f}) + "\n" for f in finds), encoding="utf-8")
    return r


def test_detects_lost_task_changed_deadline_and_finding(tmp_path):
    r = _ws(tmp_path, "| T-001 | A | VFA | 01 | 2027-01-04 | 🟠 PLAN | – | Atvira |\n| T-002 | B | VFA | 01 | – | 🟠 PLAN | – | Atvira |\n")
    before = inv.snapshot(r)
    (r / "01_EXECUTIVE_OFFICE" / "tasks.md").write_text(HDR + "| T-001 | A | VFA | 01 | 2027-01-09 | 🟠 PLAN | – | Atvira |\n", encoding="utf-8")
    (r / "08_EVALUATIONS" / "findings.jsonl").write_text(json.dumps({"fingerprint": "a"}) + "\n", encoding="utf-8")
    miss = inv.compare(before, inv.snapshot(r), r)
    assert any("T-002" in m for m in miss) and any("T-001" in m and "terminas" in m for m in miss)
    assert any("radinys b" in m for m in miss)


def test_archived_task_and_archived_file_are_not_lost(tmp_path):
    r = _ws(tmp_path, "| T-001 | A | VFA | 01 | – | 🟠 PLAN | – | Atvira |\n")
    (r / "01_EXECUTIVE_OFFICE" / "priorities.md").write_text("x", encoding="utf-8")
    before = inv.snapshot(r)
    (r / "01_EXECUTIVE_OFFICE" / "tasks.md").write_text(HDR, encoding="utf-8")
    (r / "01_EXECUTIVE_OFFICE" / "archyvas" / "atlikta_2026.md").write_text(HDR + "| T-001 | A | VFA | 01 | – | ✅ DONE | – | Atlikta 12-18 |\n", encoding="utf-8")
    (r / "01_EXECUTIVE_OFFICE" / "archyvas" / "2026-12-18").mkdir()
    (r / "01_EXECUTIVE_OFFICE" / "priorities.md").rename(r / "01_EXECUTIVE_OFFICE" / "archyvas" / "2026-12-18" / "priorities.md")
    assert inv.compare(before, inv.snapshot(r), r) == []
