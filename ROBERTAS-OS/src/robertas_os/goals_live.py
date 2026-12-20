"""Gyvi tikslų rodikliai Command Centeriui.

Principas: tik tikri duomenys. Kiekvienas rodiklis turi šaltinį:
- "auto": apskaičiuota iš projekto failų (tasks.md, delegation.md, draugiškų lentelė, portfelio snapshot, Radar, W1 testas);
- "review": iš Roberto sekmadienio peržiūros atsakymo (01_EXECUTIVE_OFFICE/goal_reviews.jsonl, rašo W4);
- "pending": duomenų dar nėra, rodomas tekstas, kada pradės pildytis.
Jokių numatytųjų ar išgalvotų reikšmių.
"""
from __future__ import annotations

import re
from datetime import date, timedelta

REVIEW_METRICS = {
    # raktas: (tikslas, pavadinimas, vienetas, siekis arba None)
    "03.career_actions": ("03", "Karjeros veiksmai per savaitę", "", None),
    "05.sport_sessions": ("05", "Treniruotės per savaitę", "", None),
    "06.hours_saved": ("06", "Sutaupyta laiko per savaitę", " val.", 3.0),
}
MIN_REVIEWS_FOR_RECOMMENDATION = 3
DONE_RE = re.compile(r"atlikt|baigt|done|uždaryt", re.I)
DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")


def _d(s) -> date | None:
    m = DATE_RE.search(str(s or ""))
    return date.fromisoformat(m.group(1)) if m else None


def _goal(row: dict) -> str:
    g = str(row.get("Tikslas", "")).strip()
    return g if re.fullmatch(r"0[1-6]", g) else ""


def task_state(tasks: list[dict], delegation: list[dict]) -> dict:
    """Dabartinė darbų būsena: raktas -> {goal, status}."""
    st = {}
    for r in tasks:
        k = str(r.get("ID", "")).strip()
        if k:
            st[k] = {"goal": _goal(r), "status": str(r.get("Būsena", "")).strip()}
    for r in delegation:
        k = "DEL:" + str(r.get("Darbas", "")).strip()[:60]
        st[k] = {"goal": _goal(r), "status": str(r.get("Būsena", "")).strip()}
    return st


def history_update(history: list[dict], state: dict, ts: str) -> dict | None:
    """Grąžina naują istorijos įrašą, jei kas nors pasikeitė (arba pirmą bazinį). Nieko nerašo."""
    last = {}
    for h in history:
        if "baseline" in h:
            last = {k: dict(v) for k, v in h["baseline"].items()}
        for c in h.get("changes", []):
            last[c["id"]] = {"goal": c.get("goal", ""), "status": c.get("to", "")}
    if not history:
        return {"ts": ts, "baseline": state}
    changes = []
    for k, v in state.items():
        prev = last.get(k)
        if prev is None:
            changes.append({"id": k, "goal": v["goal"], "from": None, "to": v["status"]})
        elif prev.get("status") != v["status"] or prev.get("goal") != v["goal"]:
            changes.append({"id": k, "goal": v["goal"], "from": prev.get("status"), "to": v["status"]})
    for k in last:
        if k not in state and not DONE_RE.search(str(last[k].get("status", ""))):  # atlikto darbo perkėlimas į archyvą nėra pokytis
            changes.append({"id": k, "goal": last[k].get("goal", ""), "from": last[k].get("status"), "to": "(pašalinta)"})
    return {"ts": ts, "changes": changes} if changes else None


def activity(history: list[dict], state: dict, today: date) -> dict:
    out = {}
    since = _d(history[0]["ts"]) if history else today
    for g in ["01", "02", "03", "04", "05", "06"]:
        open_n = sum(1 for k, v in state.items() if not k.startswith("DEL:") and v["goal"] == g and not DONE_RE.search(v["status"]))
        dates = [_d(h["ts"]) for h in history for c in h.get("changes", []) if c.get("goal") == g]
        dates = [x for x in dates if x]
        done7 = sum(1 for h in history for c in h.get("changes", [])
                    if c.get("goal") == g and DONE_RE.search(str(c.get("to", ""))) and _d(h["ts"]) and (today - _d(h["ts"])).days < 7)
        changed7 = sum(1 for x in dates if (today - x).days < 7)
        last = max(dates) if dates else None
        out[g] = {"open": open_n, "changed_7d": changed7, "done_7d": done7,
                  "last_change": last.isoformat() if last else None,
                  "days_since": (today - last).days if last else None,
                  "tracking_since": since.isoformat() if since else None}
    return out


def _next_sunday(d: date) -> date:
    return d + timedelta(days=(6 - d.weekday()) % 7 or 7)


