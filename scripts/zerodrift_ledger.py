"""ZeroDrift hash-chained state ledger, workspace manifest, and chain verifier."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

GENESIS_HASH = "0" * 64


def canonical_json(obj: Any) -> str:
    """Serialize JSON with sorted keys and compact separators for stable hashing."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    """Return lowercase SHA-256 hex digest of UTF-8 text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def atomic_write_json(path: Path, payload: Any) -> None:
    """Write JSON atomically via temp file + fsync + replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def compute_workspace_hash(workspace: Path) -> str:
    """Compute a deterministic SHA-256 digest over workspace files (excluding .git and .zerodrift)."""
    entries: list[str] = []
    for item in sorted(workspace.rglob("*")):
        if not item.is_file():
            continue
        rel = item.relative_to(workspace).as_posix()
        if rel.startswith(".git/") or rel.startswith(".zerodrift/") or rel == ".git" or rel == ".zerodrift":
            continue
        file_digest = hashlib.sha256(item.read_bytes()).hexdigest()
        entries.append(f"{rel}:{file_digest}")
    return sha256_text("\n".join(entries))


def init_run(workspace: Path, run_id: str, objective: str) -> Path:
    """Initialize .zerodrift/ ledger and event log; refuse to overwrite an active run."""
    zd_dir = workspace / ".zerodrift"
    ledger_path = zd_dir / "ledger.json"
    if ledger_path.exists():
        raise FileExistsError(f"Active ZeroDrift ledger already exists at {ledger_path}")

    (zd_dir / "checkpoints").mkdir(parents=True, exist_ok=True)
    (zd_dir / "evidence").mkdir(parents=True, exist_ok=True)

    baseline_hash = compute_workspace_hash(workspace)
    ledger = {
        "ledger_version": "1.0.0",
        "run_id": run_id,
        "objective_hash": sha256_text(objective),
        "status": "ACTIVE",
        "sequence": 0,
        "baseline_hash": baseline_hash,
        "last_committed_action": None,
        "invariants": [],
        "artifacts": [],
        "actions": [],
    }
    atomic_write_json(ledger_path, ledger)
    atomic_write_json(zd_dir / "events.json", [])
    return zd_dir


def record_action(
    workspace: Path,
    action_id: str,
    event_type: str,
    pre_hash: str,
    post_hash: str,
    verdict: str,
    evidence_sha256: str,
) -> dict[str, Any]:
    """Append a hash-chained event and update ledger.json atomically."""
    if verdict not in ("PASS", "FAIL", "INCONCLUSIVE"):
        raise ValueError(f"Invalid verdict: {verdict!r}")

    zd_dir = workspace / ".zerodrift"
    ledger_path = zd_dir / "ledger.json"
    events_path = zd_dir / "events.json"
    if not ledger_path.exists() or not events_path.exists():
        raise FileNotFoundError("ZeroDrift run not initialized; run 'init' first.")

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    events: list[dict[str, Any]] = json.loads(events_path.read_text(encoding="utf-8"))

    prev_hash = sha256_text(canonical_json(events[-1])) if events else GENESIS_HASH
    seq = len(events) + 1
    event = {
        "run_id": ledger["run_id"],
        "sequence": seq,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "event_type": event_type,
        "action_id": action_id,
        "pre_hash": pre_hash,
        "post_hash": post_hash,
        "verdict": verdict,
        "evidence_sha256": evidence_sha256,
        "previous_event_hash": prev_hash,
    }
    events.append(event)
    atomic_write_json(events_path, events)

    ledger["sequence"] = seq
    if verdict == "PASS":
        ledger["last_committed_action"] = action_id
    else:
        ledger["status"] = "BLOCKED"
    ledger["actions"].append(
        {
            "action_id": action_id,
            "sequence": seq,
            "pre_hash": pre_hash,
            "post_hash": post_hash,
            "verdict": verdict,
        }
    )
    atomic_write_json(ledger_path, ledger)
    return event


def verify_chain(workspace: Path) -> tuple[bool, list[str]]:
    """Verify monotonic sequence numbers and SHA-256 hash chain in events.json."""
    zd_dir = workspace / ".zerodrift"
    ledger_path = zd_dir / "ledger.json"
    events_path = zd_dir / "events.json"
    if not ledger_path.exists() or not events_path.exists():
        return False, ["missing .zerodrift/ledger.json or events.json"]

    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    events = json.loads(events_path.read_text(encoding="utf-8"))
    errors: list[str] = []

    expected_prev = GENESIS_HASH
    for idx, ev in enumerate(events, 1):
        if ev.get("sequence") != idx:
            errors.append(f"event {idx}: expected sequence {idx}, got {ev.get('sequence')}")
        if ev.get("run_id") != ledger.get("run_id"):
            errors.append(f"event {idx}: run_id mismatch")
        if ev.get("previous_event_hash") != expected_prev:
            errors.append(f"event {idx}: previous_event_hash mismatch")
        expected_prev = sha256_text(canonical_json(ev))

    if ledger.get("sequence") != len(events):
        errors.append(f"ledger sequence {ledger.get('sequence')} != len(events) {len(events)}")

    return len(errors) == 0, errors


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="ZeroDrift hash-chained ledger CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize .zerodrift/ in a workspace.")
    p_init.add_argument("--workspace", default=".", help="Workspace directory.")
    p_init.add_argument("--run-id", required=True, help="Unique run identifier.")
    p_init.add_argument("--objective", required=True, help="Run objective text.")

    p_snap = sub.add_parser("snapshot", help="Compute workspace SHA-256 hash.")
    p_snap.add_argument("--workspace", default=".", help="Workspace directory.")

    p_rec = sub.add_parser("record", help="Record an atomic action event.")
    p_rec.add_argument("--workspace", default=".", help="Workspace directory.")
    p_rec.add_argument("--action-id", required=True)
    p_rec.add_argument("--event-type", default="ACTION_COMMIT")
    p_rec.add_argument("--pre-hash", required=True)
    p_rec.add_argument("--post-hash", required=True)
    p_rec.add_argument("--verdict", required=True, choices=["PASS", "FAIL", "INCONCLUSIVE"])
    p_rec.add_argument("--evidence-sha256", required=True)

    p_ver = sub.add_parser("verify", help="Verify event hash chain and ledger.")
    p_ver.add_argument("--workspace", default=".", help="Workspace directory.")

    args = parser.parse_args(argv)
    ws = Path(args.workspace).resolve()

    if args.cmd == "init":
        try:
            zd = init_run(ws, args.run_id, args.objective)
            print(f"INITIALIZED: {zd}")
            return 0
        except FileExistsError as exc:
            print(f"error: {exc}")
            return 1

    if args.cmd == "snapshot":
        print(compute_workspace_hash(ws))
        return 0

    if args.cmd == "record":
        ev = record_action(
            ws,
            args.action_id,
            args.event_type,
            args.pre_hash,
            args.post_hash,
            args.verdict,
            args.evidence_sha256,
        )
        print(f"RECORDED seq={ev['sequence']} action={ev['action_id']} verdict={ev['verdict']}")
        return 0

    if args.cmd == "verify":
        ok, errs = verify_chain(ws)
        if ok:
            print("VERIFY PASS: ledger and event hash chain valid")
            return 0
        print(f"VERIFY FAIL: {len(errs)} error(s)")
        for e in errs:
            print(f"  - {e}")
        return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
