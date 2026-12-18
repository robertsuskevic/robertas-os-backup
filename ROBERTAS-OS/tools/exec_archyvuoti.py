"""Executive Office tvarka: atlikti darbai -> archyvas, darbų sąrašas surikiuojamas.

Paleisti: python3 tools/exec_archyvuoti.py [--today YYYY-MM-DD] [--dry-run]
- tasks.md: eilutės su ✅ arba Būsena „Atlikta MM-DD“, kai MM-DD < šiandien, perkeliamos į archyvas/atlikta_2026.md.
  Šiandien atlikti lieka (Command Center juos rodo išbrauktus iki rytojaus).
- delegation.md: tas pats pagal Būseną „Atlikta MM-DD“.
- tasks.md lentelė surikiuojama: 🔴 → 🟠 → Patikslinti → 🔁 → ✅; grupėje pagal terminą, tada ID.
Nieko netrina: kiekviena eilutė arba lieka, arba atsiduria archyve (tikrinama prieš rašant).
Tik Python standartinė biblioteka, be tinklo.
"""
from __future__ import annotations

import argparse
import re
import sys
import zoneinfo
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXEC = ROOT / "01_EXECUTIVE_OFFICE"
ARCH = EXEC / "archyvas" / "atlikta_2026.md"
DONE_DATE = re.compile(r"(?:Atlikta|✅)\s*(\d{2})-(\d{2})")


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_bounds(lines: list[str]) -> tuple[int, int]:
    """Pirmos lentelės duomenų eilučių [pradžia, pabaiga) indeksai (po antraštės ir |---|)."""
    for i, l in enumerate(lines):
        if l.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[-\s|:]+\|$", lines[i + 1].strip()):
            j = i + 2
            while j < len(lines) and lines[j].startswith("|"):
                j += 1
            return i + 2, j
    raise ValueError("lentelė nerasta")


def done_on(cells: list[str], header: list[str], today: date) -> date | None:
    row = dict(zip(header, cells))
    st = row.get("Būsena", "")
    pr = row.get("Prioritetas", "")
    is_done = "✅" in pr or re.match(r"\s*(✅\s*)?Atlikta", st)
    if not is_done:
        return None
    m = DONE_DATE.search(st)
    if not m:
        return date.min  # atlikta, data nežinoma -> archyvuoti
    mo, d = int(m.group(1)), int(m.group(2))
    y = today.year - (1 if mo > today.month else 0)
    try:
        return date(y, mo, d)
    except ValueError:
        return date.min


def _prio_rank(row: dict) -> int:
    p = row.get("Prioritetas", "")
    for k, v in (("🔴", 0), ("🟠", 1), ("🟡", 1), ("Patikslinti", 2), ("🔁", 3), ("⚪", 4), ("✅", 5)):
        if k in p:
            return v
    return 2


def _sort_key(row: dict):
    t = row.get("Terminas", "")
    m = re.search(r"\d{4}-\d{2}-\d{2}", t)
    n = int(re.sub(r"\D", "", row.get("ID", "0")) or 0)
    return (_prio_rank(row), m.group(0) if m else "9999", n)


def process(path: Path, today: date, sort: bool) -> tuple[str, list[str], list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    a, b = table_bounds(lines)
    header = split_row(lines[a - 2])
    keep, moved = [], []
    for l in lines[a:b]:
        cells = split_row(l)
        d = done_on(cells, header, today)
        (moved if d is not None and d < today else keep).append(l)
    if sort:
        keep.sort(key=lambda l: _sort_key(dict(zip(header, split_row(l)))))
    new = lines[:a] + keep + lines[b:]
    assert len(keep) + len(moved) == b - a
    return "\n".join(new) + "\n", moved, header


def append_archive(section: str, header: list[str], rows: list[str], stamp: str) -> None:
    ARCH.parent.mkdir(parents=True, exist_ok=True)
    text = ARCH.read_text(encoding="utf-8") if ARCH.exists() else (
        "# Archyvas: atlikti darbai 2026\n\n_Atlikti darbai iš `tasks.md` ir `delegation.md`. "
        "Perkelia `tools/exec_archyvuoti.py` kitą dieną po atlikimo. Niekas netrinama: ID lieka unikalus._\n")
    hdr = f"\n## {section}\n\n| " + " | ".join(header) + " |\n|" + "---|" * len(header) + "\n"
    if f"## {section}" not in text:
        text = text.rstrip("\n") + "\n" + hdr
    # pridėti eilutes į sekcijos lentelės galą
    parts = text.split(f"## {section}")
    head, tail = parts[0], parts[1]
    tl = tail.split("\n")
    # rasti sekcijos lentelės pabaigą
    end = next((i for i, l in enumerate(tl) if i > 0 and l.startswith("## ")), len(tl))
    idx = max(i for i, l in enumerate(tl[:end]) if l.startswith("|"))
    tl[idx + 1:idx + 1] = rows
    text = head + f"## {section}" + "\n".join(tl)
    ARCH.write_text(text.rstrip("\n") + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    today = date.fromisoformat(a.today) if a.today else datetime.now(zoneinfo.ZoneInfo("Europe/Vilnius")).date()
    total = 0
    for fname, section, sort in (("tasks.md", "Darbai", True), ("delegation.md", "Deleguoti", False)):
        p = EXEC / fname
        new, moved, header = process(p, today, sort)
        total += len(moved)
        print(f"{fname}: archyvuojama {len(moved)}")
        if a.dry_run:
            continue
        if moved:
            append_archive(section, header, moved, today.isoformat())
        p.write_text(new, encoding="utf-8")
    print(f"Iš viso perkelta: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
