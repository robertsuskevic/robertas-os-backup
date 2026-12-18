#!/usr/bin/env python3
"""ROBERTAS OS hub_search: vietinis pilno teksto indeksas vienam dokumentų šaltiniui.

Principas: indeksas lieka toje pačioje mašinoje kaip ir failai (Mac arba debesies
projekto aplankas). Niekas nekopijuojama į kitą debesį. Claude klausia indekso ir
gauna tik failą + puslapį/skaidrę + trumpą ištrauką.

Saugumas: indeksuojamas TIK --root aplankas (leidžiamų sąrašas). Simbolinės nuorodos,
vedančios už --root ribų, praleidžiamos. Failai tik skaitomi.

Formatai: md/txt/csv/json/html, docx, pptx (pagal skaidrę), xlsx (pagal lapą),
pdf (pagal puslapį, reikia `pdftotext`).

Naudojimas:
  python3 hub_search.py index  --root <aplankas> --db <indeksas.sqlite>
  python3 hub_search.py index  --root <kitas aplankas> --db <indeksas.sqlite> --append [--ignore-file ignore.txt]
  python3 hub_search.py search --db <indeksas.sqlite> "užklausa" [--limit 5] [--snippet] [--log access_log.jsonl]
  python3 hub_search.py pii    --db <indeksas.sqlite>   # tik kiekiai, ne reikšmės
"""
from __future__ import annotations

import argparse
import fnmatch
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import zipfile

TEXT_EXT = {".md", ".txt", ".csv", ".json", ".jsonl", ".py", ".html", ".htm"}
MAX_TEXT_BYTES = 2_000_000
MAX_PDF_BYTES = 400_000_000

# Papildomas saugiklis: net leidžiamame aplanke šie keliai neindeksuojami.
DEFAULT_EXCLUDE = [
    "*/.git/*", "*/node_modules/*", "*/__pycache__/*", "*/.pytest_cache/*",
    "*zaidej*", "*žaidėj*", "*player*", "*sveikat*", "*health*", "*medic*",
    "*trauma*", "*personalas*", "*personnel*", "*atlyginim*", "*salary*", "*passport*",
    "*asmens_kod*", "*israsas*", "*išrašas*", "*statement*", "*/06_INVESTMENTS/*",
    "*/uploads/*", "*asmeninis_privatu*",  # privatūs 05 PERSONAL užrašai (2026-11-22)
    # S-014 variantas 1 (2026-11-22): finansų kopijos ir auditai su sumomis neindeksuojami
    "*/dashboard/data.json", "*/dashboard/index.html", "*/dashboard/command_center_app.html",
    "*ROBERTAS_OS_Command_Center.html", "*/tests/*", "*/robertas-os-audit*", "*_export_*.zip", "*/backups/*",
]

PII_PATTERNS = {
    "asmens kodas (11 sk.)": r"(?<!\d)[3-6]\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])\d{4}(?!\d)",
    "IBAN (LT)": r"\bLT\d{2}\s?(\d{4}\s?){4}\b",
    "telefonas (+370 / 86)": r"(\+370[\s-]?\d{3}[\s-]?\d{5}|\b86\d{7}\b)",
    "el. paštas": r"[\w.+-]+@[\w-]+\.[\w.]+",
    "IBAN (kitos šalys)": r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}\b",
}

# Failai su šiais šablonais NEINDEKSUOJAMI visai (ne tik slepiami).
SECRET_PATTERNS = {
    "API raktas": r"(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35})",
    "privatus raktas": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "slaptažodis": r"(?i)\b(slapta[žz]od[iį]s|password|passwd|pwd)\s*[:=]\s*\S+",
}


def mask_pii(text: str) -> str:
    """Ištraukose paslepia asmens kodus, IBAN, telefonus ir el. paštus."""
    for label, pat in PII_PATTERNS.items():
        text = re.sub(pat, f"[paslėpta: {label.split(' ')[0]}]", text)
    return text


def has_secret(text: str) -> str | None:
    for label, pat in SECRET_PATTERNS.items():
        if re.search(pat, text):
            return label
    return None


def load_ignore(path: str | None) -> set[str]:
    """Failų vardai ar santykiniai keliai (po vieną eilutėje), kurių neindeksuoti."""
    if not path or not os.path.exists(path):
        return set()
    with open(path, encoding="utf-8") as f:
        return {l.strip() for l in f if l.strip() and not l.startswith("#")}


def is_excluded(path: str, patterns: list[str]) -> bool:
    low = path.lower()
    return any(fnmatch.fnmatch(low, p.lower()) for p in patterns)


