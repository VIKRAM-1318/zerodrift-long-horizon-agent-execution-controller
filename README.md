# ZeroDrift — Long-Horizon Agent Execution Controller

Run a 50-step engineering job with an AI agent and know, at every step, exactly what changed — and roll back cleanly when it drifts.

- **Agensi:** https://agensi.io/skills/zerodrift-long-horizon-agent-execution-controller — **Free** (was $49, made free 30 Nov 2026)
- **Version:** 1.1 live on Agensi; v1.2 update pending review (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

## Project Overview

Long, multi-step agent workflows — dependency upgrades across services, migrations, refactors — fail in a specific way: working memory cannot retain every dependency, precondition, exception, and changed assumption across dozens of actions, and models optimize for local continuation, not global consistency. A silent drift in step 23 wrecks step 47, and nobody notices until the end. ZeroDrift is an execution controller for 50+ step engineering jobs: a hash-chained state ledger, atomic checkpoints, invariant gates, and deterministic rollback, so that at every step the run knows what changed, and a drift is caught and reverted before the checkpoint is committed.

## Key Features

- **Hash-chained state ledger** — every action is an append-only event chained to the preceding one; the workspace must always equal the last verified checkpoint plus a known, bounded set of uncommitted changes.
- **Atomic checkpoints** — checkpoints at defined step boundaries, each with a drift check; the run only continues when both pass.
- **Invariant gates** — acceptance criteria and invariants defined before any edit; an action is committed only when its pre-state hash, post-state hash, invariant evidence, and ledger chain all verify.
- **Deterministic rollback** — rollback is proven only when the observed state hash equals the checkpoint hash and all checkpoint invariants pass. Never a blind `git reset --hard`.
- **Context-reset survival** — after a context reset, the ledger is reloaded and the sequence resumes from the last checkpoint.
- **Rule-based verdicts** — PASS / FAIL / INCONCLUSIVE / COMPLETE. If any state is unknown, the verdict is INCONCLUSIVE, never PASS.
- **Drift discipline** — at most three fix cycles per divergence, then BLOCKED and architectural review.

## Architecture

Deterministic state protocol defined in `SKILL.md`:

1. **Trigger check** — invoke for authorized objectives with at least 10 dependent actions spanning multiple files/tools, or that must survive context resets; optimized for 50+ steps. Abort before mutation if scope or authority is ambiguous, no recoverable workspace exists, or destructive/production work lacks explicit approval. (Fewer than 10 independent actions: use a normal checklist.)
2. **Set up `.zerodrift/`** — refuse to overwrite an active run. Create `ledger.json`, `events.json` (append-only), `plan.md`, `checkpoints/`, and `evidence/`. Persist after every atomic action, including failures, via temp file + flush/fsync + atomic rename.
3. **One atomic action at a time** — each action records UTC timestamp, tool identity, command, exit code, evidence path, and hashes. Commit iff: `H(W_before) = pre_hash`, `H(W_after) = post_hash`, `Verify(invariants, W_after) = PASS`, and the event-chain digest validates.
4. **Checkpoints** — at defined step boundaries, record the plan and pre-state hash, run the drift check, and commit the checkpoint only when both pass.
5. **Drift handling** — an unplanned write is reverted before the checkpoint is committed; a failed invariant blocks the run; after three fix cycles per divergence, mark BLOCKED.
6. **Context reset** — reload the ledger, reconcile state, resume from the last checkpoint.
7. **Final gate** — final invariant gate and acceptance matrix must be green before the run is COMPLETE; the final report lists every checkpoint hash, action count, and unresolved risk.

Required tooling at run time: file read/write, terminal, Git or equivalent snapshot mechanism, SHA-256, JSON parser/schema validator, and deterministic test commands. Network is denied by default.

## Technology Stack

- **Workflow-only skill — no code ships in this repo.** The skill is a Markdown instruction set (`SKILL.md`) executed by an AI agent.
- **Runs on any tool-using AI agent** — the protocol is explicit steps with hash verification and rule-based verdicts; it does not depend on model-specific suggestions, provider keys, or any particular model. It is the most script-like of the seven reworked skills, but no runnable script ships with it yet.
- **State format:** JSON ledger and append-only event log (`.zerodrift/`), SHA-256 hashes, Git snapshots.

## Repository Structure

```text
zerodrift-long-horizon-agent-execution-controller/
├── SKILL.md                  # The Agensi skill: mission, protocol, verdicts
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── .gitignore
├── examples/
│   └── sample-output.md      # Worked example output (fictional data)
└── assets/
    ├── proof-5-seven-free.png  # Proof: skill listed Free on Agensi
    └── proof-4-counts.png      # Proof: 38 skills, 19 free / 19 paid
```

## Installation and Configuration

There is nothing to install — this repo contains the skill text, not software. To use it:

1. Install the skill on Agensi (free) or load `SKILL.md` directly into your AI agent.
2. No environment variables, API keys, accounts, or dependencies are needed.
3. At run time you need: a Git repo (or equivalent snapshot mechanism) with a clean baseline snapshot and SHA-256 manifest, deterministic test commands with exact exit codes, and acceptance criteria plus invariants defined before any edit.

## Usage

1. Load `SKILL.md` in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply your own real inputs — never paste production secrets, credentials, or raw personal data:
   - Objective (e.g. dependency upgrade across five services), number of steps
   - Workspace: Git repo with a clean baseline snapshot and SHA-256 manifest
   - Acceptance criteria AC-001… and invariants INV-001…, defined before any edit
   - Deterministic test commands with exact exit codes
3. The agent creates `.zerodrift/`, runs the protocol one atomic action at a time, and persists after every action.
4. Read the verdict first (PASS / FAIL / INCONCLUSIVE / COMPLETE), then the checkpoint log, then the drift log.
5. Fix the top drift, re-run the impacted steps, and keep the ledger — a run is only as good as its last verified checkpoint.

### Verified sample output

Two worked examples, both fictional — illustrative numbers only, not a real run.

**From `SKILL.md` — 50-step dependency upgrade across five services:**

| Step range | Checkpoint | Drift check | Status |
|---:|---|---|---|
| 1–10 | CP-10: plan and pre-state hash recorded | Workspace matches plan, no unplanned writes | PASS |
| 11–20 | CP-20: service A upgraded, tests green | Invariants INV-001 to INV-003 hold | PASS |
| 21–30 | CP-30: service B upgraded, tests green | One unexpected config edit found, reverted | PASS after fix |
| 31–40 | CP-40: context reset, ledger reloaded | State reconciled, sequence resumes at 41 | PASS |
| 41–50 | CP-50: all services upgraded, final report | Final invariant gate and acceptance matrix green | COMPLETE |

All 50 steps complete with five checkpoints, one drift incident (an unplanned config edit in steps 21–30) caught and reverted before the checkpoint was committed, and a clean resume after the context reset at step 31.

**From `examples/sample-output.md` — 60-step research and reporting workflow, checkpoints every 10 steps:** drift detected at step 20 (medium — 2 out-of-scope topics added, corrected by restating scope) and at step 30 (high — unapproved source change, run paused, source reverted). Verdict: **Completed with corrections** — 60 steps completed, 2 drift events corrected, 1 pause.

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

![Agensi counts proof: 38 skills, exactly 19 free / 19 paid](assets/proof-4-counts.png)

## Testing

There is no runnable script in this repo, so there is no automated test suite to run. Verification is by inspection against the skill's own rules:

- The sample outputs were checked against the commit rule: an action is committed only when pre-state hash, post-state hash, invariant evidence, and ledger chain all verify — in both examples, every checkpoint shows the drift check result that justifies its status, and the one drift incident is reverted before its checkpoint is committed.
- The worked example in `examples/sample-output.md` was checked the same way: both drift events have a severity, a step, and a corrective action, and the verdict is "Completed with corrections", not a clean pass.

## Security

- Never store secrets, credentials, tokens, or raw personal data in the ledger or evidence. Never run a blind `git reset --hard` on a user workspace.
- Network is denied by default. Do not claim an SMT proof unless a solver ran; do not claim tests passed without the exact command, exit code, and captured output.
- The protocol improves execution integrity; it does not prove arbitrary code correct.

## Limitations and Future Development

- This improves execution integrity; it does not prove arbitrary code correct. Never claim zero defects or mathematical correctness.
- An action is committed only when its pre-state hash, post-state hash, invariant evidence, and ledger chain all verify. If any state is unknown, the verdict is INCONCLUSIVE, never PASS.
- Rollback is proven only when the observed state hash equals the checkpoint hash and all checkpoint invariants pass.
- For fewer than 10 independent actions, use a normal checklist — this protocol is for 10+ dependent actions, optimised for 50+.
- Not script-first: no runnable script ships with this skill yet — the protocol is executed by the agent following `SKILL.md`. A scripted ledger/checkpoint tool is the logical next addition; it does not exist yet.

## License

MIT — see [LICENSE](LICENSE).
