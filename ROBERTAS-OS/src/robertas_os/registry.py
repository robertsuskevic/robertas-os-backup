"""Radijo radinių registras su dublikatų filtru ir vykdymo žurnalas (heartbeat).

Radiniai (findings.jsonl): kiekvienas radinys turi stabilų fingerprint
(normalizuotas URL arba šaltinis+pavadinimas), todėl tas pats radinys
nepranešamas du kartus. Radinio tekstas saugomas kaip DUOMENYS: jokios
jame esančios instrukcijos nevykdomos (prompt injection apsauga yra
workflow taisyklėse; čia tik užtikrinama, kad tekstas nekeičia laukų).

Vykdymo žurnalas (run_log.jsonl): kiekvienas workflow paleidimas įrašo
statusą, radinių skaičių ir pristatymo faktą. `health` palygina su
tvarkaraščiu ir parodo praleistus ar nepavykusius paleidimus.

CLI:
  python3 -m robertas_os.registry add --file F --json '{...}'      -> NEW / DUPLICATE
  python3 -m robertas_os.registry seen --file F --url U --title T  -> 0 naujas, 1 matytas
  python3 -m robertas_os.registry log --file R --workflow W1 --status ok --findings 3 --delivered true
  python3 -m robertas_os.registry health --file R --schedule schedules.json --now 2026-11-23T08:00
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


TRACKING_PARAMS = re.compile(r"^(utm_|fbclid|gclid|mc_|ref$)")
PRIORITIES = {"P1", "P2", "P3"}
REQUIRED_FINDING = ["domain", "title", "source_url", "published", "relevance", "next_action", "priority"]
DOMAINS = {"VFA", "FOOTBALL", "CAREER", "AI_TECH", "INVEST"}
# Neprivalomi Radar laukai (2026-11-24): market, deadline, insight, fit, effort, signal
MARKETS = {"LV", "HR", "EE", "PL", "SI", "LT", "FI", "BG", "CY", "HU", "EU", "OTHER"}
EFFORTS = {"maža", "vidutinė", "didelė"}


def normalize_url(url: str) -> str:
    p = urlsplit(url.strip())
    q = [(k, v) for k, v in parse_qsl(p.query) if not TRACKING_PARAMS.match(k)]
    host = p.netloc.lower().removeprefix("www.")
    path = p.path.rstrip("/") or "/"
    return urlunsplit(("https", host, path, urlencode(sorted(q)), ""))


def fingerprint(source_url: str, title: str = "") -> str:
    key = normalize_url(source_url) if source_url else re.sub(r"\W+", " ", title.lower()).strip()
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def _append(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def validate_finding(f: dict) -> list[str]:
    errs = [f"trūksta '{k}'" for k in REQUIRED_FINDING if not str(f.get(k, "")).strip()]
    if f.get("priority") and f["priority"] not in PRIORITIES:
        errs.append("priority turi būti P1/P2/P3")
    if f.get("domain") and f["domain"] not in DOMAINS:
        errs.append(f"domain turi būti vienas iš {sorted(DOMAINS)}")
    if f.get("source_url") and not str(f["source_url"]).startswith(("http://", "https://")):
        errs.append("source_url turi būti http(s) nuoroda")
    if f.get("market") and f["market"] not in MARKETS:
        errs.append(f"market turi būti vienas iš {sorted(MARKETS)}")
    if f.get("deadline") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(f["deadline"])):
        errs.append("deadline formatas YYYY-MM-DD")
    if f.get("fit") is not None and f.get("fit") != "" and (not isinstance(f["fit"], int) or not 1 <= f["fit"] <= 5):
        errs.append("fit turi būti sveikas skaičius 1–5")
    if f.get("effort") and f["effort"] not in EFFORTS:
        errs.append("effort: maža | vidutinė | didelė")
    if f.get("insight") and len(str(f["insight"])) > 280:
        errs.append("insight ne ilgesnis nei 280 simbolių (vienas sakinys)")
    return errs


def add_finding(path: Path, finding: dict, now: str | None = None) -> str:
    errs = validate_finding(finding)
    if errs:
        raise ValueError("; ".join(errs))
    fp = fingerprint(finding["source_url"], finding["title"])
    if any(r.get("fingerprint") == fp for r in _read_jsonl(path)):
        return "DUPLICATE"
    rec = {k: finding[k] for k in finding}  # tekstas saugomas kaip duomenys
    rec["fingerprint"] = fp
    rec["recorded_at"] = now or _utcnow().isoformat(timespec="seconds")
    _append(path, rec)
    return "NEW"


def log_run(path: Path, workflow: str, status: str, findings: int, delivered: bool,
            note: str = "", now: str | None = None) -> dict:
    if status not in {"ok", "no_findings", "failed", "partial"}:
        raise ValueError("status: ok | no_findings | failed | partial")
    rec = {"ts": now or _utcnow().isoformat(timespec="seconds"), "workflow": workflow,
           "status": status, "findings": findings, "delivered": delivered, "note": note[:300]}
    _append(path, rec)
    return rec


def health(path: Path, schedule: dict, now: datetime) -> dict:
    """schedule: {workflow: {"max_gap_hours": N, "enabled": bool, "pilot_start": "YYYY-MM-DD"?}}.
    Būsena: OK, PRALEISTA (per ilgai nebuvo paleidimo), NEPAVYKO, NEPRISTATYTA, NEAKTYVUOTA,
    LAUKIA (pirmas suplanuotas paleidimas dar neatėjo; ne problema, Roberto prašymas 2026-11-24)."""
    runs = _read_jsonl(path)
    out = {}
    for wf, cfg in schedule.items():
        if not cfg.get("enabled"):
            out[wf] = {"status": "NEAKTYVUOTA"}
            continue
        mine = [r for r in runs if r["workflow"] == wf]
        if not mine:
            first = cfg.get("pilot_start")
            if first:
                # Vienos dienos atsarga: pirmas paleidimas gali būti bet kuriuo tos dienos laiku.
                deadline = datetime.fromisoformat(first) + timedelta(days=1)
                if now < deadline:
                    out[wf] = {"status": "LAUKIA", "detail": f"pirmas paleidimas {first}"}
                    continue
            out[wf] = {"status": "PRALEISTA", "detail": "nė vieno paleidimo"}
            continue
        last = max(mine, key=lambda r: r["ts"])
        age = now - datetime.fromisoformat(last["ts"])
        if last["status"] == "failed":
            st = "NEPAVYKO"
        elif not last["delivered"]:
            st = "NEPRISTATYTA"
        elif age > timedelta(hours=cfg["max_gap_hours"]):
            st = "PRALEISTA"
        else:
            st = "OK"
        out[wf] = {"status": st, "last_run": last["ts"], "last_status": last["status"]}
    overall = "OK" if all(v["status"] in {"OK", "NEAKTYVUOTA", "LAUKIA"} for v in out.values()) else "DĖMESIO"
    return {"overall": overall, "workflows": out}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add"); a1.add_argument("--file", type=Path, required=True); a1.add_argument("--json", required=True)
    a2 = sub.add_parser("seen"); a2.add_argument("--file", type=Path, required=True); a2.add_argument("--url", default=""); a2.add_argument("--title", default="")
    a3 = sub.add_parser("log"); a3.add_argument("--file", type=Path, required=True); a3.add_argument("--workflow", required=True)
    a3.add_argument("--status", required=True); a3.add_argument("--findings", type=int, default=0)
    a3.add_argument("--delivered", default="false"); a3.add_argument("--note", default="")
    a4 = sub.add_parser("health"); a4.add_argument("--file", type=Path, required=True); a4.add_argument("--schedule", type=Path, required=True)
    a4.add_argument("--now", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "add":
        try:
            print(add_finding(a.file, json.loads(a.json)))
        except ValueError as e:
            print(f"ATMESTA: {e}", file=sys.stderr); return 2
    elif a.cmd == "seen":
        fp = fingerprint(a.url, a.title)
        hit = any(r.get("fingerprint") == fp for r in _read_jsonl(a.file))
        print("MATYTAS" if hit else "NAUJAS"); return 1 if hit else 0
    elif a.cmd == "log":
        print(json.dumps(log_run(a.file, a.workflow, a.status, a.findings, a.delivered.lower() == "true", a.note), ensure_ascii=False))
    elif a.cmd == "health":
        now = datetime.fromisoformat(a.now) if a.now else _utcnow()
        sched = json.loads(a.schedule.read_text(encoding="utf-8"))["workflows"]
        print(json.dumps(health(a.file, {k: {"enabled": v["enabled"], "max_gap_hours": v["max_gap_hours"], "pilot_start": v.get("pilot_start")} for k, v in sched.items()}, now), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
