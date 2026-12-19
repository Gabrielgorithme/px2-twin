# SEAR-CAD: re-solve SEAR-7075D at its final geometry, fix the close-stop row, draw it on a working copy, re-check

Gabriel 12-17 approved the all-7075 sear changes in principle and asked that the upgraded plan from the two expert
reviews be applied. This spec is that plan as judged: `docs/sear_cad/JUDGEMENT.md` (what is stale and why, claims
checked, kept and rejected), with the two reviews beside it (`docs/sear_cad/review_fable.md`,
`docs/sear_cad/review_carbon.md`). Read the judgement before the reviews: where they differ, the judgement wins.

Tier 3 (CAD + audit verdict). Read first: `run2/DESIGN_LOCK.md` (lines on the all-7075 sear, no steel fallback, hobby
hardware, SolidWorks rules), `docs/handoffs/SEAR-7075D.md`, `docs/sear_cad/JUDGEMENT.md`, `docs/sear_7075d/`.

## Rules that hold throughout
- All 7075-T6, no steel sear, no limit lowered, no check redefined, stock hardware only, every new face named with its
  tool, setup and direction.
- **Gabriel's CAD is never saved without his approval of the specific edit.** Every edit is made on a working copy. His
  files (sear plates, trigger halves, assembly) change only after he has said yes to that exact edit, as the
  coordinator passes it on. "Approved in principle" is not approval of an edit.
- FE through `tools/fe`, at most about 3 GB per script, cached solves never relaunched, Winder one solve at a time.
- Labels on every number: simulated / hand / estimate / assumed.
- SEAR-7075D's files under `docs/sear_7075d/` stay untouched: copy what you rerun into `docs/sear_cad/`.

**Order matters: Part A can change the design, so no CAD is drawn before Gate A.** Part A, then Part B (CAD on a
working copy, then park for approval), then Part C (re-check on the read-back), then Part D (the bench-test list).

## Questions already with Gabriel (answers pending)
The coordinator has asked Gabriel questions 1, 4 and 5 below (section "Questions for Gabriel"). His answers arrive as a
`## Coordinator note` added to this spec (or in the unblock note).
- **Part A never waits for them.** Work out every row both ways where an answer changes it (for question 1: the row on
  the 0.2 mm calculated rule, and on the measured 0.35-0.45 mm gap).
- **Part B uses the answers if they have arrived.** If any of 1, 4, 5 is still unanswered when the working copy is done,
  the Part B card asks it again, with the approval questions 2 and 3.

## Part A: cheap re-solves (no CAD)

**A1. One set of constants.** hook.py:38-42, :72, :81, stop_dyn.py:33, :123 and pivot3d.py:41 still hold v −0.52 (axle
B(−201.8449, 0.6459)), rest −0.8053°, latch 2.8°, close 4.8°. Put the design point in one shared module read by all
scripts: v −1.00 (axle = B2 + v·D_LINE from `docs/sear_bush/bush_twin.py`, about B(−201.382, 0.518)), rest −1.55°,
latch 5.49°, close stop 7.71°. Copy the scripts to `docs/sear_cad/`; SEAR-7075D's files stay untouched.

**A2. Hook packaging and hand rows.** Rerun hook.py and hand_rows.py. Report: the contact window ψ and whether the
channel (R24.963 / R28.963, ψ −30.60..−1.06) still covers it with 2° at each end; bush-to-liner at open rest (was 0.537
nominal, 0.261 stacked); every clearance row, nominal and minus 0.276. If the channel moves, rerun hook_fe.py on the new
outline (two contact positions, adaptive check).

**A3. Stop dynamics.** Rerun stop_dyn.py at the new axle and rest, 4.0 mm liner, then add:
- the rebound: liner damping (state the assumed loss factor, give a low and a high case), followed 10 ms past the stop
  or to the next contact; say what the sear meets, with which face, at what energy;
- a liner 2× stiffer than the stiff reel (rows: Ø2 axle against 700, hook, needles);
- the trigger anywhere from 2.0° to its over-travel 19.9° at impact, and a fast pull (36 N held on the trigger after the
  break): contact position on the liner, including the lipless top 15°.

