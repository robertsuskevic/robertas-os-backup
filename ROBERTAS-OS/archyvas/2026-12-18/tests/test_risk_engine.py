"""Rizikos variklio testai. Visi duomenys sintetiniai (TEST_*), ne Roberto portfelis."""
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from robertas_os import risk_engine as re_

FX = Path(__file__).parent / "fixtures"
AS_OF = date(2026, 11, 21)


def _load(limits="limits_test_approved.json", history=True, lt=True):
    fx = re_.load_fx(FX / "fx_test.csv", AS_OF, 7)
    pos = re_.load_holdings(FX / "holdings_test.csv", fx, AS_OF, 7)
    lim = json.loads((FX / limits).read_text(encoding="utf-8"))
    hist = re_.load_history(FX / "history_test.csv") if history else None
    return re_.compute(pos, lim, hist, FX / "lookthrough_test.csv" if lt else None)


def test_liquid_vs_illiquid_separated():
    m = _load()
    assert m["liquid_investable_eur"] == pytest.approx(4200.0)
    assert m["illiquid_and_other_eur"] == pytest.approx(4500.0)  # pensija 3000 + gautina 2000 - paskola 500
    assert m["net_worth_eur"] == pytest.approx(8700.0)


def test_concentration_currency_speculative_cash():
    m = _load()
    assert m["weights"]["single_equity"]["TEST_CHIP"] == pytest.approx(800 / 4200, abs=1e-6)
    assert m["single_equities_share"] == pytest.approx(1200 / 4200, abs=1e-6)
    assert m["speculative_share"] == pytest.approx(400 / 4200, abs=1e-6)
    assert m["cash_share"] == pytest.approx(1000 / 4200, abs=1e-6)
    assert m["weights"]["currency"]["USD"] == pytest.approx(1200 / 4200, abs=1e-6)


def test_fund_overlap_lookthrough():
    m = _load()
    # 800 tiesiogiai + 5 % iš 2000 fondo = 900
    assert m["weights"]["issuer_lookthrough"]["TEST_CHIP"] == pytest.approx(900 / 4200, abs=1e-6)


def test_drawdown_and_twr():
    m = _load()
    assert m["max_drawdown"] == pytest.approx(-0.2)
    assert m["twr"] == pytest.approx(1.1 * 0.8 * (5600 / 5400) - 1, abs=1e-6)  # įmoka neiškreipia grąžos
    assert m["current_drawdown"] == pytest.approx(0.0)


def test_stress_scenario_ai_slowdown():
    m = _load()
    s = next(x for x in m["stress"] if x["name"].startswith("AI ciklo"))
    assert s["loss_eur"] == pytest.approx(-762.0)
    assert s["loss_pct"] == pytest.approx(-762 / 4200, abs=1e-6)


def test_approved_limit_breach_is_review_not_trade():
    m = _load()
    g2 = next(c for c in m["limit_checks"] if c["id"] == "G2")
    assert g2["status"] == "PERŽIŪRA"
    assert "pardav" not in g2["action"].lower() or "jokių" in g2["action"].lower()


def test_unapproved_limits_never_become_rules():
    m = _load(limits="../../06_INVESTMENTS/ips_limits.template.json")
    g2 = next(c for c in m["limit_checks"] if c["id"] == "G2")
    assert g2["approved"] is False
    assert g2["status"] == "VIRŠYTA_NEPATVIRTINTA_RIBA"
    assert all(c["status"] != "PERŽIŪRA" for c in m["limit_checks"])


def test_stale_prices_block_calculation(tmp_path):
    fx = re_.load_fx(FX / "fx_test.csv", AS_OF, 7)
    with pytest.raises(re_.DataQualityError, match="pasenęs"):
        re_.load_holdings(FX / "holdings_test.csv", fx, date(2026, 12, 15), 7)


def test_stale_fx_blocks_calculation():
    with pytest.raises(re_.DataQualityError, match="FX kursas USD pasenęs"):
        re_.load_fx(FX / "fx_test.csv", date(2027, 1, 1), 7)


def test_missing_field_blocks_calculation(tmp_path):
    bad = tmp_path / "h.csv"
    txt = (FX / "holdings_test.csv").read_text(encoding="utf-8").replace("Semiconductors", "", 1)
    bad.write_text(txt, encoding="utf-8")
    fx = re_.load_fx(FX / "fx_test.csv", AS_OF, 7)
    with pytest.raises(re_.DataQualityError, match="tuščias laukas 'sector'"):
        re_.load_holdings(bad, fx, AS_OF, 7)


def test_missing_fx_currency_blocks(tmp_path):
    bad = tmp_path / "h.csv"
    bad.write_text((FX / "holdings_test.csv").read_text(encoding="utf-8").replace(",USD,", ",GBP,", 1), encoding="utf-8")
    fx = re_.load_fx(FX / "fx_test.csv", AS_OF, 7)
    with pytest.raises(re_.DataQualityError, match="GBP"):
        re_.load_holdings(bad, fx, AS_OF, 7)


def test_unknown_asset_class_blocks(tmp_path):
    bad = tmp_path / "h.csv"
    bad.write_text((FX / "holdings_test.csv").read_text(encoding="utf-8").replace(",fund,", ",crypto_lev,", 1), encoding="utf-8")
    fx = re_.load_fx(FX / "fx_test.csv", AS_OF, 7)
    with pytest.raises(re_.DataQualityError, match="nežinoma turto klasė"):
        re_.load_holdings(bad, fx, AS_OF, 7)


def test_risk_change_detection():
    m = _load()
    prev = json.loads(json.dumps(m))
    prev["speculative_share"] = 0.02
    changes = re_.diff_metrics(m, prev)
    assert any(c.startswith("speculative_share") for c in changes)
    assert re_.diff_metrics(m, m) == ["Reikšmingų rizikos pokyčių nėra."]


def test_reproducible_cli(tmp_path):
    args = ["--holdings", str(FX / "holdings_test.csv"), "--fx", str(FX / "fx_test.csv"),
            "--limits", str(FX / "limits_test_approved.json"), "--history", str(FX / "history_test.csv"),
            "--lookthrough", str(FX / "lookthrough_test.csv"), "--as-of", "2026-11-21"]
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    assert re_.main(args + ["--out-json", str(a), "--out-md", str(tmp_path / "a.md")]) == 0
    assert re_.main(args + ["--out-json", str(b), "--out-md", str(tmp_path / "b.md")]) == 0
    assert a.read_text() == b.read_text()
    assert "Portfelio rizikos suvestinė" in (tmp_path / "a.md").read_text(encoding="utf-8")


def test_cli_returns_2_on_stale_data(tmp_path):
    rc = re_.main(["--holdings", str(FX / "holdings_test.csv"), "--fx", str(FX / "fx_test.csv"),
                   "--limits", str(FX / "limits_test_approved.json"), "--as-of", "2027-03-01"])
    assert rc == 2
