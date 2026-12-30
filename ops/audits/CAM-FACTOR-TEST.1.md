# Audit CAM-FACTOR-TEST #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T08:30:57+01:00, branch `run2/CAM-FACTOR-TEST`.

The cam's fatigue factor holds at 1.47 against the 1.3 limit, and nothing I found blocks the merge.

**The 1.47 is computed on the real cam.** The LeftCam in OneDrive has the same hash (`abcaf9cf`) as the export record, and the STEP file's hash matches the one stamped on all four solves.

**The factor is correct.** I scaled the peaks myself, with the 338 MPa fatigue limit:

| Spot | Load | Stress, mid / fine mesh | Factor |
|---|---|---|---|
| Plate at the cable groove's foot | 1520 N cable | 184.9 / 183.7 MPa | 1.83 / 1.84 |
| String post's neck | 940 N string | 228.2 / 230.5 MPa | 1.48 / 1.47 |

At the highest string load in the 30 nominal 190 gr runs (996 N), the neck still keeps about 1.38.

**The two meshes really are two densities.** Their node counts are nearly equal, so I read the cached fields. Node spacing at the peaks is about 0.045 mm on the mid mesh and 0.025 to 0.03 mm on the fine one.

**The test edits hold up.** The cam test got stricter (1.0 to 1.3), and I found no weakened engineering limit in the diff. The slow-list self-test, the cam factor test and the part-map tests pass here. I did not re-run the browser tests or the whole slow list.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Cam hole wall in a dry fire (px2_twin/effort/rows.json cam_h1_hole_wall_cf, 0.0906 MPa/N): u is 0.995 at the recorded 5050 N cable load, but SHOT-SWING on the 12-29 tips gives 5162 N in nine dry fires of ten (docs/dryfire/swing/shot/load.json), which scales to 468 MPa, u 1.02 on yield. The cable groove's foot goes from about 1.31 to 1.34. Decide whether the dry-fire cable load of rule 28 moves to about 5160 N, then re-judge the hole wall: either it falls under the small permanent mark Gabriel accepted on the cams, or it needs a little geometry."},
    {"severity": "info", "text": "The two cam meshes have nearly equal node counts (99 569 / 96 871 and 87 099 / 88 797) because only the hot-spot balls get finer. Read from the cached fields, node spacing at the peaks is about 0.045 mm (mid) against 0.025 to 0.03 mm (fine), so they are two real densities where it counts. Peaks agree within 1 %."},
    {"severity": "info", "text": "conftest.py cad_pin sees only a test's own source text (derived.json, load_manifest() or the marker. A pin reached through a helper, a fixture, a module constant or another hash record is not recognised and must carry @pytest.mark.cad_pin. A text search of the slow and nightly files for the usual CAD record names found no other case today."},
    {"severity": "info", "text": "test_toy_accuracy now asks for at least 4 exception causes instead of 5, and the dry-fire peak window in test_twin_honest moved from 6.8..8.0 to 6.4..7.6 ms at the same width. Both follow the 12-29 CAD, are explained in the handoff and were accepted by the coordinator; no engineering limit was loosened."},
    {"severity": "info", "text": "The slow list was covered by a mix of worker, Winder, GitHub and background runs, not one single run. test_fe_tex and test_toy_shell are named as failing on Winder only, cause not looked into. This audit did not re-run the browser tests."}
  ],
  "summary": "Checked: OneDrive LeftCam, export record and STEP hashes match the solves; factors recomputed by hand (plate 1.83/1.84 at 1520 N, post neck 1.48/1.47 at 940 N, limit 1.3); mesh density at the peaks read from the cached fields; test edits, energy ranges and the slow-list selection reviewed; cam factor, slow-list and part-map tests re-run green.\nVerdict: pass with notes; one follow-up on the cam's hole wall at the newer dry-fire cable load."
}
```
