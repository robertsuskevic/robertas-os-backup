"""ROBERTAS OS INVEST: deterministinis rizikos variklis.

Principai:
- Skaičius skaičiuoja kodas, ne LLM. Šis modulis neturi tinklo prieigos.
- Trūkstami arba pasenę duomenys sustabdo skaičiavimą (DataQualityError),
  o ne sukuria klaidinantį rezultatą.
- IPS ribos taikomos kaip taisyklės tik tada, kai jos pažymėtos approved=true.
  Nepatvirtintos ribos rodomos tik informaciškai.
- Ribos pažeidimas reiškia peržiūrą, ne pardavimo rekomendaciją.

Naudojimas:
  python3 -m robertas_os.risk_engine --holdings H.csv --fx FX.csv --limits L.json \
      [--history V.csv] [--lookthrough LT.csv] [--previous prev.json] \
      [--as-of 2026-11-21] [--out-json out.json] [--out-md out.md]
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

REQUIRED_HOLDING_FIELDS = [
    "as_of", "account", "instrument_id", "name", "asset_class", "quantity",
    "price", "currency", "sector", "region", "speculative", "liquidity_tier",
]
# Turto klasės, kurios laikomos likviduoju investiciniu portfeliu.
INVESTABLE_CLASSES = {"equity", "etf", "fund", "cash"}
# Niekada neįtraukiama į investuojamą kapitalą.
NON_INVESTABLE_CLASSES = {"pension_II", "pension_III", "receivable", "real_estate", "liability", "other"}
ALLOWED_CLASSES = INVESTABLE_CLASSES | NON_INVESTABLE_CLASSES


class DataQualityError(Exception):
    """Duomenys nepilni, pasenę arba prieštaringi: skaičiavimas sustabdomas."""


@dataclass
class Position:
    account: str
    instrument_id: str
    name: str
    asset_class: str
    quantity: float
    price: float
    currency: str
    sector: str
    region: str
    speculative: bool
    liquidity_tier: str
    as_of: date
    value_eur: float = 0.0


def _parse_date(s: str, ctx: str) -> date:
    try:
        return date.fromisoformat(s.strip())
    except Exception as e:  # noqa: BLE001
        raise DataQualityError(f"Neteisinga data '{s}' ({ctx})") from e


def _parse_float(s: str, ctx: str) -> float:
    try:
        return float(str(s).strip().replace(",", "."))
    except Exception as e:  # noqa: BLE001
        raise DataQualityError(f"Neteisingas skaičius '{s}' ({ctx})") from e


def load_fx(path: Path, as_of: date, max_age_days: int) -> dict[str, float]:
    """FX CSV: currency,rate_to_eur,as_of. EUR = 1 visada."""
    rates = {"EUR": 1.0}
    with open(path, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            cur = (row.get("currency") or "").strip().upper()
            if not cur:
                raise DataQualityError(f"FX eilutė {i}: trūksta valiutos")
            rate = _parse_float(row.get("rate_to_eur", ""), f"FX eilutė {i}")
            if rate <= 0:
                raise DataQualityError(f"FX eilutė {i}: kursas turi būti > 0")
            d = _parse_date(row.get("as_of", ""), f"FX eilutė {i}")
            if (as_of - d).days > max_age_days:
                raise DataQualityError(
                    f"FX kursas {cur} pasenęs: {d} (> {max_age_days} d. iki {as_of})")
            rates[cur] = rate
    return rates


def load_holdings(path: Path, fx: dict[str, float], as_of: date, max_age_days: int) -> list[Position]:
    positions: list[Position] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing_cols = [c for c in REQUIRED_HOLDING_FIELDS if c not in (reader.fieldnames or [])]
        if missing_cols:
            raise DataQualityError(f"Pozicijų faile trūksta stulpelių: {', '.join(missing_cols)}")
        for i, row in enumerate(reader, start=2):
            ctx = f"pozicijų eilutė {i}"
            for c in REQUIRED_HOLDING_FIELDS:
                if str(row.get(c, "")).strip() == "":
                    raise DataQualityError(f"{ctx}: tuščias laukas '{c}'")
            ac = row["asset_class"].strip()
            if ac not in ALLOWED_CLASSES:
                raise DataQualityError(f"{ctx}: nežinoma turto klasė '{ac}'")
            cur = row["currency"].strip().upper()
            if cur not in fx:
                raise DataQualityError(f"{ctx}: nėra FX kurso valiutai {cur}")
            d = _parse_date(row["as_of"], ctx)
            if (as_of - d).days > max_age_days:
                raise DataQualityError(
                    f"{ctx}: kaina/likutis pasenęs ({d}, > {max_age_days} d.)")
            qty = _parse_float(row["quantity"], ctx)
            price = _parse_float(row["price"], ctx)
            spec = row["speculative"].strip().lower() in {"1", "true", "taip", "yes"}
            p = Position(row["account"].strip(), row["instrument_id"].strip(), row["name"].strip(), ac,
                         qty, price, cur, row["sector"].strip(), row["region"].strip(), spec,
                         row["liquidity_tier"].strip(), d)
            p.value_eur = qty * price * fx[cur]
            if ac == "liability":
                p.value_eur = -abs(p.value_eur)
            positions.append(p)
    if not positions:
        raise DataQualityError("Pozicijų failas tuščias")
    return positions


def _weights(items: dict[str, float], total: float) -> dict[str, float]:
    return {k: round(v / total, 6) for k, v in sorted(items.items(), key=lambda kv: -kv[1])} if total else {}


def _group(positions: list[Position], key) -> dict[str, float]:
    out: dict[str, float] = {}
    for p in positions:
        k = key(p)
        out[k] = out.get(k, 0.0) + p.value_eur
    return out


def max_drawdown(values: list[float]) -> float:
    """Didžiausias nuosmukis nuo piko (neigiamas skaičius arba 0)."""
    peak, mdd = float("-inf"), 0.0
    for v in values:
        peak = max(peak, v)
        if peak > 0:
            mdd = min(mdd, v / peak - 1)
    return round(mdd, 6)


def time_weighted_return(history: list[dict]) -> float:
    """TWR iš eilučių {date, value_eur, net_flow_eur}; srautas laikomas dienos pradžioje."""
    if len(history) < 2:
        raise DataQualityError("TWR reikia bent 2 istorijos taškų")
    r = 1.0
    for prev, cur in zip(history, history[1:]):
        base = prev["value_eur"] + cur["net_flow_eur"]
        if base <= 0:
            raise DataQualityError(f"TWR: neigiama arba nulinė bazė {cur['date']}")
        r *= cur["value_eur"] / base
    return round(r - 1, 6)


def load_history(path: Path) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f), start=2):
            rows.append({
                "date": _parse_date(row["date"], f"istorija {i}"),
                "value_eur": _parse_float(row["value_eur"], f"istorija {i}"),
                "net_flow_eur": _parse_float(row.get("net_flow_eur") or "0", f"istorija {i}"),
            })
    rows.sort(key=lambda r: r["date"])
    return rows


def lookthrough_exposure(positions: list[Position], lt_path: Path | None) -> dict[str, float]:
    """Emitento poveikis: tiesioginės akcijos + fondų sudėtis (fund_id,underlying_id,weight)."""
    exp: dict[str, float] = {}
    for p in positions:
        if p.asset_class == "equity":
            exp[p.instrument_id] = exp.get(p.instrument_id, 0.0) + p.value_eur
    if lt_path is None:
        return exp
    by_id = {p.instrument_id: p for p in positions}
    with open(lt_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            fund = by_id.get(row["fund_id"].strip())
            if fund is None:
                continue
            u = row["underlying_id"].strip()
            exp[u] = exp.get(u, 0.0) + fund.value_eur * _parse_float(row["weight"], "look-through")
    return exp


def stress_test(positions: list[Position], scenarios: list[dict]) -> list[dict]:
    """Scenarijus: {name, shocks: {"sector:X"|"asset_class:Y"|"currency:Z"|"default": -0.3}}.
    Taikomas vienas (pirmas atitikęs) šokas pagal prioritetą sector > asset_class > default,
    plius valiutos šokas, jei nurodytas."""
    out = []
    invest = [p for p in positions if p.asset_class in INVESTABLE_CLASSES]
    base = sum(p.value_eur for p in invest)
    for sc in scenarios:
        sh = sc["shocks"]
        loss = 0.0
        for p in invest:
            if p.asset_class == "cash":
                s = 0.0
            else:
                s = sh.get(f"sector:{p.sector}", sh.get(f"asset_class:{p.asset_class}", sh.get("default", 0.0)))
            fx_s = sh.get(f"currency:{p.currency}", 0.0)
            loss += p.value_eur * ((1 + s) * (1 + fx_s) - 1)
        out.append({"name": sc["name"], "loss_eur": round(loss, 2),
                    "loss_pct": round(loss / base, 6) if base else 0.0,
                    "source_note": sc.get("source_note", "hipotetinis scenarijus")})
    return out


def check_limits(metrics: dict, limits: dict) -> list[dict]:
    """Grąžina ribų patikras. Taisykle tampa tik approved=true riba."""
    results = []
    for rule in limits.get("rules", []):
        metric = rule["metric"]
        actual = metrics
        for part in metric.split("."):
            actual = actual.get(part) if isinstance(actual, dict) else None
        if isinstance(actual, dict):  # pvz., maksimalus svoris tarp pozicijų
            actual = max(actual.values()) if actual else 0.0
        if actual is None:
            results.append({"id": rule["id"], "status": "NEĮMANOMA_PATIKRINTI", "approved": rule.get("approved", False)})
            continue
        op = rule.get("op", "<=")
        th = rule["threshold"]
        ok = actual <= th if op == "<=" else actual >= th
        status = "OK" if ok else ("PERŽIŪRA" if rule.get("approved") else "VIRŠYTA_NEPATVIRTINTA_RIBA")
        results.append({"id": rule["id"], "metric": metric, "actual": round(actual, 6), "op": op,
                        "threshold": th, "approved": bool(rule.get("approved")), "status": status,
                        "action": rule.get("action", "peržiūra, ne sandoris")})
    return results


def compute(positions: list[Position], limits: dict, history: list[dict] | None = None,
            lt_path: Path | None = None) -> dict:
    invest = [p for p in positions if p.asset_class in INVESTABLE_CLASSES]
    non_inv = [p for p in positions if p.asset_class in NON_INVESTABLE_CLASSES]
    liquid_total = sum(p.value_eur for p in invest)
    if liquid_total <= 0:
        raise DataQualityError("Likvidaus investicinio portfelio vertė <= 0")
    risky = [p for p in invest if p.asset_class != "cash"]
    metrics = {
        "liquid_investable_eur": round(liquid_total, 2),
        "illiquid_and_other_eur": round(sum(p.value_eur for p in non_inv), 2),
        "net_worth_eur": round(sum(p.value_eur for p in positions), 2),
        "by_asset_class_eur": {k: round(v, 2) for k, v in _group(positions, lambda p: p.asset_class).items()},
        "weights": {
            "position": _weights(_group(risky, lambda p: p.instrument_id), liquid_total),
            "single_equity": _weights(_group([p for p in risky if p.asset_class == "equity"], lambda p: p.instrument_id), liquid_total),
            "sector": _weights(_group(risky, lambda p: p.sector), liquid_total),
            "region": _weights(_group(risky, lambda p: p.region), liquid_total),
            "currency": _weights(_group(invest, lambda p: p.currency), liquid_total),
            "liquidity_tier": _weights(_group(invest, lambda p: p.liquidity_tier), liquid_total),
        },
        "cash_share": round(sum(p.value_eur for p in invest if p.asset_class == "cash") / liquid_total, 6),
        "single_equities_share": round(sum(p.value_eur for p in invest if p.asset_class == "equity") / liquid_total, 6),
        "speculative_share": round(sum(p.value_eur for p in invest if p.speculative) / liquid_total, 6),
    }
    lt = lookthrough_exposure(positions, lt_path)
    metrics["weights"]["issuer_lookthrough"] = _weights(lt, liquid_total)
    if history:
        metrics["max_drawdown"] = max_drawdown([h["value_eur"] for h in history])
        metrics["twr"] = time_weighted_return(history)
        peak = max(h["value_eur"] for h in history)
        metrics["current_drawdown"] = round(history[-1]["value_eur"] / peak - 1, 6)
    metrics["stress"] = stress_test(positions, limits.get("stress_scenarios", []))
    metrics["limit_checks"] = check_limits(metrics, limits)
    return metrics


def diff_metrics(cur: dict, prev: dict | None, threshold_pp: float = 0.02) -> list[str]:
    """Reikšmingi rizikos pokyčiai (>= threshold_pp procentiniais punktais)."""
    if not prev:
        return ["Nėra ankstesnio momentinio vaizdo: pokyčių palyginimas negalimas."]
    changes = []
    for k in ("cash_share", "single_equities_share", "speculative_share"):
        a, b = cur.get(k, 0), prev.get(k, 0)
        if abs(a - b) >= threshold_pp:
            changes.append(f"{k}: {b:.1%} → {a:.1%}")
    for grp in ("sector", "currency", "position"):
        c, p = cur["weights"].get(grp, {}), prev.get("weights", {}).get(grp, {})
        for name in set(c) | set(p):
            a, b = c.get(name, 0), p.get(name, 0)
            if abs(a - b) >= threshold_pp:
                changes.append(f"{grp}/{name}: {b:.1%} → {a:.1%}")
    return changes or ["Reikšmingų rizikos pokyčių nėra."]


def render_markdown(m: dict, as_of: date, changes: list[str], top_n: int = 5) -> str:
    def top(d):
        return "\n".join(f"| {k} | {v:.1%} |" for k, v in list(d.items())[:top_n]) or "| – | – |"
    lines = [
        f"# Portfelio rizikos suvestinė (duomenys iki {as_of})",
        "",
        "_Apskaičiuota deterministiniu kodu (`risk_engine.py`). Tai ne investicinė rekomendacija._",
        "",
        f"- Likvidus investicinis portfelis: **€{m['liquid_investable_eur']:,.2f}**",
        f"- Nelikvidus ir kitas turtas (pensijos, gautinos, NT, minus įsipareigojimai): €{m['illiquid_and_other_eur']:,.2f}",
        f"- Grynoji vertė: €{m['net_worth_eur']:,.2f}",
        f"- Grynieji: {m['cash_share']:.1%} · Individualios akcijos: {m['single_equities_share']:.1%} · Spekuliatyvi dalis: {m['speculative_share']:.1%}",
    ]
    if "twr" in m:
        lines.append(f"- TWR per laikotarpį: {m['twr']:.2%} · Maks. nuosmukis: {m['max_drawdown']:.1%} · Dabartinis nuosmukis nuo piko: {m['current_drawdown']:.1%}")
    lines += ["", "## Didžiausios pozicijos", "| Pozicija | Svoris |", "|---|---|", top(m["weights"]["position"]),
              "", "## Sektoriai", "| Sektorius | Svoris |", "|---|---|", top(m["weights"]["sector"]),
              "", "## Valiutos", "| Valiuta | Svoris |", "|---|---|", top(m["weights"]["currency"]),
              "", "## Emitentų poveikis su fondų look-through", "| Emitentas | Svoris |", "|---|---|",
              top(m["weights"]["issuer_lookthrough"]), "", "## Stresų scenarijai", "| Scenarijus | Nuostolis € | % |", "|---|---|---|"]
    lines += [f"| {s['name']} | {s['loss_eur']:,.0f} | {s['loss_pct']:.1%} |" for s in m["stress"]] or ["| – | – | – |"]
    lines += ["", "## IPS ribos", "| ID | Faktas | Riba | Patvirtinta | Būsena |", "|---|---|---|---|---|"]
    for c in m["limit_checks"]:
        if "actual" in c:
            lines.append(f"| {c['id']} | {c['actual']:.1%} | {c['op']} {c['threshold']:.0%} | {'taip' if c['approved'] else 'ne'} | {c['status']} |")
        else:
            lines.append(f"| {c['id']} | – | – | {'taip' if c['approved'] else 'ne'} | {c['status']} |")
    lines += ["", "## Pokyčiai nuo praėjusio karto", *[f"- {c}" for c in changes], ""]
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdings", required=True, type=Path)
    ap.add_argument("--fx", required=True, type=Path)
    ap.add_argument("--limits", required=True, type=Path)
    ap.add_argument("--history", type=Path)
    ap.add_argument("--lookthrough", type=Path)
    ap.add_argument("--previous", type=Path)
    ap.add_argument("--as-of", default=date.today().isoformat())
    ap.add_argument("--out-json", type=Path)
    ap.add_argument("--out-md", type=Path)
    a = ap.parse_args(argv)
    as_of = date.fromisoformat(a.as_of)
    limits = json.loads(a.limits.read_text(encoding="utf-8"))
    max_age = int(limits.get("max_data_age_days", 7))
    try:
        fx = load_fx(a.fx, as_of, max_age)
        pos = load_holdings(a.holdings, fx, as_of, max_age)
        hist = load_history(a.history) if a.history else None
        m = compute(pos, limits, hist, a.lookthrough)
    except DataQualityError as e:
        print(f"SUSTABDYTA (duomenų kokybė): {e}", file=sys.stderr)
        return 2
    prev = json.loads(a.previous.read_text(encoding="utf-8")) if a.previous and a.previous.exists() else None
    md = render_markdown(m, as_of, diff_metrics(m, prev))
    if a.out_json:
        a.out_json.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.out_md:
        a.out_md.write_text(md, encoding="utf-8")
    if not a.out_md:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
