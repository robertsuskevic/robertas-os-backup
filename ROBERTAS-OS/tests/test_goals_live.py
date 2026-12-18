from datetime import date

from robertas_os import goals_live as gl

GOALS = [{"num": n} for n in ["01", "02", "03", "04", "05", "06"]]
T = [{"ID": "T-1", "Tikslas": "02", "Būsena": "Atvira", "Terminas": "2027-01-16", "Užduotis": "Draugiškos"},
     {"ID": "T-2", "Tikslas": "01", "Būsena": "Atvira", "Terminas": "–", "Deleguota kam": "Tomas", "Užduotis": "Ataskaitos"}]
DL = [{"Darbas": "Ataskaitos", "Tikslas": "01", "Atsakingas": "Tomas", "Būsena": "Perduota"}]
FR = [{"Data": "2027-01-16", "Varžybos": "A – VFA"}, {"Data": "2027-01-23", "Varžybos": "Laisva, reikia varžovo"}]
TODAY = date(2026, 11, 22)


def run(reviews=None, history=None, w1=None):
    return gl.build(GOALS, T, DL, [], None, w1 or {"rows": []}, FR, reviews or [], {}, history or [], TODAY)


def test_no_fake_values_without_reviews():
    g = run()
    assert g["05"]["indicators"][0]["basis"] == "pending" and g["05"]["indicators"][0]["value"] is None
    assert g["06"]["indicators"][0]["basis"] == "pending"


def test_friendlies_and_milestone_from_real_table():
    g = run()
    i = g["02"]["indicators"][0]
    assert i["display"] == "1/2" and g["02"]["milestone"]["date"] == "2027-01-16"


def test_delegation_not_double_counted():
    assert run()["01"]["indicators"][0]["display"] == "1 iš 1"


def test_review_values_used_and_recommendation_waits_for_three():
    r = [{"date": "2026-11-29", "metrics": {"05.sport_sessions": 3}}]
    g = run(reviews=r)
    assert g["05"]["indicators"][0]["display"] == "3" and g["05"]["indicators"][0]["basis"] == "review"
    rec = g["05"]["recommendation"]
    assert rec["active"] is False and rec["starts"] == "2026-12-13"
    r3 = r + [{"date": "2026-12-06", "metrics": {}}, {"date": "2026-12-13", "metrics": {}}]
    assert run(reviews=r3)["05"]["recommendation"]["active"] is True


def test_history_records_only_changes():
    st = gl.task_state(T, DL)
    base = gl.history_update([], st, "2026-11-22T10:00:00Z")
    assert "baseline" in base
    assert gl.history_update([base], st, "2026-11-22T11:00:00Z") is None
    T2 = [dict(T[0], **{"Būsena": "Atlikta"}), T[1]]
    ch = gl.history_update([base], gl.task_state(T2, DL), "2026-11-23T08:00:00Z")
    assert ch["changes"][0]["id"] == "T-1" and ch["changes"][0]["to"] == "Atlikta"
    act = gl.activity([base, ch], gl.task_state(T2, DL), date(2026, 11, 24))
    assert act["02"]["done_7d"] == 1 and act["02"]["days_since"] == 1


def test_tentative_friendly_not_counted_as_confirmed():
    rows = [{"Data": "2027-01-16", "Varžybos": "A – VFA"}, {"Data": "2027-02-06", "Varžybos": "VFA – FC Elva, preliminariai"},
            {"Data": "2027-02-20", "Varžybos": "Laisva, reikia varžovo"}]
    fr = gl.friendlies(rows, gl.date(2026, 11, 23))
    assert fr["confirmed"] == 1 and fr["tentative"] == 1 and fr["slots"] == 3


def test_personal_card_no_numbers_and_try_list():
    from datetime import date as _d
    from robertas_os import goals_live as gl2
    goals = [{"num": n} for n in ["01", "02", "03", "04", "05", "06"]]
    cal = {"events": [{"date": "2026-12-17", "title": "Sportas"}]}
    g = gl2.build(goals, [], [], [], None, None, [], [], {}, [], _d(2026, 12, 17), personal_habits=6, calendar=cal,
                  try_list=["Kamerinės muzikos vakaras", "Trakų pėsčiųjų takas"])
    assert not any("Sportas" in str(i.get("label")) for i in g["05"]["indicators"])
    assert g["05"]["focus"].startswith("🌿 Noriu išbandyti: ") and "Emocin" not in g["05"]["focus"]
    assert g["06"]["milestone"]["date"] == "2026-12-20"
