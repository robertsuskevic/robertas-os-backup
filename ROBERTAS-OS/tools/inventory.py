"""Inventorius: ar supaprastinant niekas nedingo (Refinement Phase, 2026-12-18).

    python3 tools/inventory.py snapshot --out 08_EVALUATIONS/inventory/<pavadinimas>.json
    python3 tools/inventory.py compare --before 08_EVALUATIONS/inventory/<pavadinimas>.json

Tikrina: kiekvienas darbo ID (tasks, delegation, archyvas) vis dar yra vienoje iš trijų vietų;
terminas nepasikeitė (išskyrus atliktus ar archyvuotus); visi 6 tikslai; visi Radar radiniai;
visi suplanuoti workflow; visi faktiniai failai, kuriuos kas nors skaitė, arba yra, arba perkelti į archyvą.
Grąžina 0, jei nieko nedingo, 2, jei kažko trūksta. Tik standartinė biblioteka.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXEC = "01_EXECUTIVE_OFFICE"
TASK_FILES = {"tasks": f"{EXEC}/tasks.md", "delegation": f"{EXEC}/delegation.md", "archive": f"{EXEC}/archyvas/atlikta_2026.md"}


def _rows(text: str):
    head = None
    for ln in text.splitlines():
        if not ln.startswith("|"):
            head = None if not ln.strip() else head
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if cells and cells[0] == "ID":
            head = cells
            continue
        if head and re.match(r"^T-\d+", cells[0]):
            yield dict(zip(head, cells + [""] * (len(head) - len(cells))))


def snapshot(root: Path) -> dict:
    tasks = {}
    for where, rel in TASK_FILES.items():
        p = root / rel
        if not p.exists():
            continue
        for r in _rows(p.read_text(encoding="utf-8")):
            tid = re.match(r"T-\d+", r["ID"]).group(0)
            tasks.setdefault(tid, {"where": where, "title": r.get("Užduotis") or r.get("Darbas") or "",
                                   "deadline": r.get("Terminas", ""), "prio": r.get("Prioritetas", ""),
                                   "status": r.get("Būsena", "")})
    goals = re.findall(r"^## (\d{2}) ·", (root / EXEC / "goals.md").read_text(encoding="utf-8"), flags=re.M)
    finds = []
    fp = root / "08_EVALUATIONS/findings.jsonl"
    for ln in fp.read_text(encoding="utf-8").splitlines() if fp.exists() else []:
        if ln.strip():
            finds.append(json.loads(ln).get("fingerprint"))
    sched = json.loads((root / "07_AUTOMATIONS/schedules.json").read_text(encoding="utf-8"))["workflows"]
    files = sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                   if p.is_file() and p.suffix in {".md", ".json", ".jsonl"} and "__pycache__" not in p.parts
                   and not p.relative_to(root).as_posix().startswith(("reports/", "08_EVALUATIONS/inventory/", "dashboard/")))
    return {"tasks": tasks, "goals": goals, "findings": finds, "workflows": sorted(sched), "files": files}


def _archived(root: Path, rel: str) -> bool:
    name = Path(rel).name
    return any(p.name == name for p in root.glob("**/archyvas/**/*") if p.is_file())


def compare(before: dict, after: dict, root: Path) -> list[str]:
    miss = []
    for tid, b in before["tasks"].items():
        a = after["tasks"].get(tid)
        if not a:
            miss.append(f"darbas {tid} dingo ({b['title'][:50]})")
        elif a["where"] != "archive" and b["deadline"] != a["deadline"] and not re.search(r"Atlikta|✅", a["status"] + a["prio"]):
            miss.append(f"darbo {tid} terminas pakeistas: {b['deadline']} → {a['deadline']}")
    miss += [f"tikslas {g} dingo" for g in before["goals"] if g not in after["goals"]]
    miss += [f"Radar radinys {f[:8]} dingo" for f in before["findings"] if f not in after["findings"]]
    miss += [f"workflow {w} dingo" for w in before["workflows"] if w not in after["workflows"]]
    miss += [f"failas {f} dingo (ne archyve)" for f in before["files"] if f not in after["files"] and not _archived(root, f)]
    return miss


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("--out", required=True)
    c = sub.add_parser("compare")
    c.add_argument("--before", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        out = ROOT / a.out
        out.parent.mkdir(parents=True, exist_ok=True)
        snap = snapshot(ROOT)
        out.write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"OK: {len(snap['tasks'])} darbai, {len(snap['goals'])} tikslai, {len(snap['findings'])} radiniai, "
              f"{len(snap['workflows'])} workflow, {len(snap['files'])} failai")
        return 0
    before = json.loads((ROOT / a.before).read_text(encoding="utf-8"))
    miss = compare(before, snapshot(ROOT), ROOT)
    print("NIEKO NEDINGO" if not miss else "TRŪKSTA:\n- " + "\n- ".join(miss))
    return 0 if not miss else 2


if __name__ == "__main__":
    sys.exit(main())
