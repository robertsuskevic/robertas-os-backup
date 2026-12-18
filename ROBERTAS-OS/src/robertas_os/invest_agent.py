"""ROBERTAS OS W13 Investicijų sargas: kasdienis portfelio įvertis ir įspėjimai.

Kaip veikia:
1. Agentas (suplanuota užduotis) po JAV rinkų uždarymo surenka indeksų ir akcijų dienos pokyčius su šaltiniais
   ir įrašo į 06_INVESTMENTS/market_moves.json (tik viešus rinkos duomenis, jokių Z2).
2. Šis modulis apskaičiuoja portfelio dienos pokyčio ĮVERTĮ pagal instrumentų „proxy“ indeksus
   (fondų NAV dar nežinomas; Robur fondai dažnai atsilieka viena diena) ir taikomas taisykles įspėjimams.
3. Pranešama tik kai yra ką daryti ar žinoti; tas pats įspėjimas nekartojamas (agent_state.json).

Visi siūlymai yra peržiūros žingsniai, ne sandoriai. Žinutėse sumos apvalinamos (Z2 taisyklė).

Naudojimas (iš ROBERTAS-OS katalogo):
  PYTHONPATH=src python3 -m robertas_os.invest_agent check            # tik parodo
  PYTHONPATH=src python3 -m robertas_os.invest_agent check --commit   # įrašo būseną (kad nekartotų)
"""
from __future__ import annotations

import argparse
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

DAY_DROP_P1 = -0.02      # portfelio įvertis per dieną: P1 + cooling-off
DAY_MOVE_P2 = 0.015      # |pokytis| >= 1,5 %: paminėti (P2)
STOCK_MOVE = 0.10        # atskira akcija ±10 % per dieną
INDEX_DD_BUY = -0.10     # S&P 500 ar MSCI World nuo piko ≤ −10 %: plano „pirkčiau“ galimybė
INDEX_DD_BUY2 = -0.20
EARNINGS_DAYS = 3        # įspėti apie laikomos įmonės rezultatus prieš N dienų
STATE_KEEP_DAYS = 30


def _f(x):
    return None if x is None else float(x)


# Jei pagrindinio proxy nėra, imamas artimas pakaitalas (2026-12-08: be jų padengimas buvo tik ~25 %).
PROXY_FALLBACK = {
    "NASDAQ100": ("NASDAQ_COMP",),
    "MSCI_WORLD": ("SP500",),      # ~70 % JAV; apytikslis pakaitalas
    "MSCI_EM": ("MSCI_ASIA",),
}
LOW_COVERAGE = 0.6       # žemiau šios ribos įvertis žymimas kaip nepatikimas


