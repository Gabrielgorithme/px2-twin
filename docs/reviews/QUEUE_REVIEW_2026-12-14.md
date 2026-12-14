# PX2 queue review (2026-12-14, 17:10)

Read-only review of `run2/QUEUE.json`, the 14 open specs, `state.json`, DESIGN_LOCK, the three 12-14 reviews, the
handoffs the open tasks build on, and TRIG-STOPS' in-progress handoff in its worktree (`wt2/w1`). Nothing was edited,
started or messaged. SolidWorks, the tests and the twin were not run.

## Summary for Gabriel

- **190 tasks: 176 done, 3 running, 11 waiting.** Running: TRIG-STOPS, TRIG-HOLD, TWIN-FE-TIME. Six of the 11 waiting
  tasks need SolidWorks, and they go one at a time.
- **The biggest hole: TRIG-STOPS' result has nowhere to go.** It finds that today's Ø2 stop pins break on the first
  full-draw shot (1.4-2.5 kN, 3.0-3.8 GPa against about 1.3 GPa). Its fix changes the sear, six plates, pin D and the
  sear spring. No task puts that in your CAD, and SEAR-BUSH is about to redesign the same sear, pins and spring
  without knowing it.
- **Don't cut any trigger part or frame plate yet.** The sear, both trigger halves, the six frame plates and the outer
  plates are each still changed by 2 to 4 waiting tasks. The LimbClamp and the Tensioner each have one edit waiting
  (BOW-CAD).
- **Two tasks are set to edit the same LimbClamp axle bore** (PINS-SIMPLE deepens it by 1 mm, BOW-CAD rounds its end
  and solves it), with no order between them. The PINS-SIMPLE half is also out of date: your cam axles are 6 x 25
  needle rollers, so there is nothing to grind.
- **The run will pick the SolidWorks tasks in the wrong order.** It takes PINS-SIMPLE, then SEAR-BUSH (the biggest),
  then TRIG-STOCK, and only then BOW-CAD and PLATE-FIX, which need Winder before 12-15 17:00. I'd run BOW-CAD first.
- **Three specs ask for things a worker can't do or can't buy:** E37-SWITCH is told to edit DESIGN_LOCK and QUEUE.json
  (both write-protected); SAFE-GLUE points at the Ø2 dowels on the list, which are 25 mm long for a 31 mm core;
  BOW-CAD forgets the black POM spacers.
- **Missing before a first shot:** one page that says how to bring the bow up (staged draws, knob torque, string
  length, no full-draw release on the old stop pins, chronograph), and one list that says which parts are final and
  safe to cut.
- **Nothing in the queue looks like overkill for 5 000 shots**, except that SEAR-BUSH is too big for one task and
  TRIG-STOPS' sear fix adds a step and a rib to the hard steel part you mill yourself: that one needs your eyes.

## Ranked findings

