"""ROBERTAS OS INVEST: kasdienis planas „kaip patyręs investuotojas“.

Ką daro: kiekvienai pozicijai priskiria aiškią poziciją (stance) ir vieną sakinį kodėl, suformuoja
vieną dienos sprendimą („Šiandien: ...“), iki 3 konkrečių veiksmų ir naujų pinigų planą.

Principai (iš IPS B ir _COMMON_RULES.md):
- Sprendimus priima kodas pagal taisykles; Claude prideda tik tekstą (decisions.json: holding_notes,
  daily_comment, new_money). Jokių sandorių, jokių sumų pirkti ar parduoti.
- Ribos pažeidimas = peržiūra, ne automatinis pardavimas. „MAŽINTI“ siūlomas tik kaip perbalansavimo
  peržiūra su memo, ne kaip skubus veiksmas.
- Cooling-off metu visi pirkimai ir pardavimai atidedami.
- Ilgalaikis investuotojas kasdien dažniausiai nieko nedaro. Planas tai sako aiškiai, o ne tyli.
"""
from __future__ import annotations

from datetime import date

# Pozicijų kategorijos (rodoma Robertui lietuviškai)
BUY = "PIRKTI DALIMIS"        # nauji pinigai čia (tik bazė, tik pagal planą)
HOLD = "LAIKYTI"
NO_ADD = "NEBEPIRKTI"         # laikyti, bet nauji pinigai ne čia
WAIT = "LAUKTI REZULTATŲ"
CHECK = "PATIKRINTI TEZĘ"
TIDY = "SUTVARKYTI"           # per smulki pozicija: peržiūroje didinti iki prasmingos arba uždaryti
TRIM = "PERŽIŪRĖTI DALĮ"      # perbalansavimo kandidatas (peržiūra su memo, ne pardavimas šiandien)

TONE = {BUY: "ok", HOLD: "info", NO_ADD: "warn", WAIT: "gold", CHECK: "bad", TIDY: "test", TRIM: "warn"}
ORDER = {CHECK: 0, WAIT: 1, BUY: 2, TRIM: 3, NO_ADD: 4, TIDY: 5, HOLD: 6}

TINY = 0.003           # < 0,3 % portfelio: per maža, kad turėtų įtakos
STOCK_MOVE = 0.10      # akcija ±10 % per dieną → patikrinti tezę
EARN_DAYS = 3          # rezultatai per N d. → laukti
REBALANCE_BAND = 0.05  # IPS B: perbalansuoti, kai nukrypimas > 5 pp
US_HEAVY = 0.55        # JAV dalis, virš kurios naujų pinigų į JAV fondus nereikia [Į]


def _p(x: float, d: int = 1) -> str:
    s = f"{abs(x) * 100:.{d}f}".replace(".", ",") + " %"
    return ("−" if x < 0 else "+" if x > 0 else "") + s


def _w(x: float) -> str:
    return (f"{x * 100:.1f}" if x < 0.1 else f"{x * 100:.0f}").replace(".", ",") + " %"


def _short(name: str) -> str:
    return name.replace(" UCITS ETF", "").replace("Robur Access Edge", "Robur Edge").replace("Robur Access", "Robur")


def _check(ips: dict, prefix: str) -> dict | None:
    for c in (ips or {}).get("checks", []):
        if c["name"].startswith(prefix):
            return c
    return None


def _earnings(decisions: dict, today: date) -> dict[str, dict]:
    out = {}
    for u in (decisions or {}).get("upcoming", []):
        if not u.get("holding"):
            continue
        try:
            d = date.fromisoformat(str(u["date"])[:10])
        except ValueError:
            continue
        if 0 <= (d - today).days <= EARN_DAYS:
            out[u["holding"]] = {**u, "days": (d - today).days}
    return out


