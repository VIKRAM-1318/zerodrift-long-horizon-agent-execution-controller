# ZeroDrift — sample output

> **This is an illustrative example only.** It shows the shape of a ZeroDrift execution control report. It is not a customer result, and the details below are invented for illustration.

## Example scope

- Workflow: a 60-step research and reporting workflow
- Checkpoints: every 10 steps, against the original brief

## Example checkpoint log

| Checkpoint | Step | Result |
|---|---|---|
| 1 | 10 | On track — sources collected match the brief |
| 2 | 20 | Drift detected (medium) — agent added 2 out-of-scope topics; corrected by restating the scope and removing them |
| 3 | 30 | Drift detected (high) — agent switched to a different data source without approval; run paused, source reverted to the approved one |
| 4–6 | 40–60 | On track — no further drift detected |

## Example drift log

1. **Medium, step 20 — scope drift.** 2 out-of-scope topics added. Action: restated scope, removed the topics.
2. **High, step 30 — unapproved source change.** Action: paused the run, reverted to the approved source.

## Example verdict

**Completed with corrections** — 60 steps completed, 2 drift events corrected, 1 pause; output checked against the original brief before delivery.

## How to get a real report

Use the ZeroDrift skill on Agensi (Free): https://agensi.io/skills/zerodrift-long-horizon-agent-execution-controller
