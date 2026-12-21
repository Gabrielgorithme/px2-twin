# First queue of the next run: precut notes + audit, reconciled (next_queue, 2026-12-21)

Sources: precut notes (fec359cd), `notes_triage/follow_ups.md`, `rules_ledger/ledger.md` + lead's decisions
(`STAGE2_NOTES.md`), `PLAN.md`, `_TEMPLATE.md`, branch `run2/TRIG-INSERT` (2d4cfc6d), `GABRIEL_BACKLOG.md`; checked in
`main` read-only. "#n" = ledger row. Hours are agent-hours, estimated from the follow-ups' sizes.

## 1. Precut notes, item by item

| # | Precut item | Verdict | Why (checked in repo) | Goes to |
|---|---|---|---|---|
| 1 | PlateSliderV3_M head pocket floor: r 0.75 cutter | **change**: merge with the window-corner r0.75 note (follow-ups 2.11) and make it a CAD read-back | On no drawing: `git grep "head pocket"` outside handoffs hits only the precut note | PLATE-R075-CHECK (pilot) |
| 2 | Knob screws: CAD M6x16, list M6x20 (K17) | **keep** | `SHOPPING_LIST.md:511` M6x20 10.9/12.9; `docs/as_size/hand_checks.json:211` still M6x16. Follow-on of DRY-FIX, not a new CAD change, so no question | KNOB-M6X20-CAD |
| 3 | P29 "A2 or 8.8" -> 8.8 only | **keep** (bundled, < 0.5 h) | `SHOPPING_LIST.md:474` still "A2 or 8.8" | BUILD-DOCS-FIX |
| 4 | Koyo HK0608 has no price | **drop as a task** | Asking a shop for a quote is a message and money: Gabriel's action, not an agent's (HW-LIST6 already searched) | Gabriel list (standing) |
| 5 | StopBlock98A unkeyed: CA glue | **change**: coordinator decides (small quirk), one assembly line | The case against printed lips (0.294 vs "0.3 rule") falls: a spring leg is a designed fit (#19), 0.006 mm is below precision | BUILD-DOCS-FIX |
| 6 | Spring coil to trigger sweep 0.172 vs 0.2 mm | **change**: no task, one hand-check line | Re-measured already (CAD-RESYNC-1220 handoff l.33-37: 0.1725 mm, 0.758 as drawn). #19: in-plane guideline; the 0.0275 mm shortfall is below the precision line | BUILD-DOCS-FIX |
| 7 | Plate fields judged at 276 MPa (6061) | **change**: one 7075 allowable, 460 / 338 (#24, decided 12-21: `material_7075.md`) | Still true (OutPlateV2, PlateArm fields: "6061-T6 Sy 276", `*.json:14`). Also MidPlateV2 "Sy 455", `verdicts.py:8` 503, Sear 460: three 7075 values | ALLOWABLE-7075 |
| 8 | Twin labels the sear 4140 | **keep** (bundled) | `tests/test_drift.py:50` KNOWN_RED still holds `latch.sear_material_name` | TWIN-LABELS |
| 9 | p2_sized pull 12.3 N under 15 N | **change**: judged at the real force band (#1, lead's decision), merged | Partly overtaken: TRIG-INSERT puts CAD outlines into p2_sized (12.29 -> 12.51 N at 368.9 N). **Fact correction:** SEAR-CAD's "18-25 N" is at **517 N** (`SEAR-CAD.md:1486,1605`), not like for like | TRIG-REAL-LOAD (pilot); TWIN-LATCH-SPEC only if the models differ |
| 10 | Final check: cad_stale clean, refusals closed | **keep, split** | Still open: 5 pending records in `data/cad_sync/pending/`, no `data/cad_sync` commit since CAD-RESYNC-1220 wrote the accept commands (coordinator's to run) | Coordinator at run start + CUT-GATE |
| 11 | Over-travel stop 0.74 deg from the roller | **keep**: question, then a CAD edit | No ledger row touches it (a jam). Worst case 1.06 deg > 0.74 deg margin | Decision G1, TRIG-STOP-TRIM |
| 12 | SEAR-BUSH worst-build creep re-run; bench test 7 ~18.6 deg | **change**: judge at 331-408 N, not 517 N; 4 deg end a guideline, 1.5 deg a real floor (#4) | TRIG-INSERT §3: **nominal break at 331 N is already 4.091 deg** | TRIG-TOL-REAL; test 7 to BUILD-DOCS-FIX |

Tally: **kept 5** (2, 3, 8, 10, 11), **changed 6** (1, 5, 6, 7, 9, 12), **dropped 1** (4).

## 2. Audit points the precut notes miss

| Source | Point | Task |
|---|---|---|
| follow-ups 1.3 | Tensioner FE on 15 747 mm3, CAD is 19 773 mm3 | TENSIONER-RESOLVE (pilot), TENSIONER-FIELD |
| follow-ups 1.1, #1, #3, #18 | Pull and self-hold judged at 517 N; R6 self-opening (+0.14 deg) at 331 N mu 0.30, old springs (TRIG-REVIEW-CHK) | TRIG-REAL-LOAD (pilot), PULL-CHECK-ALIGN |
| #28, follow-ups 1.4 | Dry fire at EA 1200 in the lock; cord EA 222.5 (140-272); no sourced dynamic allowance; RearLimbHolder M4 slip | DRYFIRE-EA-LOAD, DRYFIRE-REJUDGE |
| follow-ups 2.1, ledger 1.2 | Bench sheet pins Ø2 -> Ø3, spacers, item 8 pass value; sear side fit and S1 wire as bench checks | BUILD-DOCS-FIX |
| #24 | One 7075 allowable | ALLOWABLE-7075 |
| #22 | Play gauge 150 N "limit" vs lock 120 N | TWIN-LABELS |
| follow-ups 2.3-2.10 | `or True`, stow test, cushions (E5), per-quantity exceptions, lite peak, toy loads, shot registry | U-family |

15 points added (13 new tasks, 2 folded into existing ones).

## 3. Merged queue

Tiers: A = automatic, L = light, F = full. Mem: l / m / h (heavy = FE solve, twin build, browser campaign). SW: none / read / edit.
**Bold id** = pilot. Wave = earliest start.

### Family TRIG: trigger at the real load (all after TRIG-INSERT merges)

| id | Goal | Done when (rule, load case) | h | SW | Mem | Pri | Depends (reason) | Tier | Question for Gabriel |
|---|---|---|---|---|---|---|---|---|---|
| **TRIG-REAL-LOAD** | Pull, self-hold, creep and jar-off at the real latched band on both latch models | Table at 331/369/408/517 N x mu 0.05/0.15/0.30: R8 pull (#1, floor at 331 N mu 0.05), R6 hold (#3, at 331 N mu 0.30), R7 break (#4), jar-off g (#18, reported); rest-bush setting that brings pull to 15 N | 1.0 | none | m | 1 | TRIG-INSERT: its CAD contact outlines | F | **G2**: pull at 331/369/408/517 N, bar chart with 10/15 N lines |
| TRIG-TOL-REAL | Worst-build creep and hold over the tolerance draws, at 331-408 N | Every draw: break >= 1.5 deg (#4 floor), hold <= 0 deg within 50 % of break (#3); 4 deg end reported (guideline) | 1.5 | none | m | 2 | TRIG-INSERT: outlines. Not on TRIG-REAL-LOAD | F | Only if a floor breaks (G5) |
| TRIG-STOP-TRIM | Over-travel flank trimmed ~0.13 mm in TriggerLeft/Right | Backup; read-back; stop >= 21.5 deg, margin > 1.06 deg worst case (TRIG-INSERT §4 stack); rest flank unchanged | 1.0 | edit | m | 1 | G1 answer (his CAD); KNOB-M6X20-CAD (one SolidWorks at a time) | F | No (answered by G1) |
| PULL-CHECK-ALIGN | `sim.py:2974` floor and `test_sim.py:43` bounds follow his G2 answer | Check judged at the load case he picks; old 5 < pull < 45 gone | 0.5 | none | l | 2 | G2 answer (a threshold is his); TRIG-REAL-LOAD (numbers) | F | No |
| TWIN-LATCH-SPEC | Twin build latch spec brought onto SEAR-CAD's design | **Conditional**: queued only if TRIG-REAL-LOAD finds the two models > 5 % apart | 1.0 | none | m | 3 | TRIG-REAL-LOAD: the gap | F | No |

### Family DRY: strength on the real cord

| id | Goal | Done when | h | SW | Mem | Pri | Depends (reason) | Tier | Question |
|---|---|---|---|---|---|---|---|---|---|
| **TENSIONER-RESOLVE** | Tensioner FE on the 12-20 STEP at (b) | Converged (two meshes, u >= 0.6) at 190 gr E37 shot (fatigue 369.8, 25k) and dry fire EA 222.5 and 272 (no yield, Sy 460); M4 slip line | 1.25 | none | h | 1 | none | F | G4 only if u > 0.85 |
| TENSIONER-FIELD | Twin Tensioner fields at (b) 190 gr replace the (c) 154 gr ones | Fields exported, stale rows gone from MARGIN-SWEEP | 1.0 | none | m | 3 | TENSIONER-RESOLVE: its solve | F | No |
| DRYFIRE-EA-LOAD | Sourced dynamic-stiffening factor for HMPE at ms loading; dry-fire Ts/Tp at EA 272 x factor | Factor with citation and band; peak loads from the twin's dry-fire path | 1.0 | none | l | 1 | none | F | No |
| DRYFIRE-REJUDGE | Every dry-fire row at that load, beside its EA 1200 row | Table per part (cam, Tensioner, knob, limb clamp, RearLimbHolder, risers): u at both | 1.0 | none | l | 2 | DRYFIRE-EA-LOAD (load); TENSIONER-RESOLVE (Tensioner rows) | F | **G3**: that table, one bar picture |

### Family ALLOW: one 7075 allowable

| id | Goal | Done when | h | SW | Mem | Pri | Depends (reason) | Tier | Question |
|---|---|---|---|---|---|---|---|---|---|
| ALLOWABLE-7075 | One 7075-T6 value everywhere: yield 460, fatigue 338 (`material_7075.md`): `verdicts.py` 503 -> 460, plate fields 276 and 455 -> 460, 369.8 -> 338 | No 7075 part is judged at 503, 455 or 276; references re-recorded and shown old -> new; rows that move listed | 2 | none | m | 2 | none | F | No (Gabriel 12-21) |

### Family CAD: SolidWorks, ordered so edits do not queue behind each other

| id | Goal | Done when | h | SW | Mem | Pri | Depends (reason) | Tier | Question |
|---|---|---|---|---|---|---|---|---|---|
| **PLATE-R075-CHECK** | Which PlateSliderV3_M corners rely on the r 0.75 cutter; machining note written | Table of corners (CAD radius, cutter, PLATE-FIX margin); note file; picture | 1.0 | read | m | 1 | none (SolidWorks free once TRIG-INSERT is out) | L | No |
| KNOB-M6X20-CAD | Both CableKnob screws M6x20 in CAD | Backup; no interference over the knob's range; read-back | 0.75 | edit | m | 2 | PLATE-R075-CHECK (one SolidWorks at a time) | F | No |
| CAD-RESYNC-NEXT | One resync for both saves | Export, mesh set, p2_sized re-pointed, trigger packs re-baked, stop margin re-measured on meshes | 2.0 | read | h | 2 | KNOB-M6X20-CAD and TRIG-STOP-TRIM (their saves); coordinator's accepts (open refusals) | F | No |
| CUT-GATE | Pre-cut check | `cad_stale` no live row behind CAD, 0 open refusals, every row of this queue closed or parked by Gabriel | 0.5 | none | l | 3 | CAD-RESYNC-NEXT (last CAD read); BUILD-DOCS-FIX | A | No |

### Family DOCS / TWIN / TESTS

| id | Goal | Done when | h | SW | Mem | Pri | Depends (reason) | Tier |
|---|---|---|---|---|---|---|---|---|
| BUILD-DOCS-FIX | Bench sheet and shopping list match lock 7 | Ø3 pins, spacers 4.975/0.425, item 8 kg at radius, test 7 ~18.6 deg, sear boss facing 0.05-0.08/side + free swing, S1 wire and coil hand checks, P29 8.8, StopBlock98A glue line | 1.0 | none | l | 2 | TRIG-INSERT (test 7 value) | F |
| **PLAY-CUSHIONS** | Play moves the cushions with the carriage | E5 gone, agreement walk passes | 1.0 | none | m | 2 | none | A |
| TOY-ACC-PER-QUANTITY | Exceptions match per quantity and segment | 5 N hand-force mutation fails the walk | 0.75 | none | m | 3 | PLAY-CUSHIONS (same exception table) | A |
| TOY-LOADS-MAX | Live loads = max(pull, return) | Every pack row | 0.5 | none | l | 3 | none | L |
| TEST-TRUTH | `test_toy_latch.py:60,338` `or True`; `test_twin1b.py` stow floor | Each fails under a deliberate mutation | 0.75 | none | l | 3 | none | A |
| TWIN-LABELS | Sear 7075-T6 label; Play gauge 120 N | KNOWN_RED entry removed (nut entry left: frozen part) | 0.5 | none | l | 3 | none | L |
| DMESH-LITE-PEAK | Lite level shows the governing peak or marks itself low | Within 0.1 % or click-marker | 1.0 | none | m | 3 | none | L |
| SHOT-REGISTRY-REAUDIT | `bolt`, `shot_dynamics` re-audited | Registry green | 1.0 | none | l | 3 | none | F |

**Totals: 23 tasks (1 conditional), 22.0 agent-hours (21.0 without the conditional). SolidWorks: 2 edit
(KNOB-M6X20-CAD, TRIG-STOP-TRIM), 2 read (PLATE-R075-CHECK, CAD-RESYNC-NEXT); 19 none.**

### Order (4 slots)

| Wave | Starts | Why first |
|---|---|---|
| 0 (coordinator) | Ask G1; run the written accept commands | G1's number exists; it gates the only trigger CAD edit |
| 1 | The four pilots, then DRYFIRE-EA-LOAD | They lead to G2 and G3 |
| 2 | KNOB-M6X20-CAD, TRIG-TOL-REAL, BUILD-DOCS-FIX, ALLOWABLE-7075, DRYFIRE-REJUDGE | The knob edit uses the SolidWorks wait for G1 |
| 3 | TRIG-STOP-TRIM (after G1), PULL-CHECK-ALIGN (after G2), TENSIONER-FIELD, U-family | — |
| 4 | CAD-RESYNC-NEXT, then CUT-GATE | One resync for both edits |

Not queued (his backlog): strings around cams, 0.78 display strain, SK75 modulus, friction selector, sear material.

## 4. Gabriel's decisions, in the order they arise

| # | When | Decision (his template) | Number and picture | Produced by |
|---|---|---|---|---|
| G1 | Run start | "Are you okay for trimming ~0.13 mm off the over-travel flank of TriggerLeft and TriggerRight, for purpose of the sear never jamming?" (alt: bench file) | Margin 0.74 deg nominal vs 1.06 deg worst case; `docs/cards/TRIG-INSERT_margin.png` | TRIG-INSERT (done) |
| G2 | After wave 1 | Pull floor value at the real force: 15 N target + 10 N hard minimum (recommended), or 15 N hard | Pull at 331/369/408/517 N; bar chart with 10 and 15 N lines | TRIG-REAL-LOAD |
| G3 | After wave 2 | Dry-fire cord stiffness: EA 272 kN x sourced allowance (recommended) or EA 1200 kN | u per part at both; one bar picture | DRYFIRE-EA-LOAD + DRYFIRE-REJUDGE |
| G4 | Conditional | Tensioner geometry change, only if a row at the real case is above u 0.85 | Converged u and spot picture | TENSIONER-RESOLVE |
| G5 | Conditional | Trigger geometry or bench change, only if a build breaks the 1.5 deg creep floor or self-opens | Failing draws, hold-angle plot | TRIG-TOL-REAL |
| — | Standing | Request a quote for the Koyo HK0608 (his action) | — | — |

## Added by the pilot (12-21)

| Task | What | Size (h) |
|---|---|---|
| REWORK-SAME-SLOT | Dispatch a rework to the worktree that holds its builder session when it is free | 0.5 |
| GREEN-SAYS-WHAT | "green (slow tests pending since <sha>)"; log "paused by <task>" once; pause slow tests only while a heavy job runs on this PC | 1 |
| STOP-LINE-ENFORCED | A handoff row above the spec's stop line parks the task with a card instead of ending ready | 1 |
| MERGE-SKIP-DOCS | Let the targeted-test skip see which docs/ files a twin-wide test really reads | 2 |
| UP-WARNS-WINDER | `coord.py up` warns when the Winder runner's heartbeat is stale or its process is gone | 0.3 |
| TENSIONER-FILLET-REJUDGE | Gabriel added a 3.5 mm fillet at the root corner himself (12-21): read his CAD back, re-export, re-run the five load rows on it | 1.5 |
| DRYFIRE-EA-LOAD, DRYFIRE-REJUDGE | The dry-fire load; then the question to Gabriel | 2 |
| PLATE-CORNER-FILLET | Right carriage plate corner at 0.951 fatigue with r 0.75: the floor fillet radius (ball end mill, no upper limit, Gabriel 12-21) that brings it to 0.85 or under, and whether there is room; same corner on the left plate | 1.5 |
| TOOL-RULE-SWEEP | Find other handoffs and notes that treated r 0.75 as a maximum (grep "largest", "r 0.75") and list the corners whose margin a larger fillet would fix | 1 |
| PULL-CHECK-ALIGN | Now unblocked: 10 N minimum judged at r 38 mm with the rest setting named | 0.5 |
