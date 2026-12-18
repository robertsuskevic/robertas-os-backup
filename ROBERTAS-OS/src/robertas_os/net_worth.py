"""ROBERTAS OS: bendrų lėšų (investicijos + grynieji) pokytis tarp įrašų.

Pokytis = rinkos poveikis (sąskaitų bendro P/L pokytis) + pinigų srautas iš/į išorę
(pajamos minus išlaidos). Vidiniai pervedimai (grynieji -> investicijos) sumos nekeičia.
Lyginama tik tai, kas yra abiejuose įrašuose („like-for-like“); naujos kategorijos rodomos atskirai.
Neigiamas pinigų srautas = išleista daugiau, nei uždirbta (signalas „einu į minusą“).

Naudojimas: PYTHONPATH=src python3 -m robertas_os.net_worth [--file 06_INVESTMENTS/net_worth.json] [--json]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def eur(item: dict, entry: dict, field: str = "value") -> float | None:
    v = item.get(field)
    if v is None:
        return None
    return v if item["currency"] == "EUR" else v / entry["fx"]["usd_per_eur"]


def total(entry: dict) -> dict:
    by = {}
    for it in entry["items"]:
        by[it["bucket"]] = by.get(it["bucket"], 0.0) + eur(it, entry)
    return {"total_eur": round(sum(by.values()), 2), "by_bucket": {k: round(v, 2) for k, v in by.items()},
            "carried": [it["key"] for it in entry["items"] if it.get("carried_from")]}


def compare(prev: dict, cur: dict) -> dict:
    p = {it["key"]: it for it in prev["items"]}
    c = {it["key"]: it for it in cur["items"]}
    common = sorted(set(p) & set(c))
    d_total = sum(eur(c[k], cur) - eur(p[k], prev) for k in common)
    market, market_complete = 0.0, True
    for k in common:
        if c[k]["bucket"] != "investment":
            continue
        a, b = eur(p[k], prev, "pl_total"), eur(c[k], cur, "pl_total")
        if "pl_total" not in c[k] and "pl_total" not in p[k]:
            continue  # smulkūs likučiai be P/L
        if a is None or b is None:
            market_complete = False
            continue
        market += b - a
    flow = d_total - market
    return {
        "from": prev["date"], "to": cur["date"],
        "change_like_for_like_eur": round(d_total, 2),
        "market_effect_eur": round(market, 2), "market_effect_complete": market_complete,
        "net_flow_eur": round(flow, 2),
        "new_items": sorted(set(c) - set(p)), "dropped_items": sorted(set(p) - set(c)),
        "new_items_eur": round(sum(eur(c[k], cur) for k in set(c) - set(p)), 2),
        "decline": d_total < 0, "spending_exceeds_income": flow < 0,
    }


def report(data: dict) -> dict:
    es = sorted(data["entries"], key=lambda e: e["date"])
    hist = [{"date": e["date"], **total(e)} for e in es]
    changes = [compare(a, b) for a, b in zip(es, es[1:])]
    return {"history": hist, "changes": changes,
            "since_first": compare(es[0], es[-1]) if len(es) > 1 else None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", type=Path, default=Path("06_INVESTMENTS/net_worth.json"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = report(json.loads(a.file.read_text(encoding="utf-8")))
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    for h in r["history"]:
        extra = f" (neatnaujinta: {', '.join(h['carried'])})" if h["carried"] else ""
        print(f"{h['date']}: €{h['total_eur']:,.0f} {h['by_bucket']}{extra}")
    for c in r["changes"]:
        flag = " ⚠️ MAŽĖJA" if c["decline"] else ""
        print(f"{c['from']}→{c['to']}: palyginama {c['change_like_for_like_eur']:+,.0f} € = rinka {c['market_effect_eur']:+,.0f}"
              f"{'' if c['market_effect_complete'] else ' (nepilna)'} + srautas {c['net_flow_eur']:+,.0f}{flag}"
              + (f"; nauja: {', '.join(c['new_items'])} {c['new_items_eur']:+,.0f} €" if c["new_items"] else ""))


if __name__ == "__main__":
    main()