def recommendation_status(reviews: list[dict], recs: dict, today: date) -> dict:
    n = len(reviews)
    if n >= MIN_REVIEWS_FOR_RECOMMENDATION:
        return {"active": True, "reviews": n, "items": (recs or {}).get("goals", {}), "month": (recs or {}).get("month"),
                "generated_at": (recs or {}).get("generated_at")}
    last = max((_d(r.get("date")) for r in reviews if _d(r.get("date"))), default=None)
    d = last or today
    for _ in range(MIN_REVIEWS_FOR_RECOMMENDATION - n):
        d = _next_sunday(d)
    return {"active": False, "reviews": n, "starts": d.isoformat(), "need": MIN_REVIEWS_FOR_RECOMMENDATION}


def friendlies(rows: list[dict], today: date) -> dict | None:
    if not rows:
        return None
    conf = [r for r in rows if r.get("Varžybos") and not re.search(r"laisva|preliminar", r["Varžybos"], re.I)]
    tent = [r for r in rows if re.search(r"preliminar", str(r.get("Varžybos", "")), re.I)]
    nxt = sorted((r for r in conf if _d(r.get("Data")) and _d(r.get("Data")) >= today), key=lambda r: r["Data"])
    return {"confirmed": len(conf), "slots": len(rows), "tentative": len(tent),
            "next": {"date": nxt[0]["Data"], "text": nxt[0]["Varžybos"]} if nxt else None}