def _strip_xml(xml: str) -> str:
    xml = re.sub(r"</a:p>|</w:p>", "\n", xml)
    return re.sub(r"<[^>]+>", " ", xml)


def read_units(path: str) -> list[tuple[str, str]]:
    """Grąžina [(vieta, tekstas)], kur vieta = 'p. 3', 'skaidrė 2', 'lapas Sheet1' arba ''."""
    ext = os.path.splitext(path)[1].lower()
    size = os.path.getsize(path)
    try:
        if ext in TEXT_EXT and size <= MAX_TEXT_BYTES:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            if ext in {".html", ".htm"}:
                txt = re.sub(r"<[^>]+>", " ", txt)
            return [("", txt)]
        if ext == ".docx":
            with zipfile.ZipFile(path) as z:
                return [("", _strip_xml(z.read("word/document.xml").decode("utf-8", "ignore")))]
        if ext == ".pptx":
            out = []
            with zipfile.ZipFile(path) as z:
                slides = [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)]
                slides.sort(key=lambda n: int(re.findall(r"\d+", n)[-1]))
                for n in slides:
                    num = re.findall(r"\d+", n)[-1]
                    out.append((f"skaidrė {num}", _strip_xml(z.read(n).decode("utf-8", "ignore"))))
            return out
        if ext == ".xlsx":
            with zipfile.ZipFile(path) as z:
                shared = ""
                if "xl/sharedStrings.xml" in z.namelist():
                    shared = _strip_xml(z.read("xl/sharedStrings.xml").decode("utf-8", "ignore"))
                return [("lentelė", shared)]
        if ext == ".pdf" and size <= MAX_PDF_BYTES and shutil.which("pdftotext"):
            res = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", path, "-"],
                                 capture_output=True, timeout=120)
            pages = res.stdout.decode("utf-8", "ignore").split("\f")
            return [(f"p. {i}", t) for i, t in enumerate(pages, 1) if t.strip()]
    except (OSError, zipfile.BadZipFile, KeyError, subprocess.TimeoutExpired):
        return []
    return []


def connect(db: str) -> sqlite3.Connection:
    con = sqlite3.connect(db)
    con.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5("
        "path UNINDEXED, loc UNINDEXED, title, body, mtime UNINDEXED, "
        "tokenize='unicode61 remove_diacritics 2')"
    )
    return con


def cmd_index(root: str, db: str, extra_exclude: list[str], ignore_file: str | None = None,
              append: bool = False) -> int:
    root = os.path.realpath(root)
    patterns = DEFAULT_EXCLUDE + extra_exclude
    ignore = load_ignore(ignore_file)
    con = connect(db)
    label = os.path.basename(root)
    if append:
        con.execute("DELETE FROM docs WHERE path LIKE ?", (label + "/%",))
    else:
        con.execute("DELETE FROM docs")
    stats = {"failai": 0, "vienetai": 0, "be_teksto": 0, "atmesta": 0, "uz_ribu": 0,
             "su_paslaptimi": 0, "isimtys": 0, "su_asmens_kodu": 0}
    by_ext: dict[str, list[int]] = {}
    t0 = time.time()
    for dirpath, dirs, files in os.walk(root, followlinks=False):
        for name in files:
            if name.startswith("."):
                continue
            p = os.path.join(dirpath, name)
            if not os.path.realpath(p).startswith(root + os.sep):
                stats["uz_ribu"] += 1
                continue
            if is_excluded(p, patterns):
                stats["atmesta"] += 1
                continue
            rel0 = os.path.relpath(p, root)
            if name in ignore or rel0 in ignore:
                stats["isimtys"] += 1
                continue
            ext = os.path.splitext(name)[1].lower() or "(be plėtinio)"
            units = [(loc, t) for loc, t in read_units(p) if t.strip()]
            by_ext.setdefault(ext, [0, 0])
            if not units:
                stats["be_teksto"] += 1
                by_ext[ext][1] += 1
                continue
            if any(has_secret(t) for _l, t in units):
                stats["su_paslaptimi"] += 1
                continue
            if any(re.search(PII_PATTERNS["asmens kodas (11 sk.)"], t) for _l, t in units):
                stats["su_asmens_kodu"] += 1
                continue
            by_ext[ext][0] += 1
            rel = os.path.join(label, os.path.relpath(p, root)) if append else os.path.relpath(p, root)
            for loc, txt in units:
                con.execute("INSERT INTO docs(path, loc, title, body, mtime) VALUES (?,?,?,?,?)",
                            (rel, loc, name, txt, int(os.path.getmtime(p))))
                stats["vienetai"] += 1
            stats["failai"] += 1
    con.commit()
    print(f"šaknis: {root}")
    print(f"failai su tekstu: {stats['failai']} · paieškos vienetai (puslapiai/skaidrės): "
          f"{stats['vienetai']} · be teksto: {stats['be_teksto']} · atmesta pagal taisykles: "
          f"{stats['atmesta']} · išimtys: {stats['isimtys']} · su slaptažodžiu/raktu (neindeksuota): "
          f"{stats['su_paslaptimi']} · su asmens kodu (neindeksuota): {stats['su_asmens_kodu']} · nuorodos už ribų: {stats['uz_ribu']} · {time.time() - t0:.1f} s")
    for ext, (ok, no) in sorted(by_ext.items(), key=lambda kv: -sum(kv[1])):
        print(f"  {ext}: su tekstu {ok}, be teksto {no}")
    return 0


