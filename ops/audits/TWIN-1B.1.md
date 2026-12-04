# Audit TWIN-1B #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T04:22:49+01:00, branch `run2/TWIN-1B`.

I recommend **PASS-WITH-NOTES** for TWIN-1B: nothing would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked**
- **Build output:** I ran `run_build("p2_pick")` on the branch. It gives 48 PASS, 5 WARN, 0 FAIL. The rows match the handoff: rear pin 189.7 / 85.2 MPa against 500, end caps on the mid sliders 341.4 MPa (560.3 on the outer sliders), nut-sear 1414.4 MPa against 3000, push angle 35.8°, convergence PASS.
- **Rear pin, by hand:** bending stress scales as 1/d³, so 844.2 × (3/5)³ gives about 182 MPa. The build's 189.7 is close, and the gap is plausibly the changed bore and flats. The build's values also fall between CAD-C's mu 0.1 and 0.3 rows, as mu 0.2 should.
- **Nut-sear stress, by hand:** a line contact of 81 N/mm on r 1.5, steel on steel, gives about 1408 MPa, against the row's 1414.
- **Lever as drawn:** I checked the profile against the front-pin path.
  - The profile is conservative: it gives −10.15 at x −3.356, where the CAD section reads −10.43.
  - While the plates sweep, the front pin passes over the drawn lever at least 3.4 mm higher, so the stowed pose decides.
  - At the stowed pose, the CAD 2D gap is 0.408 mm with no overlap.
  - The check still uses slot bottom ≥ lever top. Only the lever changed, which the acceptance allows.
- **Latch convergence:** travel 1.35 mm, where the coarse step dips, is also on the half and quarter grids. Neither shows the dip, so it is a solver artefact. Half and quarter agree within 0.002° (35.83°), and the check stays on.
- **Limits:** only the nut-sear limit changed, as authorised. The 3000 MPa matches `00_constraints.md` D6, and 450 MPa stays the sim's default and a selectable option. No test was changed and no file under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched. Each new sim argument defaults to the old behaviour.

**Not checked independently:** the cam mass (19.17 g, not 16.82 g) does not appear in the build output I read, so I took it from the handoff and the mass-loader code. Its effect is 3.4 % at most, so it does not change a verdict either way.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "slider_beam rear_pin output note still names the '3x33 Dowel-2, d = plates_sliders.dowel_d_mm' while the build runs the Ø5 override; the check row note says Ø5 correctly, but the output label is stale (wording only).",
    "stow_lever_floor: the twin's 1D gap is 2.44 mm, but the real stowed clearance is the CAD 2D gap of 0.408 mm (MidPlateV2 to PlateArm, from the 2026-11-30 snapshot). That is close to the shop's tolerance. The handoff says so; keep 0.408 as the figure to watch, and re-read the snapshot if a later CAD task moves the front slot or the arm.",
    "latch_nut_sear_stress now passes at 1414/3000 MPa with crown r 1.5 and the contact aligned. The steel nut's binding contact is still TRIG-NUT's R9a 2883 MPa at 1.3 mrad (3.9 % margin). The twin row's 53 % margin is not the nut's margin.",
    "The build output does not show the cam mass (19.17 g); the auditor took it from the handoff and the masses.py code path. Its effect is 3.4 % at most, so it is not material.",
    "Latch at half step costs about +10 s cold per build; fine, but a later step change would need the convergence check re-read, not just its status."
  ],
  "summary": "Ran run_build('p2_pick') on the branch (48 PASS / 5 WARN / 0 FAIL, every handoff number matched) and checked by hand: Ø5 pin by 1/d³ (~182 vs 189.7 MPa), Hertz (~1408 vs 1414 MPa), the lever profile against the front-pin path and the CAD 2D gap, and latch convergence (the 1.35 mm dip is absent at finer steps on the same grid points); only the authorised limit changed and no test was weakened. PASS-WITH-NOTES."
}
```
