# ZeroDrift — Long-Horizon Agent Execution Controller

**Run a 50-step engineering job with an AI agent and know, at every step, exactly what changed — and roll back cleanly when it drifts.**

- **Agensi:** https://agensi.io/skills/zerodrift-long-horizon-agent-execution-controller — Free — was $49, made free 30 Nov 2026
- **Version:** 1.1.0 (senior rework; was 1.0.0 in the live SKILL.md file)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

**GitHub:** [https://github.com/VIKRAM-1318/zerodrift-long-horizon-agent-execution-controller](https://github.com/VIKRAM-1318/zerodrift-long-horizon-agent-execution-controller)

## Who this is for

US engineering teams running long, multi-step agent workflows — dependency upgrades across services, migrations, refactors — where a silent drift in step 23 can wreck step 47.

## What you get

A gated, evidence-first workflow that returns a verdict (PASS / CONDITIONAL / BLOCKED / UNKNOWN) with a findings table, the evidence behind each finding, and a concrete fix or next step for each one. Unknowns are marked UNKNOWN — never passed.

## Sample input

- Objective: dependency upgrade across five services (fictional example), 50 steps
- Workspace: Git repo with a clean baseline snapshot and SHA-256 manifest
- Acceptance criteria AC-001… and invariants INV-001 to INV-003, defined before any edit
- Deterministic test commands with exact exit codes (fictional)

## Sample output

*Example — illustrative numbers only, not a real run.*

| Step range | Checkpoint | Drift check | Status |
|---:|---|---|---|
| 1–10 | CP-10: plan and pre-state hash recorded | Workspace matches plan, no unplanned writes | PASS |
| 11–20 | CP-20: service A upgraded, tests green | Invariants INV-001 to INV-003 hold | PASS |
| 21–30 | CP-30: service B upgraded, tests green | One unexpected config edit found, reverted | PASS after fix |
| 31–40 | CP-40: context reset, ledger reloaded | State reconciled, sequence resumes at 41 | PASS |
| 41–50 | CP-50: all services upgraded, final report | Final invariant gate and acceptance matrix green | COMPLETE |

In this example the run completes all 50 steps with five checkpoints, one drift incident (an unplanned config edit in steps 21–30) caught and reverted before the checkpoint was committed, and a clean resume after the context reset at step 31. The final report lists every checkpoint hash, action count, and unresolved risk.

## How to run it

1. Install the skill on Agensi and load SKILL.md in your agent.
2. Supply your own real inputs (see "Sample input" above for the shape).
3. Follow the workflow in SKILL.md in order; do not skip the evidence step.
4. Read the verdict, then the findings, then the fixes.

## Honest limits

- This improves execution integrity; it does not prove arbitrary code correct. Never claim zero defects or mathematical correctness.
- An action is committed only when its pre-state hash, post-state hash, invariant evidence, and ledger chain all verify. If any state is unknown, the verdict is INCONCLUSIVE, never PASS.
- Rollback is proven only when the observed state hash equals the checkpoint hash and all checkpoint invariants pass. Never run a blind `git reset --hard` on a user workspace.
- For fewer than 10 independent actions, use a normal checklist — this protocol is for 10+ dependent actions, optimised for 50+.

## Rework notes

See REWORK-NOTES.md for exactly what changed in this senior rework, and CHANGELOG.md for the version history. Price, slug, and core purpose are unchanged.
