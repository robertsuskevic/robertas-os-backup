"""Bendrų lėšų pokyčio testai (sumos imamos iš duomenų, ne užrašomos)."""
import json
from pathlib import Path

import pytest

from robertas_os.net_worth import compare, report

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "06_INVESTMENTS/net_worth.json").read_text(encoding="utf-8"))


def e(date, items, fx=1.1):
    return {"date": date, "fx": {"usd_per_eur": fx}, "items": items}


def test_internal_transfer_is_neutral():
    a = e("1", [{"key": "I", "bucket": "investment", "currency": "EUR", "value": 100, "pl_total": 0},
                {"key": "C", "bucket": "bank_cash", "currency": "EUR", "value": 50}])
    b = e("2", [{"key": "I", "bucket": "investment", "currency": "EUR", "value": 150, "pl_total": 0},
                {"key": "C", "bucket": "bank_cash", "currency": "EUR", "value": 0}])
    c = compare(a, b)
    assert c["change_like_for_like_eur"] == 0 and c["net_flow_eur"] == 0 and not c["decline"]


def test_market_vs_spending_and_new_items():
    a = e("1", [{"key": "I", "bucket": "investment", "currency": "EUR", "value": 100, "pl_total": 10},
                {"key": "C", "bucket": "bank_cash", "currency": "EUR", "value": 50}])
    b = e("2", [{"key": "I", "bucket": "investment", "currency": "EUR", "value": 120, "pl_total": 30},
                {"key": "C", "bucket": "bank_cash", "currency": "EUR", "value": 40},
                {"key": "H", "bucket": "physical_cash", "currency": "EUR", "value": 5}])
    c = compare(a, b)
    assert c["market_effect_eur"] == 20 and c["net_flow_eur"] == -10
    assert c["spending_exceeds_income"] and c["new_items"] == ["H"] and c["new_items_eur"] == 5


def test_real_file_totals_match_items():
    r = report(DATA)
    last = DATA["entries"][-1]
    exp = sum(i["value"] / (1 if i["currency"] == "EUR" else last["fx"]["usd_per_eur"]) for i in last["items"])
    assert r["history"][-1]["total_eur"] == pytest.approx(exp, abs=0.01)
