"""Unit tests for ZeroDrift hash-chained ledger and workspace manifest."""

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import zerodrift_ledger as zd


def test_init_refuses_overwrite(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("print('hi')\n", encoding="utf-8")
    zd.init_run(tmp_path, "run-001", "Upgrade dependencies")
    with pytest.raises(FileExistsError):
        zd.init_run(tmp_path, "run-002", "Duplicate")


def test_hash_chain_record_and_verify(tmp_path: Path) -> None:
    target = tmp_path / "service.txt"
    target.write_text("v1\n", encoding="utf-8")
    zd.init_run(tmp_path, "run-001", "Migrate service")

    pre = zd.compute_workspace_hash(tmp_path)
    target.write_text("v2\n", encoding="utf-8")
    post = zd.compute_workspace_hash(tmp_path)
    assert pre != post

    ev1 = zd.record_action(tmp_path, "ACT-001", "ACTION_COMMIT", pre, post, "PASS", zd.sha256_text("ok"))
    ev2 = zd.record_action(tmp_path, "ACT-002", "CHECKPOINT", post, post, "PASS", zd.sha256_text("cp"))
    assert ev1["sequence"] == 1
    assert ev2["sequence"] == 2

    ok, errs = zd.verify_chain(tmp_path)
    assert ok is True
    assert errs == []


def test_tampered_event_detected_by_verify(tmp_path: Path) -> None:
    (tmp_path / "file.txt").write_text("a\n", encoding="utf-8")
    zd.init_run(tmp_path, "run-001", "Test tamper")
    h = zd.compute_workspace_hash(tmp_path)
    zd.record_action(tmp_path, "ACT-001", "ACTION_COMMIT", h, h, "PASS", zd.sha256_text("1"))
    zd.record_action(tmp_path, "ACT-002", "ACTION_COMMIT", h, h, "PASS", zd.sha256_text("2"))

    events_path = tmp_path / ".zerodrift" / "events.json"
    events = json.loads(events_path.read_text(encoding="utf-8"))
    events[0]["action_id"] = "TAMPERED"
    events_path.write_text(json.dumps(events), encoding="utf-8")

    ok, errs = zd.verify_chain(tmp_path)
    assert ok is False
    assert any("previous_event_hash mismatch" in e for e in errs)