def new_money_plan(portfolio: dict, profiles: dict, ips: dict, decisions: dict) -> dict:
    """Kur eina kiti nauji pinigai. Claude pasiūlymas iš decisions.json `new_money`, validuojamas kodu:
    leidžiami tik bazės (core) instrumentai, kol satelitai virš ribos."""
    H = {h["key"]: h for h in portfolio.get("holdings", [])}
    sat = _check(ips, "Satelitai")
    over = bool(sat and not sat["ok"])
    cfg = (decisions or {}).get("new_money") or {}
    split, rejected = [], []
    for s in cfg.get("split", []):
        h, pr = H.get(s.get("key")), profiles.get(s.get("key"), {})
        role = (h or {}).get("role") or pr.get("role")
        if over and role != "core":
            rejected.append(s.get("key"))
            continue
        split.append({"key": s["key"], "name": _short((h or {}).get("name", s["key"])), "share": float(s.get("share", 0)),
                      "why": s.get("why", "")})
    if not split:  # atsarginis variantas: didžiausias bazės fondas su mažiausia tech dalimi
        cands = sorted((h for h in H.values() if h.get("role") == "core" and h.get("tech_ai_est", 1) <= 0.25),
                       key=lambda h: -h["weight"])
        if cands:
            split = [{"key": cands[0]["key"], "name": _short(cands[0]["name"]), "share": 1.0,
                      "why": "Didžiausias plačios bazės fondas su mažesne technologijų dalimi."}]
    tot = sum(s["share"] for s in split) or 1.0
    for s in split:
        s["share"] = round(s["share"] / tot, 2)
    fix = sat.get("new_money_to_fix_eur") if sat else None
    text = ("Kol satelitai virš ribos, 100 % naujų pinigų tik į bazę." if over
            else "Pagal IPS B: ~80 % į bazę, ~20 % į satelitus.")
    return {"split": split, "rejected": rejected, "satellites_over": over, "text": text,
            "to_fix_eur": fix, "why": cfg.get("why", ""), "updated": cfg.get("updated")}


