from datetime import date
import pytest
from robertas_os import radar, registry as rg

T = date(2026, 11, 24)


def f(**k):
    base = {"domain": "CAREER", "title": "x", "priority": "P3", "recorded_at": "2026-11-22T08:00:00", "fingerprint": k.get("title", "x")}
    base.update(k)
    return base


def test_market_inferred_from_title_and_explicit_wins():
    assert radar.infer_market({"domain": "CAREER", "title": "Ekstraklasa ruduo: 7 klubai"}) == "PL"
    assert radar.infer_market({"domain": "CAREER", "title": "Dinamo Zagreb treneris"}) == "HR"
    assert radar.infer_market({"domain": "CAREER", "title": "LT U21 pozicija"}) == "LT"
    assert radar.infer_market({"domain": "CAREER", "title": "Zagreb", "market": "LV"}) == "LV"
    assert radar.infer_market({"domain": "VFA", "title": "Erasmus+"}) == "LT"
    assert radar.infer_market({"domain": "CAREER", "title": "kažkas"}) == "OTHER"


def test_heat_weights_priority_and_ignores_tests_and_invest():
    out = radar.build([f(title="Virslīga A", priority="P1"), f(title="Virslīga B", priority="P2", fingerprint="b"),
                       f(title="Virslīga C", test_run=True), f(domain="INVEST", title="Virslīga D")], T)
    lv = next(m for m in out["markets"] if m["code"] == "LV")
    assert (lv["signals"], lv["score"], lv["heat"]) == (2, 5, 2)
    assert out["total"] == 2


def test_old_signals_count_but_do_not_heat():
    out = radar.build([f(title="Virslīga", recorded_at="2026-05-01T00:00:00")], T)
    lv = next(m for m in out["markets"] if m["code"] == "LV")
    assert lv["signals"] == 1 and lv["heat"] == 0


def test_secondary_markets_hidden_without_signals():
    codes = [m["code"] for m in radar.build([], T)["markets"]]
    assert "LV" in codes and "HU" not in codes
    codes = [m["code"] for m in radar.build([f(title="Debrecen")], T)["markets"]]
    assert "HU" in codes


def test_deadlines_sorted_and_attention_by_priority():
    out = radar.build([f(title="a", fingerprint="a", deadline="2026-12-10", priority="P2"),
                       f(title="b", fingerprint="b", deadline="2026-11-30", priority="P1"),
                       f(title="c", fingerprint="c", deadline="2026-10-01"),
                       f(title="d", fingerprint="d", priority="P3")], T)
    assert [d["fingerprint"] for d in out["deadlines"]] == ["b", "a"]
    assert out["deadlines"][0]["days_left"] == 6
    assert out["attention"] == ["b", "a"]
    assert out["career_window"] is True


def test_registry_validates_optional_radar_fields(tmp_path):
    ok = {"domain": "CAREER", "title": "t", "source_url": "https://x.org/a", "published": "2026-11-20",
          "relevance": "r", "next_action": "n", "priority": "P2", "market": "HR", "deadline": "2026-12-31",
          "fit": 4, "effort": "maža", "insight": "Trumpai."}
    assert rg.add_finding(tmp_path / "f.jsonl", ok) == "NEW"
    for bad, msg in [({"market": "XX"}, "market"), ({"deadline": "gruodį"}, "deadline"),
                     ({"fit": 9}, "fit"), ({"effort": "daug"}, "effort"), ({"insight": "x" * 300}, "insight")]:
        with pytest.raises(ValueError, match=msg):
            rg.add_finding(tmp_path / "g.jsonl", dict(ok, source_url="https://x.org/" + msg, **bad))


def test_closed_finding_not_in_deadlines_or_attention():
    from datetime import date
    from robertas_os import radar
    f = [{"domain": "CAREER", "title": "x", "priority": "P2", "deadline": "2026-12-15", "fingerprint": "a", "closed": "2026-12-10"},
         {"domain": "CAREER", "title": "y", "priority": "P2", "deadline": "2026-12-16", "fingerprint": "b"}]
    r = radar.build(f, date(2026, 12, 10))
    assert [d["fingerprint"] for d in r["deadlines"]] == ["b"]
    assert r["attention"] == ["b"]


def test_attention_drops_expired_duplicates_linked_and_stale():
    from datetime import date as _d
    base = {"domain": "VFA", "priority": "P2", "recorded_at": "2026-12-10T00:00:00"}
    fs = [{**base, "fingerprint": "a", "deadline": "2026-12-15"},            # terminas praėjo
          {**base, "fingerprint": "b", "duplicate_of": "c", "deadline": "2027-02-11"},
          {**base, "fingerprint": "c", "deadline": "2027-02-11", "task": "T-058"},  # sprendimas darbų sąraše
          {**base, "fingerprint": "d", "recorded_at": "2026-10-01T00:00:00"},       # >45 d. be termino
          {**base, "fingerprint": "e", "deadline": "2027-01-20"}]
    r = radar.build(fs, _d(2026, 12, 17))
    assert r["attention"] == ["e"]
    assert "b" not in r["enriched"] and r["total"] == 4
