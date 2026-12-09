# Audit FE-KNOB #1 — PASS-WITH-NOTES
Run 2, 2026-12-09T12:19:38+01:00, branch `run2/FE-KNOB`.

The merge from main and the knob numbers both check out, so the verdict is PASS-WITH-NOTES with no blockers. Since the last audit the only change is that merge. It doesn't touch the knob files or the handoff, and the branch itself changes nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.

- **Loads:** the cable tensions match FE-BOW's `TENS_LOADS` and the DRY-PAST table. Every solve is in equilibrium to under 0.0001 %.
- **Groove:** the hand row works out to 44.4 MPa per 1000 N against the FE's 46.73. At the 7284 N past-brace dry fire that gives 340 MPa against yield 276, margin 0.81. This failing spot is reported openly, matching the hand row; it isn't hidden or waived. The two-density checks change by 1.4 % (groove) and 1.35 % (countersink), so both are converged.
- **M6 screw:** I redid the statics by hand. The cone's wedge lift is 4/π of the side load (1.273), and the moment at the ear face is 2.34 + 4.58 ≈ 6.92 per unit Ts (FE 6.97). On the minor diameter (4.773) that gives about 735 MPa per 1000 N in von Mises, or 1256 MPa at the 1708 N shot. The tight-joint shear (4/3·V/A) is 127.3 MPa at 1708 N, exactly the hand row.
- **Tests:** none weakened. No test in the tree yet uses main's new riser u < 1 exemption, so it doesn't affect this branch.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The M6 loose-screw result (735 MPa per kN, 2.75 x m6_screw_no_preload, 'a loose screw would yield at a 154 gr shot') comes from a one-sided cosine bearing on a frictionless cone with the head free to tilt. Neither the cone's tilt restraint on the far side nor friction on the ear face is modelled, so it is an upper estimate. Later tasks should treat it as conservative. The tight-joint row m6_screw_shear governs and matches the FE.",
    "Handoff section 2 says 'every fix carries 100.0 % of its load'. That holds for the bush and the clamp only: the knob's two fixes carry 121 % (seat) and 68 % (underside), a cancelling couple. Equilibrium holds, so this is wording only.",
    "The only change since the last audit is the merge from main (Abaqus colour scale, FE-HANDLE fields, the riser test exemption in DESIGN_LOCK). It touches no FE-KNOB file, and no test in the tree uses the u<1 exemption yet."
  ],
  "summary": "Checked the merge delta and protected paths, and re-derived the groove (hand 44.4 vs FE 46.7 MPa/kN, 340 MPa at 7284 N, margin 0.81, matching the hand row), the M6 wedge 4/pi, moment, von Mises (1256 MPa at 1708 N) and shear (127.3) against fe_knob_results.json; two-density changes 1.4 %. The numbers hold and no test was weakened, so PASS-WITH-NOTES."
}
```