| # | Task(s) | What | Why it matters | Suggested queue change |
|---|---|---|---|---|
| 1 | TRIG-STOPS, SEAR-BUSH, TRIG-STOCK | TRIG-STOPS' recommended stops (nothing applied) have no CAD task, and SEAR-BUSH has no dep on TRIG-STOPS although both redesign the sear, pins C/D and the sear spring | The one known "breaks on the first shot" part. Two designs of the same sear would be drawn against each other | Add dep SEAR-BUSH ← TRIG-STOPS. Card TRIG-STOPS' designs F and S to Gabriel when it merges. Add `STOPS-CAD` (needs_sw) after his answer, or fold it into SEAR-BUSH's CAD pass |
| 2 | PINS-SIMPLE, BOW-CAD | Both edit the LimbClamp blind axle bore; no dep. PINS-SIMPLE's I5 "6 x 26" half is stale (axles are NRB 6 x 25 needle rollers) | A bore deepened after its end radius was solved makes the solve worthless | Drop the 6 x 26 half of I5 from PINS-SIMPLE. Add dep PINS-SIMPLE ← BOW-CAD |
| 3 | BOW-CAD, PLATE-FIX, SEAR-BUSH | Pick rule gives SolidWorks to PINS-SIMPLE, SEAR-BUSH, TRIG-STOCK before BOW-CAD and PLATE-FIX | Both need Winder, free until 12-15 17:00; they touch the parts he is likeliest to cut first | Hold PINS-SIMPLE, SEAR-BUSH, TRIG-STOCK. SolidWorks order: BOW-CAD, PLATE-FIX, SAFE-GLUE, then the trigger tasks |
| 4 | E37-SWITCH | Spec lines 6-9 tell the worker to switch "DESIGN_LOCK lines", "acceptance texts in QUEUE.json" and "docs/established facts" | `run2/` is protected and `docs/established/` is orchestrator-only: the branch is refused at merge, or the worker stops | Coordinator edits those himself; spec says "list them, don't edit" |
| 5 | SEAR-BUSH | Too big for one session and holds SolidWorks through a study: stock search, redesign, Monte Carlo, CAD, list. Written before R6 went one-sided. Likely to end in a card (B2 is at 4.053° against 4.0 once the sear's flex is counted; the gate asks 0.15° of margin) | Blocks TRIG-STOCK, which is simple and removes a part nobody sells | Split: `SEAR-BUSH` study (no SolidWorks) and `SEAR-BUSH-CAD`. Add the R6 line and a re-run of TRIG-HOLD's rest setting on the final geometry. Remove SEAR-BUSH from TRIG-STOCK's deps |
| 6 | SAFE-GLUE | "the Ø2 stock already on the list" is P11, 2 x 25; the core is about 31 mm. ISO 8734 Ø2 dowels stop near 20-25 mm | The worker finds no stock part, or draws one that can't be bought | Name what to look for: a Ø2 x ≥ 32 hardened pin, HSS drill blank or Ø2 spring-steel rod, from his sources, and re-check the neck with that material |
| 7 | BOW-CAD | Spec has 3 items; BOW-PAPER §1.4 step 6 says BOW-CAD also sets the limb-clamp spacers to black POM. No load case or life stated for the LimbClamp solve ("against the 7075 limits") | The CAD keeps PLA, which BOW-PAPER found crushes. The solve could be judged at E40 / 10⁵ | Add item 4 (spacers POM) and "judged at E37, static and 25 000 cycles" |
| 8 | (none) | No bow-level first-shot sheet (BUILD_READINESS item 1, still open) | The safety steps are spread over six handoffs; "no full-draw release on the Ø2 stop pins" is only in TRIG-STOPS | Add `BOW-BRINGUP`, paper only, after TRIG-STOPS |
| 9 | (none) | No final pass after six CAD tasks: whole-assembly interference, one STEP, one mesh refresh, one Excel, and a per-part "final / still open" list | He starts cutting next week from CAD that six tasks edited one after the other | Add `CUT-READY` (needs_sw, last), and a second mesh refresh there |
| 10 | E37-SWITCH, TWIN-MESH | Both start when MAINRED-ANIM merges and both regenerate pinned twin references (cam mass, worst cases) | Merge conflicts in recorded references; rework | Add dep E37-SWITCH ← TWIN-MESH |
| 11 | TRIG-STOCK | "together with S1's channel edit": nobody owns the 3.9 → 4.3 spring channel, and it isn't in the acceptance | The stock trigger spring binds in a 3.9 channel (HW-BUY) | Say TRIG-STOCK makes both channel edits; add to acceptance |
| 12 | PINS-SIMPLE, TRIG-STOCK, TRIG-HOLD | Three tasks set the eccentric bush: I8 (fit and the "rest ≥ −1.0°" bench rule), idea 5 (OD 6.5 → 6.0, six plate holes), TRIG-HOLD (the rest setting) | I8's bench rule may contradict TRIG-HOLD's new setting | Move I8 into TRIG-STOCK, worded from TRIG-HOLD's result |
| 13 | All list tasks | Each regenerates the same Excel file in OneDrive from its own branch | The file shows the last branch that ran, not main | Regenerate once from main in `CUT-READY`; say so in HW-LIST4 |
| 14 | TWIN-MESH, TWIN-FE-TIME | TWIN-MESH line 14 says "black PLA spacers"; both ask for screenshots, against CLAUDE.md's "numbers, not screenshots" | Small | Fix the two lines |
| 15 | HW-LIST4 | Koyo is "quote only" in the EU and Amazon.fr refused the browser on 12-14 | Likely ends on the fallback; the gain is 1.0 against 0.9 | Cap it: one pass, then the SKF/INA line. No change otherwise |

## Details

### 1. TRIG-STOPS' result isn't wired into the queue

TRIG-STOPS is on its fourth session (`wt2/w1/docs/handoffs/TRIG-STOPS.md`). What it recommends, nothing applied:
- nut stop: a Ø3 hardened dowel with a printed TPU 95A sleeve (OD 6.5) at B(−192.0, 22.4), in a boss added to the top
  edge of the six frame plates (z 23.0 → 25.4);
- sear stop (design S): a step cut in the sear's lobe with a 2.0 mm rib kept at +y, a Ø3 dowel with a TPU sleeve at
  B(−202.25, 14.5), pin D from Ø2 to Ø3, the stock sear spring with leg S1 cut to 7.0 ± 0.1 and S2 bent to 194.6°,
  two printed spacers;
- a bench test of the printed sleeve's stiffness (window 90.7-143.5 MPa), and a harder filament if it fails, which is
  a purchase.

What collides with it:
- **SEAR-BUSH** (spec lines 67-70) moves pin C by 1.9 mm "so the stock 180° sear spring goes in with its legs only
  cut, not re-bent", and asks whether pins C and D can be Ø2 stock in drilled holes. Design S makes pin D Ø3 and
  re-bends S2. SEAR-BUSH also moves holes in the sear that design S reshapes. Its deps are CAD-TOUCH, SAFE-SOURCE,
  TRIG-REVIEW-CHK and TRIG-HOLD: not TRIG-STOPS.
- **TRIG-STOCK** idea 5 re-bores six plate holes; the nut boss edits the same six plates.
- **PLATE-FIX** changes the outer plates' material; the boss list names OutPlateV2. Check whether it is the same part.
- **TRIG-HOLD** tunes the rest stop with today's sear spring (28.13 N·mm at the latch); design S has 39.2. TRIG-STOPS
  reports the pull barely moves (28.94 against 29.03 N), so this is small.

Needs Gabriel, and the spec doesn't say so: design S puts a step and a rib (a feature at part depth, not a through
profile) on the steel sear he said he'd mill himself from plate at 28-45 HRC. He should see it before anything
builds on it. SEAR-BUSH's "cheeks as the fork" option also depends on which plate thicknesses he owns; nobody asks.

