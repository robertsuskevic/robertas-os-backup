"""Opportunity Radar suvestinė Command Center'iui (skaičiuoja kodas, ne LLM).

Iš `findings.jsonl` (be bandomųjų ir INVEST) apskaičiuoja:
- rinkų „šilumą“: kiek signalų per 90 d. kiekvienoje tikslinėje rinkoje (P1=3, P2=2, P3=1 balai);
- terminus: radiniai su `deadline` (YYYY-MM-DD), likusios dienos;
- dėmesio eilę: P1/P2 radiniai, kuriems Robertas dar nepriėmė sprendimo (sprendimai
  saugomi Command Center duomenų bazėje, todėl čia tik kandidatai; JS juos filtruoja);
- karjeros langą: lapkritis–sausis yra aktyviausias Baltijos trenerių samdos laikas.

Laukas `market` neprivalomas: jei jo nėra, rinka nustatoma pagal raktinius žodžius pavadinime.
"""
from __future__ import annotations

import re
from datetime import date

# Tikslinės rinkos: 04_CAREER/rinku_prioritetai_2027-2029.md (2026-11-22)
MARKETS = [
    {"code": "LV", "name": "Latvija", "tier": 1},
    {"code": "HR", "name": "Kroatija", "tier": 2},
    {"code": "EE", "name": "Estija", "tier": 3},
    {"code": "PL", "name": "Lenkija", "tier": 4},
    {"code": "SI", "name": "Slovėnija", "tier": 5},
    {"code": "LT", "name": "Lietuva", "tier": 0},   # LFF, jaunimo rinktinės, VFA aplinka
    {"code": "FI", "name": "Suomija", "tier": 6},
    {"code": "BG", "name": "Bulgarija", "tier": 6},
    {"code": "CY", "name": "Kipras", "tier": 6},
    {"code": "HU", "name": "Vengrija", "tier": 6},
]
MARKET_CODES = {m["code"] for m in MARKETS} | {"EU", "OTHER"}

_KEYWORDS = [
    ("LV", r"latvi|virsl[iī]ga|rfs\b|liep[aā]ja|riga\b|rīga"),
    ("HR", r"kroat|hnl\b|prva nl|zagreb|hajduk|istra|rijeka|osijek|varaždin|varazdin"),
    ("EE", r"eston|estija|meistriliiga|flora\b|levadia|nõmme|nomme"),
    ("PL", r"lenkij|ekstraklas|legia|i liga|pol(and|ish)"),
    ("SI", r"slovėn|sloven|prvaliga|maribor|olimpija|celje"),
    ("HU", r"vengr|hungar|debrecen|dvtk|ferencv"),
    ("FI", r"suomi|suomij|veikkausliiga|finland"),
    ("BG", r"bulgar|ludogorets"),
    ("CY", r"kipr|cyprus|omonia|apoel"),
    ("LT", r"\blff\b|\blt\b|lietuv|toplyg|vilni|žalgir|zalgir|u21|u19|u17"),
]
WEIGHT = {"P1": 3, "P2": 2, "P3": 1}
ACTIVE_WINDOW_MONTHS = {11, 12, 1}
STALE_DAYS = 45


def infer_market(f: dict) -> str:
    m = str(f.get("market") or "").upper()
    if m in MARKET_CODES:
        return m
    if f.get("domain") == "VFA":
        return "LT"
    text = f"{f.get('title', '')} {f.get('relevance', '')}".lower()
    for code, rx in _KEYWORDS:
        if re.search(rx, text):
            return code
    return "OTHER" if f.get("domain") == "CAREER" else ""


def _date(s) -> date | None:
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", str(s or ""))
    if not m:
        return None
    try:
        return date(int(m[1]), int(m[2]), int(m[3]))
    except ValueError:
        return None


def build(findings: list[dict], today: date) -> dict:
    # `duplicate_of`: tas pats signalas kitu URL (2026-12-17) – rodomas tik originalas
    real = [f for f in findings if not f.get("test_run") and f.get("domain") != "INVEST" and not f.get("duplicate_of")]
    open_ = [f for f in real if not f.get("closed")]  # `closed`: Roberto uždarytas radinys (nebekeliamas)
    for f in real:
        f["market"] = infer_market(f)
        d = _date(f.get("deadline"))
        f["days_left"] = (d - today).days if d else None

    markets = []
    for m in MARKETS:
        xs = [f for f in real if f["market"] == m["code"]]
        recent = [f for f in xs if (d := _date(f.get("recorded_at"))) and (today - d).days <= 90]
        score = sum(WEIGHT.get(f.get("priority"), 1) for f in recent)
        last = max((str(f.get("recorded_at", ""))[:10] for f in xs), default="")
        heat = 0 if score == 0 else 1 if score <= 2 else 2 if score <= 5 else 3
        if m["tier"] == 6 and not xs:
            continue  # antrinės rinkos rodomos tik kai turi signalų (mažiau triukšmo)
        markets.append({**m, "signals": len(xs), "recent": len(recent), "score": score, "heat": heat, "last": last})

    deadlines = sorted(
        ({"fingerprint": f.get("fingerprint"), "title": f.get("title"), "deadline": f.get("deadline"),
          "days_left": f["days_left"], "priority": f.get("priority"), "domain": f.get("domain")}
         for f in open_ if f["days_left"] is not None and f["days_left"] >= -3),
        key=lambda x: x["days_left"])

    def needs_decision(f: dict) -> bool:
        """P1/P2, neuždarytas, terminas nepraėjęs, nesusietas su darbu, ne senesnis nei 45 d. be termino (2026-12-17)."""
        if f.get("priority") not in ("P1", "P2") or f.get("task"):
            return False
        if f["days_left"] is not None:
            return f["days_left"] >= 0
        rec = _date(f.get("recorded_at"))
        return rec is None or (today - rec).days <= STALE_DAYS

    attention = [f.get("fingerprint") for f in sorted(
        (f for f in open_ if needs_decision(f)),
        key=lambda f: (WEIGHT.get(f.get("priority"), 0) * -1,
                       f["days_left"] if f["days_left"] is not None else 999))]

    by_domain: dict[str, int] = {}
    for f in real:
        by_domain[f["domain"]] = by_domain.get(f["domain"], 0) + 1

    return {
        "today": today.isoformat(),
        "markets": markets,
        "deadlines": deadlines,
        "attention": attention,
        "by_domain": by_domain,
        "total": len(real),
        "career_window": today.month in ACTIVE_WINDOW_MONTHS,
        "enriched": {f.get("fingerprint"): {"market": f["market"], "days_left": f["days_left"]} for f in real},
    }
