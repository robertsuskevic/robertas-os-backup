"""ROBERTAS OS Command Center: statinio dashboardo generatorius.

Skaito TIK esamus darbo erdvės failus (run_log, findings, schedules, registrus,
ataskaitas) ir sugeneruoja vieną savarankišką `dashboard/index.html`.
Jokios duomenų bazės, jokių rankinių duomenų, jokių išorinių užklausų.
Z2 (portfelio kiekiai, sumos) čia neskaitomi ir nerodomi.

Paleidimas (iš ROBERTAS-OS katalogo):
    python3 dashboard/build_dashboard.py            # su testų patikra
    python3 dashboard/build_dashboard.py --no-tests # greičiau
    python3 dashboard/build_dashboard.py --no-tests --source W1_EXECUTIVE_BRIEF  # iš suplanuoto paleidimo

Patikimumas: index.html rašomas atomiškai. Jei atnaujinimas nepavyksta, paliekami
paskutiniai patikimi duomenys, o puslapyje parodoma klaida (būsenos blokas).
Kiekvienas bandymas įrašomas į dashboard/refresh_log.jsonl.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "dashboard" / "index.html"
TEMPLATE = ROOT / "dashboard" / "template.html"
SHORTCUT = ROOT.parent / "ROBERTAS_OS_Command_Center.html"
DATA_JSON = ROOT / "dashboard" / "data.json"
APP_HTML = ROOT / "dashboard" / "command_center_app.html"


# ---------- skaitymas ----------
def read(rel: str) -> str:
    p = ROOT / rel
    return p.read_text(encoding="utf-8") if p.exists() else ""


def read_jsonl(rel: str) -> list[dict]:
    out = []
    for line in read(rel).splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"_corrupt": line[:120]})
    return out


def read_json(rel: str) -> dict:
    try:
        return json.loads(read(rel) or "{}")
    except json.JSONDecodeError:
        return {"_corrupt": True}


def md_tables(text: str) -> list[dict]:
    """Grąžina [{heading, rows:[{col: val}]}] visoms Markdown lentelėms."""
    tables, heading, lines = [], "", text.splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            heading = ln.lstrip("#").strip()
        if ln.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:\-|]+\|\s*$", lines[i + 1]):
            cols = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows, j = [], i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                if any(cells):
                    rows.append(dict(zip(cols, cells + [""] * (len(cols) - len(cells)))))
                j += 1
            tables.append({"heading": heading, "cols": cols, "rows": rows})
            i = j
            continue
        i += 1
    return tables


def first_table(text: str, heading_contains: str = "") -> dict:
    for t in md_tables(text):
        if heading_contains.lower() in t["heading"].lower():
            return t
    return {"heading": "", "cols": [], "rows": []}


# ---------- saugus Markdown → HTML (ataskaitų tekstas yra duomenys) ----------
TAG_CLASS = {"F": "t-f", "V": "t-v", "P": "t-p", "Į": "t-i", "A": "t-a", "R": "t-r", "N": "t-n",
             "P1": "p1", "P2": "p2", "P3": "p3"}


def md_inline(s: str) -> str:
    s = html.escape(s, quote=True)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)",
               lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener noreferrer">{m.group(1)}</a>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[(F|V|P|Į|A|R|N|P1|P2|P3)\]", lambda m: f'<span class="tag {TAG_CLASS[m.group(1)]}">{m.group(1)}</span>', s)
    return s


def md_block(text: str) -> str:
    paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    return "".join("<p>" + "<br>".join(md_inline(l) for l in p.splitlines()) + "</p>" for p in paras)


def latest_report(kind: str) -> dict | None:
    d = ROOT / "reports" / kind
    files = sorted(d.glob("*.md")) if d.exists() else []
    if not files:
        return None
    f = files[-1]
    txt = f.read_text(encoding="utf-8")
    lines = []  # vienos eilutės įžvalgoms pirmame ekrane: paprastas tekstas, be antraščių
    for ln in txt.splitlines():
        t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", ln.strip()).lstrip("-* ").replace("**", "").replace("`", "").strip()
        if t and not ln.lstrip().startswith("#") and not t.startswith("|"):
            lines.append(t[:240])
        if len(lines) >= 40:
            break
    return {"date": f.stem, "file": f"reports/{kind}/{f.name}", "count": len(files), "html": md_block(txt), "lines": lines}


# ---------- testai ----------
def run_tests() -> dict:
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"],
                           cwd=ROOT, capture_output=True, text=True, timeout=180)
        tail = (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]
        passed = int(m.group(1)) if (m := re.search(r"(\d+) passed", tail[0])) else 0
        failed = int(m.group(1)) if (m := re.search(r"(\d+) (failed|error)", tail[0])) else 0
        return {"ok": r.returncode == 0, "passed": passed, "failed": failed, "summary": tail[0][:160],
                "ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    except Exception as e:  # noqa: BLE001
        return {"ok": False, "passed": 0, "failed": 0, "summary": f"Testų paleisti nepavyko: {e}"[:160],
                "ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def last_tests() -> dict | None:
    """Be --tests paliekamas paskutinis žinomas testų rezultatas (su ran_at), o ne „nepaleista“."""
    try:
        prev = json.loads(DATA_JSON.read_text(encoding="utf-8"))
        return (prev.get("data") or prev).get("tests")
    except Exception:  # noqa: BLE001
        return None


# ---------- duomenų modelis ----------
def parse_goals(text: str) -> list[dict]:
    goals = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        lines = block.strip().splitlines()
        head = lines[0].strip()
        num, _, title = head.partition("·")
        g = {"num": num.strip(), "title": title.strip() or head}
        for ln in lines[1:]:
            m = re.match(r"-\s*([^:]+):\s*(.*)", ln.strip())
            if m:
                g[m.group(1).strip()] = m.group(2).strip()
        g["automations"] = [x.strip() for x in g.get("Automatizacijos", "").split(",") if x.strip() and x.strip() != "–"]
        g["domains"] = [x.strip() for x in g.get("Radar sritys", "").split(",") if x.strip()]
        g["areas"] = [x.strip() for x in g.get("Kryptys", "").split(";") if x.strip()]
        g["docs"] = []
        for part in g.get("Dokumentai", "").split(" ; "):
            name, _, url = part.partition("|")
            if url.strip().startswith("https://"):
                g["docs"].append({"name": name.strip(), "url": url.strip()})
        goals.append(g)
    return goals


def portfolio_data() -> dict | None:
    """Naujausias finansinis snapshot'as per robertas_os.portfolio (kodas skaičiuoja, ne LLM)."""
    snaps = sorted((ROOT / "06_INVESTMENTS" / "snapshots").glob("*.json"))
    if not snaps:
        return None
    try:
        sys.path.insert(0, str(ROOT / "src"))
        from robertas_os.portfolio import build, load
        prof = load(ROOT / "06_INVESTMENTS/instrument_profiles.json")["profiles"]
        fi_p = ROOT / "06_INVESTMENTS/fi_config.template.json"
        fi = load(fi_p) if fi_p.exists() else None
        prev = build(load(snaps[-2]), prof, fi) if len(snaps) > 1 else None
        dec_p, ips_p = ROOT / "06_INVESTMENTS/decisions_state.json", ROOT / "06_INVESTMENTS/ips_variants.json"
        dec = load(dec_p) if dec_p.exists() else None
        ips = load(ips_p) if ips_p.exists() else None
        upd_p = ROOT / "06_INVESTMENTS/account_updates.json"
        upd_all = load(upd_p) if upd_p.exists() else {}
        res = build(load(snaps[-1]), prof, fi, prev, dec, ips, upd_all)
        res["ips_variants"] = ips
        res["decisions_state"] = dec
        res["snapshot_count"] = len(snaps)
        res["decisions"] = read_json("06_INVESTMENTS/decisions.json")
        from robertas_os.invest_view import build_view
        mv_p, st_p = ROOT / "06_INVESTMENTS/market_moves.json", ROOT / "06_INVESTMENTS/agent_state.json"
        res["view"] = build_view(res, upd_all.get("updates", []), res["decisions"],
                                 profiles=prof, moves=load(mv_p) if mv_p.exists() else None,
                                 agent_state=load(st_p) if st_p.exists() else None, ds=dec)
        return res
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"[:300], "snapshot_file": snaps[-1].name}


