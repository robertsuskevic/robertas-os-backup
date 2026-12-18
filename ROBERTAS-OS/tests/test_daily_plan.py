"""Kasdienis planas: pozicijų kategorijos, dienos sprendimas, naujų pinigų validacija (fiktyvūs skaičiai)."""
from datetime import date, datetime, timezone

from robertas_os.daily_plan import BUY, CHECK, NO_ADD, TIDY, WAIT, build_plan
from robertas_os.invest_view import build_view
from test_invest_view import _portfolio

PROF = {"F": {"proxy": {"SP500": 1.0}, "region": {"US": 1.0}, "role": "core"}, "S": {"region": {"US": 1.0}}}
NOW = datetime(2026, 1, 12, 22, 0, tzinfo=timezone.utc)
TODAY = date(2026, 1, 12)


def _plan(moves=None, decisions=None, ds=None, now=NOW):
    v = build_view(_portfolio(), [], decisions or {}, now, profiles=PROF, moves=moves, ds=ds)
    return v, v["plan"]


def _rows(plan):
    return {r["key"]: r for r in plan["holdings"]}


def test_quiet_day_says_do_nothing_and_stock_not_added_while_satellites_over():
    _, p = _plan(decisions={"new_money": {"split": [{"key": "F", "share": 1}]}})
    assert p["headline"]["verb"] == "NIEKO NEDARYTI"
    r = _rows(p)
    assert r["F"]["stance"] == BUY and r["S"]["stance"] == NO_ADD


def test_new_money_rejects_satellite_when_over_limit():
    _, p = _plan(decisions={"new_money": {"split": [{"key": "S", "share": 0.5}, {"key": "F", "share": 0.5}]}})
    nm = p["new_money"]
    assert nm["rejected"] == ["S"] and [s["key"] for s in nm["split"]] == ["F"] and nm["split"][0]["share"] == 1.0


def test_big_stock_move_asks_to_check_thesis():
    m = {"date": "2026-01-12", "as_of": "2026-01-12T21:30:00Z", "indices": {"SP500": {"pct": 0.2}},
         "stocks": {"S": {"pct": -14.0, "why": "gairės"}}, "fx": {}}
    _, p = _plan(moves=m)
    assert _rows(p)["S"]["stance"] == CHECK
    assert p["headline"]["verb"] == "PATIKRINTI"
    assert any("tezė" in t["text"] for t in p["todo"])


def test_earnings_soon_means_wait():
    dec = {"upcoming": [{"date": "2026-01-14", "title": "S rezultatai", "holding": "S"}]}
    _, p = _plan(decisions=dec)
    assert _rows(p)["S"]["stance"] == WAIT and p["headline"]["verb"] == "LAUKTI"


def test_cooling_off_overrides_everything():
    m = {"date": "2026-01-12", "as_of": "2026-01-12T21:30:00Z", "indices": {"SP500": {"pct": -3.0}},
         "stocks": {"S": {"pct": -12.0}}, "fx": {}}
    v, p = _plan(moves=m)
    assert v["cooling_off"]["active"]
    assert p["headline"]["verb"] == "LAUKTI" and "nepirk" in p["headline"]["title"]
    assert not any("įnašą" in t["text"] for t in p["todo"])


def test_tiny_position_flagged_for_tidy():
    pf = _portfolio()
    pf["holdings"][1]["weight"] = 0.001
    v = build_view(pf, [], {}, NOW, profiles=PROF)
    p = build_plan(pf, PROF, v, None, {}, None, TODAY)
    assert _rows(p)["S"]["stance"] == TIDY


def test_no_imperative_sell_words():
    _, p = _plan()
    txt = " ".join([p["headline"]["text"]] + [r["why"] for r in p["holdings"]] + [t["text"] for t in p["todo"]]).lower()
    assert "parduok" not in txt and "pirk " not in txt