def nowcast(portfolio: dict, profiles: dict, moves: dict | None, base_total: float | None = None) -> dict | None:
    """Dienos pokyčio įvertis pagal proxy indeksus. Grąžina None, jei rinkos duomenų nėra.

    Pozicijos be jokio proxy duomens NEBELAIKOMOS 0 %: jų pokytis prilyginamas padengtų pozicijų
    vidutiniam pokyčiui (ekstrapoliacija), o `pct_covered_only` rodo seną (tik padengtą) dydį.
    Iki 2026-12-08 trūkstami ~75 % portfelio buvo skaičiuojami kaip 0 % ir kritimas buvo ~4 kartus sumažintas."""
    if not moves or not moves.get("date"):
        return None
    ret: dict[str, float] = {}
    for grp in ("indices", "stocks"):
        for k, v in (moves.get(grp) or {}).items():
            if v and v.get("pct") is not None:
                ret[k] = float(v["pct"]) / 100
    fx = (moves.get("fx") or {}).get("EURUSD", {}).get("pct")
    fx = float(fx) / 100 if fx is not None else 0.0   # EUR brangsta → USD turtas pinga eurais
    H = portfolio.get("holdings", [])
    inv = sum(h["value_eur"] for h in H) or 1.0
    base = base_total or inv
    rows, covered, total, missing = [], 0.0, 0.0, []
    for h in H:
        pr = profiles.get(h["key"], {})
        px0 = pr.get("proxy") or {h["key"]: 1.0}
        px, subst = {}, []
        for k, wgt in px0.items():
            if k not in ret:
                alt = next((a for a in PROXY_FALLBACK.get(k, ()) if a in ret), None)
                if alt is None:
                    px = None
                    break
                subst.append(f"{k}→{alt}")
                k = alt
            px[k] = px.get(k, 0.0) + wgt
        if px is None:
            missing.append(h["key"])
            continue
        r_local = sum(w * ret[k] for k, w in px.items())
        usd_share = 1.0 if h["type"] == "stock" else pr.get("region", {}).get("US", 0.0)
        r_eur = (1 + r_local) * (1 - usd_share + usd_share / (1 + fx)) - 1
        w = h["value_eur"] / inv
        eur = r_eur * w * base
        covered += w
        total += eur
        rows.append({"key": h["key"], "name": h["name"], "ticker": h.get("ticker"), "weight": round(w, 4),
                     "pct": round(r_eur, 4), "eur": round(eur, 2), **({"proxy_subst": subst} if subst else {})})
    if not rows:
        return None
    rows.sort(key=lambda r: r["eur"])
    covered_only = total
    if covered < 0.999:
        total = total / covered        # trūkstamos pozicijos ≈ padengtų vidurkis
    return {
        "date": moves["date"], "as_of": moves.get("as_of", moves["date"]),
        "pct": round(total / base, 4), "eur": round(total, 2), "coverage": round(covered, 4),
        "extrapolated": covered < 0.999, "low_coverage": covered < LOW_COVERAGE,
        "pct_covered_only": round(covered_only / base, 4), "missing": missing,
        "fx_eurusd_pct": round(fx, 4),
        "worst": rows[:3], "best": [r for r in rows[::-1][:3] if r["eur"] > 0],
        "holdings": rows, "basis": "estimate",
        "note": "Įvertis pagal rinkos indeksus ir akcijų kainas, ne fondų NAV. Robur fondų kainos dažnai atsinaujina kitą dieną.",
    }


def _r10(x: float) -> str:
    v = round(x / 10) * 10
    s = f"{abs(v):,.0f}".replace(",", " ")
    return ("−" if v < 0 else "+" if v > 0 else "") + s + " €"


def _p(x: float, d: int = 1) -> str:
    s = f"{abs(x) * 100:.{d}f}".replace(".", ",") + " %"
    return ("−" if x < 0 else "+" if x > 0 else "") + s