def is_vfa(row: dict) -> bool:
    return any("VFA" in str(v).upper() for k, v in row.items() if k.lower() in {"sritis", "domain", "area"})


def build_data(with_tests: bool = True) -> dict:
    sched = read_json("07_AUTOMATIONS/schedules.json").get("workflows", {})
    reg = {r.get("ID", ""): r for r in first_table(read("01_BUSENA.md"), "Workflow")["rows"]}  # 2026-12-18: 02 → 01_BUSENA
    runs = [r for r in read_jsonl("08_EVALUATIONS/run_log.jsonl") if "_corrupt" not in r]
    corrupt_runs = sum(1 for r in read_jsonl("08_EVALUATIONS/run_log.jsonl") if "_corrupt" in r)
    for r in runs:
        r["is_test"] = str(r.get("note", "")).upper().startswith("TEST")

    workflows = []
    for wid, cfg in sched.items():
        short = wid.split("_")[0]
        workflows.append({
            "id": wid, "short": short, "name": reg.get(short, {}).get("Pavadinimas", wid),
            "cron": cfg.get("cron_vilnius", ""), "enabled": bool(cfg.get("enabled")),
            "status_doc": cfg.get("status", ""), "max_gap_hours": cfg.get("max_gap_hours", 0),
            "pilot_start": cfg.get("pilot_start"), "has_task": bool(cfg.get("scheduled_task_id")),
            "note": cfg.get("note", ""), "output": reg.get(short, {}).get("Išvestis", ""),
        })

    findings = [f for f in read_jsonl("08_EVALUATIONS/findings.jsonl") if "_corrupt" not in f]
    for f in findings:
        f["zone"] = "VFA" if f.get("domain") == "VFA" else "PERSONAL"

    exec_dir = "01_EXECUTIVE_OFFICE/"
    pr_text = read(exec_dir + "priorities.md")
    week = (m.group(1).strip() if (m := re.search(r"Savaitė:\s*(.+)", pr_text)) else "")
    tasks = first_table(read(exec_dir + "tasks.md"))["rows"]
    delegation = first_table(read(exec_dir + "delegation.md"))["rows"]
    decisions = first_table(read(exec_dir + "decision_journal.md"))["rows"]
    for coll in (tasks, delegation, decisions):
        for r in coll:
            r["_zone"] = "VFA" if is_vfa(r) else "PERSONAL"

    impl = read("01_BUSENA.md")
    wl = read_json("06_INVESTMENTS/watchlist.json")
    ips = read_json("06_INVESTMENTS/ips_limits.template.json")
    rules = ips.get("rules", [])
    approved_limits_file = (ROOT / "06_INVESTMENTS/ips_limits.json").exists()

    cost_rows = first_table(read("07_COST_AND_MAINTENANCE.md"), "Kaštai")["rows"]
    next_actions, next_updated = [], ""  # 10_NEXT_ACTIONS.md archyvuotas 2026-12-18

    data = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "workflows": workflows,
        "goals": parse_goals(read("01_EXECUTIVE_OFFICE/goals.md")),
        "registry": [{"id": r.get("ID", ""), "name": r.get("Pavadinimas", ""), "status": r.get("Būsena", ""), "when": r.get("Kada (Vilnius)", "")} for r in reg.values()],
        "runs": runs,
        "corrupt_runs": corrupt_runs,
        "findings": findings,
        "priorities": {"week": week, "rows": first_table(pr_text)["rows"]},
        "tasks": tasks, "delegation": delegation, "decisions": decisions,
        "components": first_table(impl, "Komponentų")["rows"],
        "capabilities": first_table(impl, "Aplinkos")["rows"],
        "opportunities": first_table(read("04_CAREER/opportunity_registry.md"))["rows"],
        "reports": {k: latest_report(k) for k in ("brief", "invest", "radar")},
        "invest": {
            "watchlist_approved": bool(wl.get("approved_by_robertas")),
            "holdings_count": len(wl.get("holdings", []) or []),
            "watchlist_count": len(wl.get("watchlist", []) or []),
            "ips_rules_total": len(rules),
            "ips_rules_approved": sum(1 for r in rules if r.get("approved")) if not approved_limits_file else None,
            "ips_approved_file": approved_limits_file,
            "rules": [{k: r.get(k) for k in ("id", "metric", "op", "threshold", "approved", "action")} for r in rules],
        },
        "costs": cost_rows,
        "artifact_url": read_json("dashboard/artifact.json").get("url"),
        "status_board": read_json("07_AUTOMATIONS/status_board.json"),
        "w1test": {"rows": first_table(read("08_EVALUATIONS/W1_14D_TEST.md"), "Kasdienis")["rows"],
                   "weeks": first_table(read("08_EVALUATIONS/W1_14D_TEST.md"), "Penktadienio")["rows"]},
        "calendar": read_json("01_EXECUTIVE_OFFICE/calendar_week.json"),
        "library": read_json("05_FOOTBALL/skaitykla.json"),  # trenerio skaitykla (02 First Team, W14)
        "portfolio": portfolio_data(),
        "next_actions": {"updated": next_updated, "rows": next_actions},
        "tests": run_tests() if with_tests else last_tests(),
    }
    data["goals_live"], data["_task_hist_append"] = goals_live_data(data)
    data["radar"] = radar_data(findings)
    return data


