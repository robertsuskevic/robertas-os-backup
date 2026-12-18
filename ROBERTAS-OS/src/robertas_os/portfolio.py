"""ROBERTAS OS INVEST: finansinės padėties snapshot'o suderinimas ir portfelio analizė.

Principai (kaip risk_engine):
- Skaičius skaičiuoja kodas, ne LLM. Jokios tinklo prieigos.
- Duomenų klasės: observed (iš ekrano nuotraukų), calculated (kodas), estimate (įvertis), unknown.
- Be patikrinto, datuoto FX kurso skaičiavimas sustabdomas (DataQualityError).
- Gautinos ir laukiamos sumos niekada neįtraukiamos į turimą ar investuojamą kapitalą.
- Jokios istorijos neišgalvojama: pokytis rodomas tik turint ankstesnį patikrintą snapshot'ą.

Naudojimas:
  python3 -m robertas_os.portfolio --snapshot 06_INVESTMENTS/snapshots/2026-11-22.json \
      [--profiles 06_INVESTMENTS/instrument_profiles.json] [--fi-config 06_INVESTMENTS/fi_config.template.json] \
      [--updates 06_INVESTMENTS/account_updates.json] [--out 06_INVESTMENTS/portfolio_summary.json]
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from robertas_os.fi_model import gross_up

TOL_EUR = 0.02          # suapvalinimo tolerancija sumoms
TOL_QTY_PRICE = 0.02    # 2 %: kiekis × kaina vs rodoma vertė (kiekiai ir kainos suapvalinti)
MAX_FX_AGE_DAYS = 7


class DataQualityError(Exception):
    pass


def load(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def eur_per_unit(snap: dict, currency: str) -> float:
    if currency == "EUR":
        return 1.0
    for fx in snap.get("fx", []):
        if fx.get("pair") == f"EUR{currency}" and fx.get("usd_per_eur") and fx.get("date") and fx.get("source"):
            age = (date.fromisoformat(snap["snapshot_date"]) - date.fromisoformat(fx["date"])).days
            if age < 0 or age > MAX_FX_AGE_DAYS:
                raise DataQualityError(f"FX {fx['pair']} pasenęs arba ateities data ({fx['date']})")
            return 1.0 / float(fx["usd_per_eur"])
    raise DataQualityError(f"Nėra patikrinto, datuoto FX kurso valiutai {currency}")


def reconcile(snap: dict) -> list[dict]:
    """Patikrina, ar pozicijų suma atitinka sąskaitos sumą, ir ar kiekis × kaina ≈ vertė."""
    checks = []
    for acc in snap["accounts"]:
        pos_sum = round(sum(p["value"] for p in acc["positions"]) + acc.get("cash", 0.0), 2)
        diff = round(pos_sum - acc["reported_total"], 2)
        checks.append({"account": acc["id"], "check": "pozicijų suma = sąskaitos suma", "expected": acc["reported_total"],
                       "actual": pos_sum, "diff": diff, "currency": acc["currency"],
                       "ok": abs(diff) <= TOL_EUR, "kind": "total"})
        if "reported_pl" in acc and all("pl" in p for p in acc["positions"]):
            pl_sum = round(sum(p["pl"] for p in acc["positions"]), 2)
            d = round(pl_sum - acc["reported_pl"], 2)
            checks.append({"account": acc["id"], "check": "pozicijų P/L suma = sąskaitos P/L", "expected": acc["reported_pl"],
                           "actual": pl_sum, "diff": d, "currency": acc["currency"], "ok": abs(d) <= TOL_EUR, "kind": "pl"})
        for p in acc["positions"]:
            if "shares" in p and "price" in p:
                calc = round(p["shares"] * p["price"], 2)
                rel = (calc - p["value"]) / p["value"] if p["value"] else 0.0
                checks.append({"account": acc["id"], "check": f"{p['key']}: kiekis × kaina ≈ vertė", "expected": p["value"],
                               "actual": calc, "diff": round(calc - p["value"], 2), "currency": acc["currency"],
                               "ok": abs(rel) <= TOL_QTY_PRICE, "kind": "qty_price",
                               "note": "kiekiai ir kainos ekrane suapvalinti; autoritetinga rodoma vertė"})
    return checks


def build(snap: dict, profiles: dict, fi_cfg: dict | None = None, previous: dict | None = None,
          decisions: dict | None = None, ips: dict | None = None, updates: dict | None = None) -> dict:
    """updates: 06_INVESTMENTS/account_updates.json turinys. Naudojama tik tai, kas naujesnė už snapshot'ą:
    cash_updates (naujausias pakeičia banko grynuosius, brokerio grynieji lieka), inflow_updates
    (status "received" pašalina gautiną/laukiamą sumą; pinigai jau įskaičiuoti grynuosiuose) ir purchase_updates
    (pirkimai: suma pridedama prie pozicijos; grynuosius mažina atskiras cash_updates įrašas)."""
    checks = reconcile(snap)
    fx_used = {}
    holdings: dict[str, dict] = {}
    accounts = []
    for acc in snap["accounts"]:
        k = eur_per_unit(snap, acc["currency"])
        if acc["currency"] != "EUR":
            fx_used[acc["currency"]] = k
        acc_val = 0.0
        for p in acc["positions"]:
            v = p["value"] * k
            acc_val += v
            h = holdings.setdefault(p["key"], {"key": p["key"], "name": p["name"], "type": p["type"], "value_eur": 0.0,
                                               "pl_eur": 0.0, "pl_known": True, "accounts": [],
                                               "ticker": p.get("ticker")})
            h["value_eur"] += v
            if "pl" in p:
                h["pl_eur"] += p["pl"] * k
            elif "pl_pct" in p:   # kaštai išvedami iš rodomo P/L % (apskaičiuota, ne stebėta)
                cost = p["value"] / (1 + p["pl_pct"] / 100)
                h["pl_eur"] += (p["value"] - cost) * k
                h["pl_derived"] = True
            else:
                h["pl_known"] = False
            h["accounts"].append({"account": acc["id"], "value": p["value"], "currency": acc["currency"],
                                  "pl": p.get("pl"), "pl_pct": p.get("pl_pct")})
        accounts.append({"id": acc["id"], "institution": acc["institution"], "label": acc["label"],
                         "currency": acc["currency"], "invested_eur": round(acc_val, 2),
                         "reported_total": acc["reported_total"], "reported_pl_pct": acc.get("reported_pl_pct", acc.get("reported_perf_pct"))})

    # Pirkimai tarp snapshot'ų (purchase_updates): pridedami prie pozicijos įsigijimo verte (P/L 0, kol nėra naujo snapshot'o)
    snap_day0 = date.fromisoformat(snap["snapshot_date"])
    purchases = [u for u in (updates or {}).get("purchase_updates", [])
                 if date.fromisoformat(str(u["executed_at"])[:10]) > snap_day0]
    # Snapshot'e matomi neįvykdyti pavedimai (pending_orders): jų nėra sąskaitos sumoje, todėl pridedami kaip pirkimai.
    # To paties dienos purchase_updates aukščiau neįtraukiami, tad dvigubai neskaičiuojama.
    for acc_s in snap["accounts"]:
        if acc_s.get("pending_orders"):
            purchases.append({"account": acc_s["id"], "currency": acc_s["currency"],
                              "orders": [{"key": o["key"], "amount": o["amount"]} for o in acc_s["pending_orders"]]})
    for u in purchases:
        for o in u["orders"]:
            v = o["amount"] * eur_per_unit(snap, u.get("currency", "EUR"))
            prof = profiles.get(o["key"], {})
            h = holdings.setdefault(o["key"], {"key": o["key"], "name": prof.get("name", o["key"]),
                                               "type": prof.get("type", "fund"), "value_eur": 0.0, "pl_eur": 0.0,
                                               "pl_known": True, "accounts": [], "ticker": None})
            h["value_eur"] += v
            h["accounts"].append({"account": u["account"], "value": o["amount"], "currency": u.get("currency", "EUR"),
                                  "pl": 0.0, "pl_pct": 0.0, "pending_purchase": True})
            acc = next((a for a in accounts if a["id"] == u["account"]), None)
            if acc:
                acc["invested_eur"] = round(acc["invested_eur"] + v, 2)

    invested = sum(h["value_eur"] for h in holdings.values())
    broker_cash = sum(acc.get("cash", 0.0) * eur_per_unit(snap, acc["currency"]) for acc in snap["accounts"])
    # bucket "investment": neinvestuoti pinigai investicinėse sąskaitose, Roberto sprendimu skaičiuojami prie investicijų
    # (ne grynųjų). broker_cash_bucket "investment" taip pat perkelia brokerio sąskaitų grynuosius.
    inv_cash = sum(c["value"] * eur_per_unit(snap, c["currency"]) for c in snap.get("cash", []) if c.get("bucket") == "investment")
    if snap.get("broker_cash_bucket") == "investment":
        inv_cash += broker_cash
        broker_cash = 0.0
    bank_cash = sum(c["value"] * eur_per_unit(snap, c["currency"]) for c in snap.get("cash", []) if c.get("bucket") != "investment")
    snap_day = date.fromisoformat(snap["snapshot_date"])
    newer = lambda u, k: date.fromisoformat(str(u[k])[:10]) > snap_day  # noqa: E731
    cu = sorted((u for u in (updates or {}).get("cash_updates", []) if newer(u, "observed_at")),
                key=lambda u: str(u["observed_at"]))
    cash_basis = {"as_of": snap["snapshot_date"], "basis": "snapshot"}
    if cu:
        bank_cash = cu[-1]["value"] * eur_per_unit(snap, cu[-1].get("currency", "EUR"))
        cash_basis = {"as_of": cu[-1]["observed_at"], "basis": "update", "source": cu[-1].get("source", "")}
    received = {u["code"]: u for u in (updates or {}).get("inflow_updates", [])
                if u.get("status") == "received" and newer(u, "received_at")}
    cash = bank_cash + broker_cash
    invested_total = invested + inv_cash   # pozicijos + neinvestuoti pinigai investicinėse sąskaitose
    liquid = invested_total + cash
    inflows = [x for x in snap.get("expected_inflows", []) if x["code"] not in received]
    rec = [x for x in inflows if x["kind"] == "receivable"]
    exp = [x for x in inflows if x["kind"] != "receivable"]
    rec_sum = sum(x["value"] * eur_per_unit(snap, x["currency"]) for x in rec)
    exp_sum = sum(x["value"] * eur_per_unit(snap, x["currency"]) for x in exp)

    # Ekspozicijos
    missing_profiles = [k for k in holdings if k not in profiles]
    if missing_profiles:
        raise DataQualityError(f"Trūksta instrumentų profilių: {missing_profiles}")
    region: dict[str, float] = {}
    role: dict[str, float] = {}
    aclass: dict[str, float] = {}
    tech = 0.0
    for h in holdings.values():
        pr = profiles[h["key"]]
        h["weight"] = h["value_eur"] / invested
        h["role"] = pr["role"]
        h["tech_ai_est"] = pr["tech_ai"]
        for r, w in pr["region"].items():
            region[r] = region.get(r, 0.0) + h["value_eur"] * w
        role[pr["role"]] = role.get(pr["role"], 0.0) + h["value_eur"]
        aclass[pr["asset_class"]] = aclass.get(pr["asset_class"], 0.0) + h["value_eur"]
        tech += h["value_eur"] * pr["tech_ai"]

    ranked = sorted(holdings.values(), key=lambda h: -h["value_eur"])
    stocks = [h for h in ranked if h["type"] == "stock"]
    us_large = ["VANGUARD_SP500", "ROBUR_EDGE_USA", "ROBUR_EDGE_GLOBAL", "ROBUR_TECHNOLOGY", "MSFT"]
    overlap_val = sum(holdings[k]["value_eur"] for k in us_large if k in holdings)

    warnings = []
    def warn(level, title, detail, basis):
        warnings.append({"level": level, "title": title, "detail": detail, "basis": basis})
    us_share = region.get("US", 0.0) / invested
    tech_share = tech / invested
    if tech_share > 0.25:
        warn("P2", "Technologijų ir AI koncentracija", f"~{tech_share:.0%} investicijų (įvertis, su fondų technologijų dalimi)", "estimate")
    if us_share > 0.55:
        warn("P3", "JAV dalis", f"~{us_share:.0%} investicijų yra JAV akcijos (įvertis)", "estimate")
    if overlap_val / invested > 0.40:
        warn("P2", "Persidengiantys JAV didelių įmonių fondai",
             f"S&P 500 ETF, Robur USA, Robur Global, Robur Technology ir MSFT kartu {overlap_val / invested:.0%}; tos pačios įmonės kartojasi keliuose fonduose", "calculated")
    spec = role.get("speculative", 0.0)
    if stocks:
        warn("P3", "Revolut spekuliatyvi dalis", f"{sum(h['value_eur'] for h in stocks) / invested:.1%} investicijų; rodomas sąskaitos rezultatas {next(a['reported_pl_pct'] for a in accounts if a['id']=='REVOLUT')} %", "calculated")
    if len(holdings) >= 12:
        warn("P3", "Daug smulkių pozicijų", f"{len(holdings)} skirtingų instrumentų; {sum(1 for h in ranked if h['weight'] < 0.02)} iš jų < 2 % portfelio", "calculated")
    if cash / liquid > 0.20:
        warn("P3", "Didelė grynųjų dalis", f"{cash / liquid:.0%} likvidaus turto grynaisiais; ar tai rezervas, ar laukia investavimo, nuspręsi IPS", "calculated")
    if rec_sum:
        warn("P2", "Gautinos sumos nepatvirtintos", f"€{rec_sum:,.0f} gautinų (iš jų [€] iš VFA, susijusi šalis); datos ir atgavimas nežinomi", "observed")

    policy = apply_policy(decisions, ips, invested, cash, stocks, tech_share, role) if ips else None

    change = None
    if previous:
        pv = previous.get("financial_position", {}).get("invested_eur")
        if pv:
            change = {"from_date": previous.get("snapshot_date"), "invested_change_eur": round(invested_total - pv, 2),
                      "note": "Pokytis apima ir rinkos judėjimą, ir įnešimus/išėmimus; be sandorių istorijos jų atskirti negalima"}

    fi = fi_block(liquid, invested_total, fi_cfg) if fi_cfg else None

    gaps = [
        "Tikslūs fondų ISIN, klasės (acc/dist) ir benchmark",
        "Fondų mokesčiai (OCF) – be jų negalima palyginti fondų kaštų",
        "Įsigijimo kaina pagal sandorius (dabar tik rodomas P/L)",
        "Sandorių ir įnešimų istorija (be jos nėra grąžos per laikotarpį ir nuosmukio)",
        "Gautinų sumų datos ir atgavimo tikimybė",
        "Pensijų (II/III pakopa), NT, paskolų ir VFA verslo vertės duomenys",
        "Faktinės mėnesio išlaidos ir rezervo poreikis",
        *(["Ar laukiamam mokėjimui (A) yra teisinis pagrindas"] if "A" not in received else []),
        "Tavo amžius (FI iki 45 m. horizontui) ir galimos mėnesio įmokos",
        "Rizikos tolerancija: ką darytum, jei portfelis kristų 25 %",
    ]

    return {
        "snapshot_date": snap["snapshot_date"],
        "source": snap["source"],
        "fx": snap.get("fx", []),
        "reconciliation": checks,
        "reconciliation_ok": all(c["ok"] for c in checks if c["kind"] in ("total", "pl")),
        "financial_position": {
            "invested_eur": round(invested_total, 2),
            "invested_positions_eur": round(invested, 2),
            "invested_uninvested_cash_eur": round(inv_cash, 2),
            "cash_eur": round(cash, 2),
            "liquid_eur": round(liquid, 2),
            "receivables_pending_eur": round(rec_sum, 2),
            "expected_unconfirmed_eur": round(exp_sum, 2),
            "scenario_all_received_eur": round(liquid + rec_sum + exp_sum, 2),
            "cash_basis": cash_basis,
            "received_inflows": [{"code": c, "value": next((x["value"] for x in snap.get("expected_inflows", [])
                                                            if x["code"] == c), None), "received_at": u["received_at"]}
                                 for c, u in received.items()],
            "labels": {"invested_eur": "calculated", "cash_eur": "observed", "receivables_pending_eur": "observed (nepatikrinta)",
                       "expected_unconfirmed_eur": "observed (nepatvirtinta)", "scenario_all_received_eur": "scenarijus"},
        },
        "accounts": accounts,
        "holdings": [{**h, "value_eur": round(h["value_eur"], 2), "pl_eur": round(h["pl_eur"], 2),
                      "weight": round(h["weight"], 4)} for h in ranked],
        "exposure": {
            "role": {k: round(v / invested, 4) for k, v in sorted(role.items(), key=lambda x: -x[1])},
            "asset_class": {k: round(v / invested, 4) for k, v in sorted(aclass.items(), key=lambda x: -x[1])},
            "region_est": {k: round(v / invested, 4) for k, v in sorted(region.items(), key=lambda x: -x[1])},
            "tech_ai_est": round(tech_share, 4),
            "us_large_cap_overlap": round(overlap_val / invested, 4),
            "cash_share_of_liquid": round(cash / liquid, 4),
            "top1": round(ranked[0]["weight"], 4), "top3": round(sum(h["weight"] for h in ranked[:3]), 4),
            "largest_single_stock": round(max((h["weight"] for h in stocks), default=0.0), 4),
        },
        "warnings": warnings,
        "change": change,
        "fi": fi,
        "policy": policy,
        "data_gaps": gaps,
        "not_included": snap.get("not_included", []),
        "fx_used_eur_per_unit": fx_used,
    }


DRAWDOWN_REACTIONS = {"sell": "Parduočiau dalį ar viską", "hold": "Laikyčiau ir nieko nedaryčiau", "buy": "Pirkčiau daugiau"}


def apply_policy(decisions: dict | None, ips: dict, invested: float, cash: float, stocks: list, tech_share: float,
                 role: dict) -> dict:
    """Taiko PASIRINKTO IPS varianto ribas. Be pasirinkimo grąžina tik būseną 'laukia'."""
    d = decisions or {}
    v = d.get("ips_variant")
    out = {"status": "pending", "variant": v, "checks": [], "reserve": None, "notes": []}
    if v not in ips.get("variants", {}):
        return out
    p = ips["variants"][v]
    out["status"] = "approved"
    out["name"] = p["name"]
    spec = sum(h["value_eur"] for h in stocks if h["role"] == "speculative") / invested
    big = max((h["value_eur"] / invested for h in stocks), default=0.0)
    sat = (role.get("speculative", 0) + role.get("satellite", 0) + role.get("thematic", 0)) / invested
    for name, val, lim in (("Spekuliatyvi dalis", spec, p["speculative_max"]), ("Viena akcija", big, p["single_stock_max"]),
                           ("Technologijų ir AI tema [Į]", tech_share, p["tech_theme_max"]),
                           ("Satelitai (teminiai fondai + akcijos)", sat, p["satellite_max"])):
        out["checks"].append({"name": name, "value": round(val, 4), "limit": lim, "ok": val <= lim})
    exp = d.get("essential_expenses_month_eur")
    if exp:
        need = exp * p["reserve_months"]
        out["reserve"] = {"months": p["reserve_months"], "required_eur": round(need, 2), "cash_eur": round(cash, 2),
                          "surplus_eur": round(cash - need, 2), "ok": cash >= need}
    else:
        out["notes"].append("Rezervo dydžiui trūksta būtinų mėnesio išlaidų")
    r = d.get("drawdown_reaction")
    if r == "sell" and v in ("B", "C"):
        out["notes"].append("Atsakymas „parduočiau“ prie −25 % prieštarauja pasirinktam variantui: verta svarstyti A")
    return out


def fi_block(liquid: float, invested: float, cfg: dict) -> dict:
    """[€]/mėn. tikslo kapitalo poreikis ir reikalingos įmokos skirtingiems horizontams.
    Prielaidos imamos iš fi_config (fi_matrix), viskas realiomis (šiandienos) kainomis."""
    m = cfg["fi_matrix"]
    target_month = 6000
    need_month = target_month * (1 + m["irregular_expense_buffer"])
    gross_annual = gross_up(need_month * 12, m["withdrawal_tax_rate"], m["gain_share_of_withdrawal"])
    caps = {str(wr): round(gross_annual / wr, -3) for wr in m["withdrawal_rates"]}
    base = gross_annual / 0.035
    rows = []
    for real in (0.025, 0.04, 0.055):
        for years in (8, 10, 12, 15, 20):
            fv_start = liquid * (1 + real) ** years
            ann = (base - fv_start) * real / ((1 + real) ** years - 1) if base > fv_start else 0.0
            rows.append({"real_return": real, "years": years, "required_annual_contribution": round(ann, -2),
                         "required_monthly_contribution": round(ann / 12, -1)})
    return {
        "target_net_month": target_month,
        "assumptions": {"irregular_buffer": m["irregular_expense_buffer"], "withdrawal_tax_rate": m["withdrawal_tax_rate"],
                        "gain_share_of_withdrawal": m["gain_share_of_withdrawal"], "real_terms": True},
        "gross_annual_withdrawal": round(gross_annual, -2),
        "required_capital": caps,
        "required_capital_base_3_5": round(base, -3),
        "current_liquid": round(liquid, 2),
        "share_of_base_target": round(liquid / base, 4),
        "gap_base": round(base - liquid, -3),
        "contribution_table": rows,
        "partial_fi_example": {
            "note": "Jei [€]/mėn. neto dengia trenerio ar kitos pajamos, kapitalo poreikis mažėja daugiau nei per pusę",
            "required_capital_3_5": round(gross_up(max(0, need_month - m["partial_professional_income_net_month"]) * 12,
                                                    m["withdrawal_tax_rate"], m["gain_share_of_withdrawal"]) / 0.035, -3),
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True, type=Path)
    ap.add_argument("--profiles", type=Path, default=Path("06_INVESTMENTS/instrument_profiles.json"))
    ap.add_argument("--fi-config", type=Path, default=Path("06_INVESTMENTS/fi_config.template.json"))
    ap.add_argument("--previous", type=Path)
    ap.add_argument("--decisions", type=Path, default=Path("06_INVESTMENTS/decisions_state.json"))
    ap.add_argument("--ips", type=Path, default=Path("06_INVESTMENTS/ips_variants.json"))
    ap.add_argument("--updates", type=Path, default=Path("06_INVESTMENTS/account_updates.json"))
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    try:
        res = build(load(a.snapshot), load(a.profiles)["profiles"], load(a.fi_config) if a.fi_config.exists() else None,
                    load(a.previous) if a.previous else None,
                    load(a.decisions) if a.decisions.exists() else None, load(a.ips) if a.ips.exists() else None,
                    load(a.updates) if a.updates.exists() else None)
    except DataQualityError as e:
        print(f"SUSTABDYTA: {e}")
        return 2
    fp = res["financial_position"]
    bad = [c for c in res["reconciliation"] if not c["ok"]]
    print(f"Snapshot {res['snapshot_date']} · suderinimas: {'OK' if res['reconciliation_ok'] else 'NESUTAMPA'}"
          f"{' · įspėjimai: ' + str(len(bad)) if bad else ''}")
    print(f"Investuota €{fp['invested_eur']:,.2f} · grynieji €{fp['cash_eur']:,.2f} · likvidus €{fp['liquid_eur']:,.2f} · "
          f"gautinos €{fp['receivables_pending_eur']:,.0f} · laukiama €{fp['expected_unconfirmed_eur']:,.0f} · scenarijus €{fp['scenario_all_received_eur']:,.2f}")
    if a.out:
        a.out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
