"""D6: paruošia kopiją privačiai GitHub repozitorijai (robertas-os-backup).
Neįtraukia finansų zonos (S-014): 06_INVESTMENTS/, dashboard/data.json, dashboard/index.html,
reports/invest/. Kituose failuose (išskyrus 05_FOOTBALL/, VFA) tikslios € sumos pakeičiamos „[€]“.
Tiksli pilna kopija lieka backups/ (tools/backup.py).
  python3 tools/offsite_export.py /kelias/i/repo-klona
"""
import re, shutil, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
EXCL_DIRS = ("06_INVESTMENTS/", "reports/invest/", ".git/")
EXCL_FILES = {"dashboard/data.json", "dashboard/index.html"}
SKIP_PARTS = {"__pycache__", ".pytest_cache"}
TEXT = {".md", ".json", ".jsonl", ".py", ".html", ".txt", ".csv", ".ini", ".yml", ".yaml"}
MONEY = re.compile(r"(€\s?\d[\d\s.,]*\d|\d[\d\s.,]*\d\s?(€|EUR\b)|\d\s?(€|EUR\b))")

def export(dst: pathlib.Path) -> dict:
    n = red = 0
    for old in dst.iterdir():  # išvalom viską, išskyrus .git ir README
        if old.name in (".git",):
            continue
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(EXCL_DIRS) or rel in EXCL_FILES or SKIP_PARTS & set(p.parts):
            continue
        out = dst / "ROBERTAS-OS" / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        if p.suffix.lower() in TEXT and not rel.startswith("05_FOOTBALL/"):
            t = p.read_text(encoding="utf-8", errors="surrogateescape")
            t2, k = MONEY.subn("[€]", t)
            red += k
            out.write_text(t2, encoding="utf-8", errors="surrogateescape")
        else:
            shutil.copy2(p, out)
        n += 1
    (dst / "README.md").write_text(
        "# robertas-os-backup\n\nPrivati ROBERTAS OS kopija už projekto ribų (D6).\n\n"
        "- Neįtraukta: `06_INVESTMENTS/`, `reports/invest/`, `dashboard/data.json`, `dashboard/index.html`.\n"
        "- Tikslios € sumos ne futbolo failuose pakeistos „[€]“.\n"
        "- Pilna tiksli kopija: projekto `backups/` (tools/backup.py).\n", encoding="utf-8")
    return {"files": n, "redacted": red}

if __name__ == "__main__":
    print(export(pathlib.Path(sys.argv[1])))
