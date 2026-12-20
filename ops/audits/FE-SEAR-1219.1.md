# Audit FE-SEAR-1219 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T20:40:38+01:00, branch `run2/FE-SEAR-1219`.

The branch passes with notes: I found nothing that blocks.

**What I checked**
- **Gabriel's sear file:** I hashed `OneDrive/PX2/Components/Sear.SLDPRT` myself and it is still `65772b22…`. The STEP copy in `docs/fe/inputs` matches `2bab70a7…`, the hash in CAD-RESYNC-1219's export record. That record also matches the handoff on volume (947.53 mm³), the two bodies and the 7075 density.
- **Tests:** the diff removes exactly the TEMPORARY pieces:
  - in the manifest: `allow_cad_mismatch`, `cad_mismatch_note`, the accuracy tag, `hold_mesh_set`, `rotate_B` and `translate_B`;
  - in code and tests: the hold in `tools/fe/twin.py`, and the sear-only branches in `test_fe_trig.py`, `test_fe_export.py` and `test_view_mesh.py`.

  `test_fe_pick.py` goes back to ≥ 91 fresh fields. `max_rel_diff_pct ≤ 5` and "every masked region has twin vertices" are asserted again with no exception. No tolerance, limit or matching-point rule changed. The allowable goes from 655 to 460 MPa; that is the coordinator's material order, and it is a stricter limit, not a weaker one. Apart from the Sear, the only manifest change is `Ø` rewritten as `\u00d8`, which reads the same.
- **Main result** (`latched.json`, run `f059a61ad6cdfcdf`):
  - Peak 146.76 MPa, u 0.319, converged −0.5 % between h 0.361 and 0.18 mm.
  - The applied loads add up to (−495.55, 1140.04) N, which is the nose-dowel force (−90.96, 1037.01) plus the roller-axle force (−404.59, 103.03). The pivot takes 100.00 % of it, the equilibrium error is 3e‑5 %, and the stabilizers carry under 0.5 %.
  - The twin export has 322 matching points (rule: ≥ 20), largest difference 3.21 %, twin peak 146.8 MPa (+0.02 %), on mesh set px2_2026-12-20.
  - All 55 FE-mesh files the twin's index points to exist. The deleted old mesh `f1ed4dde4b12` is referenced only in an ignored scratch file.
- **Hand estimate:** about 1040 N on the nose arm at roughly 3 mm from its root gives about 70 MPa in plain bending. A concentration factor of about 2 at the root makes about 140 MPa, close to the 146.8 MPa the solve reports.
- **Lug-root cases:** cited with their keys, not re-solved, after the hash check.

**Notes**
1. The u of 0.319 leaves out the sharp layer steps. The real part's margin there depends on the R0.25 bull-nose radius in the drawing note, and no solve has checked that radius: the axle-lug step was still rising at 401 MPa. The handoff says this, but recorded fact 2 ("the R0.25 round is required") could be read as "R0.25 is enough". It is not verified that R0.25 keeps that step under 460 MPa.
2. Several masked step spots (127–183 MPa at h 0.2–0.8 mm) are called singular because they are the same kind of feature as the steps that were refined. They were not refined one by one. That is acceptable for sharp re-entrant steps.
3. The field id still ends in `_4140` while the part is 7075-T6. The manifest's `material` field says so plainly, as the coordinator allowed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Twin u 0.319 leaves out the sharp layer steps (axle-lug step 401 MPa at h 0.05 mm, still rising). The real margin there depends on the R0.25 drawing-note round, which no solve has checked; established fact 2 ('R0.25 round is required') should not be read as 'R0.25 is enough'. A later check on R0.25 at the axle-lug step under the latched load would close it.",
    "Several masked step spots (127-183 MPa at h 0.2-0.8 mm) are called singular because they are the same feature as the refined steps, not refined one by one; acceptable for sharp re-entrant steps, but each mask's reason quotes the axle-lug numbers, not its own.",
    "Field id keeps '_4140' for a 7075-T6 part; the manifest 'material' field says so plainly, as the coordinator's 12-19 note allows.",
    "Apart from the Sear, the only manifest.d/FE-TRIG.json change is 'Ø' rewritten as \\u00d8 (reads the same, adds diff noise)."
  ],
  "summary": "Checked Gabriel's Sear.SLDPRT hash (65772b22, re-hashed by me), the STEP hash 2bab70a7, the removal of every TEMPORARY flag and exemption with no rule or tolerance weakened, the solve's equilibrium (applied loads = nose-dowel + roller-axle forces, pivot 100 %), the -0.5 % convergence, the 322-point twin export, the FE-mesh index files, and a bending hand estimate (~140 vs 146.8 MPa). Verdict PASS-WITH-NOTES."
}
```