def alerts(view: dict, nc: dict | None, moves: dict | None, decisions: dict | None, ds: dict | None,
           today: date) -> list[dict]:
    """Taisyklės → įspėjimai. Kiekvienas turi stabilų `key` pasikartojimams atpažinti."""
    out = []
    if nc:
        if nc["pct"] <= DAY_DROP_P1:
            out.append({"key": f"day:{nc['date']}", "level": "P1", "kind": "drop",
                        "title": f"Portfelis šiandien apie {_p(nc['pct'])} ({_r10(nc['eur'])})",
                        "why": "Didelis dienos kritimas. Pagal IPS įsijungia 72 val. cooling-off.",
                        "action": "Nieko nepirk ir neparduok impulsu. Jei kyla noras veikti: memo + 72 val."})
        elif abs(nc["pct"]) >= DAY_MOVE_P2:
            out.append({"key": f"day:{nc['date']}", "level": "P2", "kind": "move",
                        "title": f"Portfelis šiandien apie {_p(nc['pct'])} ({_r10(nc['eur'])})",
                        "why": "Didesnis nei įprastas dienos judesys.", "action": "Veiksmų nereikia; tik žinoti."})
    for k, v in ((moves or {}).get("stocks") or {}).items():
        if v and v.get("pct") is not None and abs(float(v["pct"])) / 100 >= STOCK_MOVE:
            pct = float(v["pct"]) / 100
            out.append({"key": f"stock:{k}:{(moves or {}).get('date')}", "level": "P2", "kind": "stock",
                        "title": f"{k} {_p(pct)} per dieną",
                        "why": v.get("why") or "Didelis atskiros akcijos judesys.",
                        "action": "Patikrink, ar pasikeitė investavimo tezė. Jei ne, nieko nedaryk; jei taip, memo ir 72 val.",
                        "url": v.get("url", "")})
    for c in (view.get("ips") or {}).get("checks", []):
        state = "over" if not c["ok"] else ("near" if c["limit"] - c["value"] <= 0.01 else "ok")
        if state != "ok":
            nm = c["name"].split(" (")[0].replace(" [Į]", "")
            out.append({"key": f"ips:{nm}:{state}", "level": "P2", "kind": "ips",
                        "title": f"IPS: {nm} {c['value'] * 100:.0f} % (riba {c['limit'] * 100:.0f} %)" + (" viršyta" if state == "over" else " arti ribos"),
                        "why": "Pažeidimas = peržiūra, ne pardavimas.",
                        "action": "Nauji pinigai tik į diversifikuotą bazę; sprendimą dėl ribos priimk po cooling-off."})
    for u in (decisions or {}).get("upcoming", []):
        if not u.get("holding"):
            continue
        try:
            d = date.fromisoformat(str(u["date"])[:10])
        except ValueError:
            continue
        if 0 <= (d - today).days <= EARNINGS_DAYS:
            out.append({"key": f"event:{u['holding']}:{d}", "level": "P2", "kind": "earnings",
                        "title": f"{u['title']} ({'šiandien' if d == today else d.strftime('%m-%d')})",
                        "why": u.get("why", "Laikoma pozicija."),
                        "action": "Nieko nedaryk prieš rezultatus. Po jų sargas įvertins, ar tezė galioja.", "url": u.get("url", "")})
    res = (view.get("ips") or {}).get("reserve") or {}
    if (ds or {}).get("drawdown_reaction") == "buy" and res.get("ok"):
        for idx in ("SP500", "MSCI_WORLD"):
            dd = ((moves or {}).get("indices") or {}).get(idx, {}).get("drawdown_from_high_pct")
            if dd is None:
                continue
            dd = float(dd) / 100
            lvl = INDEX_DD_BUY2 if dd <= INDEX_DD_BUY2 else INDEX_DD_BUY if dd <= INDEX_DD_BUY else None
            if lvl is None:
                continue
            name = "S&P 500" if idx == "SP500" else "MSCI World"
            out.append({"key": f"buy:{idx}:{int(lvl * 100)}", "level": "P2", "kind": "opportunity",
                        "title": f"Galimybė pagal tavo planą: {name} {_p(dd, 0)} nuo piko",
                        "why": "Tavo IPS atsakymas „−25 %: pirkčiau“ ir rezervas padengtas. Satelitai virš ribos, todėl tik bazė.",
                        "action": "Svarstyk dalį rezervo pertekliaus į plačią bazę (ne technologijų temą), dalimis, po cooling-off ir su memo. Sumą sprendi tu."})
            break
    return out


def diff_new(found: list[dict], state: dict) -> list[dict]:
    seen = state.get("alerted", {})
    return [a for a in found if a["key"] not in seen]


def commit(found: list[dict], state: dict, now: datetime) -> dict:
    seen = dict(state.get("alerted", {}))
    keep_after = (now - timedelta(days=STATE_KEEP_DAYS)).isoformat()
    seen = {k: v for k, v in seen.items() if v >= keep_after or k.startswith(("ips:", "buy:"))}
    live = {a["key"] for a in found}
    # IPS ir pirkimo galimybės įspėjimai nebegaliojant ištrinami, kad grįžę būtų pranešti iš naujo
    seen = {k: v for k, v in seen.items() if not k.startswith(("ips:", "buy:")) or k in live}
    for a in found:
        seen.setdefault(a["key"], now.isoformat(timespec="seconds"))
    return {"alerted": seen, "last_check": now.isoformat(timespec="seconds").replace("+00:00", "Z")}


LVL_ICON = {"P1": "🔴", "P2": "🟠", "P3": "⚪"}


