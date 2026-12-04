# Audit SAFE-NEW #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T10:50:19+01:00, branch `run2/SAFE-NEW`.

I found no blockers on this branch. The verdict is **PASS-WITH-NOTES**.

**What I verified**
- **Diff scope:** the branch adds `docs/handoffs/SAFE-NEW.md` and four files under `docs/safe_new/`. Nothing under `run2/` or `ops/` changed, nor `CLAUDE.md` or `.gitattributes`.
- **Reproducibility:** I re-ran `safe_new.py` and it gives byte-identical JSON.
- **Lever direction:** the 11-30 midarm sweep reaches x −300 and z −84. That confirms the crank turns down and back, so the script's sign is right.
  - The lever's swept area never enters the box x −219…−200, z 0…12.9 (it comes within 1.3 mm of it).
  - The bolt is 5.03 mm from the sweep.
  - The script leaves the midarm out, so I checked it myself: it is 11.7 mm from the bolt and 10.9 mm from the new tooth.
- **Safe stop angle:** I worked out the keyhole-waist contact by hand and got 1.034°, the same as the script. Halving the step gives 1.035°, so it is converged.
- **Break angle and margin:** the TRIG-HW twin rows show that rest + break is constant (2.80–3.38° absolute). So a safety fixed to the frame really is independent of the rest setting.
  - The worst-case stop is 0.16–1.91° (±0.87° for 0.1 mm combined error at r 6.564).
  - That leaves 0.89° to the break.
- **Clearances:**
  - New tooth: clear of the MidPlateV2 trigger window and the Tensioner slab.
  - New detent groove and anchor: 2.2 mm from the nearest plate hole, and well apart from CAD-D5's stop-bolt detent groove (which runs x −218 → −222.9).
- **Hand recalculations that match the JSON:**
  - Bolt force: 150 × 32.16 / 6.564 = 735 N.
  - Stresses: neck 773 MPa, bearing 80 MPa, plate shear-out 63 MPa.
  - Detent: k = 7.19 N/mm, wire stress 1432 MPa, about 9 N push.
  - The CAD change-list cap centres are correct.
- **Recorded facts:** each one I checked is in the file it names and labelled correctly.
- **Latch and stops:** the stop bolt, the nut and the latch contacts are untouched, so TRIG-CHK1/2 don't need re-checking.

**Notes (none changes a pass/fail)**
1. **Margin under load:** the 0.89° margin is the contact angle only. At the 150 N yank the bolt bends about 0.024 mm (about 0.21°), and the hardened bolt will dent the 7075 keyhole edges (my estimate: about 0.1–0.3°, part of it permanent). That leaves roughly 0.4–0.6° before the break, so it still holds. At the 45 N pull cap the effect is under 0.1°.
2. **Keyhole blends:** the R0.3 rounded edges in the CAD list are not in the script. They move the stop by +0.04° (1.074°).
3. **Tight tolerance at the bench rest:** in the worst-case tolerance stack, Safe still engages up to a rest of +0.16°, against a bench rest of up to +0.10°. That is only 0.06° to spare. Holding the keyhole and plate hole positions to ±0.03 mm (within the CNC's ability) would fix it.
4. **Detent groove room:** the 1.6 mm groove lets the wire lift 0.40 mm, and it needs 0.334 mm. Hold the groove position to ±0.03 mm or widen it to 1.8 mm.
5. **Existing stop-bolt detent wire (already there before this branch):** the builder's own estimate gives it 1.57× its tensile strength when it pops out. By the same model it is already about 1.06× when seated, so it would take a permanent set on assembly. That should go to a follow-up task.
6. **Small inconsistencies:** the plate-frame coordinate and the "6.390 from the pivot hole" dimension disagree by 0.003 mm. The wire centre is quoted at y 12.10 while the groove's mid-depth is 12.05. Both are negligible.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Safe margin 0.89 deg is geometric first contact only: bolt bending at the 150 N yank (~0.024 mm, ~0.21 deg, my unit-load integration on the builder's support model) plus local bedding of the keyhole waist edges (Hertz on R0.3 corners far above 7075 yield, ~0.1-0.3 deg) leave ~0.4-0.6 deg to the 2.80 break; still holds, negligible at the 45 N cap. Worth a line in sec. 3 and the bench check.",
    "R0.3 convex blends at the keyhole waist (CAD list) are not modelled; with them the nominal Safe stop is 1.074 deg instead of 1.034 (+0.04 deg).",
    "At the worst +-0.05/+-0.05 stack the Safe stop falls to 0.16 deg, only 0.06 deg above the bench rest limit +0.10, so Safe barely engages; tolerance the plate hole and keyhole positions to +-0.03 (within Gabriel's CNC) in the CAD task.",
    "Detent groove 1.6 wide gives 0.40 lift vs 0.334 needed (0.07 spare); hold its position to +-0.03 or widen to 1.8.",
    "Pre-existing: by the builder's own model the CAD-D5 stop-bolt detent wire (d0.5, leg 4.9, 0.41 preload) is ~1.06 Rm already seated (1.57 at pop) and will take a set on assembly; raise it as a follow-up task rather than an idea.",
    "Midarm sweep is not in safe_new.py's lever footprint; checked independently with trig_hw.midarm_sweep (eye R4.75): 11.7 mm to the bolt, 10.9 mm to the tooth. Worth adding to the script.",
    "Minor: plate-frame Y 26.3867 vs '6.390 from the pivot hole' differ by 0.003; wire centre y 12.10 vs groove mid-depth 12.05. Both negligible."
  ],
  "summary": "Re-ran safe_new.py (identical JSON) and checked the Safe stop analytically (1.034 deg) and with a halved step, the absolute break from the hw_twin rows, the lever direction and window, midarm/Tensioner/MidPlateV2/groove clearances, and the loads and detent by hand; no file changed under run2/, ops/, CLAUDE.md or .gitattributes. Every acceptance line is met and the recorded facts are labelled correctly; the notes cover margins under load, tolerances and a pre-existing wire-stress item: PASS-WITH-NOTES."
}
```
