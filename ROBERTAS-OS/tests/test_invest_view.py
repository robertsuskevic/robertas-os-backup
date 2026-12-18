"""Investicijų ekrano modelis: atnaujinimai, situacija, cooling-off, IPS veiksmai (fiktyvūs skaičiai)."""
from datetime import datetime, timezone

from robertas_os.invest_view import build_view


def _portfolio():
    return {
        "snapshot_date": "2026-01-10", "source": "test",
        "fx_used_eur_per_unit": {"USD": 0.5},
        "financial_position": {"invested_eur": 1100.0, "cash_eur": 500.0},
        "accounts": [
            {"id": "A", "institution": "Bankas", "label": "Fondai", "currency": "EUR", "invested_eur": 1000.0},
            {"id": "B", "institution": "Brokeris", "label": "Akcijos", "currency": "USD", "invested_eur": 100.0},
        ],
        "holdings": [
            {"key": "F", "name": "Fondas", "type": "fund", "value_eur": 1000.0, "pl_eur": 100.0, "weight": 0.909,
             "role": "core", "tech_ai_est": 0.2, "accounts": [{"account": "A", "value": 1000.0, "currency": "EUR", "pl": 100.0}]},
            {"key": "S", "name": "Akcija", "type": "stock", "value_eur": 100.0, "pl_eur": -50.0, "weight": 0.091,
             "role": "speculative", "tech_ai_est": 1.0, "accounts": [{"account": "B", "value": 200.0, "currency": "USD", "pl": None, "pl_pct": -33.33}]},
        ],
        "exposure": {"tech_ai_est": 0.27, "role": {"core": 0.909, "speculative": 0.091}},
        "policy": {"status": "approved", "variant": "B", "name": "Test",
                   "checks": [{"name": "Satelitai (teminiai fondai + akcijos)", "value": 0.091, "limit": 0.05, "ok": False},
                              {"name": "Viena akcija", "value": 0.091, "limit": 0.10, "ok": True}],
                   "reserve": {"months": 6, "required_eur": 300, "cash_eur": 500, "surplus_eur": 200, "ok": True}},
    }


UPD = [{"account": "A", "observed_at": "2026-01-11T10:00:00Z", "value": 970.0, "pl": 70.0, "day_change": -30.0, "day_change_pct": -3.0}]
NOW = datetime(2026, 1, 11, 12, 0, tzinfo=timezone.utc)


def test_update_overrides_snapshot_only_for_its_account():
    v = build_view(_portfolio(), UPD, {}, NOW)
    s = v["situation"]
    assert s["invested_eur"] == 1070.0
    assert s["day_change_eur"] == -30.0
    assert s["since_snapshot_eur"] == -30.0
    acc = {a["id"]: a for a in v["accounts"]}
    assert acc["A"]["basis"] == "update" and acc["B"]["basis"] == "snapshot"
    assert round(acc["B"]["pl_eur"], 0) == -50  # išvesta iš P/L % ir FX


def test_old_update_is_ignored():
    old = [{**UPD[0], "observed_at": "2026-01-09T10:00:00Z"}]
    v = build_view(_portfolio(), old, {}, NOW)
    assert v["situation"]["invested_eur"] == 1100.0 and v["situation"]["day_change_eur"] is None


def test_cooling_off_after_big_drop_and_expiry():
    v = build_view(_portfolio(), UPD, {}, NOW)
    assert v["cooling_off"]["active"] and v["cooling_off"]["until"] == "2026-01-14T10:00:00Z"
    assert v["actions"][0]["label"] == "LAUKTI"
    later = build_view(_portfolio(), UPD, {}, datetime(2026, 1, 15, tzinfo=timezone.utc))
    assert not later["cooling_off"]["active"]
    assert all(a["label"] != "LAUKTI" for a in later["actions"])


def test_ips_breach_is_review_with_new_money_math_and_no_trade():
    v = build_view(_portfolio(), [], {}, NOW)
    br = [c for c in v["ips"]["checks"] if not c["ok"]]
    assert len(br) == 1 and br[0]["new_money_to_fix_eur"] == round(0.091 * 1100 / 0.05 - 1100, -2)
    act = [a for a in v["actions"] if a["label"] == "PERŽIŪRĖTI"][0]
    assert "ne pardavimas" in act["why"]
    assert v["verdict"]["tone"] == "warn"


def test_claude_items_kept_but_ips_kind_skipped_and_upcoming_filtered():
    dec = {"items": [{"label": "INVESTIGATE", "title": "X", "kind": "ips"}, {"label": "WAIT", "title": "Y"}],
           "upcoming": [{"date": "2026-01-01", "title": "senas"}, {"date": "2026-02-01", "title": "naujas"}]}
    v = build_view(_portfolio(), [], dec, NOW)
    titles = [a["title"] for a in v["actions"]]
    assert "Y" in titles and "X" not in titles
    assert [u["title"] for u in v["upcoming"]] == ["naujas"]


def test_verdict_recovered_after_drop_and_lt_labels():
    from robertas_os.invest_view import verdict, actions
    sit = {"day_change_pct": -0.03, "since_snapshot_pct": -0.03}
    ips = {"reserve": {"ok": True}, "breaches": 0, "checks": []}
    assert verdict(sit, {"active": True}, ips)["tone"] == "warn"
    v = verdict(sit, {"active": True}, ips, {"pct": 0.012, "stale": False})
    assert v["tone"] == "ok" and "atsigauna" in v["title"]
    assert verdict(sit, {"active": True}, ips, {"pct": 0.012, "stale": True})["tone"] == "warn"
    acts = actions(sit, {"active": False}, ips, {"items": [{"label": "INVESTIGATE", "title": "x"}]}, None)
    assert acts[0]["label"] == "IŠSIAIŠKINTI"