def radar_data(findings: list[dict]) -> dict:
    """Radar suvestinė (src/robertas_os/radar.py): rinkų šiluma, terminai, dėmesio eilė."""
    sys.path.insert(0, str(ROOT / "src"))
    from robertas_os import radar
    import zoneinfo
    return radar.build(findings, datetime.now(zoneinfo.ZoneInfo("Europe/Vilnius")).date())


TASK_HIST = ROOT / "dashboard" / "task_history.jsonl"


def try_list() -> list[str]:
    """„🌿 Noriu išbandyti“ (idejos_ir_saviugda.md): tik pavadinimai, be pastabų."""
    txt = read("01_EXECUTIVE_OFFICE/idejos_ir_saviugda.md")
    if "## 🌿 Noriu išbandyti" not in txt:
        return []
    sec = txt.split("## 🌿 Noriu išbandyti", 1)[1].split("\n## ", 1)[0]
    out = []
    for ln in sec.splitlines():
        m = re.match(r"^-\s+(.+?)(?:\s+·\s+.*)?$", ln.strip())
        if m and not m.group(1).startswith("_"):
            out.append(m.group(1).strip()[:60])
    return out


def goals_live_data(data: dict):
    """Tikslų rodikliai (src/robertas_os/goals_live.py). Istoriją papildo tik main(), ne testai."""
    sys.path.insert(0, str(ROOT / "src"))
    from robertas_os import goals_live as gl
    from datetime import date as _date
    import zoneinfo
    today = datetime.now(zoneinfo.ZoneInfo("Europe/Vilnius")).date()
    history = read_jsonl(str(TASK_HIST.relative_to(ROOT)))
    state = gl.task_state(data["tasks"], data["delegation"])
    pending = gl.history_update(history, state, _now())
    hist_all = history + ([pending] if pending else [])
    fr = first_table(read("05_FOOTBALL/vfa_draugiskos_2027.md"))["rows"]
    reviews = read_jsonl("01_EXECUTIVE_OFFICE/goal_reviews.jsonl")
    recs = read_json("01_EXECUTIVE_OFFICE/goal_recommendations.json")
    live = gl.build(data["goals"], data["tasks"], data["delegation"], data["findings"], data.get("portfolio"),
                    data.get("w1test"), fr, reviews, recs, hist_all, today,
                    calendar=data.get("calendar"),
                    try_list=try_list())
    return live, pending


