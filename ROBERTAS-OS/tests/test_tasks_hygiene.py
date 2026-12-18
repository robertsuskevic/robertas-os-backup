"""Darbų sąrašo higiena (_COMMON_RULES 14, 2026-12-17): ≤3 🔴 ir švarūs pavadinimai."""
import re
from pathlib import Path

TASKS = Path(__file__).resolve().parents[1] / "01_EXECUTIVE_OFFICE" / "tasks.md"


def _rows():
    for line in TASKS.read_text(encoding="utf-8").splitlines():
        if line.startswith("| T-"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            yield {"id": c[0], "title": c[1], "prio": c[5], "status": c[7]}


def test_max_three_do():
    do = [r["id"] for r in _rows() if r["prio"].startswith("🔴")]
    assert len(do) <= 3, f"🔴 DO daugiau nei 3: {do}"


def test_open_task_titles_clean():
    bad = []
    for r in _rows():
        if r["prio"].startswith("✅"):
            continue
        t = r["title"]
        if "`" in t or re.search(r"\bT-\d{3}\b", t) or re.search(r"[\w-]+/[\w./-]+", t) or len(t) > 110:
            bad.append(f"{r['id']}: {t[:60]}")
    assert not bad, "Pavadinimuose techninė info arba per ilga: " + "; ".join(bad)
