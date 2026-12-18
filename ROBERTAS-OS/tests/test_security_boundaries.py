"""Leidimų ribų testai: darbo erdvėje negali būti paslapčių ar Z2/Z4 duomenų failų."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECRET_PATTERNS = [r"sk-ant-[A-Za-z0-9]", r"sk-[A-Za-z0-9]{20,}", r"AKIA[0-9A-Z]{16}", r"ghp_[A-Za-z0-9]{20,}",
                   r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\bLT\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\b"]
FORBIDDEN_NAMES = re.compile(r"(statement|išrašas|israsas|account_statement|holdings(?!_test)|asmens_kodas|credentials|\.env$|password)", re.I)


def _files():
    return [p for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]


def test_no_secrets_or_iban_in_workspace():
    me = Path(__file__).resolve()
    for p in _files():
        if p.resolve() == me or p.suffix.lower() not in {".md", ".py", ".json", ".csv", ".jsonl", ".txt", ".yaml"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            assert not re.search(pat, txt), f"Galima paslaptis/IBAN faile {p.relative_to(ROOT)}"


def test_no_financial_statements_in_shared_workspace():
    bad = [str(p.relative_to(ROOT)) for p in _files() if FORBIDDEN_NAMES.search(p.name) and "tests" not in p.parts]
    assert not bad, f"Z2 duomenys neturi būti bendroje darbo erdvėje: {bad}"


def test_all_ips_limits_in_template_unapproved():
    import json
    d = json.loads((ROOT / "06_INVESTMENTS/ips_limits.template.json").read_text(encoding="utf-8"))
    assert all(r["approved"] is False for r in d["rules"])


def _z2_needles():
    """Tikslios asmeninės sumos iš snapshot (S-014 variantas 1, 2026-11-22)."""
    import json
    snap = json.loads((ROOT / "06_INVESTMENTS/snapshots/2026-11-22.json").read_text(encoding="utf-8"))
    vals = [a["reported_total"] for a in snap["accounts"]] + [c["value"] for c in snap["cash"]]
    out = set()
    for v in vals:
        if float(v).is_integer() and v % 100 == 0:
            continue  # apvalūs skaičiai per daug bendri
        whole = f"{int(v):d}"
        out |= {f"{v:.2f}", f"{v:.2f}".replace(".", ","), f"{int(v):,}".replace(",", " ") + ",", whole[:-3] + " " + whole[-3:] + ","}
    return out


Z2_ALLOWED = ("06_INVESTMENTS/", "dashboard/data.json", "dashboard/index.html")


def test_exact_z2_amounts_only_in_allowed_places():
    needles = _z2_needles()
    me = Path(__file__).resolve()
    bad = []
    for p in _files():
        rel = p.relative_to(ROOT).as_posix()
        if p.resolve() == me or rel.startswith(Z2_ALLOWED) or p.suffix.lower() not in {".md", ".py", ".json", ".csv", ".jsonl", ".txt", ".html"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        hit = [n for n in needles if n in txt]
        if hit:
            bad.append(rel)
    assert not bad, f"Tikslios Z2 sumos už 06_INVESTMENTS/ ir dashboardo: {bad}"