**A4. S12.** pivot3d.py with (a) the mask following the face (|y| ≤ face − 0.2) for every variant, (b) the pivot
reaction re-derived at v −1.00 / latch 5.49°, (c) one stacked run: boss 0.12, hold from y 6.0, bore play 0.008 and
0.015, (d) one refined one-piece-hub run with bosses, for comparison only. Pass: ≤ 460 MPa at 600 N on the stacked run,
no estimated +10 %. Also report the 25k row at the fatigue load with the same stress measure SEAR-7075C used for F3, and
say which it is. If it fails, in this order: boss Ø7 × 0.18 faced at assembly to the measured slot (side gap 0.05-0.08
per side); then the two-half sear split at y 0; then stop with `needs_human` and the options, all in 7075.

**A5. Close-stop row, done properly.**
- Correct the row: pad-to-sear worst gap is 0.089 / 0.098 / 0.164 mm (S1 / S2 / S3) on the 0.276 stack, 0.26 mm RSS;
  it does not meet 0.2 mm by calculation. Use one stack (0.276) for every clearance between trigger and sear; fix
  close_ear.py:175.
- Proposed fix: pad drawn 0.40 mm, filed at assembly to a 0.35-0.45 mm feeler gap with the sear latched, bedded on both
  halves with marking blue. Show the closing angle over that band (expected latch + 2.0..2.6°), where the 1.9-2.6°
  window comes from (nut cocking sweep), and how the gap is reached with a feeler gauge in the assembly; if it cannot be
  reached, give the bench method (halves and sear on pins in a plate).
- Snap energy: replace the assumed 5° snap angle by the cocking kinematics. Add the rebound energy from A3 if it reaches
  the pad, and the one-half-first contact. Row against 369.8 at 25k.
- The row reads "pass" only with Gabriel's yes to question 1 (measured gap in place of the 0.2 mm calculated rule).
  Until then it reads "open: waits for Gabriel's rule decision", with both numbers.

**A6. Latch twin, numbers only.** latch_wide.py at v −1.00 / −1.55: ≥ 300 Wide draws (500 if the runtime allows),
`chk1.corner_cases`, and a case with one common cutter offset on the sear and trigger outlines. Report failure counts
per row and the 95 % bound (0 of 300 → below 1 %). Second variant: the trigger rest re-set per draw on the existing
eccentric bushes; state the bench quantity that sets it and how finely it must be read. Repair the "p3d" compliance
path (line 34 names a run that does not exist; no run stores `u_rel_600_mm`) and run nominal on both compliances.

**A7. Hand checks.** Drop / jar-off: g level that overcomes the pull floor, today's trigger and with the hook (mass and
radius from hook.json; refined in Part C). Liner retention with the glue at zero: what holds the top 15° sideways and
radially. Side stack: 10.5 + 2 × boss in the 11.0 slot across three plate thicknesses.

