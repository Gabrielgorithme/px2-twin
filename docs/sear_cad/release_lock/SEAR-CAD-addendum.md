# SEAR-CAD spec addendum (draft 2, Fable judge 2026-12-18): release lock, solved in context

Status: **draft for the coordinator. In force only after Gabriel's answer to the question at the end.**
Basis: `C:\PX2work\scratch\sear_lock_judge\JUDGEMENT.md` (first part), `verdict_context.png`.
Criteria (Gabriel 12-18): solve in context, keep what is solved, hobby-project rigour.

## Decision proposed
No geometry change. The release row closes on: lubricant on the nose dowel and the sear pivot, a per-build
slow-release bench check, and a de-cock rule. Options (b) and (c) of the card are dropped. Gate A then closes and
Part B starts on the geometry as it stands.

## If Gabriel says yes: steps

**L1. Release row, re-stated honestly (no new solve).** Replace "2 of 300 at μ 0.30, ≥ 7.8° greased" by:
- exact dips 16.06-20.49° (300 Wide builds, computed, judge's `study_mc.json`);
- lock angle = atan μ + pivot term asin(1.5·sin(atan μp)/5.07) + 1.3° springs (hand);
- greased 0.15 / 0.15: 0 of 300 locked, worst margin **3.7°**; static-safe to contact μ **0.22** (pivot greased);
- dry pushed slowly: every build can stop in the dip (stated, accepted corner, caught by L3);
- real shot: momentum, estimate to μ ≈ 0.45, label `estimate`.
Accept: the row carries these numbers and labels; option (b) is recorded as a step artefact.

**L2. Twin test fix, small.** Release sweep with a sear step ≤ 0.02° through the dip (or a root-find), so the reported
dip is the true minimum. Accept: draw 154 16.71 ± 0.1°, draw 0 20.29 ± 0.1°, same dip at v −0.52 and v −0.60.
Adding the pivot term to `free()` is welcome, not required.

**L3. Bench list and build sheet (Part D text only).**
- Slow-release check, per build, at assembly and after any strip-down: string on the cocking carriage, trigger
  pulled and held, string eased forward slowly, 10 times lubricated: the nut pushes the sear through without
  stopping (**must pass**). Then 10 times wiped dry as handled: result noted (information, not a reject).
- Lubricant: the grade Gabriel names, on the nose dowel, the sear pivot and the task's existing grease points;
  renewed each session.
- De-cock only on the carriage. A bow that hangs after the trigger is pulled: downrange, string back on the
  carriage, never knocked.
- Retrofit trigger: a stop in the lubricated check, any hang in use, or scoring on the dowel → option 2 below.
- The card's "20 dry + 20 greased shots" gate is dropped: shots test momentum, not the lock.

**L4. DESIGN_LOCK line 156** gets Gabriel's wording (coordinator edit, with his quote).

**L5. Latch rows:** nothing to re-run. The 300-draw batch at μ 0.05 already covers a lubricated nose (0 no-latch,
creep ≤ 3.80°, floor ≥ 16.21 N). State that in the Gate A table.

## What stays valid
Everything: nut, sear, nose dowel, pivots, axle v −0.52, hook and channel, stop, close-stop pad 0.25 mm, latch batch,
S12, frame.

## If Gabriel says no (no lubricant on that contact): option 2, the Ø3 roller sleeve
Hardened sleeve Ø3 × Ø1.5 turning on a hardened Ø1.5 pin at today's dowel centre. Steps: (1) solve pin bending and
the cheek hole edge (F3 ≤ 369.8 MPa at 897 N; pin estimate 0.5-0.9 GPa); (2) CAD fit: sleeve turns freely, ≥ 0.2 mm
to the 7075; (3) latch batch at μ_ns 0 only; (4) release row: worst margin ≥ +1.5° at journal 0.30 / pivot 0.30
(judge: +1.6°), ≥ +4° with the pivot greased (judge: +4.0°). Source of the sleeve to be found first (not seen in
stock; a Ø4 × Ø1.5 drill bush DIN 179 exists at a German shop and is option 3, which re-runs the latch batch).

## Question for Gabriel (his template)
"Are you okay for allowing grease (or a dry MoS2 film) on the sear's nose dowel where the nut touches it, lifting the
'no oil on the nut-sear contact' line for that dowel, for the purpose of keeping every part exactly as drawn and
going on to Part B, with one slow-release bench check per build?"