STATUS_RE = re.compile(r'(<script id="status" type="application/json">)(.*?)(</script>)', re.S)
LOG = ROOT / "dashboard" / "refresh_log.jsonl"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def _log(rec: dict) -> None:
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def _history() -> list[dict]:
    if not LOG.exists():
        return []
    out = []
    for l in LOG.read_text(encoding="utf-8").splitlines()[-8:]:
        try:
            out.append(json.loads(l))
        except json.JSONDecodeError:
            pass
    return out


def render(data: dict, status: dict) -> str:
    tpl = TEMPLATE.read_text(encoding="utf-8")
    if "/*__DATA__*/null" not in tpl or "/*__STATUS__*/null" not in tpl:
        raise RuntimeError("template.html neturi duomenų vietų")
    return tpl.replace("/*__DATA__*/null", _js(data)).replace("/*__STATUS__*/null", _js(status))


def render_app() -> str:
    """Claude puslapio versija: be įterptų duomenų, skaito dashboard/data.json per files capability."""
    tpl = TEMPLATE.read_text(encoding="utf-8")
    html_txt = tpl.replace("/*__DATA__*/null", "null").replace("/*__STATUS__*/null", "null")
    # Claude puslapis pats prideda doctype/head/body: paliekame tik <title>, <style> ir turinį
    html_txt = re.sub(r"(?is)<!doctype html>|</?html[^>]*>|</?head>|</?body[^>]*>|<meta[^>]*>", "", html_txt)
    return html_txt.strip() + "\n"


