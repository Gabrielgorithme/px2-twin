# Audit TOY-STOP #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T01:39:42+01:00, branch `run2/TOY-STOP`.

**Verdict: PASS-WITH-NOTES. Nothing blocks.**

The branch adds only new files under `docs/toy_stop/` and the handoff. It touches nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `px2_twin/`. All five acceptance lines are answered:
- **Releases:** five release angles, each with its energy band.
- **Load path:** traced from the CAD meshes. The slider noses touch first, then the lever lands on the body after another 0.45°.
- **Impact estimate:** every input is labelled, and the hand-over kick is checked the same way.
- **Verdict for Gabriel:** stated plainly, including the finger hazard and the cheapest changes.
- **Play marker:** it stays, and the handoff says why (no lower bound on the bounce once the lever starts to bend).

**What I checked myself:**
- **Recorded facts:** the 1.18 J limit [1.09–1.28], the 3.52 overload ratio at full draw, the kick of 1.25 J [1.02–1.48] with 1.714 J as the upper bound, and every release-table row match `stop_study.json` exactly.
- **Reproduction:** rerunning the model at 90 elements gives the same numbers as the branch (275.2 MPa at 1.18 J; 971.3 MPa and 17 881 N at 12.19 J).
- **Mesh check:** at 150 elements the ratio at 1.18 J is 0.9937 against 0.9971. The limit is converged to 0.3 %.
- **Hand estimate:** I treated the lever as a simply supported beam, about 9 mm deep (I ≈ 800 mm⁴ from the CAD sections), with a point load in the middle. It reaches 276 MPa at about 1.6 J of strain energy. That is the same order as the 1.18 J the model gives, and the model's dynamic peak is the more conservative of the two.
- **Static check:** first yield needs about 390 N at the contact point, which agrees with the handoff's "about 330 N at the grip".
- **Model internals:** rigid rotation of the lever produces zero bending moment, as it should. The section-based moment of inertia (1.449e-3 kg m²) is close to the CAD value (1.683e-3), which backs the ×1.16 mass scaling for the dowels and screws.

**Notes (none blocks):**
1. **Where the lever yields first.** At 150 elements the peak stress at 1.18 J moves from 95 mm to about 32 mm from the pivot (274.3 MPa). Both sections are almost equally loaded. The energy limit doesn't change, but the claim that it governs "just outboard of the crank boss" should name both places.
2. **A CAD contact the handoff doesn't mention.** In `cad_contacts.json` the "2x1 Oblong Slider Trimmed" pair overlaps MidPlateV2 by 1.23 mm² at x −7.2, z 7.8. That is larger than the nose overlap the handoff calls first contact. It is probably a fit overlap, but it should be said. It can't change the result: doubling the nose stiffness moves it by less than 1.5 %.
3. **Kick friction is a rough split.** The friction deduction uses the ratio of friction to string torque over the hand-over stretch, which is a reduced-model choice. It is labelled as such, and the frictionless 1.714 J upper bound is reported beside it.
4. **Odd line in `cad_sections.py`.** Its polygon merge has a dead `... and False` branch, so it always uses the symmetric difference of the cut loops. The resulting areas are consistent with the CAD moment of inertia, so the results are fine; the line is just confusing to read.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Peak-stress location is mesh-sensitive: at 150 elements the 1.18 J governing peak moves from s 95 mm to s ~32 mm (274.3 vs 275.2 MPa); the limit is unchanged (ratio 0.9937 vs 0.9971), but 'just outboard of the crank boss' should say near-pivot and post-boss sections are about equally loaded.",
    "cad_contacts.json lists '2x1 Oblong Slider Trimmed' vs MidPlateV2 with 1.23 mm2 overlap at x -7.2 z 7.8, larger than the 0.05 mm2 nose touch the handoff calls first contact; probably a fit overlap, so the handoff should mention it. It cannot change the result (noses x2 moves it <1.5 %).",
    "Kick friction deduction (Qf/|Qc| ratio of the hooks table) is a reduced-model choice; it is labelled, and the 1.714 J upper bound is reported.",
    "cad_sections.py polygon merge has a dead '... and False' branch (always symmetric difference); the areas are consistent with the CAD inertia (1.449e-3 vs 1.683e-3 kg m2 incl. dowels), so no effect."
  ],
  "summary": "Checked the diff (new docs/toy_stop files + handoff only, nothing protected), every recorded fact against stop_study.json, reproduced the 90-element impact (275.2 MPa at 1.18 J, 971 MPa/17.9 kN at 12.19 J), a 150-element mesh check (limit within 0.3 %), and a simply-supported beam energy hand estimate (~1.6 J to yield, same order). Verdict PASS-WITH-NOTES: numbers hold; minor wording on the governing location and an unmentioned CAD overlap."
}
```
