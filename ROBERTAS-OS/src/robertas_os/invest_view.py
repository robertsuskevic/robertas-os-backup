"""ROBERTAS OS INVEST: Command Center „Investicijų“ ekrano modelis.

Ką daro: iš patikrinto snapshot'o (portfolio.build rezultato) ir Roberto pateiktų sąskaitų
atnaujinimų (06_INVESTMENTS/account_updates.json) apskaičiuoja dabartinę situaciją, pokyčius,
pokyčių veiksnius, IPS ribų būseną, cooling-off langą ir siūlomus kitus žingsnius.

Principai:
- Skaičius skaičiuoja kodas. Claude pildo tik tekstinį rinkos kontekstą (decisions.json „market“, „upcoming“).
- Atnaujinimas naudojamas tik jei jis naujesnis už snapshot'ą; pozicijų svoriai lieka iš snapshot'o.
- Siūlymai yra peržiūros žingsniai, ne sandoriai. Jokių pirkimo ar pardavimo sumų.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

BIG_DAY_MOVE = -0.02        # portfelio dienos kritimas, nuo kurio taikomas 72 val. cooling-off
BIG_PERIOD_MOVE = -0.05     # kritimas nuo snapshot'o
COOLING_HOURS = 72
NEW_MONEY_TECH_EST = 0.15   # įvertis: technologijų dalis diversifikuotoje bazėje be JAV technologijų perviršio


def _ts(s: str) -> datetime:
    s = str(s)
    if len(s) == 10:
        s += "T12:00:00Z"
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def _lt_pct(x: float, d: int = 1) -> str:
    return (f"{x * 100:+.{d}f} %").replace("-", "−").replace(".", ",")


def _vilnius(dt: datetime) -> str:
    try:
        from zoneinfo import ZoneInfo
        dt = dt.astimezone(ZoneInfo("Europe/Vilnius"))
        tz = ""
    except Exception:  # noqa: BLE001
        tz = " UTC"
    days = ["pr", "an", "tr", "kt", "pn", "št", "sk"]
    return f"{dt:%m-%d} ({days[dt.weekday()]}) {dt:%H:%M}{tz}"


def _pct(a: float, b: float) -> float | None:
    return round(a / b, 4) if b else None


def account_rows(portfolio: dict, updates: list[dict]) -> list[dict]:
    """Kiekvienai sąskaitai: naujausia žinoma vertė EUR, P/L ir dienos pokytis (jei pateiktas)."""
    snap_d = portfolio["snapshot_date"]
    snap_ts = _ts(snap_d)
    fx = portfolio.get("fx_used_eur_per_unit", {})
    by_acc: dict[str, list[dict]] = {}
    for u in updates:
        by_acc.setdefault(u["account"], []).append(u)
    # P/L iš snapshot'o pozicijų (EUR), sugrupuota pagal sąskaitą
    pl_snap: dict[str, float] = {}
    for h in portfolio.get("holdings", []):
        for a in h["accounts"]:
            k = fx.get(a["currency"], 1.0)
            if a.get("pl") is not None:
                pl = a["pl"] * k
            elif a.get("pl_pct") is not None:
                pl = (a["value"] - a["value"] / (1 + a["pl_pct"] / 100)) * k
            else:
                continue
            pl_snap[a["account"]] = pl_snap.get(a["account"], 0.0) + pl
    rows = []
    for acc in portfolio["accounts"]:
        k = fx.get(acc["currency"], 1.0)
        snap_val = acc["invested_eur"]
        row = {"id": acc["id"], "institution": acc["institution"], "label": acc["label"], "currency": acc["currency"],
               "snapshot_value_eur": round(snap_val, 2), "value_eur": round(snap_val, 2),
               "pl_eur": round(pl_snap.get(acc["id"], 0.0), 2), "day_change_eur": None, "day_change_pct": None,
               "as_of": snap_d, "basis": "snapshot", "source": portfolio.get("source", "")}
        newer = sorted((u for u in by_acc.get(acc["id"], []) if _ts(u["observed_at"]) > snap_ts),
                       key=lambda u: _ts(u["observed_at"]))
        if newer:
            u = newer[-1]
            row.update({"value_eur": round(u["value"] * k, 2), "as_of": u["observed_at"], "basis": "update",
                        "source": u.get("source", "")})
            if u.get("pl") is not None:
                row["pl_eur"] = round(u["pl"] * k, 2)
            if u.get("day_change") is not None:
                row["day_change_eur"] = round(u["day_change"] * k, 2)
                row["day_change_pct"] = (u["day_change_pct"] / 100 if u.get("day_change_pct") is not None
                                         else _pct(u["day_change"], u["value"] - u["day_change"]))
        cost = row["value_eur"] - row["pl_eur"]
        row["pl_pct"] = _pct(row["pl_eur"], cost)
        row["change_since_snapshot_eur"] = round(row["value_eur"] - snap_val, 2)
        rows.append(row)
    return rows


def situation(portfolio: dict, rows: list[dict]) -> dict:
    total = sum(r["value_eur"] for r in rows)
    pl = sum(r["pl_eur"] for r in rows)
    snap_total = sum(r["snapshot_value_eur"] for r in rows)
    day_rows = [r for r in rows if r["day_change_eur"] is not None]
    day = sum(r["day_change_eur"] for r in day_rows) if day_rows else None
    covered = sum(r["value_eur"] for r in day_rows) / total if day_rows and total else 0.0
    as_of = max((r["as_of"] for r in rows), key=lambda s: _ts(s))
    fp = portfolio["financial_position"]
    return {
        "as_of": as_of,
        "snapshot_date": portfolio["snapshot_date"],
        "invested_eur": round(total, 2),
        "pl_eur": round(pl, 2),
        "pl_pct": _pct(pl, total - pl),
        "day_change_eur": round(day, 2) if day is not None else None,
        "day_change_pct": _pct(day, total - day) if day is not None else None,
        "day_coverage": round(covered, 4),
        "day_accounts": [r["id"] for r in day_rows],
        "since_snapshot_eur": round(total - snap_total, 2),
        "since_snapshot_pct": _pct(total - snap_total, snap_total),
        "cash_eur": fp["cash_eur"],
        "liquid_eur": round(total + fp["cash_eur"], 2),
        "updated_accounts": [r["id"] for r in rows if r["basis"] == "update"],
    }


def cooling_off(sit: dict, market: dict | None, now: datetime) -> dict:
    """IPS bendra taisyklė: 72 val. cooling-off po didelių judesių. Grąžina aktyvų langą arba None."""
    triggers = []
    if sit["day_change_pct"] is not None and sit["day_change_pct"] <= BIG_DAY_MOVE:
        triggers.append((_ts(sit["as_of"]), "portfelis per dieną " + _lt_pct(sit["day_change_pct"], 2)))
    if sit["since_snapshot_pct"] is not None and sit["since_snapshot_pct"] <= BIG_PERIOD_MOVE:
        triggers.append((_ts(sit["as_of"]), "nuo snapshot'o " + _lt_pct(sit["since_snapshot_pct"])))
    mm = (market or {}).get("major_move")
    if mm and mm.get("at"):
        triggers.append((_ts(mm["at"]), mm.get("label", "didelis rinkos judesys")))
    if not triggers:
        return {"active": False}
    start, why = max(triggers, key=lambda t: t[0])
    until = start + timedelta(hours=COOLING_HOURS)
    return {"active": now < until, "from": start.isoformat().replace("+00:00", "Z"),
            "until": until.isoformat().replace("+00:00", "Z"), "reason": why,
            "hours_left": max(0, round((until - now).total_seconds() / 3600))}


def ips_status(portfolio: dict, invested: float) -> dict:
    pol = portfolio.get("policy") or {}
    if pol.get("status") != "approved":
        return {"status": "pending", "checks": [], "reserve": None}
    ex = portfolio["exposure"]
    checks = []
    for c in pol["checks"]:
        gap = c["value"] - c["limit"]
        item = {**c, "gap_pp": round(gap * 100, 1)}
        if not c["ok"]:
            # Kiek naujų pinigų į bazę reikėtų, kad dalis grįžtų į ribą (be pardavimų). Matematika, ne pasiūlymas pirkti.
            if c["name"].startswith("Satelitai"):
                item["new_money_to_fix_eur"] = round(c["value"] * invested / c["limit"] - invested, -2)
                item["fix_basis"] = "calculated"
            elif c["name"].startswith("Technolog"):
                t = NEW_MONEY_TECH_EST
                item["new_money_to_fix_eur"] = round((c["value"] - c["limit"]) * invested / (c["limit"] - t), -2)
                item["fix_basis"] = "estimate"
        checks.append(item)
    breaches = [c for c in checks if not c["ok"]]
    return {"status": "approved", "variant": pol.get("variant"), "name": pol.get("name"), "checks": checks,
            "breaches": len(breaches), "reserve": pol.get("reserve"), "notes": pol.get("notes", []),
            "core_share": ex["role"].get("core", 0.0)}


def drivers(portfolio: dict, rows: list[dict], sit: dict) -> list[dict]:
    """Kas lemia pokyčius: apskaičiuoti iš sąskaitų ir pozicijų (ne rinkos naujienos)."""
    out = []
    moved = [r for r in rows if abs(r["change_since_snapshot_eur"]) >= 1]
    total_move = sum(r["change_since_snapshot_eur"] for r in moved)
    for r in sorted(moved, key=lambda r: r["change_since_snapshot_eur"]):
        share = r["change_since_snapshot_eur"] / total_move if total_move else 0
        out.append({"kind": "account", "title": f"{r['institution']}: {r['label'].lower()}",
                    "value_eur": r["change_since_snapshot_eur"], "share": round(share, 4), "basis": "calculated"})
    H = portfolio.get("holdings", [])
    inv = sum(h["value_eur"] for h in H) or 1
    hi_tech = [h for h in H if h.get("tech_ai_est", 0) >= 0.9]
    out.append({"kind": "tech", "title": "Jautriausia technologijų kritimui",
                "share": round(sum(h["value_eur"] for h in hi_tech) / inv, 4),
                "names": [h["name"] for h in sorted(hi_tech, key=lambda h: -h["value_eur"])][:6],
                "tech_total": portfolio["exposure"]["tech_ai_est"], "basis": "estimate"})
    stocks = [h for h in H if h["type"] == "stock"]
    if stocks:
        val = sum(h["value_eur"] for h in stocks)
        pl = sum(h["pl_eur"] for h in stocks)
        out.append({"kind": "stocks", "title": "Revolut akcijos", "share": round(val / inv, 4),
                    "pl_pct": _pct(pl, val - pl), "impact_if_minus_20_eur": round(-0.2 * val, -1),
                    "basis": "calculated"})
    return out


# W4/Claude įrašai decisions.json naudoja angliškas kategorijas; ekrane rodomos lietuviškai
LABEL_LT = {"INVESTIGATE": "IŠSIAIŠKINTI", "CONSIDER": "APSVARSTYTI", "WAIT": "LAUKTI", "AVOID": "VENGTI",
            "REVIEW EXISTING POSITION": "PERŽIŪRĖTI", "REVIEW": "PERŽIŪRĖTI", "DECIDE": "NUSPRĘSTI"}


def actions(sit: dict, cool: dict, ips: dict, decisions: dict, today: date) -> list[dict]:
    """Siūlomi kiti žingsniai: taisyklėmis (cooling-off, IPS) + Claude įrašai iš decisions.json."""
    out = []
    if cool.get("active"):
        until = _ts(cool["until"])
        out.append({"label": "LAUKTI", "tone": "gold", "title": "Jokių neplanuotų sandorių iki " + _vilnius(until),
                    "why": f"IPS taisyklė: 72 val. cooling-off po didelio judesio ({cool['reason']}).",
                    "action": "Jei kils noras pirkti ar parduoti: parašyk trumpą memo (kodėl, kiek, kas paneigtų) ir grįžk jam pasibaigus. ≤1 neplanuotas sandoris per mėnesį.",
                    "source": "ips_variants.json · common"})
    br = [c for c in ips.get("checks", []) if not c["ok"]]
    if br:
        parts = [f"{c['name'].split(' (')[0].replace(' [Į]', '')} {c['value'] * 100:.0f} % vs {c['limit'] * 100:.0f} %" for c in br]
        fix = [c for c in br if c.get("new_money_to_fix_eur")]
        fx = "; ".join(f"{c['name'].split(' (')[0].replace(' [Į]', '')}: ~€{c['new_money_to_fix_eur']:,.0f}".replace(",", " ") for c in fix)
        out.append({"label": "PERŽIŪRĖTI", "tone": "warn", "title": "IPS ribos viršytos: " + "; ".join(parts),
                    "why": "Ribos buvo viršytos dar prieš šį kritimą, todėl tai struktūros klausimas, ne reakcija į rinką. Pagal IPS pažeidimas = peržiūra, ne pardavimas.",
                    "action": "Nauji pinigai pagal IPS B tik į diversifikuotą bazę, ne į technologijų temą."
                              + (f" Kiek naujų pinigų reikėtų, kad dalis grįžtų į ribą be pardavimų: {fx}." if fx else "")
                              + " Po cooling-off nuspręsk: laukti, kol bazė užaugs, ar keisti ribą (variantas C).",
                    "source": "policy · portfolio.py"})
    res = ips.get("reserve")
    if res and not res.get("ok"):
        out.append({"label": "PAPILDYTI", "tone": "bad", "title": "Rezervas mažesnis nei IPS reikalauja",
                    "why": f"Reikia {res['months']} mėn. būtinų išlaidų.", "action": "Nauji pinigai pirmiausia į rezervą.",
                    "source": "policy"})
    for it in (decisions or {}).get("items", []):
        if it.get("kind") == "ips":
            continue
        out.append({"label": LABEL_LT.get(str(it.get("label", "")).upper(), it.get("label", "")), "tone": "info", "title": it.get("title", ""), "why": it.get("why", ""),
                    "action": it.get("action", ""), "needs_you": bool(it.get("needs_you")), "source": it.get("source", "")})
    return out[:5]


def verdict(sit: dict, cool: dict, ips: dict, nc: dict | None = None) -> dict:
    """Viena eilutė pirmam ekranui. Tonas: ok / warn / bad."""
    d = sit.get("day_change_pct")
    down = (d is not None and d <= BIG_DAY_MOVE) or (sit.get("since_snapshot_pct") or 0) <= BIG_PERIOD_MOVE
    res_ok = (ips.get("reserve") or {}).get("ok", True)
    if not res_ok:
        return {"tone": "bad", "title": "Rezervas mažesnis nei IPS", "text": "Pirmiausia rezervas, tada investicijos."}
    recovered = bool(nc and not nc.get("stale") and nc.get("pct") is not None and nc["pct"] >= 0)
    if down and recovered:
        return {"tone": "ok", "title": "Po kritimo rinkos atsigauna, planas galioja",
                "text": f"Paskutinis tavo programėlės skaičius rodė kritimą, bet vėliau rinkos kilo ({_lt_pct(nc['pct'], 2)}, įvertis). "
                        + "Skubių veiksmų nereikia: rezervas padengtas, "
                        + ("galioja 72 val. cooling-off." if cool.get("active") else "IPS ribos peržiūrimos ramiai.")}
    if down:
        return {"tone": "warn", "title": "Rinka krenta, tavo planas galioja",
                "text": "Kritimas yra rinkos judesys, ne tavo klaida. Skubių veiksmų nereikia: rezervas padengtas, sandorių nėra, "
                        + ("galioja 72 val. cooling-off." if cool.get("active") else "IPS ribos peržiūrimos ramiai.")}
    if ips.get("breaches"):
        return {"tone": "warn", "title": "Ramu, bet struktūrą verta peržiūrėti",
                "text": f"{ips['breaches']} IPS ribos viršytos. Tai peržiūra, ne pardavimas."}
    return {"tone": "ok", "title": "Viskas pagal planą", "text": "IPS ribos laikomos, rezervas padengtas."}


def build_view(portfolio: dict, updates: list[dict] | None, decisions: dict | None, now: datetime | None = None,
               profiles: dict | None = None, moves: dict | None = None, agent_state: dict | None = None,
               ds: dict | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    rows = account_rows(portfolio, updates or [])
    sit = situation(portfolio, rows)
    market = dict((decisions or {}).get("market") or {})
    nc = None
    if profiles and moves:
        from robertas_os.invest_agent import nowcast
        nc = nowcast(portfolio, profiles, moves, sit["invested_eur"])
        # Įvertis rodomas tik jei naujesnis už paskutinį Roberto atnaujinimą
        if nc and _ts(nc["as_of"]) <= _ts(sit["as_of"]):
            nc["stale"] = True
        if nc and not nc.get("stale") and nc["pct"] <= BIG_DAY_MOVE:
            mm = market.get("major_move") or {}
            if not mm.get("at") or _ts(nc["as_of"]) > _ts(mm["at"]):
                market["major_move"] = {"at": nc["as_of"], "label": "portfelio įvertis per dieną " + _lt_pct(nc["pct"])}
    cool = cooling_off(sit, market, now)
    ips = ips_status(portfolio, sit["invested_eur"])
    upcoming = [u for u in (decisions or {}).get("upcoming", []) if str(u.get("date", ""))[:10] >= now.date().isoformat()]
    view = {
        "situation": sit,
        "accounts": rows,
        "cooling_off": cool,
        "ips": ips,
        "drivers": drivers(portfolio, rows, sit),
        "market": market,
        "actions": actions(sit, cool, ips, decisions or {}, now.date()),
        "upcoming": sorted(upcoming, key=lambda u: u["date"])[:6],
        "verdict": verdict(sit, cool, ips, nc),
        "computed_at": now.isoformat(timespec="seconds").replace("+00:00", "Z"),
        "nowcast": nc,
        "agent": {"last_check": (agent_state or {}).get("last_check"),
                  "last_result": (agent_state or {}).get("last_result"),
                  "history": ((agent_state or {}).get("history") or [])[-10:]} if agent_state else None,
    }
    if profiles is not None:
        from robertas_os.daily_plan import build_plan
        try:
            from zoneinfo import ZoneInfo
            today = now.astimezone(ZoneInfo("Europe/Vilnius")).date()
        except Exception:  # noqa: BLE001
            today = now.date()
        view["plan"] = build_plan(portfolio, profiles, view, moves, decisions, ds, today)
    return view
