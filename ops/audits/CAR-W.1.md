# Audit CAR-W #1 — PASS-WITH-NOTES
Run 2, 2026-12-05T17:37:42+01:00, branch `run2/CAR-W`.

The countersink blocker is fixed and nothing in the new joint is wrong enough to block. Verdict: PASS-WITH-NOTES.

**What changed.** The M3 countersunk screw is gone. It is now an M2.5x16 ISO 4762 class 12.9 socket head screw in a Ø4.8 x 2.6 counterbore at C (6.00, 24.00), tightened to 0.57 N·m with oil on thread and head. The walls are restated with the counterbore, the head–spacer joint is re-checked using the real SliderSpacer outline, and D5 lists each alternative with numbers.

**How I checked it**
- **Script reproduced.** I ran `spacer_joint.py` with its output sent to the scratchpad. The result is identical to the committed `spacer_joint_metrics.json`, and the branch was not touched.
- **Walls, by hand.** Counterbore radius 2.4 at z 24.0: 24.0 − 2.4 − 21.2 = 0.40 to the window ceiling, and 26.89 − 26.4 = 0.49 to the top edge. Both match. The M2.5 head (Ø4.5 x 2.5) sits in the Ø4.8 x 2.6 counterbore with its top at |y| 9.90, below the 10.0 outer face. That avoids the stow-sweep problem: the sweep passes 0.062 mm from IgliCoating and meets OutPlateV2 from |y| 10.5.
- **Preload, by hand.** Thread and head friction, with the head friction radius taken as (4.18 + 3.1)/4 = 1.82:
  - μ 0.10: 570 / (0.2006 + 0.182) = 1490 N
  - μ 0.14: 570 / (0.2527 + 0.2548) = 1123 N

  Both match the file.
- **Thread engagement.** 16 − 3.5 − 7.8 = 4.7 mm, so the screw tip ends at |y| 8.6. Matches.
- **Recorded facts.** Each one matches the file it names: 1094 / 1606 N needed to keep the face closed, the 1123–1490 N preload band, the 0.06 mm sweep, the −0.20 countersink wall, and 1498 / 2200 N for the old M3 position. The labels (hand, simulated, CAD mesh) are correct.
- **Head bearing.** 248.8 MPa at E40 against a 250 MPa allowable. At 600 N, which is a one-off overload, the joint opens and the fully-open upper bound is 315 MPa. That is below yield, and the handoff says so openly.

**Why the notes don't block.** The thin margins all rest on stated assumptions and are disclosed. None of them lowers one of Gabriel's limits.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The no-gap margin at E40 is thin: 1.03 at the high-friction end, and 0.91 if assembled dry, which leaves the screw at roughly 46 MPa alternating stress, close to the endurance limit of a small 12.9 thread. Oil on thread and head is therefore a must-do assembly step. CAD-CARW and Gabriel should see it on the drawing or build note, and a thread-locker would change the friction band.",
    "At E40 the head bearing (248.8 MPa) sits right at the 250 MPa allowable, so the torque cannot be raised to recover preload margin. Any later change to friction or torque must re-run spacer_joint.py.",
    "C10 (the section through the counterbore and the head-to-lane hand-over: SF 1.68 at E40, 1.15 at 600 N, peak assumed as 2 x mean) is a hand check, not FE. The 0.40 mm wall beside the Ø4.8 counterbore has a stress concentration that is not modelled (Kt about 3 gives roughly 180 / 265 MPa, still under 455). The CalculiX follow-up named in D7 should cover it.",
    "spacer_joint_metrics.json key 'x_scan_z24.045' is mislabelled: the scan runs at z_C 24.00 (zs = 24.0).",
    "The handoff summary still says 'The tooth, the plate and the screw joint hold ... at 600 N on the hooks'. With the M2.5 the joint opens at 600 N; it stays elastic, and D5 and C4 say so. Wording only."
  ],
  "summary": "Round 2: checked only the countersink blocker and the rework diff. Re-ran spacer_joint.py (output identical to the committed JSON), checked the counterbore walls (0.40 / 0.49), torque-to-preload (1123-1490 N), engagement, sweep clearance and every recorded fact by hand. The M2.5 counterbored joint fits with real walls and the joint re-check is sound: PASS-WITH-NOTES."
}
```
