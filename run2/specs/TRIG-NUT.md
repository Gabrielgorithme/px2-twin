# Spec for TRIG-NUT: the nut under the catch insert, stiff enough with the glue at zero

Added 2026-12-03 14:25 by the coordinator under DESIGN_LOCK section 0, from TRIG-MFG's stop (`docs/handoffs/TRIG-MFG.md` on branch `run2/TRIG-MFG`, commits 16ec6337 and a6e79c9d; read it first).

## Why
TRIG-MFG redesigned the trigger for Gabriel's lying-flat machining. The trigger halves and release block pass (Ø1 dowel capture), and so does every metal-only retention row of the new end-mill nut pocket ("newD"). But with the glue counted as zero, **the thin 7075 strip under the catch insert bends too much** at 600 N μ 0.30:
- the current TRIG-FIX nut: **566 MPa** (Sy 503), so the validated design already fails this check in the same model. TRIG-CHK2 never ran it as a check: pass 2 saw this bending as the "doubler effect" that opens the bond;
- the end-mill pocket newD: **1530–1548 MPa** at the shoulder relief (L2; hand 856 × Kt 1.7).
No corner geometry fixes it. Glue can't help either: DESIGN_LOCK section 3 counts it as zero, and TRIG-MFG-B showed every bond line in this pocket goes into tension.

## Decided before this task
Route (c) of TRIG-MFG's card: **the bending goes into steel, or into more aluminium**. Compare at least:
1. **A longer steel catch part** that reaches from the catch tip to the nut's pivot pin (or another strong anchor), so the steel carries the bending and the aluminium only locates it. It is wire-EDM cut from hardened steel and bought from the cheapest source (PCBWay), so its outline is free.
2. **A thicker nut section under the catch** (an outline change), with the nut closing on the real midarm eye re-run.
3. Any better idea you find, such as a steel nut body for the catch zone, or a different load path from the sear into the pivot pin.
Choose under section 0: the option that passes with the glue at zero and disturbs the least, preferring the one that keeps the latch and the nut outline where they are. Say why, with numbers for each.

## Rules (from TRIG-MFG, unchanged)
- `run2/specs/TRIG-MFG.md` applies in full: machining rule (7075 internal profile corners ≥ R1.1, R0.6 strict minimum, no side milling, no second set-up); **preserve every existing function**, with a function list and numbers before and after; keep the latch (catch face, catch edge, sear contact, angles, pivot positions); metal-only retention in every in-plane direction; sideways held by adhesive (Gabriel's choice).
- DESIGN_LOCK section 3: steel catch parts 58–61 HRC, hardened before final shaping, cheapest source.
- Start from TRIG-MFG's work (its newD pocket, its FE models and scripts, its block and halves design, which stays as it is). Don't edit TRIG-MFG's files in place: copy them.

## Checks (glue at zero, 600 N μ 0.30 and 517 N, tolerance spread)
- **The nut under the catch**, the new check: max principal and von Mises stress against Sy 503 at the governing points, converged (L1 → L2).
- TRIG-MFG's metal-only retention rows, the nut thin sections (pocket to pivot bore), tip fatigue, R9a/R9b at the sear contact, and the nut closing on the real midarm eye if the outline changed.
- If no option passes, stop with `needs_human` in plain words.

## Output
`docs/handoffs/TRIG-NUT.md`: the options compared with numbers; the chosen design; the function list; the checks table; the corner list; a drawing table in the CAD-D format for CAD-D1 (it supersedes TRIG-MFG's and CAD-D's nut and insert geometry); a supplier note for the steel part(s); `## Decisions`.

## Follow-up after Gabriel's choice (12-03 17:05): option (a), one-piece hardened-steel nut (C-open)
Gabriel chose **(a)**: the whole nut is one hardened tool-steel part, bought (he will get quotes from PCBWay or JLCCNC). There is no insert any more. The 7075 acceptance above is superseded by this section. Finish on the same branch:
1. **Scallop-fill blend:** blend the top end of the scallop fill (local s -2.99, z -1.43) tangentially. Show it converged L1 -> L2 below 1000 MPa at 600 N mu 0.30 and below 763.5 MPa at 517 N. Do the same for the riser R1.0 fillet, the tip-end R0.15, the thin sections and the bore.
2. **Latch re-check on the modified outline:** the sear and its dowel clear the blend in every pose of closing, latching and release. Re-run TRIG-CHK2's closing (`docs/trigger_chk2/chk2v2_closing.py`) on both midarm eyes (R4.0 and R4.75 / Ø5.1, as TRIG-CHK2 did). Re-run TRIG-CHK1's latch rows; read R9a at W 6.60. If the sear doesn't clear, stop with `needs_human` in plain words.
3. **Function list:** before and after (section 4 of the handoff), completed with these checks.
4. **Drawing table:** the steel nut in the CAD-D format (frame B, true lines and arcs with dimensions) for CAD-D1, plus the corner list.
5. **Supplier note for a quote** (PCBWay / JLCCNC, qty 3):
   - the material options they normally stock (A2, D2/SKD11 or the cheapest suitable equivalent), with hardness 58-61 HRC;
   - the process order: features milled annealed, then harden, then grind and wire-EDM with skim cuts;
   - the critical dimensions and tolerances, and the surface notes;
   - the files the quote needs (STEP plus a PDF drawing; CAD-D1 makes them).
6. Supersede the TRIG-MFG insert data where it is stale; record DESIGN_LOCK-relevant facts in `## Decisions`.
TRIG-GLUE studies the adhesive alternative in parallel. Don't wait for it.
