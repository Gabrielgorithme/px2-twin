# PX2 Ops

Architecture for running the PX2 digital-twin work with autonomous agents on two PCs. Written 2026-11-30. This folder is the seed: at bootstrap it is imported into the `px2-twin` git repository as `ops/`, and the repository copy becomes the one that counts. After that, only the morning report is copied back here.

Status: complete package, nothing running yet. `BOOTSTRAP.md` brings it up on the MSI and then on Winder, with Gabriel present. After that the agents are on their own: the Claude that wrote this is not reachable during the run, and everything it knew is in these files.

| File | What it is | Read it when |
|---|---|---|
| `NORTH_STAR.md` | What Gabriel wants and how to decide without him | Every session, first |
| `ARCHITECTURE.md` | Machines, sessions, git, ownership, task lifecycle, failure runbook | Before touching anything |
| `AUDIT_STANDARD.md` | How work is checked, with the trigger review as case law | Before auditing, and before handing work to audit |
| `BOARD.json` | 49 tasks in 7 lanes with dependencies and acceptance checks | To find your next task |
| `PREFLIGHT.md` | Setup steps, checks and drills before the first night | During setup |
| `BOOTSTRAP.md` | Step-by-step bring-up of each PC, for the bootstrap session | First, on each PC |
| `run/` | The helper, the loops, the watchdog, `pcs.json`, and every prompt the unattended sessions read | It runs from here |
| `seed/05_review.md` | Copy of the independent trigger review | If the twin's copy is missing |

## Lanes

| Lane | Machine | Does |
|---|---|---|
| CORE | Winder | Twin core, drift detector, calibration chain, cycle timeline contract |
| TRIG | Winder | Trigger and latch v3.1: closes the five blocking items of the review |
| STR | Winder | String lengths and cable anchors, cams frozen |
| BAL | Winder | Ballistics: energy model, time-domain model, after-shot loads, bolt |
| VIS | Winder | 3D viewer, mesh pipeline, overlays, the LinkedIn animation |
| CAD | MSI | The only writer of the SolidWorks files; exports for the twin |
| OPS | both | Bootstrap, done with Gabriel |

## What starts first

The first task is DRY-01, a deliberately tiny one that proves the whole cycle (lane, audit, merge) before Gabriel goes to bed. Then eight tasks have no other dependency and start in parallel: CORE-01, CORE-04, TRIG-01, CAD-00, STR-01, STR-05, BAL-01, VIS-01.

The trigger CAD (CAD-05) waits for the trigger release (TRIG-10), which waits for a full independent audit. Until then the CAD lane has export and snapshot work (CAD-01, CAD-02) and the fixes that don't depend on the new trigger (CAD-03).

## Sources

- Gabriel's answers of 2026-11-30.
- `Handoff_2026-11-29/HANDOFF.md`, `docs/fix_list_2026-11-29.csv`, `Claude outputs/CAD_CHANGES_2026-11-29.md`.
- `DigitalTwin/AGENT_GUIDE.md`, `TRIGGER_AGENT_BRIEF.md`, `docs/trigger_v2/04_handoff.md`, `docs/trigger_v2/05_review.md`.
- Claude Code documentation, read 2026-11-30: headless mode, desktop app, computer use, scheduled tasks, dynamic workflows, agent teams, setup.