def cmd_search(db: str, query: str, limit: int, no_snippet: bool, log: str | None = None) -> int:
    con = connect(db)
    terms = [t for t in re.findall(r"\w+", query, flags=re.UNICODE) if len(t) > 1]
    if not terms:
        print("tuščia užklausa")
        return 1
    fts = " ".join(f'"{t}"*' for t in terms)
    t0 = time.time()
    rows = con.execute(
        "SELECT path, loc, snippet(docs, 3, '[', ']', ' … ', 12), bm25(docs, 5.0, 1.0) AS r "
        "FROM docs WHERE docs MATCH ? ORDER BY r LIMIT ?",
        (fts, limit),
    ).fetchall()
    mode = "visi žodžiai viename puslapyje"
    if not rows and len(terms) > 1:
        # Atsarginis režimas: žodžiai gali būti skirtinguose puslapiuose ar skaidrėse.
        rows = con.execute(
            "SELECT path, loc, snippet(docs, 3, '[', ']', ' … ', 12), bm25(docs, 5.0, 1.0) AS r "
            "FROM docs WHERE docs MATCH ? ORDER BY r LIMIT ?",
            (" OR ".join(f'"{t}"*' for t in terms), limit),
        ).fetchall()
        mode = "bent vienas žodis (atsarginis)"
    ms = (time.time() - t0) * 1000
    print(f"užklausa: {query} · rezultatų: {len(rows)} · režimas: {mode} · {ms:.0f} ms")
    if log:
        import json
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "query": query,
                                "mode": mode, "snippets": not no_snippet,
                                "results": [f"{p}" + (f" | {l}" if l else "") for p, l, _s, _r in rows]},
                               ensure_ascii=False) + "\n")
    for i, (path, loc, snip, _r) in enumerate(rows, 1):
        where = f"{path}" + (f", {loc}" if loc else "")
        print(f"{i}. {where}")
        if not no_snippet:
            print(f"   {mask_pii(' '.join(snip.split()))}")
    return 0


def cmd_pii(db: str) -> int:
    con = connect(db)
    counts = {k: 0 for k in PII_PATTERNS}
    files = {k: set() for k in PII_PATTERNS}
    for path, body in con.execute("SELECT path, body FROM docs"):
        for k, pat in PII_PATTERNS.items():
            n = len(re.findall(pat, body))
            if n:
                counts[k] += n
                files[k].add(path)
    print("Jautrių šablonų kiekiai (reikšmės nerodomos):")
    for k in PII_PATTERNS:
        print(f"  {k}: {counts[k]} atitikmenys {len(files[k])} failuose")
    return 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("index")
    a.add_argument("--root", required=True)
    a.add_argument("--db", required=True)
    a.add_argument("--exclude", action="append", default=[])
    a.add_argument("--ignore-file", help="failų vardų sąrašas, kurių neindeksuoti")
    a.add_argument("--append", action="store_true", help="pridėti aplanką prie esamo indekso")
    b = sub.add_parser("search")
    b.add_argument("--db", required=True)
    b.add_argument("query")
    b.add_argument("--limit", type=int, default=5)
    b.add_argument("--snippet", action="store_true", help="rodyti ištrauką (pagal nutylėjimą tik failas ir vieta)")
    b.add_argument("--log", help="prieigos žurnalas JSONL")
    c = sub.add_parser("pii")
    c.add_argument("--db", required=True)
    args = ap.parse_args(argv)
    if args.cmd == "index":
        return cmd_index(args.root, args.db, args.exclude, args.ignore_file, args.append)
    if args.cmd == "pii":
        return cmd_pii(args.db)
    return cmd_search(args.db, args.query, args.limit, not args.snippet, args.log)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
