"""Finansinės nepriklausomybės scenarijų modelis (deterministinis).

Viskas skaičiuojama REALIOMIS (šiandienos) kainomis:
  reali grąža = (1 + nominali grąža - mokesčiai(fees)) / (1 + infliacija) - 1
Mokesčiai (GPM) taikomi supaprastintai: efektyvus metinis „tax drag“ grąžai.
Gautinos sumos įtraukiamos tik pagal tikimybę ir tik tais metais, kai tikimasi gauti.
Pensijų turtas ir NT atskirti: neįtraukiami į investuojamą kapitalą, nebent nurodyta.
Rezultatai yra scenarijai, ne prognozės ar garantijos.

Naudojimas: python3 -m robertas_os.fi_model --config fi_config.json
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def real_return(nominal: float, fees: float, tax_drag: float, inflation: float) -> float:
    return (1 + nominal - fees - tax_drag) / (1 + inflation) - 1


def project(start: float, annual_contribution: float, r: float, years: int,
            receivables: list[dict] | None = None) -> list[float]:
    """Vertės kelias metų pabaigoje. Įmoka metų pabaigoje (konservatyvu)."""
    path, v = [], start
    rec_by_year: dict[int, float] = {}
    for rc in receivables or []:
        y = int(rc["expected_year_offset"])
        rec_by_year[y] = rec_by_year.get(y, 0.0) + rc["amount"] * rc["probability"]
    for y in range(1, years + 1):
        v = v * (1 + r) + annual_contribution + rec_by_year.get(y, 0.0)
        path.append(round(v, 2))
    return path


def years_to_target(start: float, contrib: float, r: float, target: float, cap: int = 60,
                    receivables: list[dict] | None = None) -> int | None:
    for y, v in enumerate(project(start, contrib, r, cap, receivables), start=1):
        if v >= target:
            return y
    return None


def target_capital(annual_expenses: float, withdrawal_rate: float) -> float:
    return annual_expenses / withdrawal_rate


def run(cfg: dict) -> dict:
    target = target_capital(cfg["annual_expenses_real"], cfg["withdrawal_rate"])
    out = {"target_capital_real": round(target, 2), "status": cfg.get("data_status", "NEPATIKRINTA"),
           "scenarios": []}
    for sc in cfg["scenarios"]:
        r = real_return(sc["nominal_return"], cfg["fees"], cfg["tax_drag"], sc["inflation"])
        rec = cfg.get("receivables", []) if sc.get("include_receivables") else None
        path = project(cfg["start_investable"], sc["annual_contribution"], r, cfg["horizon_years"], rec)
        out["scenarios"].append({
            "name": sc["name"], "real_return": round(r, 6), "value_at_horizon": path[-1],
            "years_to_target": years_to_target(cfg["start_investable"], sc["annual_contribution"], r, target, receivables=rec),
        })
    return out


def gross_up(net_annual: float, withdrawal_tax_rate: float, gain_share: float) -> float:
    """Kiek reikia išimti bruto, kad liktų net_annual, kai apmokestinama tik prieaugio dalis."""
    eff = withdrawal_tax_rate * gain_share
    if not 0 <= eff < 1:
        raise ValueError("neteisingas efektyvus mokesčio tarifas")
    return net_annual / (1 - eff)


def requirements_matrix(cfg: dict) -> list[dict]:
    """FI kapitalo poreikis kiekvienam gyvenimo būdo lygiui, išėmimo normai ir FI tipui.
    FI tipai:
      full     – visos išlaidos (+ nereguliarios) dengiamos iš kapitalo;
      partial  – dalį dengia profesinės pajamos (cfg.partial_professional_income_net_month);
      business – dalį dengia pasikartojančios verslo/NT pajamos (cfg.business_property_income_net_month).
    Visi skaičiai realiomis (šiandienos) kainomis."""
    m = cfg["fi_matrix"]
    out = []
    for monthly in m["lifestyle_net_month"]:
        need_month = monthly * (1 + m["irregular_expense_buffer"])
        for fi_type, offset in (("full", 0.0),
                                ("partial", m["partial_professional_income_net_month"]),
                                ("business", m["business_property_income_net_month"])):
            gap_annual = max(0.0, need_month - offset) * 12
            gross = gross_up(gap_annual, m["withdrawal_tax_rate"], m["gain_share_of_withdrawal"])
            for wr in m["withdrawal_rates"]:
                out.append({"lifestyle_net_month": monthly, "fi_type": fi_type, "withdrawal_rate": wr,
                            "required_liquid_capital": round(gross / wr, -3)})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, type=Path)
    ap.add_argument("--matrix", action="store_true", help="FI kapitalo poreikio matrica")
    a = ap.parse_args(argv)
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    if a.matrix:
        rows = requirements_matrix(cfg)
        print("| €/mėn. neto | FI tipas | 3,0 % | 3,5 % | 4,0 % |\n|---|---|---|---|---|")
        for monthly in cfg["fi_matrix"]["lifestyle_net_month"]:
            for t in ("full", "partial", "business"):
                vals = [r["required_liquid_capital"] for r in rows if r["lifestyle_net_month"] == monthly and r["fi_type"] == t]
                print(f"| {monthly:,} | {t} | " + " | ".join(f"€{v/1e6:.2f} mln." for v in vals) + " |")
        return 0
    res = run(cfg)
    print(f"Tikslinis kapitalas (realiomis €): {res['target_capital_real']:,.0f}  · duomenų būsena: {res['status']}")
    for s in res["scenarios"]:
        y = s["years_to_target"] or ">60"
        print(f"- {s['name']}: reali grąža {s['real_return']:.2%}, vertė horizonte €{s['value_at_horizon']:,.0f}, metai iki tikslo {y}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