def message(new: list[dict], nc: dict | None, view: dict, today: date) -> str:
    """Trumpa žinutė Robertui (Markdown). Sumos apvalintos."""
    head = f"**Investicijų sargas · {today.strftime('%m-%d')}**"
    line = (f"Portfelis šiandien apie **{_p(nc['pct'])}** ({_r10(nc['eur'])}), įvertis pagal rinkas." if nc
            else "Rinkos duomenų šiandien nėra.")
    if nc and nc.get("extrapolated"):
        line += (f" Duomenys tik {nc['coverage'] * 100:.0f} % portfelio, likusi dalis įvertinta pagal juos"
                 + (" (įvertis nepatikimas)." if nc.get("low_coverage") else "."))
    plan = view.get("plan") or {}
    hd = plan.get("headline")
    if not new:
        if hd:
            return f"{head} · **{hd['verb']}** · {hd['title']}. {line}"
        return f"{head} · nieko veikti nereikia. {line}"
    has_day = any(a["kind"] in ("drop", "move") for a in new)
    parts = [head] + ([] if has_day else [line]) + [""]
    for i, a in enumerate(sorted(new, key=lambda a: a["level"]), 1):
        parts.append(f"{i}. {LVL_ICON.get(a['level'], '')} **{a['title']}**  \n{a['why']}  \n→ {a['action']}")
    if hd:
        parts += ["", f"**Šiandienos sprendimas: {hd['verb']}.** {hd['text']}"]
    co = view.get("cooling_off") or {}
    parts += ["", "Pasiūlymai, ne sandoriai." + (" Galioja 72 val. cooling-off." if co.get("active") else "")]
    return "\n".join(parts)


def run(root: Path, now: datetime | None = None, commit_state: bool = False) -> dict:
    import sys
    sys.path.insert(0, str(root / "src"))
    from robertas_os.invest_view import build_view
    from robertas_os.portfolio import build, load
    now = now or datetime.now(timezone.utc)
    inv = root / "06_INVESTMENTS"
    snaps = sorted((inv / "snapshots").glob("*.json"))
    prof = load(inv / "instrument_profiles.json")["profiles"]
    ds = load(inv / "decisions_state.json") if (inv / "decisions_state.json").exists() else None
    ips = load(inv / "ips_variants.json") if (inv / "ips_variants.json").exists() else None
    fi_p = inv / "fi_config.template.json"
    upd_all = load(inv / "account_updates.json") if (inv / "account_updates.json").exists() else {}
    p = build(load(snaps[-1]), prof, load(fi_p) if fi_p.exists() else None, None, ds, ips, upd_all)
    dec = load(inv / "decisions.json") if (inv / "decisions.json").exists() else {}
    upd = upd_all.get("updates", [])
    moves = load(inv / "market_moves.json") if (inv / "market_moves.json").exists() else None
    view = build_view(p, upd, dec, now, profiles=prof, moves=moves, ds=ds)
    nc = view.get("nowcast")
    found = alerts(view, nc, moves, dec, ds, now.date())
    st_p = inv / "agent_state.json"
    state = json.loads(st_p.read_text(encoding="utf-8")) if st_p.exists() else {}
    new = diff_new(found, state)
    out = {"date": now.date().isoformat(), "nowcast": nc and {k: nc[k] for k in ("pct", "coverage", "date")},
           "alerts_all": [a["key"] for a in found], "alerts_new": new,
           "notify": bool(new), "message": message(new, nc, view, now.date()),
           "plan": view.get("plan") and {"headline": view["plan"]["headline"], "todo": view["plan"]["todo"],
                                         "counts": view["plan"]["counts"]}}
    if commit_state:
        ns = commit(found, state, now)
        ns["last_result"] = {"notify": bool(new), "new": len(new), "date": out["date"],
                             "alerts": [{k: a.get(k) for k in ("level", "kind", "title", "why", "action", "url")} for a in new]}
        hist = state.get("history", [])[-29:]
        hist.append({"ts": ns["last_check"], "notify": bool(new), "new": len(new),
                     "pct": nc and nc["pct"]})
        ns["history"] = hist
        tmp = st_p.with_suffix(".tmp")
        tmp.write_text(json.dumps(ns, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(st_p)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check"])
    ap.add_argument("--root", type=Path, default=Path.cwd())
    ap.add_argument("--commit", action="store_true", help="įrašyti būseną, kad tie patys įspėjimai nesikartotų")
    a = ap.parse_args(argv)
    out = run(a.root, commit_state=a.commit)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
