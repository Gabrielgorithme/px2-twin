# CUT-GATE: it is written, part by part, what may be cut and what still blocks

## Why
Gabriel cuts nothing before January, and then he needs one page that says which part is ready. A part is ready when his CAD, the twin and the solves agree and each open margin is closed or accepted by him. (Rewritten 12-29; the 12-22 version named blocks that are gone.)

## Inputs to use, not re-derive
- `python -m px2_twin.cad_stale`, `data/cad_sync/pending/`, `px2_twin/effort/rows.json`, `C:/PX2work/run2_state/FOLLOW_UPS.md`
- Handoffs of 12-26 to 12-30: CAD-RESYNC-BOW (loads, parts), SHOT-SWING (cam post), BOW-FIELDS (lever pivot, last pictures), BOW-FINER-CHECKS, HANDLE-KEY-SEAT, HANDLE-LIP-CAD, HANDLE-LOOK-CAD, CARRIAGE-TAPE-CAD, CARRIAGE-TOOTH-CAD, POCKET-RIM-CAD, POSTS-SCREWS-CAD, POST-ONE-KIND, BOW-EDITS-CAD, TENSIONER-CHAMFER-CAD, NUT-CATCH-REAL
- `docs/mfg/`, the bench sheet, `docs/handles/fold/mill/PLAN.md`, `docs/procurement/shopping_list.csv`
- What he accepted, not to be reopened: `run2/DESIGN_LOCK.md` and the log in `run2/lock/` (cams, limb clamp, limb posts and clamp slot face keep small marks after a dry fire; string and cables may break)

## Files
- Change: `docs/mfg/CUT_GATE.md` (new), handoff. Nothing else

## Steps
1. `cad_stale`, `merge_problems` and open refusals: expected empty; name what is not.
2. Table, one row per machined part of the bow and the folding handle, both hands: CAD file and hash, material and stock thickness, set-ups, governing u with its load case and label, cutters it needs that he does not have on the tools list, machining note, state.
   State is one of: **ready**; **wait for a measurement** (which, how, five minutes or an evening); **wait for a bought part** (cut to fit it); **wait for a task**.
   Known measurements: the delivered nut's catch before the sear's dowel holes; the cushion press test before retainers and front limb holder; the trial pin hole in 6061 scrap; his plate's true thickness for the carriage plates (6.10) and the 15 mm limit; ER11 nut width and cutter reach where the plan counts on it.
3. Order: what to cut first so that each part can be checked against the next one, which parts are worth a cheap trial first, which ones can't be repaired once cut (cams last or first, and why). No nesting, no feeds or speeds, no STEP export (his words: 12-27, 12-22).
4. Check the tables against each other: does every part in his assembly appear, does every bought part have a shopping row, does any note still describe a shape that is gone (swivel, rear handle, clamp caps, four liners, 5 mm spacers)? Fix nothing outside the page: list it.
5. A first page for Gabriel, for a phone: ready / waiting for what / nothing else to decide. Plain words, each part with what it is.

6. Scope (Gabriel 12-30: "if you keep letting the scope creep to industrial level the queue is never going to end"): propose no new study. An open point is either something that really stops a part from being cut, or one line under "known and left as is". Bench checks he can do himself go on one short list.

7. The cam gets its own line for Gabriel before it is cut: at the string post the margin is 1.35 with every swing counted, 1.18 to 1.25 if the string's short spikes are real (SHOT-RING, not settled) against his 1.3. Say plainly what leaving it means and what the simplest way out would be if he wants more; he decides, this page doesn't.

8. Known and left as is, one line each for Gabriel: the tensioner's hidden low edge in a dry fire (0.97 level, 1.09 if the cable pulls 0.5 degree low: a hidden mark under 0.6 mm by the earlier elastic-plastic check, no bend; TENSIONER-EDGE-CAD); its underside may lightly touch the body plate in a dry fire (sinks 0.31 to 0.36 mm, gap 0.30).

## Numeric rules
Ledger #23 (u at most 0.85, cams margin 1.3), #24 (7075: 460 yield, 338 fatigue), #28 (one dry fire on real cord), #33, #33b.

## Done when
Every machined part has one state with one reason and who unblocks it, and the list of leftovers is empty or has a line each.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
This task reports only: it accepts no margin and closes no question.
