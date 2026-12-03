# Spec for TRIG-FIX: trigger redesign after the final checks

Added 2026-12-03 by the coordinator under `DESIGN_LOCK.md` section 0. TRIG-CHK1 and TRIG-CHK2 verified TRIG-03's layout and found failures. Of the fixes they proposed, the only one that meets every limit, and touches no finished CAD (the trigger has none yet), is this redesign. The two checks then run again on its result.

## What failed (simulated, from the two check branches)
- **R8 trigger pull:** 20.8 / 36.3 / 63.2 N at r 38 and 517 N (μ 0.05 / 0.15 / 0.30), 23.6 / 41.6 / 72.8 N at 600 N, and up to 143.9 N on the finger band, against 15–30 N with a 45 N cap. Friction at the sear–trigger contact drives a 3.5× spread, so no finger position can satisfy R8.
- **R9a contact stress:** nose 3205 MPa at 2 mrad tilt and 4145 MPa at 5.6 mrad; release spine 4561–5598 MPa with no tilt; limit ≤ 3000 MPa.
- **Dry nut–sear release, R4 and R7** fail at dry μ 0.30 on the nut–sear contact. Oil there is rejected.
- **Insert tip fatigue:** 773.8 vs 763.5 MPa.
- **R12 closing:** the real PlateMidarmV2 top edge behind the eye stops the nut at +1.34°, so there is no capture at any μ.
- **Insert peel:** the bond is in tension in every phase, 119–213 MPa at the heel at 600 N μ 0.30, far above epoxy strength.

## Read first
- `git show run2/TRIG-CHK1:docs/handoffs/TRIG-CHK1.md` and `git show run2/TRIG-CHK2:docs/handoffs/TRIG-CHK2.md`: the full tables and the fixes with numbers.
- Start by merging both check branches into yours (`git merge run2/TRIG-CHK1 run2/TRIG-CHK2`) to get their scripts, including `LatchSpec.mu_st` and `docs/trigger_chk1/`. Resolve conflicts in favour of the more complete code.
- `docs/handoffs/TRIG-03.md`, and `DESIGN_LOCK.md` sections 0 and 3.

## Design scope (TRIG-CHK1 option (a), plus TRIG-CHK2's decisions)
1. **Sear–trigger stage:** a rolling tail contact (the twin with μ_st 0.005 gives r 38 pull 14.9–18.8 N, R4 ≥ 0.395, R7 3.19–3.24) and a finger groove at arm 30 ± 4.5 mm. R8 must land in 15–30 N at every μ and both loads, and never above 45 N.
2. **Release surface:** rolled, replacing the R0.1 edge (effective R ≥ 0.32 mm untilted, ≥ 1.08 mm at 2 mrad).
3. **Tilt control:** line-reamed plates and H6/h5 pins, for tilt ≤ 1 mrad. State the tolerance chain. If 1 mrad isn't credible, design R9a for the tilt that is.
4. **Insert:** ≥ 6.5 mm wide (tip 761.9 MPa) or a shoulder band b 0.02–0.05 (234.7 MPa). Choose under section 0.
5. **Insert heel captured mechanically** (DESIGN_LOCK section 3), with an undercut/dovetail wall or a 7075 hook over the heel. Size it for the full lift (about 442 N at 600 N μ 0.30, 381 N at 517 N), so the bond sees only shear and compression. Use the same choice for the trigger blade and the captive tail dowel.
6. **Nut closing:** relieve the nut (bottom R8 periphery, 1.03 mm²) or the midarm top edge (1.51 mm²), whichever undoes the least already-validated work, and never leave a ligament under 2.0 mm. Write the comparison down.

## Fixed constraints
The pivot bore stays at z 16.0. Materials: nut 7075-T6, sear 4140. Oil is allowed on sear–trigger, never on nut–sear. The latch is sized for 517 / 600 N. No rule, window or threshold is edited.

## Output
`docs/handoffs/TRIG-FIX.md`:
- every trigger part (nut, insert, sear, trigger halves) as lines and arcs in frame B, with materials and tolerances;
- a `## Decisions` section;
- a table rerunning every rule that failed above, at 517 and 600 N, μ 0.05 / 0.15 / 0.30, with nut–sear dry at 0.30.

This handoff replaces TRIG-03's handoff as CAD-D's geometry source. TRIG-CHK1 suggested bench-testing dry release on a physical part before committing. List that as a recommended test for Gabriel; it does not block this task.