**Gate A.** One table in `docs/handoffs/SEAR-CAD.md`: each row at the final geometry, nominal and stacked, old value
beside it. If v, rest, boss, pad, liner thickness or the channel changed, say so and update the numbers Part B draws.
If a row fails with no 7075 fix found, stop with `needs_human` (picture: the row's value against its limit).

## Part B: CAD on a working copy, then park for approval

Copy the sear plates, the two trigger halves and the assembly to a working folder; edit the copies only. Edit the
original sketch of each feature, no stacked patches. Gabriel's files are not opened for writing and not saved.
1. Sear cheeks: Ø6.0 × 0.15 boss (or A4's result) round the pivot bore on each outer face, edge break ≤ 0.1 mm, no
   chamfer; axle hole to v −1.00; lobe trim c 5.49°. Drawing note: pivot bore line-reamed Ø3 H7 with the three plates
   pinned; sear left bare (both notes follow Gabriel's answers to 4 and 5 if they have arrived).
2. Trigger halves: hook from §3 of the SEAR-7075D handoff at A2's geometry (channel 3.5 deep per half, full-round Ø4
   ends, 9.0 mm backing, belly lowered 2.0 mm, R1.5 re-entrant corners, cheek band cut at z_B −0.3, lips 1.2 mm);
   close-stop pad 0.40 mm conforming to the cheek edge at B(−205.10, 2.49), both halves (or what Gabriel's answer to
   question 1 asks for); trigger rest at −1.55°.
3. Liner as a part: TPU 4.0 × 7.0 arc, R2.0 ends.
4. For each new face: tool, setup, direction. `flat_mill_check`, `part_check`, zero rebuild errors, no missing mates on
   the copy. Inventory of Gabriel's CAD files (size, modified time, hash) before and after: unchanged.
5. **Park with `needs_human`.** The card carries one picture, `docs/cards/SEAR-CAD_edits.png`, made from the working
   copy: the sear cheek and the trigger half, before and after, each edit marked. The card asks approval for the exact
   edits, in Gabriel's template, as questions 2 and 3 below, with each edit listed (feature, dimension, old → new).
   It also asks again any of questions 1, 4 and 5 still unanswered. Nothing is saved into Gabriel's files before his
   yes.

**After the unblock.** The coordinator's note says which edits Gabriel approved. Apply exactly those to his files (the
run's backup zip checked first), with zero rebuild errors and the inventory showing only the approved files changed.
An edit he did not approve stays on the working copy only, and the handoff says so.

## Part C: re-check on the CAD read-back
On the CAD as approved (his files after the approved edits; the working copy for any edit not yet approved, labelled so):
- Latch twin on the read-back outlines: same draws and corners as A6.
- hook_fe on the CAD hook outline; S12 on the CAD sear; stop_dyn with the CAD inertias.
- Clearances in the assembly: frame mid plates against the hook's centre band above z_B 0 (the study's open check); nut
  cocking sweep against the close stop; sear rebound path; coil, leg, Tensioner; side stack in the slot.
- Mass and centre of mass of the trigger with the hook → the drop number.
- Final table as Gate A, read-back values.

## Part D: bench tests for Gabriel before cutting the real parts
1. TPU coupon drop: Ø7 rod, 0.25 and 0.40 J, on a 4.0 mm printed strip in a channel, room and fridge temperature; dent
   depth against A3's prediction.
2. Liner pull test in a scrap channel, no glue.
3. First sear cut as a test piece: plates pinned, line-reamed, pivot dowel as go gauge; 50 dry cycles on the latch,
   then look at the bore edge and the nose seats.
4. At assembly: file the pad to the feeler gap, blue on both halves; set the rest on the eccentric bushes as A6 defines;
   grease on pivot, boss faces and pad.

## Questions for Gabriel
1. (asked by the coordinator; pending) Are you okay for changing the clearance rule on the close-stop pad of the trigger
   halves, from 0.2 mm by calculation to a 0.35-0.45 mm gap you file and measure with a feeler gauge at assembly, for
   the purpose of closing the close-stop row without a new part?
2. (asked by this task with the picture, after Part B) Are you okay for changing the two sear cheek plates (a Ø6 ×
   0.15 mm boss round the pivot bore, the axle hole moved 0.48 mm, the lobe trimmed) and reaming the pivot bore with
   the three plates pinned together, for the purpose of passing the pivot-bore and latch rows in 7075?
3. (asked by this task with the picture, after Part B) Are you okay for changing the two trigger halves (the hook with
   its liner channel, a 0.40 mm close-stop pad, rest at −1.55°), for the purpose of stopping the sear on the bush and
   replacing the close-stop dowel?
4. (asked by the coordinator; pending) Are you okay for buying a Ø3 H7 reamer, feeler gauges, marking blue and a small
   pull gauge if you do not have them, for the purpose of fitting the sear at assembly?
5. (asked by the coordinator; pending) Are you okay for leaving the sear plates bare (no anodise), for the purpose of
   keeping their fatigue strength? And did you plan to anodise the trigger halves?

## Acceptance
- Gate A table and final table in `docs/handoffs/SEAR-CAD.md`; every row of SEAR-7075D's table re-stated at v −1.00
  with its label.
- The close-stop row no longer reads "pass" on 0.185 mm.
- Latch rows carry a draw count ≥ 300 and a failure bound.
- Working-copy CAD with zero rebuild errors; Gabriel's files unchanged before his approval (inventory diff), and after
  it only the approved edits applied.
- The bench list and the five questions, with Gabriel's answers where given, in the result block.

## Coordinator note (Gabriel 12-18)
- **Close-stop pad**, replacing the judge's "draw 0.40, file to 0.35-0.45": draw the pad 0.25 mm on both trigger
  halves. Cut each pad face in the same clamping as that half's pivot bore and dimension it from that bore. Cut both
  frame pivot holes in one setup. For trigger-sear clearance rows, use the bore-datum stack of 0.156 mm instead of
  0.276; its ±0.05 bore-to-face band is an assumption about one-clamping accuracy, not a measurement. Expected worst
  gap 0.259 mm against the 0.2 rule, stop at latch +2.5° nominal. Assembly gets one feeler-gauge check, filing only if
  it fails; the 0.40 filed pad is the fallback. Before CAD, check the worst-case stop at latch +3.4° against the nut
  cocking sweep (step A5); if it fails, park. Basis: `docs/sear_cad/pad_alt/` (pad_options.py, pad_clear_vs_d.py,
  pad_options.png). Gabriel's approval: "Yes" to "changing both trigger halves so the close-stop pad is drawn 0.25 mm
  and its face is cut in the same clamping as the pivot bore and dimensioned from it, with one feeler-gauge check at
  assembly, for keeping 0.2 mm clearance to the sear without filing".
- **Fitting tools:** yes. The bench list may include a Ø3 H7 reamer, feeler gauges, marking blue and a pull gauge, if
  he lacks them.
- **No anodizing on any part.** The sear stays bare and greased.

## Coordinator note 2 (Gabriel 12-18, release lock)
- **Decision** (Gabriel 12-18: "Let's do this then"): grease or MoS2 film on the sear's nose dowel and pivot; the sear
  is drawn as it is now. One slow-release bench check per build; de-cock only with the cocking aid. DESIGN_LOCK's old
  "oil rejected on the nut-sear contact" line is superseded. Basis: `docs/sear_cad/release_lock/` (judge, Carbon and
  Fable reviews).
- **Gate A:** record the release row as **LUBRICATED**, with the judge's exact-kinematics numbers: worst build = draw
  125, dip 16.06°; greased margin **+3.7°** with the pivot greased, **+1.1°** with the pivot dry. State that the
  release relies on lubricant plus shot momentum (rough estimate: fires to contact μ 0.45, label `estimate`), not on
  geometry; a slow push on dry steel can hang.
- **No release geometry change.** Options (b) and (c) of the card are dropped; Part B proceeds on the geometry as it
  stands.
- **Part D** (bench list and build sheet) gets: the per-build slow-release bench check (string on the cocking aid,
  trigger held, string eased forward slowly; the sear must release without stopping, lubricated); the de-cocking rule
  (de-cock only with the cocking aid; a bow that hangs is pointed downrange and the string put back on the cocking aid,
  never knocked); greasing the nose dowel and the sear pivot at assembly and at maintenance.
- **Optional, separate:** an iglidur pivot bush study runs as its own task, outside SEAR-CAD; it does not block Gate A.

## Coordinator note 3 (Gabriel 12-18, stale geometry)
The 2D studies read a trigger outline frozen on 12-03 (`docs/cad/CAD-D3/trigL_faces_after.json` through
`docs/trigger_hw/hw_geom.py`); SEAR-BUSH re-cut the roller pocket on 12-16, and the frame plates changed with STOPS-CAD.
Basis: `docs/incident_stale_geom/` (REPORT.md, scale.png). Gabriel 12-18: "Do what Fable said". In this order:
- **Read back** both trigger halves (TriggerLeft, TriggerRight) and the frame plates from Gabriel's **untouched current
  CAD**, not the working copy with the hook attempt drawn. Record each file's hash and time with the read-back.
- **Re-run the close stop** on that read-back and confirm "never touches" (-1° to +14°) on the untouched file. Re-run
  the hook rows on it: `hook_fe.py` (FE), `partb_geom.py` (Part B geometry) and the hook centre band against the frame
  plates, with the STOPS-CAD boss.
- **Run TRIG-STOCK's latch follow-up**: latch twin and TRIG-CHK1 rows (pull floor, cap, creep) on the final springs,
  plunger and stop bolt.
- **Draw only after that.** No Part B drawing, and no card to Gabriel on a geometry margin, before these rows are on the
  read-back (DESIGN_LOCK, "CAD read-back first").

## Coordinator note 4 (Gabriel 12-19, sleeve locating pocket)
Gabriel's suggestion, his words: "let's make a small imprint on midplate and have the sleeve fit into it, so it's
cleanly aligned and can't drift." Context: the TPU SearStopSleeve (OD 6.5) is intentionally 0.4 mm eccentric to its
Ø2.9 dowel (TRIG-STOPS2), so the TPU facing the sear tooth is 2.15 mm thick (stop strain 0.358, limit 0.40 at 408 N,
softest reel). Today it has to be fitted with its mark toward the sear.
- **Design** a locating pocket in the mid plate (both plates if the sleeve spans them) that keys the sleeve's
  orientation. Simplest candidate: a round pocket for the Ø6.5 OD centred on the OD axis, 0.4 mm off the dowel, so the
  two non-coaxial cylinders lock rotation. Use a flat or small tab instead if 0.4 mm eccentricity is too weak for TPU.
  The sleeve grows by the pocket depth.
- **Check in context**, with geometry read back from his current CAD first (DESIGN_LOCK, "CAD read-back first"):
  mid-plate stress and wall to the nearest edge or hole (home-machined 7075, millable from one side with a standard end
  mill), the stop rows (strain stays ≤0.40), and no new clash. Keep everything already checked.
- **Show Gabriel** the exact edit with a before/after picture (`run2_state/cards/SEAR-CAD_pocket.png`) via a card
  before saving his CAD. This new edit is not covered by the overnight Fable gate until he has approved the drawn
  version.
- **Order:** after the tooth FE convergence item, or alongside it if convenient.

## Coordinator note 5 (Gabriel 12-19, the sear stop decisions in order)
**Note 4 (the mid-plate locating pocket for the 95A sleeve) is void:** the round TPU SearStopSleeve and its stop dowel
leave the sear stop, so there is no sleeve to key. Do not draw it. The decisions since, in order, as recorded in
`run2/lock/7_order_and_later.md`:
1. **12-19 ~14:25** (superseded in part): "Sear stop: flat face on the sear + keyed TPU block in Flexfill 98A (Gabriel
   12-19 ~14:25, "Flat face + 98A (Recommended)", his answer to SEAR-CAD's card)." Its sentence "The sear-spring coil
   (pin D) and the stock spring stay where they are" no longer holds.
2. **12-19 ~15:20** (superseded by 3): "Sear stop room: move the pin D coil + stiffer stock spring (Gabriel 12-19 ~15:20,
   "Move coil + stiffer spring (Recommended)", answer to SEAR-CAD's card ...)."
3. **12-19 ~20:55** (in force): "Sear stop, the exact CAD edits (Gabriel 12-19 ~20:55, "Yes, apply all (Recommended)",
   answer to SEAR-CAD's edits card `docs/cards/SEAR-CAD_edits.png`; applied by SEAR-CAD session 21 ...)." The five edits:
   flat stop lug on the Sear; pin D moved 2.5 mm to B(-210.50, 12.25) in the six slider plates; backer slot replacing the
   stop-dowel hole in the two MidPlateV2; stock SearSpring 1.4 mm wire / OD 7 / 3 turns (Amazon.fr B0CZYLVJ4M); new
   StopBlock98A (Flexfill 98A) and BackerBar7075.
4. **12-19 ~23:00**: A. Slider is updated to match by a separate task, SEAR-ASM ("Yes, update it (Recommended)"), and the
   cocking-margin / soft-98A margin study is SEAR-MARGIN ("Find geometry margin (Recommended)"). Neither is SEAR-CAD's
   work: finish the merge rework only, with no further CAD edit.
