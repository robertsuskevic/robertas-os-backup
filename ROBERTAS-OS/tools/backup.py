"""ROBERTAS OS atsarginės kopijos ir failų versijų istorija.

Paleisti (iš ROBERTAS-OS katalogo):
    python3 tools/backup.py                 # kasdienė kopija (paleidžia W1); savaitės ir mėnesio pagal datą
    python3 tools/backup.py --status        # kiek kopijų, paskutinė data, ar kopija ne senesnė nei 4 d.
    python3 tools/backup.py --history tasks.md          # kada failas keitėsi (iš manifestų)
    python3 tools/backup.py --restore <zip> --file 01_EXECUTIVE_OFFICE/tasks.md --to /tmp/atkurta
        # atkuria į ATSKIRĄ katalogą, niekada neperrašo darbo erdvės

Kas kur (`/mnt/project-files/backups/`, už ROBERTAS-OS ribų, kad bendra paieška nematytų):
- `daily/ros_YYYY-MM-DD.zip`   tekstiniai failai (md, json, jsonl, py, html, csv...), laikoma 14 naujausių
- `weekly/ros_YYYY-MM-DD.zip`  tas pats, sukuriama, jei paskutinė savaitinė senesnė nei 7 d., laikoma 8
- `monthly/ros_full_YYYY-MM.zip` visa darbo erdvė su PDF, pptx, nuotraukomis, kartą per mėnesį, laikoma 3
- `manifests/YYYY-MM-DD.json`  kiekvieno failo dydis ir sha256 (versijų istorija), laikoma visi
- `changes.log`                kas pridėta / pakeista / pašalinta lyginant su ankstesne kopija

Saugumas: kopijose yra Z2 finansų duomenys (S-014 leidžiamos vietos, žr. 04_SECURITY_S014_FINANSU_KOPIJOS.md).
Kopijos niekur nesiunčiamos. Rašoma atomiškai (.tmp → rename), ZIP patikrinamas po įrašymo.
Tik Python standartinė biblioteka, be tinklo.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT.parent / "backups"
TEXT_EXT = {".md", ".json", ".jsonl", ".py", ".html", ".csv", ".txt", ".yaml", ".yml", ".css", ".js"}
SKIP_DIRS = {"__pycache__", ".pytest_cache", ".git", "node_modules"}
KEEP = {"daily": 14, "weekly": 8, "monthly": 3}


def iter_files(root: Path, text_only: bool):
    for p in sorted(root.rglob("*")):
        if not p.is_file() or SKIP_DIRS & set(p.relative_to(root).parts):
            continue
        if p.name.endswith(".tmp"):
            continue
        if text_only and p.suffix.lower() not in TEXT_EXT:
            continue
        yield p


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest(root: Path) -> dict:
    return {p.relative_to(root).as_posix(): {"size": p.stat().st_size, "sha256": sha256(p)}
            for p in iter_files(root, text_only=False)}


def write_zip(root: Path, out: Path, text_only: bool) -> int:
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    n = 0
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in iter_files(root, text_only):
            z.write(p, "ROBERTAS-OS/" + p.relative_to(root).as_posix())
            n += 1
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
        if bad:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f"ZIP patikra nepavyko: {bad}")
    os.replace(tmp, out)
    return n


def diff(prev: dict, cur: dict) -> dict:
    added = sorted(set(cur) - set(prev))
    removed = sorted(set(prev) - set(cur))
    changed = sorted(k for k in set(cur) & set(prev) if cur[k]["sha256"] != prev[k]["sha256"])
    return {"added": added, "changed": changed, "removed": removed}


def prune(folder: Path, keep: int) -> list[str]:
    files = sorted(folder.glob("*.zip"))
    gone = []
    for f in files[:-keep] if len(files) > keep else []:
        f.unlink()
        gone.append(f.name)
    return gone


def latest(folder: Path) -> date | None:
    files = sorted(folder.glob("*.zip"))
    if not files:
        return None
    stem = files[-1].stem.split("_")[-1]
    try:
        return date.fromisoformat(stem if len(stem) == 10 else stem + "-01")
    except ValueError:
        return None


def run(root: Path, dest: Path, today: date) -> dict:
    res = {"date": today.isoformat(), "made": [], "pruned": []}
    d = today.isoformat()
    res["files"] = write_zip(root, dest / "daily" / f"ros_{d}.zip", text_only=True)
    res["made"].append(f"daily/ros_{d}.zip")
    lw = latest(dest / "weekly")
    if lw is None or (today - lw).days >= 7:
        write_zip(root, dest / "weekly" / f"ros_{d}.zip", text_only=True)
        res["made"].append(f"weekly/ros_{d}.zip")
    month = today.strftime("%Y-%m")
    if not (dest / "monthly" / f"ros_full_{month}.zip").exists():
        write_zip(root, dest / "monthly" / f"ros_full_{month}.zip", text_only=False)
        res["made"].append(f"monthly/ros_full_{month}.zip")
    for kind, keep in KEEP.items():
        res["pruned"] += prune(dest / kind, keep)

    mdir = dest / "manifests"
    mdir.mkdir(parents=True, exist_ok=True)
    prev_files = sorted(p for p in mdir.glob("*.json") if p.stem != d)
    prev = json.loads(prev_files[-1].read_text(encoding="utf-8"))["files"] if prev_files else {}
    cur = manifest(root)
    tmp = mdir / f"{d}.json.tmp"
    tmp.write_text(json.dumps({"date": d, "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                               "files": cur}, ensure_ascii=False, indent=0), encoding="utf-8")
    os.replace(tmp, mdir / f"{d}.json")
    ch = diff(prev, cur)
    res["changes"] = {k: len(v) for k, v in ch.items()}
    with (dest / "changes.log").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"date": d, **ch}, ensure_ascii=False) + "\n")
    return res


def status(dest: Path, today: date) -> dict:
    out = {k: len(list((dest / k).glob("*.zip"))) for k in KEEP}
    ld = latest(dest / "daily")
    out["latest_daily"] = ld.isoformat() if ld else None
    out["ok"] = bool(ld) and (today - ld).days <= 4
    return out


def history(dest: Path, rel: str) -> list[str]:
    rows, last = [], None
    for m in sorted((dest / "manifests").glob("*.json")):
        f = json.loads(m.read_text(encoding="utf-8"))["files"]
        h = next((v["sha256"] for k, v in f.items() if k == rel or k.endswith("/" + rel)), None)
        if h != last:
            rows.append(f"{m.stem}: {'pašalintas' if h is None else 'pakeistas' if last else 'yra'}")
            last = h
    return rows


def restore(zpath: Path, rel: str, to: Path) -> Path:
    to = to.resolve()
    if to == ROOT or ROOT in to.parents:
        raise SystemExit("Atkurti tik į atskirą katalogą, ne į ROBERTAS-OS.")
    with zipfile.ZipFile(zpath) as z:
        name = "ROBERTAS-OS/" + rel.lstrip("/")
        z.extract(name, to)
    return to / name


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--today")
    ap.add_argument("--dest", default=str(DEST))
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--history")
    ap.add_argument("--restore")
    ap.add_argument("--file")
    ap.add_argument("--to")
    a = ap.parse_args(argv)
    dest = Path(a.dest)
    today = date.fromisoformat(a.today) if a.today else date.today()
    if a.status:
        print(json.dumps(status(dest, today), ensure_ascii=False))
        return 0
    if a.history:
        print("\n".join(history(dest, a.history)) or "Istorijos nėra")
        return 0
    if a.restore:
        if not (a.file and a.to):
            ap.error("--restore reikia --file ir --to")
        print(restore(Path(a.restore), a.file, Path(a.to)))
        return 0
    print(json.dumps(run(ROOT, dest, today), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
