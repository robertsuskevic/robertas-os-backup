"""Snapshot suderinimo ir finansinės padėties testai.

S-014 (2026-11-22, variantas 1): tikslios sumos šiame faile nerašomos; laukiamos reikšmės
skaičiuojamos iš paties snapshot (vienintelis šaltinis 06_INVESTMENTS/)."""
import copy
import json
from pathlib import Path

import pytest

from robertas_os.portfolio import DataQualityError, build, reconcile

ROOT = Path(__file__).resolve().parents[1]
SNAP = json.loads((ROOT / "06_INVESTMENTS/snapshots/2026-11-22.json").read_text(encoding="utf-8"))
PROF = json.loads((ROOT / "06_INVESTMENTS/instrument_profiles.json").read_text(encoding="utf-8"))["profiles"]
FI = json.loads((ROOT / "06_INVESTMENTS/fi_config.template.json").read_text(encoding="utf-8"))


ACC = {a["id"]: a for a in SNAP["accounts"]}
USD = SNAP["fx"][0]["usd_per_eur"]


def test_swedbank_positions_reconcile_to_account_totals():
    tot = {c["account"]: c for c in reconcile(SNAP) if c["kind"] == "total"}
    for acc in ("SWB_MAIN", "SWB_ETF"):
        assert tot[acc]["ok"] and tot[acc]["actual"] == pytest.approx(ACC[acc]["reported_total"])
    assert tot["REVOLUT"]["ok"]  # pozicijos + grynieji ≈ sąskaitos suma


def test_identical_holdings_combined_without_double_counting():
    res = build(SNAP, PROF, FI)
    sp = next(h for h in res["holdings"] if h["key"] == "VANGUARD_SP500")
    expected_sp = sum(p["value"] for a in SNAP["accounts"] if a["currency"] == "EUR"
                      for p in a["positions"] if p["key"] == "VANGUARD_SP500")
    assert sp["value_eur"] == pytest.approx(expected_sp)
    assert len(sp["accounts"]) == 2
    assert sum(1 for h in res["holdings"] if h["key"] == "VANGUARD_SP500") == 1
    eur_inv = sum(a["reported_total"] for a in SNAP["accounts"] if a["currency"] == "EUR")
    usd_inv = ACC["REVOLUT"]["reported_total"] - ACC["REVOLUT"].get("cash", 0)
    assert res["financial_position"]["invested_eur"] == pytest.approx(eur_inv + usd_inv / USD, abs=0.02)


def test_cash_counted_once_and_receivables_never_in_liquid():
    fp = build(SNAP, PROF, FI)["financial_position"]
    cash = sum(c["value"] for c in SNAP["cash"] if c["currency"] == "EUR") + ACC["REVOLUT"].get("cash", 0) / USD
    assert fp["cash_eur"] == pytest.approx(cash, abs=0.01)
    assert fp["liquid_eur"] == pytest.approx(fp["invested_eur"] + fp["cash_eur"], abs=0.01)
    rec = sum(x["value"] for x in SNAP["expected_inflows"] if x["kind"] == "receivable")
    exp = sum(x["value"] for x in SNAP["expected_inflows"] if x["kind"] == "expected_unconfirmed")
    assert fp["receivables_pending_eur"] == rec and fp["expected_unconfirmed_eur"] == exp
    assert fp["scenario_all_received_eur"] == pytest.approx(fp["liquid_eur"] + rec + exp, abs=0.01)


def test_missing_or_stale_fx_stops_calculation():
    s = copy.deepcopy(SNAP); s["fx"] = []
    with pytest.raises(DataQualityError):
        build(s, PROF, FI)
    s = copy.deepcopy(SNAP); s["fx"][0]["date"] = "2026-10-01"
    with pytest.raises(DataQualityError):
        build(s, PROF, FI)


def test_reconciliation_mismatch_is_flagged():
    s = copy.deepcopy(SNAP); s["accounts"][0]["reported_total"] += 500.00
    res = build(s, PROF, FI)
    assert res["reconciliation_ok"] is False


def test_fi_target_uses_spending_not_gross_income():
    fi = build(SNAP, PROF, FI)["fi"]
    assert fi["required_capital_base_3_5"] > 2_000_000  # €6k/mėn. neto ≠ €6k pajamų
    assert 0 < fi["share_of_base_target"] < 0.05


def test_no_history_means_no_change_claim():
    assert build(SNAP, PROF, FI)["change"] is None


IPS = json.loads((ROOT / "06_INVESTMENTS/ips_variants.json").read_text(encoding="utf-8"))


def test_policy_pending_until_robertas_chooses():
    assert build(SNAP, PROF, FI, decisions={"ips_variant": None}, ips=IPS)["policy"]["status"] == "pending"