def atomic_write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)  # skaitytojas mato arba seną, arba naują failą, niekada pusinio


def mark_failure(out: Path, source: str, err: str) -> bool:
    """Palieka paskutinius patikimus duomenis, tik pakeičia būsenos bloką klaidos žinute."""
    if not out.exists():
        return False
    html_txt = out.read_text(encoding="utf-8")
    m = STATUS_RE.search(html_txt)
    if not m:
        return False
    try:
        prev = json.loads(m.group(2).replace("<\\/", "</"))
    except json.JSONDecodeError:
        prev = {}
    prev.update({"last_attempt": _now(), "last_attempt_source": source, "last_attempt_ok": False,
                 "error": err[:300], "history": _history()})
    atomic_write(out, html_txt[:m.start(2)] + _js(prev) + html_txt[m.end(2):])
    return True


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-tests", action="store_true")
    ap.add_argument("--source", default="rankinis", help="kas paleido: W1_EXECUTIVE_BRIEF, W4_INVEST_WEEKLY, W5_RADAR, rankinis")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--simulate-failure", action="store_true", help="testui: imituoja duomenų skaitymo klaidą")
    a = ap.parse_args(argv)
    global LOG
    LOG = a.out.parent / "refresh_log.jsonl"  # žurnalas šalia išvesties (testai nerašo į tikrąjį)
    ts = _now()
    try:
        if a.simulate_failure:
            raise RuntimeError("Imituota klaida (testas): nepavyko perskaityti šaltinių")
        data = build_data(with_tests=not a.no_tests)
        hist_add = data.pop("_task_hist_append", None)
        if not data["workflows"]:
            raise RuntimeError("schedules.json tuščias arba sugadintas")
        _log({"ts": ts, "source": a.source, "ok": True})
        status = {"last_ok": ts, "last_ok_source": a.source, "last_attempt": ts, "last_attempt_source": a.source,
                  "last_attempt_ok": True, "error": "", "history": _history()}
        atomic_write(a.out, render(data, status))
        if a.out == OUT:
            atomic_write(APP_HTML, render_app())
            if hist_add:  # darbų būsenų pokyčiai: iš jų skaičiuojama tikslų veikla
                with TASK_HIST.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(hist_add, ensure_ascii=False) + "\n")
        if a.out == OUT:  # gyvam Claude puslapiui: tie patys duomenys kaip JSON
            atomic_write(DATA_JSON, json.dumps({"data": data, "status": status}, ensure_ascii=False))
        print(f"DASHBOARD OK {ts} ({len(data['runs'])} paleidimai, {len(data['findings'])} radiniai)")
        return 0
    except Exception as e:  # noqa: BLE001
        msg = f"{type(e).__name__}: {e}"
        _log({"ts": ts, "source": a.source, "ok": False, "error": msg[:300]})
        kept = mark_failure(a.out, a.source, msg)
        if a.out == OUT:
            try:
                dj = json.loads(DATA_JSON.read_text(encoding="utf-8"))
                dj["status"].update({"last_attempt": ts, "last_attempt_source": a.source, "last_attempt_ok": False, "error": msg[:300], "history": _history()})
                atomic_write(DATA_JSON, json.dumps(dj, ensure_ascii=False))
            except Exception:  # noqa: BLE001
                pass
        print(f"DASHBOARD NEPAVYKO {ts}: {msg}. Paskutiniai duomenys {'išsaugoti' if kept else 'NERASTI'}.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