Queue change: dep SEAR-BUSH ← TRIG-STOPS; one card for designs F and S; then one trigger CAD pass in this order:
stops, roller, stop bolt. Each of them re-runs the latch rows and the tolerance runs, so three separate passes on a
moving geometry cost three re-runs.

### 2. LimbClamp bore: two tasks, one feature, and a stale half

- PINS-SIMPLE spec line 13-14 (I5): "the 2 x 25 and 6 x 26 dowels used at their bought length ... the bore depth set
  to suit". `ideas.csv` I5: "the bore goes 1 mm deeper or the pin stands 0.9 proud".
- BOW-CAD item 2 gives the same blind bore end a machinable radius and re-solves it.
- HW-LIST4 spec line 20 (coordinator 12-14 15:35): "the cam axles are NRB 6 x 25 needle rollers (Gabriel), not
  ISO 8734 dowels". A 6 x 25 needle roller is bought at length. The shopping list's P17 still says "6 m6 x 26, ground
  to 25"; HW-LIST4 should fix that line too (it names P30 and the notes only).
- I5 was also "only if T4 gives no exact lengths" (HW-SIMPLIFY line 62). The 2 x 25 half still stands.

### 3. What the pick rule will do, and what I'd run

Rule (`run2.py` 3299): status, then number of tasks waiting behind, then queue order. Ready now: MAINRED-ANIM (3 behind
it), PINS-SIMPLE, BOW-CAD, PLATE-FIX, HW-LIST4, SAFE-GLUE (0 each). SolidWorks is idle today because all three workers
are on non-SolidWorks tasks.
- Next free worker: MAINRED-ANIM. Right: it unblocks TWIN-MESH, E37-SWITCH and TWIN-REVIEW-FIX.
- Next SolidWorks task: PINS-SIMPLE (queue order). When TRIG-HOLD merges, SEAR-BUSH jumps ahead (1 behind it), then
  TRIG-STOCK (queue index 176), then BOW-CAD (183), PLATE-FIX (185), SAFE-GLUE (189).
- At 1.5-3 h a task plus audits, BOW-CAD and PLATE-FIX reach SolidWorks after the Winder window their specs rely on.

What I'd run: MAINRED-ANIM now; BOW-CAD as the first SolidWorks task (after its spec fix, finding 7); HW-LIST4 on a
free worker; then PLATE-FIX and SAFE-GLUE (both small); TWIN-MESH, then E37-SWITCH; the trigger CAD tasks after
Gabriel's answer on the stops. PLATE-FIX's first choice is a material change only, so it could ride in BOW-CAD's
session and save one SolidWorks start and one audit.

TWIN-REVIEW-FIX sits behind TWIN-FE-TIME and TWIN-MESH. That is right (same files), but its cam re-solve "on Winder"
may land after 12-15 17:00. Trial 13 is the cam now in his CAD and is already solved and converged (FE-1212), so the
task may only need to register that field. Say so in the spec.

### 4. E37-SWITCH asks for protected edits and is circular on two rows

- Lines 6-9: "DESIGN_LOCK lines ... docs/established facts ... the run's acceptance texts in QUEUE.json". `run2/` is in
  `protected_paths` (`run2.py` 1896) and CLAUDE.md forbids writing `docs/established/`. DESIGN_LOCK is already
  switched. The worker should list what it finds there and leave the edit to the coordinator.
- Line 28 lists "the LimbClamp blind-bore corner (item 4)" and "the moving outer plate" for a 25 000-cycle verdict.
  The corner has no finite stress until BOW-CAD solves it, and the plate changes in PLATE-FIX. Mark both "judged in
  BOW-CAD / PLATE-FIX" and put the E37 and 25 000-cycle basis in those two specs.