def stances(portfolio: dict, profiles: dict, view: dict, moves: dict | None, decisions: dict,
            today: date, buy_keys: set[str]) -> list[dict]:
    ips = view.get("ips") or {}
    sat, tech = _check(ips, "Satelitai"), _check(ips, "Technolog")
    sat_over, tech_over = bool(sat and not sat["ok"]), bool(tech and not tech["ok"])
    rebalance = bool(sat and sat["value"] - sat["limit"] > REBALANCE_BAND)
    cool = (view.get("cooling_off") or {}).get("active")
    ex = portfolio.get("exposure") or {}
    us = (ex.get("region_est") or {}).get("US", 0.0)
    earn = _earnings(decisions, today)
    notes = (decisions or {}).get("holding_notes") or {}
    nc = {r["key"]: r for r in ((view.get("nowcast") or {}).get("holdings") or [])} if not (view.get("nowcast") or {}).get("stale") else {}
    stock_moves = {k: v for k, v in ((moves or {}).get("stocks") or {}).items() if v and v.get("pct") is not None}
    out = []
    for h in portfolio.get("holdings", []):
        k, role, w = h["key"], h.get("role"), h["weight"]
        pr = profiles.get(k, {})
        day = nc.get(k, {}).get("pct")
        sm = stock_moves.get(h.get("ticker") or k)
        if sm is not None:
            day = float(sm["pct"]) / 100
        n = notes.get(k) or notes.get(h.get("ticker") or "") or {}
        if k in earn or (h.get("ticker") and h["ticker"] in earn):
            e = earn.get(k) or earn[h["ticker"]]
            st, why = WAIT, ("Rezultatai " + ("šiandien" if e["days"] == 0 else "rytoj" if e["days"] == 1 else f"po {e['days']} d")
                             + ". Prieš rezultatus nieko nekeisk; po jų patikrinsiu, ar tezė galioja.")
        elif sm is not None and abs(day) >= STOCK_MOVE:
            st, why = CHECK, (f"{_p(day)} per dieną. " + (sm.get("why") or "Priežastis dar nerasta.")
                              + " Klausimas ne kaina, o ar pasikeitė priežastis, dėl kurios laikai.")
        elif w < TINY:
            st, why = TIDY, (f"Tik {_w(w)} portfelio: net dvigubai pakilusi ar nukritusi nieko nepakeis. "
                             "Pusmečio peržiūroje nuspręsk: didinti iki prasmingos dalies arba uždaryti.")
        elif role == "core" and k in buy_keys:
            st, why = BUY, ("Bazė: nauji pinigai čia pagal planą, dalimis kas mėnesį."
                            + (" Dabar galioja cooling-off, todėl palauk jo pabaigos." if cool else ""))
        elif role == "core":
            us_share = (pr.get("region") or {}).get("US", 0.0)
            st, why = HOLD, ("Bazė, laikyti ilgai. " + (f"JAV jau ~{_w(us)} portfelio, todėl naujų pinigų čia nereikia."
                                                      if us_share >= 0.7 and us >= US_HEAVY else "Gera diversifikacija, nieko keisti nereikia."))
        elif role == "thematic":
            if k == "ROBUR_TECHNOLOGY" or h.get("tech_ai_est", 0) >= 0.9:
                st = TRIM if (rebalance and tech_over) else NO_ADD
                why = (f"Didžiausia technologijų rizika ({_w(w)} portfelio). Technologijų tema {_w(tech['value'])} vs riba {_w(tech['limit'])}. "
                       if tech else f"Didžiausia technologijų rizika ({_w(w)}). ")
                why += ("Perbalansavimo peržiūroje svarstyk dalį perkelti į bazę, su memo ir po cooling-off; ne skubiai."
                        if st == TRIM else "Laikyti, bet naujų pinigų ne čia.")
            else:
                st, why = (NO_ADD, f"Teminis fondas. Satelitai {_w(sat['value'])} vs riba {_w(sat['limit'])}, todėl laikyti, bet nebepirkti."
                           ) if sat_over else (HOLD, "Teminis fondas ribose.")
        else:  # satellite / speculative akcijos
            pl = h.get("pl_eur")
            plp = pl / max(h["value_eur"] - pl, 1) if h.get("pl_known") and pl is not None else None
            st = NO_ADD if sat_over else HOLD
            why = ((f"P/L {_p(plp, 0)}. " if plp is not None else "")
                   + ("Satelitinis fondas, ne bazė. " if h.get("type") != "stock"
                      else "Tezė galioja, kol nepasikeitė verslas, ne kaina. " if role == "speculative"
                      else "Kokybiška įmonė, maža dalis. ")
                   + ("Nepridėti, kol satelitai virš ribos." if sat_over else "Laikyti."))
        out.append({"key": k, "name": _short(h["name"]), "ticker": h.get("ticker"), "role": role, "weight": round(w, 4),
                    "day_pct": None if day is None else round(day, 4), "stance": st, "tone": TONE[st], "why": why,
                    "thesis": n.get("thesis", ""), "watch": n.get("watch", ""), "note_updated": n.get("updated")})
    out.sort(key=lambda r: (ORDER[r["stance"]], -r["weight"]))
    return out


