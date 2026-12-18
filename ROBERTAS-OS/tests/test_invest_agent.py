"""W13 sargas: įvertis pagal proxy, įspėjimų taisyklės, nekartojimas (fiktyvūs skaičiai)."""
from datetime import date, datetime, timezone

from robertas_os.invest_agent import alerts, commit, diff_new, message, nowcast
from robertas_os.invest_view import build_view
from test_invest_view import _portfolio

PROF = {"F": {"proxy": {"SP500": 1.0}, "region": {"US": 1.0}}, "S": {"region": {"US": 1.0}}}
NOW = datetime(2026, 1, 12, 22, 0, tzinfo=timezone.utc)


def _moves(sp=-3.0, s=-12.0, fx=0.0, dd=None):
    m = {"date": "2026-01-12", "as_of": "2026-01-12T21:30:00Z",
         "indices": {"SP500": {"pct": sp}}, "stocks": {"S": {"pct": s, "url": "https://example.com"}},
         "fx": {"EURUSD": {"pct": fx}}}
    if dd is not None:
        m["indices"]["SP500"]["drawdown_from_high_pct"] = dd
    return m


def test_nowcast_weights_proxies_and_fx():
    nc = nowcast(_portfolio(), PROF, _moves(sp=-2.0, s=-10.0), 1100.0)
    assert nc["coverage"] == 1.0
    assert round(nc["eur"], 2) == round(-0.02 * 1000 + -0.10 * 100, 2)
    up = nowcast(_portfolio(), PROF, _moves(sp=0.0, s=0.0, fx=1.0), 1100.0)
    assert up["pct"] < 0  # EUR brango: USD turtas pinga eurais


def test_missing_proxy_reduces_coverage():
    m = _moves(); del m["stocks"]
    nc = nowcast(_portfolio(), PROF, m, 1100.0)
    assert 0.9 < nc["coverage"] < 0.92


def test_big_drop_triggers_p1_stock_and_cooling():
    v = build_view(_portfolio(), [], {}, NOW, profiles=PROF, moves=_moves())
    assert v["cooling_off"]["active"]
    found = alerts(v, v["nowcast"], _moves(), {}, {}, NOW.date())
    kinds = {a["kind"]: a for a in found}
    assert kinds["drop"]["level"] == "P1" and "stock" in kinds and "ips" in kinds


def test_quiet_day_only_existing_ips_and_no_repeat():
    m = _moves(sp=0.3, s=1.0)
    v = build_view(_portfolio(), [], {}, NOW, profiles=PROF, moves=m)
    found = alerts(v, v["nowcast"], m, {}, {}, NOW.date())
    assert {a["kind"] for a in found} == {"ips"}
    st = commit(found, {}, NOW)
    assert diff_new(found, st) == []
    assert "veiksmų nereikia" in message([], v["nowcast"], v, NOW.date())


def test_buy_opportunity_only_with_buy_reaction_and_reserve():
    m = _moves(sp=-1.0, s=0.0, dd=-12.0)
    v = build_view(_portfolio(), [], {}, NOW, profiles=PROF, moves=m)
    yes = alerts(v, v["nowcast"], m, {}, {"drawdown_reaction": "buy"}, NOW.date())
    no = alerts(v, v["nowcast"], m, {}, {"drawdown_reaction": "hold"}, NOW.date())
    assert any(a["kind"] == "opportunity" for a in yes) and not any(a["kind"] == "opportunity" for a in no)
    assert all("pirk" not in a["action"].lower() or "svarstyk" in a["action"].lower() for a in yes)


def test_earnings_alert_window_and_message_rounds_amounts():
    dec = {"upcoming": [{"date": "2026-01-14", "title": "S rezultatai", "holding": "S"},
                        {"date": "2026-01-30", "title": "vėliau", "holding": "S"}]}
    v = build_view(_portfolio(), [], dec, NOW, profiles=PROF, moves=_moves())
    found = alerts(v, v["nowcast"], _moves(), dec, {}, date(2026, 1, 12))
    ev = [a for a in found if a["kind"] == "earnings"]
    assert len(ev) == 1
    msg = message(found, v["nowcast"], v, NOW.date())
    assert "," not in msg.split("(")[1].split(")")[0].replace(" ", "").rstrip("€")  # sumos be centų


def test_missing_proxy_is_extrapolated_not_zero():
    # 2026-12-08 klaida: trūkstamos pozicijos buvo 0 %, todėl kritimas buvo sumažintas
    m = _moves(sp=-2.0, s=-10.0); del m["stocks"]
    nc = nowcast(_portfolio(), PROF, m, 1100.0)
    assert nc["extrapolated"] and nc["missing"] == ["S"]
    assert abs(nc["pct"] - (-0.02)) < 1e-4          # visas portfelis ≈ padengtos dalies pokytis
    assert nc["pct_covered_only"] > nc["pct"]


def test_proxy_fallback_used():
    prof = {"F": {"proxy": {"NASDAQ100": 1.0}, "region": {"US": 1.0}}, "S": {"region": {"US": 1.0}}}
    m = _moves(sp=0.0, s=0.0); m["indices"]["NASDAQ_COMP"] = {"pct": -3.0}
    nc = nowcast(_portfolio(), prof, m, 1100.0)
    assert nc["coverage"] == 1.0
    assert any(r.get("proxy_subst") == ["NASDAQ100→NASDAQ_COMP"] for r in nc["holdings"])


def test_message_mentions_low_coverage():
    m = _moves(); del m["stocks"]
    nc = nowcast(_portfolio(), PROF, m, 1100.0)
    nc["coverage"], nc["low_coverage"] = 0.25, True
    assert "nepatikimas" in message([], nc, {}, NOW.date())
