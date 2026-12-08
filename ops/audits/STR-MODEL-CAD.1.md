# Audit STR-MODEL-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-07T04:35:04+01:00, branch `run2/STR-MODEL-CAD`.

### Audit Summary — `STR-MODEL-CAD` (Tier 3, round 1)

#### What was verified
1. **Git diff & protected paths (`main...HEAD`):**
   - Exactly 4 files changed: [2026-12-06_STR-MODEL-CAD_strings.json](file:///C:/PX2work/wt2/w2/data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json), [classification.json](file:///C:/PX2work/wt2/w2/data/cad_snapshots/classification.json), [STR-MODEL-CAD.md](file:///C:/PX2work/wt2/w2/docs/cad/STR-MODEL-CAD.md), and [STR-MODEL-CAD.md (handoff)](file:///C:/PX2work/wt2/w2/docs/handoffs/STR-MODEL-CAD.md).
   - Zero changes under `run2/`, `CLAUDE.md`, `.gitattributes`, or `ops/`.

2. **Live SolidWorks verification (read-only, no saves):**
   - **All 6 string & cable parts** in `OneDrive/PX2/Components/Strings/`: independently opened and checked via `part_check(d, rebuild=False)`, `sketch_audit(d, all_sketches=True)`, segment-type/spline inspection, sweep diameter readout, and `external_refs(d)`:
     - `LoadPrimaryString_ext`: clean, 7 bodies, `2800.816 mm³`, all 7 sketches `totalement contrainte`, 0 splines, 0 external refs, all `diff_mm = 0.0000`, sweeps `2.673 / 1.895 / 2.117 mm`.
     - `PreloadPrimaryString_ext`: clean, 7 bodies, `2802.945 mm³`, all 7 sketches `totalement contrainte`, 0 splines, 0 external refs, all `diff_mm = 0.0000`, sweeps `2.673 / 1.895 / 2.117 mm`.
     - `LoadCableP_ext` (`1212.346 mm³`), `LoadCableM_ext` (`1212.180 mm³`), `PreloadCableP_ext` (`1204.349 mm³`), `PreloadCableM_ext` (`1204.095 mm³`): each clean, 3 bodies, all 3 sketches `totalement contrainte`, 0 splines, 0 external refs, all `diff_mm = 0.0000`, sweeps `2.243 / 2.363 / 2.957 mm`.
   - **`inventory_diff` against Round 1 backup zip** (`PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip`): re-run live on all 5 edited parts (`PreloadPrimaryString_ext`, `LoadCableP/M_ext`, `PreloadCableP/M_ext`). Every diff item matches the intended Ø3.0 → `STR-SIZE` diameter and 3 → 7 primary-zone body changes (`convex R1.500 faces -> 0`, expected cylinder/torus/plane face count changes).
   - **`A. Strings.SLDASM`**: verified live in both `Load` and `Preload` (`whats_wrong == []`, 0 mates, all 6 parts `IsFixed() == True` at `[0.0, 0.0, 0.0]` with identity rotation matrix, correct configuration suppression states).
   - **`PX2.SLDASM`**: verified opens in `Load` with `A. Strings-1` fixed at `[0.0, 0.0, 0.0]`, disk size `4,869,243` bytes and mtime `2026-12-07 03:12:46` untouched.

3. **Backups & OneDrive disk audit:**
   - All 3 backups (`PX2_backup_2026-12-06_STR-MODEL-CAD_run2.zip`, `PX2_backup_2026-12-07_STR-MODEL-CAD_run2.zip`, `PX2_backup_2026-12-07_STR-MODEL-CAD_run2_round2.zip`) exist on disk, contain 218 files each, and pass `zipfile.testzip() == None`.
   - Files modified in `C:\Users\gabri\OneDrive\PX2` after the Round 1 backup are strictly the 5 redrawn string/cable parts, `A. Strings.SLDASM`, and `PX2.SLDASM` (plus two stale lock files archived under `_archive/`). Zero `~$` lock files.
   - `flat_mill_check` and STEP export do not apply to flexible cord sweeps (confirmed `OneDrive/PX2/STEP` contains no string/cable STEPs).

4. **Independent hand sanity checks:**
   - **Geometry vs [string_spec.json](file:///C:/PX2work/wt2/w2/data/string_spec.json):** zero diameter mismatches across all 26 sketches in [string_geometry.json](file:///C:/PX2work/wt2/w2/docs/cad/CAD-STR/string_geometry.json); `PRELOAD_DX = 0.0`, `knobs = "b"`.
   - **Analytical Pappus volume (`sum(L * pi * r^2)`):** agrees with CAD solid volumes to `0.002–0.009 mm³` (<0.001 %) on all 6 parts (`2800.814 vs 2800.816`, `2802.941 vs 2802.945`, `1212.337 vs 1212.346`, `1212.171 vs 1212.180`, `1204.341 vs 1204.349`, `1204.087 vs 1204.095 mm³`), with the tiny positive residual explained by the closed eye-loop throat miter.
   - **Clearance & upper-band arithmetic:** every worst-case upper-band subtraction in [2026-12-06_STR-MODEL-CAD_strings.json](file:///C:/PX2work/wt2/w2/data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json) matches `(d_max - d_nom)/2` from [string_spec.json](file:///C:/PX2work/wt2/w2/data/string_spec.json) to 4 decimal places (`0.0860`, `0.0510`, `0.1125 mm`). Key clearances match hand plane geometry: `Preload` `BoltGuide` (`25.4499 - 1.3365 - 23.646 = 0.4674 mm`, consistent with [CAD-E.md](file:///C:/PX2work/wt2/w2/docs/cad/CAD-E.md)'s `+0.300 mm` at Ø3.0 plus `0.1635 mm` radius reduction), `IgliCoating` (`25.4172 - 1.3365 - 23.0 = 1.0807 mm` Load; `25.4499 - 1.3365 - 23.0 = 1.1134 mm` Preload), `Tensioner` (`20.0 - 1.4785 - 18.0 = 0.5215 mm`), `BoltHoldArm` (`33.3 - 26.7537 = 6.5463 mm`), and `NutV2-1` (`0.1092 mm` from reported closest points).
   - **Cam-seat interference order-of-magnitude check:** live vs [string_paths.py](file:///C:/PX2work/wt2/w2/docs/cad/CAD-A3/string_paths.py) pose deltas (`-0.050 y, +0.083 z` in Load; `-0.108 y` on `MirrorLeftCam-1` in Preload) predict `~3.3 mm³` (Load) and `~8 mm³` (Preload) circular-segment overlap volumes, matching the reported `2.27–3.66 mm³` and `10.25 mm³`.
   - **Decisions & recorded facts:** all 7 decisions in [STR-MODEL-CAD.md (handoff)](file:///C:/PX2work/wt2/w2/docs/handoffs/STR-MODEL-CAD.md) comply with `DESIGN_LOCK` §0 (no margin lowered, least disruptive options chosen); all 5 proposed recorded facts accurately match the files and labels (`cad_read`, `assumed`).

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Minor timestamp typo in docs/cad/STR-MODEL-CAD.md and data/cad_snapshots/2026-12-06_STR-MODEL-CAD_strings.json: Round 3 backup PX2_backup_2026-12-07_STR-MODEL-CAD_run2_round2.zip is logged with UTC mtime 01:48:27 while other mtimes use local CET (02:48:26 on disk); size (70,660,197 B), file count (218), and testzip (None) all match.",
    "Cam-groove overlaps (0.0006-3.656 mm3 in Load, 0.377-10.254 mm3 on exact-pose MirrorLeftCam-1 in Preload) stem from the (-0.050 y, +0.083 z) mm Load and -0.108 mm y Preload mirror offsets between CAD-A2 string_paths.py poses and live PX2 cams; correctly left out of scope here and logged for a future pose-sync pass.",
    "Audit operational note: our read-only PX2.SLDASM full-assembly InterferenceDetectionManager probe (SolidWorks MCP job 4) was still computing pairwise intersections on an overly broad 10 mm AABB component selection after opening PX2 in Load (A. Strings-1 verified fixed at [0,0,0]; PX2.SLDASM untouched on disk). All 6 parts, backup inventory_diffs, and A. Strings.SLDASM Load/Preload checks completed live, and all PX2 clearances/interferences were independently cross-checked analytically against string_geometry.json, string_spec.json, and CAD-E."
  ],
  "summary": "Verified all 6 string/cable parts, backup inventory_diffs, and A. Strings (Load/Preload) live in SolidWorks plus backup zips, disk mtimes, git diff, analytical volumes, and clearance/interference math against string_spec.json and CAD-E. Zero C1 defects; PASS-WITH-NOTES."
}
```
