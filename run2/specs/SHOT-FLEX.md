# Spec for SHOT-FLEX: how much of the stored energy really reaches the bolt on p2_sized? (study, coordinator 12-11)

Added 2026-12-11 by the coordinator, from `docs/ballistics/efficiency_gap_2026-12-10.md` (read it first; copied from the coordinator's 12-10
investigation). Its findings:
- The twin's η is 0.814 on p2_sized at 154 gr: BAL-03, with the string mass lumped at the nock and no BAL-11 losses.
  That gives 11.72 J against the 11 J floor (DESIGN_LOCK §2).
- With BAL-11's four losses scaled from the frozen preset (never run on p2_sized), η is about 0.78.
- At the soft end of the EA band it is about 0.74 (10.7 J), under the floor.
- The 1-DOF model moves tips and cams only along the static draw path. The roughly 70 % of energy held in the moving
  bow is handed back almost without loss.

## Do
1. **BAL-11's four losses on p2_sized** (`docs/ballistics/losses.md`): run them for 154 / 250 / 400 gr, at EA 158.9 /
   222.5 / 270.2 kN.
2. **The missing physics.** Model the limb's own flex off the static path: tip and cam mass on the limb's modal
   stiffness, relative to the quasi-static shape. Use `shot_dynamics` / the string model; a 2-DOF or few-mode limb is
   enough. Quantify the hand-over loss and the energy left in the limbs and cams at bolt separation.
   - Converge it: halve the step and change the mode count.
   - Cross-check the 1-DOF limit: rigid flex must give back the BAL-03 number.
3. **The η band** per bolt and EA: KE against the 11 J floor, and the 154 gr margin. Compare with the evidence band in
   EFFICIENCY_GAP §3 (0.55 / 0.70 / 0.86 at 2.16 gr/lbf).
4. **Recommendation:**
   - which η the twin's floor check should read;
   - whether the flex model belongs in the twin (a follow-up edit list, not done here);
   - what Gabriel's chronograph shot plus luggage-scale draw curve would settle (EFFICIENCY_GAP §4). 47.0 m/s is the
     floor whatever η is.

## Rules
- Study only: scripts under `docs/ballistics/shot_flex/`. No twin code or default change, and no check redefined.
- If the floor is missed at nominal EA, say so plainly. Gabriel decides (DESIGN_LOCK §2 energy line). Stop with the
  best numbers: no proposal to relax 0.77 %.
- Labels honest: `simulated` / `estimated` / `assumed`.

## Acceptance
- Loss table on p2_sized (4 losses × 3 bolts × 3 EA).
- Flex model with a convergence and 1-DOF cross-check.
- η / KE band vs 11 J.
- Recommendation and follow-up list.
- `docs/handoffs/SHOT-FLEX.md` with the plain verdict first and `## Decisions`.
