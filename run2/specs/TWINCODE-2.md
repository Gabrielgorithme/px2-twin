# TWINCODE-2: the next bugs Gabriel would hit in the twin are found and fixed

## Why
Gabriel 12-22/23: "Focus the unlimited tokens towards the twin". The first review (`docs/twin/REVIEW_TWINCODE_2026-12-22.md`) found six real faults, fixed by PLAY-EDGES. Since then main got TWIN-RANGES, TWIN-HONEST, BOW-JUMP, the field and shot changes and new CAD reads; and three areas were never read.

## Inputs to use, not re-derive
- That review (method, section 3 "found sound", section 4 "could not judge"), PLAY-EDGES' handoff, `git log --since=2026-12-22 -- px2_twin`.

## Lock lines
DESIGN_LOCK rule 1; frozen presets; `run2/lock/` lines on the default view.

## Files
- Read and change: `px2_twin/web/3d/`, `px2_twin/twin/`. Not `run2/`, `data/`, CAD.

## Steps
1. Read the unread parts line by line: the tables in `toy/fe_live.js`, the drawing code in `ws/`, `twin/service.py`; then everything changed since 12-22. For each suspicion: the clicks that reach it, the code trace, a try to disprove it.
2. Two kinds count: something that visibly breaks (freeze, stale number, part at rest while the numbers move), and a **shown number that does not match its source** (wrong bolt, wrong build, wrong unit, wrong label).
3. Reproduce each in a test first (own port, never 8791), then fix it, worst first. A fix over about 40 lines or a change of look: a proposal in the handoff instead.

## Done when
Each finding is fixed with a test that failed before, or written down with why not. "Nothing found in X" is a valid result, said plainly.

## Size and budget
- Size: 3 agent-hours. Test budget: 20 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
Physics changes; new features.