def build(goals, tasks, delegation, findings, portfolio, w1test, friendly_rows, reviews, recs, history, today: date, personal_habits: int = 0, calendar: dict | None = None,
          try_list: list[str] | None = None) -> dict:
    state = task_state(tasks, delegation)
    act = activity(history, state, today)
    rec = recommendation_status(reviews, recs, today)
    by_goal = {g["num"]: {"indicators": [], "milestone": None, "activity": act.get(g["num"]), "recommendation": rec} for g in goals}

    def ind(g, **kw):
        if g in by_goal and len(by_goal[g]["indicators"]) < 2:
            by_goal[g]["indicators"].append(kw)

    def milestone_from_tasks(g):
        items = [(d, r.get("Užduotis") or r.get("Darbas")) for r in tasks + delegation
                 if _goal(r) == g and not DONE_RE.search(str(r.get("Būsena", ""))) and (d := _d(r.get("Terminas"))) and d >= today]
        if items:
            d, t = min(items)
            by_goal[g]["milestone"] = {"date": d.isoformat(), "text": re.sub(r"\s*\(.*?\)", "", str(t)).strip()}

    # review metrikos: paskutinė reikšmė + istorija
    rev_sorted = sorted(reviews, key=lambda r: str(r.get("date", "")))
    for key, (g, label, unit, target) in REVIEW_METRICS.items():
        hist = [{"date": r.get("date"), "value": r["metrics"][key]} for r in rev_sorted
                if isinstance(r.get("metrics"), dict) and isinstance(r["metrics"].get(key), (int, float))]
        if hist:
            v = hist[-1]["value"]
            ind(g, label=label, value=v, display=f"{v:g}{unit}", target=target,
                pct=(min(1, max(0, v / target)) if target else None), basis="review", history=hist[-8:])
        else:
            ind(g, label=label, value=None, display=None, target=target, pct=None, basis="pending",
                note="pradės pildytis po sekmadienio peržiūros")

    # 01 VFA strategija
    dt_ = [r for r in tasks if _goal(r) == "01" and not DONE_RE.search(str(r.get("Būsena", "")))
           and re.search(r"[A-Za-zĄ-ž]", str(r.get("Deleguota kam", "")).replace("–", ""))]
    names = {str(r.get("Deleguota kam", "")).split("(")[0].strip() for r in dt_}
    dr = [r for r in delegation if _goal(r) == "01" and str(r.get("Atsakingas", "")).split("(")[0].strip() not in names]
    t_open = sum(1 for r in tasks if _goal(r) == "01" and not DONE_RE.search(str(r.get("Būsena", ""))))
    deleg, total = len(dt_) + len(dr), t_open + len(dr)
    by_goal["01"]["indicators"].insert(0, {"label": "Perduota kitiems", "value": deleg, "display": f"{deleg} iš {total}",
                                           "target": None, "pct": deleg / total if total else None, "basis": "auto",
                                           "note": "mažesnė priklausomybė nuo tavęs = didesnė dalis"})
    milestone_from_tasks("01")

    # 02 Pirmoji komanda
    fr = friendlies(friendly_rows, today)
    if fr:
        by_goal["02"]["indicators"].insert(0, {"label": "Žiemos draugiškos patvirtintos", "value": fr["confirmed"],
                                               "display": f"{fr['confirmed']}/{fr['slots']}", "target": fr["slots"],
                                               "pct": fr["confirmed"] / fr["slots"], "basis": "auto",
                                               **({"note": f"+{fr['tentative']} preliminari"} if fr["tentative"] else {})})
        if fr["next"]:
            by_goal["02"]["milestone"] = {"date": fr["next"]["date"], "text": fr["next"]["text"]}
    if not by_goal["02"]["milestone"]:
        milestone_from_tasks("02")

    # 03 Karjera: Radar signalai
    car = [f for f in findings if f.get("domain") == "CAREER" and not f.get("test_run")]
    if car:
        p2 = sum(1 for f in car if f.get("priority") in ("P1", "P2"))
        by_goal["03"]["indicators"].insert(0, {"label": "Patikrinti karjeros signalai", "value": len(car),
                                               "display": f"{len(car)}" + (f" · {p2} svarbūs" if p2 else ""), "target": None, "pct": None, "basis": "auto"})
    milestone_from_tasks("03")

    # 04 Finansinė laisvė
    fi = (portfolio or {}).get("fi") or {}
    fp = (portfolio or {}).get("financial_position") or {}
    if fi.get("required_capital_base_3_5") and fp.get("liquid_eur") is not None:
        tgt = fi["required_capital_base_3_5"]
        by_goal["04"]["indicators"] = [{"label": "Likvidus turtas prieš FI tikslą", "value": fp["liquid_eur"], "display": None,
                                        "target": tgt, "pct": fp["liquid_eur"] / tgt, "basis": "auto", "money": True,
                                        "note": f"snapshot {portfolio.get('snapshot_date')}"}]
        part = (fi.get("partial_fi_example") or {}).get("required_capital_3_5")
        if part:
            by_goal["04"]["indicators"].append({"label": "Dalinė laisvė ([€]/mėn.)", "value": fp["liquid_eur"], "display": None,
                                                "target": part, "pct": fp["liquid_eur"] / part, "basis": "auto", "money": True})
    nxt_month = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
    first_sun = nxt_month + timedelta(days=(6 - nxt_month.weekday()) % 7)
    by_goal["04"]["milestone"] = {"date": first_sun.isoformat(), "text": "Mėnesinis portfelio snapshot (rodiklis atsinaujins)"}

    # 06 Chief of Staff: briefo įvertis iš W1 testo
    sc = []
    for r in (w1test or {}).get("rows", []):
        try:
            sc.append(float(str(r.get("Įvertis 0–3", "")).replace(",", ".")))
        except ValueError:
            pass
    if sc:
        avg = sum(sc) / len(sc)
        by_goal["06"]["indicators"].insert(0, {"label": "Rytinio briefo vertė", "value": avg, "display": f"{avg:.1f} / 3".replace(".", ","),
                                               "target": 3, "pct": avg / 3, "basis": "auto", "note": f"{len(sc)} d."})
    else:
        by_goal["06"]["indicators"].insert(0, {"label": "Rytinio briefo vertė", "value": None, "display": None, "target": 3, "pct": None,
                                               "basis": "pending", "note": "pradės pildytis nuo 11-23, kai įvertinsi briefą 0–3"})
    if today <= date(2026, 12, 7):
        by_goal["06"]["milestone"] = {"date": "2026-12-07", "text": "Rytinio briefo 14 d. testo vertinimas"}
    else:  # 2026-12-17: kasdienis 0–3 baigtas; nauda vertinama sekmadienio 📊 klausimu (W4)
        # 2026-12-18: 14 d. testo vidurkis kortelėje nebe rodomas (duomenys lieka w1test faile)
        by_goal["06"]["indicators"] = [i for i in by_goal["06"]["indicators"] if i.get("label") != "Rytinio briefo vertė"]
        sun = today + timedelta(days=(6 - today.weekday()) % 7 or 7)
        by_goal["06"]["milestone"] = {"date": sun.isoformat(), "text": "Sekmadienio naudos klausimas (📊, neprivaloma)"}
    milestone_from_tasks("05")
    # 05: be skaičių ir rodiklių (goals.md 05 principas, 2026-12-17)
    habits = [r for r in tasks if _goal(r) == "05" and "Įprotis" in str(r.get("Prioritetas", ""))]
    if habits and "05" in by_goal:
        by_goal["05"]["habit"] = re.sub(r"\s*\(.*?\)", "", str(habits[0].get("Užduotis", ""))).strip()
    if try_list and "05" in by_goal:  # 🌿 Noriu išbandyti: 2–3 įrašai, kas dieną kiti (priminimas, ne užduotis)
        k = min(3, len(try_list))
        start = today.toordinal() % len(try_list)
        pick = [try_list[(start + i) % len(try_list)] for i in range(k)]
        by_goal["05"]["focus"] = "🌿 Noriu išbandyti: " + " · ".join(pick)

    for g in by_goal.values():
        g["indicators"] = g["indicators"][:2]
    return by_goal