- The fatigue re-judging is worth doing: it should close build-readiness items 8 and 9 (cam at 154 gr, about 0.96 at
  10⁵ by the review's estimate; Tensioner at knob (c), 0.81 at 10⁵).

### 5. SEAR-BUSH

- Written 12-14 08:26, before the R6 decision. Its gate says "hold ... compare row by row with today's values"
  (line 30-32). Add: R6 is ≤ −2° only, more hold preferred, and TRIG-HOLD's rest setting is found again on the Ø7
  roller geometry, with the bench sheet updated.
- Scope: a stock search on his sources, two layouts compared, the cheeks-as-fork variant, pin C, pins C/D, latch rows,
  a Monte Carlo with the sear's flex, Hertz, needle safety, sear sections, CAD, twin inputs, shopping list. TRIG-STOPS
  took four sessions for less. As one `needs_sw` task it holds SolidWorks through all of it.
- Its tests are `test_line_endings` and `test_twin_consistency` only, although it changes the trigger sims' inputs.
  The latch tests that pin those inputs should be in its list, with the §5 old-against-new rule.
- TRIG-STOCK depends on it only for an interference check against the roller. If SEAR-BUSH cards, TRIG-STOCK waits
  with it. Drop that dep, or reverse it.

### 6. SAFE-GLUE

- Line 6: "a Ø2 hardened dowel (ISO 8734 or the Ø2 stock already on the list)". The list's Ø2 stock is P11, 2 x 25.
  SAFE-SOURCE's rod runs from 0.5 to 31.5, cut to 31.0 (P29).
- TRIG-STOCK and SAFE-GLUE both call for Loctite 648; the list dropped 648 for 641 ("Order B ... 648 out"). One of the
  two tasks should settle which compound is on the list, and why.
- No dep between SAFE-GLUE and the trigger tasks. It edits only SafetyBolt, so that is fine; run it before them so
  their interference checks see the Ø2 neck.

### 7. Overlap, redundancy, scale

- No task repeats merged work. The cam bearing decision is closed (BOW-PAPER, CAM_BEARING, DESIGN_LOCK); BOW-CAD only
  inserts the part.
- BOW-CAD item 1: CAD-TOUCH read 69.79 g per side for the tip assembly against a 55-70 g band, before the bearing
  (about 2 g) and the POM spacers (+0.2 g). Expect it to leave the band. The spec should say what the worker does
  then: re-run the shot model with the real mass and report it, not card it.
- BOW-CAD's mirror side goes through `MirrorA. Cam`, which DESIGN_LOCK §6 lists as Gabriel's own edit (mates to
  repair). The spec should say "insert directly in the mirrored cam if the mirror misbehaves" (BOW-PAPER §1.4 step 5).
- PINS-SIMPLE's I2 and I8 are list-only in HW-SIMPLIFY (T2), and its idea 6 starts with a web search for a stock
  spring. In a `needs_sw` task they hold SolidWorks for nothing.
- TRIG-HOLD and TRIG-STOPS both edit `docs/trigger_hw/bench_sheet.md` at the same time. Expect one conflict.
- Not overkill at 5 000 shots: the LimbClamp corner (it yields on every shot as drawn), PLATE-FIX (u 1.01, fixed by a
  material change), TRIG-STOPS (first-shot failure), SAFE-GLUE (his ask).

### 8. Gaps before a first build

1. **`STOPS-CAD`** (finding 1).
2. **`BOW-BRINGUP`**, one page: staged first draws from 100 N, no full-draw release until the new stops are in, the
   CableKnob 5.0-5.6 N·m with threadlocker, clamp screws at 1.0 N·m and one re-tightening, string length ±2 mm and the
   served cord in the nut groove (0.023 mm at the top of the band), left/right cam timing, the nock marker test,
   250 gr first, chronograph for the 11 J floor, what to inspect after a dry fire (cams by hand, knob screws,
   Tensioner). Every value already exists in a handoff.
3. **`CUT-READY`**, last: whole-assembly interference and rebuild check, one STEP export, the mesh refresh, the Excel
   from main, and a table of every machined part with its last edit and "final" or "waits for <task>".
4. Still his call and not queued, fine to leave: cam step 10 (trial 18, R0.2 on edge 211), the plate pocket corner
   radii (build-readiness item 11), the riser rear corner (item 12).

### What I did not check
- Whether OutPlateV2 in TRIG-STOPS' boss list is the same part as PLATE-FIX's SliderBody_OutPlateV2.
- Whether the trigger halves' spring channel is already 4.3 in the CAD (SolidWorks not opened).
- TRIG-HOLD's and TWIN-FE-TIME's work in progress.
- Whether Winder's 12-15 17:00 limit still holds; it is quoted from the specs.
