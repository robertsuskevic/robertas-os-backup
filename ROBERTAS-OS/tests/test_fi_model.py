import json
from pathlib import Path
import pytest
from robertas_os import fi_model as fi

ROOT = Path(__file__).resolve().parents[1]


def test_real_return_formula():
    assert fi.real_return(0.06, 0.0, 0.0, 0.02) == pytest.approx(1.06 / 1.02 - 1)


def test_matches_audit_calculation():
    # Audito _calculations/fi_scenarios.py: 50k, 4 %, 12k/m., 10 m. -> ~218k; ~29 m. iki 750k
    assert fi.project(50000, 12000, 0.04, 10)[-1] == pytest.approx(218090, abs=5)
    assert fi.years_to_target(50000, 12000, 0.04, 750000) == 29


def test_receivables_weighted_by_probability():
    with_rec = fi.project(0, 0, 0.0, 3, [{"amount": 10000, "probability": 0.5, "expected_year_offset": 2}])
    assert with_rec == [0, 5000, 5000]


def test_target_capital():
    assert fi.target_capital(30000, 0.035) == pytest.approx(857142.857, abs=0.01)


def test_template_runs_and_is_marked_unverified():
    cfg = json.loads((ROOT / "06_INVESTMENTS/fi_config.template.json").read_text(encoding="utf-8"))
    res = fi.run(cfg)
    assert res["status"].startswith("NEPATIKRINTA")
    vals = [s["value_at_horizon"] for s in res["scenarios"]]
    assert vals == sorted(vals)  # konservatyvus < bazinis < palankus


def test_gross_up_taxes_only_gain_share():
    assert fi.gross_up(92500, 0.15, 0.5) == pytest.approx(100000)


def test_requirements_matrix_ordering_and_values():
    cfg = json.loads((ROOT / "06_INVESTMENTS/fi_config.template.json").read_text(encoding="utf-8"))
    rows = fi.requirements_matrix(cfg)
    assert len(rows) == 3 * 3 * 3
    get = lambda m, t, w: next(r["required_liquid_capital"] for r in rows
                               if r["lifestyle_net_month"] == m and r["fi_type"] == t and r["withdrawal_rate"] == w)
    # [€] × 1,1 × 12 / 0,925 / 0,04 ≈ [€] mln.
    assert get(6000, "full", 0.04) == pytest.approx(6000 * 1.1 * 12 / 0.925 / 0.04, abs=1000)
    assert get(6000, "full", 0.03) > get(6000, "full", 0.04)       # mažesnė išėmimo norma → daugiau kapitalo
    assert get(10000, "full", 0.04) > get(6000, "full", 0.04)
    assert get(6000, "partial", 0.04) < get(6000, "full", 0.04)    # profesinės pajamos mažina poreikį