def headline(view: dict, rows: list[dict], moves: dict | None, nm: dict, ds: dict | None) -> dict:
    """Vienas dienos sprendimas. Pagal svarbą: cooling-off → tezės patikra → rezultatai → galimybė → ramu."""
    cool = view.get("cooling_off") or {}
    nc = view.get("nowcast") or {}
    nc_ok = nc and not nc.get("stale") and nc.get("pct") is not None
    day = f" Portfelis {nc['date'][5:]} apie {_p(nc['pct'], 1)} (įvertis)." if nc_ok else ""
    chk = [r for r in rows if r["stance"] == CHECK]
    wt = [r for r in rows if r["stance"] == WAIT]
    res = ((view.get("ips") or {}).get("reserve") or {})
    dd = (((moves or {}).get("indices") or {}).get("SP500") or {}).get("drawdown_from_high_pct")
    if cool.get("active"):
        return {"tone": "gold", "verb": "LAUKTI", "title": "Šiandien nieko nepirk ir neparduok",
                "text": f"Galioja 72 val. cooling-off ({cool.get('reason', '')}). Patyrę investuotojai po didelių judesių pirmiausia laukia: sprendimai, priimti iš baimės, kainuoja brangiausiai." + day}
    if chk:
        r = chk[0]
        return {"tone": "bad", "verb": "PATIKRINTI", "title": f"Patikrink {r['ticker'] or r['name']}: {_p(r['day_pct'], 0)} per dieną",
                "text": f"Tai {_w(r['weight'])} portfelio, todėl skubos nėra. Paklausk savęs: ar pasikeitė priežastis, dėl kurios ją laikai? Jei ne, nieko nedaryk." + day}
    if wt:
        r = wt[0]
        return {"tone": "gold", "verb": "LAUKTI", "title": f"Laukti {r['ticker'] or r['name']} rezultatų",
                "text": "Prieš rezultatus pozicijų nekeisk; po jų pasakysiu, ar tezė galioja." + day}
    if dd is not None and float(dd) <= -10 and (ds or {}).get("drawdown_reaction") == "buy" and res.get("ok"):
        tgt = ", ".join(s["name"] for s in nm.get("split", [])) or "bazę"
        return {"tone": "ok", "verb": "SVARSTYTI", "title": f"Galimybė pagal tavo planą: S&P 500 {_p(float(dd) / 100, 0)} nuo piko",
                "text": f"Tavo IPS atsakymas „kritimas: pirkčiau“, rezervas padengtas. Svarstyk dalį rezervo pertekliaus į {tgt}, 2–3 dalimis per kelias savaites, su memo. Sumą sprendi tu." + day}
    return {"tone": "ok", "verb": "NIEKO NEDARYTI", "title": "Šiandien veiksmų nereikia",
            "text": "Planas galioja: bazę laikyk, technologijų ir akcijų nedidink, kitą įnašą skirk bazei. Ilgalaikio investuotojo stiprybė ta, kad dauguma dienų yra tokios." + day}


def todo(view: dict, rows: list[dict], nm: dict, decisions: dict, today: date) -> list[dict]:
    """Iki 3 konkrečių veiksmų Robertui. Jei nieko nereikia, sąrašas tuščias."""
    out = []
    for r in rows:
        if r["stance"] == CHECK:
            out.append({"text": f"Perskaityk, kodėl {r['ticker'] or r['name']} judėjo {_p(r['day_pct'], 0)}, ir atsakyk: ar tezė galioja? (2 min.)",
                        "when": "šiandien"})
    if nm.get("split") and not (view.get("cooling_off") or {}).get("active"):
        parts = ", ".join(f"{s['name']} {s['share'] * 100:.0f} %" for s in nm["split"])
        out.append({"text": f"Kitą įnašą skirk: {parts}.", "when": "kito įnašo dieną"})
    tidy = [r["ticker"] or r["name"] for r in rows if r["stance"] == TIDY]
    if tidy:
        out.append({"text": f"Pusmečio peržiūrai: nuspręsk dėl smulkių pozicijų ({', '.join(tidy)}): didinti ar uždaryti.",
                    "when": "peržiūroje"})
    return out[:3]


def build_plan(portfolio: dict, profiles: dict, view: dict, moves: dict | None, decisions: dict | None,
               ds: dict | None, today: date) -> dict:
    decisions = decisions or {}
    nm = new_money_plan(portfolio, profiles, view.get("ips") or {}, decisions)
    rows = stances(portfolio, profiles, view, moves, decisions, today, {s["key"] for s in nm["split"]})
    hd = headline(view, rows, moves, nm, ds)
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["stance"]] = counts.get(r["stance"], 0) + 1
    dc = decisions.get("daily_comment") or {}
    return {"date": today.isoformat(), "headline": hd, "todo": todo(view, rows, nm, decisions, today),
            "holdings": rows, "counts": counts, "new_money": nm,
            "comment": dc if dc.get("text") else None,
            "rules": ["Ribos pažeidimas = peržiūra, ne pardavimas", "Cooling-off metu jokių sandorių",
                      "Nauji pinigai pirmiausia į bazę", "Akcijų tezė tikrinama pagal verslą, ne kainą",
                      "Pirkimai dalimis, ne visa suma iš karto"]}


def one_liner(plan: dict) -> str:
    """Kasdienė eilutė Robertui (be sumų)."""
    hd = plan["headline"]
    return f"**{hd['verb']}** · {hd['title']}."
