import importlib.util
import zipfile
from datetime import date
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("bk", Path(__file__).resolve().parents[1] / "tools" / "backup.py")
bk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bk)


def _ws(tmp_path):
    root = tmp_path / "ROBERTAS-OS"
    (root / "01_EXECUTIVE_OFFICE").mkdir(parents=True)
    (root / "01_EXECUTIVE_OFFICE" / "tasks.md").write_text("a", encoding="utf-8")
    (root / "doc.pdf").write_bytes(b"%PDF")
    (root / "__pycache__").mkdir()
    (root / "__pycache__" / "x.pyc").write_bytes(b"x")
    return root, tmp_path / "backups"


def test_daily_text_only_monthly_full_and_manifest(tmp_path):
    root, dest = _ws(tmp_path)
    r = bk.run(root, dest, date(2026, 12, 17))
    daily = zipfile.ZipFile(dest / "daily" / "ros_2026-12-17.zip").namelist()
    full = zipfile.ZipFile(dest / "monthly" / "ros_full_2026-12.zip").namelist()
    assert "ROBERTAS-OS/01_EXECUTIVE_OFFICE/tasks.md" in daily
    assert not any(n.endswith(".pdf") or "__pycache__" in n for n in daily)
    assert "ROBERTAS-OS/doc.pdf" in full and not any("__pycache__" in n for n in full)
    assert (dest / "manifests" / "2026-12-17.json").exists()
    assert r["changes"]["added"] == 2


def test_change_detection_history_and_prune(tmp_path):
    root, dest = _ws(tmp_path)
    for i in range(16):
        if i == 5:
            (root / "01_EXECUTIVE_OFFICE" / "tasks.md").write_text("b", encoding="utf-8")
        r = bk.run(root, dest, date(2026, 12, 1 + i))
    assert len(list((dest / "daily").glob("*.zip"))) == 14
    assert len(list((dest / "weekly").glob("*.zip"))) == 3  # 12-01, 12-08, 12-15
    assert r["changes"] == {"added": 0, "changed": 0, "removed": 0}
    h = bk.history(dest, "tasks.md")
    assert h == ["2026-12-01: yra", "2026-12-06: pakeistas"]


def test_status_flags_stale_backup(tmp_path):
    root, dest = _ws(tmp_path)
    bk.run(root, dest, date(2026, 12, 1))
    assert bk.status(dest, date(2026, 12, 3))["ok"] is True
    assert bk.status(dest, date(2026, 12, 10))["ok"] is False


def test_restore_never_into_workspace(tmp_path):
    root, dest = _ws(tmp_path)
    bk.run(root, dest, date(2026, 12, 1))
    z = dest / "daily" / "ros_2026-12-01.zip"
    out = bk.restore(z, "01_EXECUTIVE_OFFICE/tasks.md", tmp_path / "atkurta")
    assert out.read_text(encoding="utf-8") == "a"
    with pytest.raises(SystemExit):
        bk.restore(z, "01_EXECUTIVE_OFFICE/tasks.md", bk.ROOT / "x")