def test_saved_decision_drives_limits_and_reserve():
    pol = build(SNAP, PROF, FI, decisions={"ips_variant": "B", "essential_expenses_month_eur": 2500,
                                          "drawdown_reaction": "hold"}, ips=IPS)["policy"]
    assert pol["status"] == "approved" and pol["reserve"]["required_eur"] == 15000
    tech = next(c for c in pol["checks"] if c["name"].startswith("Technologijų"))
    assert tech["limit"] == 0.35 and tech["ok"] is False  # ~37 % > 35 %


def test_sell_reaction_conflicts_with_growth_variant():
    pol = build(SNAP, PROF, FI, decisions={"ips_variant": "C", "drawdown_reaction": "sell"}, ips=IPS)["policy"]
    assert any("prieštarauja" in n for n in pol["notes"])


def test_cash_and_inflow_updates_after_snapshot():
    """Grynųjų atnaujinimas pakeičia banko grynuosius; gauta suma nebeskaičiuojama laukiama."""
    base = build(SNAP, PROF)["financial_position"]
    a = next(x for x in SNAP["expected_inflows"] if x["code"] == "A")
    new_bank = sum(c["value"] for c in SNAP["cash"]) + a["value"]
    upd = {"cash_updates": [{"observed_at": "2099-01-01T00:00:00Z", "value": new_bank, "currency": "EUR"}],
           "inflow_updates": [{"code": "A", "status": "received", "received_at": "2099-01-01"}]}
    fp = build(SNAP, PROF, updates=upd)["financial_position"]
    assert fp["cash_eur"] == pytest.approx(base["cash_eur"] + a["value"], abs=0.01)
    assert fp["expected_unconfirmed_eur"] == pytest.approx(base["expected_unconfirmed_eur"] - a["value"], abs=0.01)
    assert fp["receivables_pending_eur"] == pytest.approx(base["receivables_pending_eur"], abs=0.01)
    assert fp["cash_basis"]["basis"] == "update" and fp["received_inflows"][0]["code"] == "A"
    old = {"cash_updates": [{"observed_at": "2000-01-01", "value": 1, "currency": "EUR"}],
           "inflow_updates": [{"code": "A", "status": "received", "received_at": "2000-01-01"}]}
    assert build(SNAP, PROF, updates=old)["financial_position"]["cash_eur"] == base["cash_eur"]


def test_purchase_updates_move_cash_into_holdings():
    """Pirkimas po snapshot'o padidina poziciją ir investuotą sumą; senesnis už snapshot'ą ignoruojamas."""
    base = build(SNAP, PROF)
    key = next(iter(PROF))
    acc = SNAP["accounts"][0]["id"]
    upd = {"purchase_updates": [{"executed_at": "2099-01-01", "account": acc, "currency": "EUR",
                                 "orders": [{"key": key, "amount": 1000}]}]}
    r = build(SNAP, PROF, updates=upd)
    assert r["financial_position"]["invested_eur"] == pytest.approx(base["financial_position"]["invested_eur"] + 1000, abs=0.01)
    old = {"purchase_updates": [{"executed_at": "2000-01-01", "account": acc, "currency": "EUR",
                                 "orders": [{"key": key, "amount": 1000}]}]}
    assert build(SNAP, PROF, updates=old)["financial_position"]["invested_eur"] == base["financial_position"]["invested_eur"]


def test_snapshot_pending_orders_counted_once():
    """Snapshot'o pending_orders pridedami prie investuotos sumos; tos pačios dienos purchase_updates neskaičiuojami antrą kartą."""
    base = build(SNAP, PROF)
    key = next(iter(PROF))
    snap = copy.deepcopy(SNAP)
    snap["accounts"][0]["pending_orders"] = [{"key": key, "amount": 500}]
    same_day = {"purchase_updates": [{"executed_at": snap["snapshot_date"], "account": snap["accounts"][0]["id"],
                                      "currency": "EUR", "orders": [{"key": key, "amount": 500}]}]}
    r = build(snap, PROF, updates=same_day)
    assert r["financial_position"]["invested_eur"] == pytest.approx(base["financial_position"]["invested_eur"] + 500, abs=0.01)


def test_investment_bucket_cash_counts_as_invested():
    """Pinigai su bucket "investment" ir broker_cash_bucket perkeliami iš grynųjų į investicijas; likvidus nesikeičia."""
    base = build(SNAP, PROF)["financial_position"]
    snap = copy.deepcopy(SNAP)
    snap["cash"].append({"label": "x", "currency": "EUR", "value": 100.0, "bucket": "investment"})
    snap["broker_cash_bucket"] = "investment"
    fp = build(snap, PROF)["financial_position"]
    broker = sum(a.get("cash", 0.0) * (1 / USD if a["currency"] == "USD" else 1) for a in SNAP["accounts"])
    assert fp["invested_eur"] == pytest.approx(base["invested_eur"] + 100 + broker, abs=0.02)
    assert fp["cash_eur"] == pytest.approx(base["cash_eur"] - broker, abs=0.02)
    assert fp["invested_positions_eur"] == pytest.approx(base["invested_eur"], abs=0.01)
