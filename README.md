# ZeroDrift — Long-Horizon Execution Controller

Execute 50+ step engineering workflows with a hash-chained state ledger, atomic checkpoints, invariant gates, and deterministic rollback.

- **Agensi:** https://agensi.io/skills/zerodrift-long-horizon-agent-execution-controller — **Free** (was $49, made free 30 Nov 2026)
- **Version:** 1.1 live on Agensi; v1.2 update pending review (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)

## Project Overview

Long, multi-step engineering workflows — cross-service dependency upgrades, migrations, and large refactors — fail when local edits silently violate earlier assumptions. ZeroDrift enforces execution integrity with:

1. **A deterministic state protocol (`SKILL.md`)** covering dependency DAGs, invariant gates, adversarial review, and rollback verification.
2. **A dependency-free Python ledger CLI (`scripts/zerodrift_ledger.py`)** that initializes `.zerodrift/`, computes canonical SHA-256 workspace manifests, appends hash-chained events via atomic temp-file writes (`fsync` + `os.replace`), and verifies chain integrity.

## Key Features

- **Hash-chained event ledger** — every action appends an event linked via `previous_event_hash` (SHA-256 over canonical JSON).
- **Atomic persistence** — writes to a temporary file, flushes/fsyncs, and atomically replaces `ledger.json` and `events.json`.
- **Workspace SHA-256 manifest** — computes deterministic workspace hashes excluding `.git/` and `.zerodrift/`.
- **Overwrite protection** — `init` refuses to overwrite an active `.zerodrift/ledger.json`.
- **Tamper detection** — `verify` validates monotonic sequence numbers, `run_id` consistency, and every SHA-256 link in the event chain.
- **Automated unit tests** — `pytest` suite (`tests/test_zerodrift_ledger.py`) verifying initialization guards, hash-chain recording, and tamper detection.

## Architecture

```mermaid
flowchart TD
    A["Clean Baseline Workspace"] --> B["zerodrift_ledger.py init"]
    B --> C["Capture Pre-State SHA-256"]
    C --> D["Execute Single Bounded Action"]
    D --> E["Capture Post-State SHA-256 & Run Invariants"]
    E -->|PASS| F["Append Hash-Chained Event (fsync + replace)"]
    E -->|FAIL / INCONCLUSIVE| G["Rollback to Last Verified Checkpoint"]
    F --> H["zerodrift_ledger.py verify"]
```

## Ledger & Checkpoint Preview

```text
+----------------------------------------------------------------------------+
| ZeroDrift Execution Ledger — run_id: upgrade-2026-11-30                    |
+----------------------------------------------------------------------------+
| Step Range | Checkpoint | Drift Check                           | Status   |
+------------+------------+---------------------------------------+----------+
| 1-10       | CP-10      | Workspace matches plan, 0 unplanned   | PASS     |
| 11-20      | CP-20      | Service A upgraded, tests green       | PASS     |
| 21-30      | CP-30      | Unexpected config edit reverted       | PASS*    |
| 31-40      | CP-40      | Context reset, ledger reloaded        | PASS     |
| 41-50      | CP-50      | Final invariant gate & matrix green   | COMPLETE |
+----------------------------------------------------------------------------+
| Chain Verification: VERIFY PASS: ledger and event hash chain valid         |
+----------------------------------------------------------------------------+
```

## Repository Structure

```text
zerodrift-long-horizon-agent-execution-controller/
├── SKILL.md                    # Execution controller protocol & verdict rules
├── README.md                   # Documentation, architecture, and CLI usage
├── LICENSE                     # MIT License
├── CHANGELOG.md                # Version history
├── .gitignore                  # Git ignores
├── scripts/
│   └── zerodrift_ledger.py     # Hash-chained ledger, snapshot & verifier CLI
├── tests/
│   └── test_zerodrift_ledger.py # Pytest unit tests
├── examples/
│   └── sample-output.md        # Worked 60-step example output
└── assets/
    ├── proof-5-seven-free.png  # Agensi Free listing screenshot
    └── proof-4-counts.png      # Agensi catalog counts screenshot
```

## Installation and Configuration

Python 3.10+ is required for the ledger CLI and test suite. No third-party runtime dependencies or API keys are needed.

```bash
git clone https://github.com/VIKRAM-1318/zerodrift-long-horizon-agent-execution-controller.git
cd zerodrift-long-horizon-agent-execution-controller
```

To run the unit tests, install `pytest`:

```bash
python -m pip install pytest
```

## Usage

```bash
# 1. Initialize .zerodrift/ in a workspace
python scripts/zerodrift_ledger.py init --workspace . --run-id run-001 --objective "Upgrade services"

# 2. Compute workspace SHA-256 snapshot
python scripts/zerodrift_ledger.py snapshot --workspace .

# 3. Record an atomic action event
python scripts/zerodrift_ledger.py record --workspace . \
  --action-id ACT-001 --pre-hash <pre> --post-hash <post> \
  --verdict PASS --evidence-sha256 <ev_hash>

# 4. Verify the entire event hash chain
python scripts/zerodrift_ledger.py verify --workspace .
```

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

![Agensi counts proof: 38 skills, exactly 19 free / 19 paid](assets/proof-4-counts.png)

## Testing

```bash
python -m py_compile scripts/zerodrift_ledger.py tests/test_zerodrift_ledger.py
python -m pytest -v
```

## Security & Limitations

- Never store secrets, credentials, or raw personal data in `.zerodrift/` logs or evidence files.
- Never run a blind `git reset --hard` on a user workspace; verify rollback against the checkpoint hash.
- The protocol improves execution integrity and auditability; it does not formally prove arbitrary code defect-free.

## License

MIT — see [LICENSE](LICENSE).
