# Audit TWIN-3 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T00:34:04+01:00, branch `run2/TWIN-3`.

I recommend **PASS-WITH-NOTES**. I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

**Acceptance lines**
- **Freshness check:** `--check` on the committed map says it is up to date (about 7 s).
- **Node coverage:** the map lists 191 nodes once each: 81 in the moving parts, 104 static, 4 limbs, 2 strings, 0 unassigned.
- **Animated parts:** all ten moving parts are `animated: true`. The worst point is 0.109 mm on the right limb tip, against the 0.5 mm limit.
- **Name table:** all CAD node names sit in one table, `NAME_TABLE`.
- **Files:** only four new files were added, and nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched.

**My own hand checks, from the mesh bounding boxes in `parts.json` and from the preset**
- **Lever:** pivot (−229.883, 5.997) to joint (−271.928, −67.875) is 85.00 mm at −119.64°. The preset's crank radius is 85.0.
- **Midarm:** joint to rear pin (−184.121, 6.0) is 114.75 mm at 40.07°. The preset's midarm length is 114.75.
- **Carriage tilt:** atan2 of the front pin (5.755, 10.78) minus atan2 of the preset's (5.32, 11.0) gives −2.28°. Both points are 12.22 mm from the rear pin, so this is a tilt, not a geometry error. The snapshot's own STEP read has the same front pin and a rear pin at −184.124.
- **"At the rear stop":** confirmed. The preset `carriage.rear_stop_x_B` is −184.12.
- **Limb-tip origin:** axle (−69.259, 47.317) minus R(−25°)·(40, 7.76) gives (−108.790, 57.189), the same as the map.
- **Recorded facts:** each number is in the map file named, with the right label (derived from CAD).
- **Part membership:** the static parts I looked at are body-fixed (they sit near x 0 to −13 or on the body), so nothing that moves was left static. Moving Tilt1 and Tilt2 to the midarm (Decision 1) is right, from where their pins sit.

**Notes (none block)**
1. One CAD name lives outside the table: the cam reference reads the `LeftCam` key of the CAD-11 face export. If a new export renames the cam part, that also needs a matching `--cam-faces` file, not only a table edit.
2. Two small motions are not simulated, and the map only shows them riding along rigidly: Tilt1/Tilt2 pivoting on the midarm, and the oblong sliders tilting with the carriage (up to 2.3°). The handoff already says so. TWIN-7 should label them as approximations in the viewer.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The cam reference reads the 'LeftCam' key of the CAD-11 face export (tools/twin_partmap.py ~l.304), so a renamed cam part needs a matching --cam-faces file as well as a NAME_TABLE edit; worth one line in the handoff's 'Still missing'.",
    "Tilt1/Tilt2 pivoting on the midarm and the oblong sliders tilting with the carriage (up to 2.3 deg) are shown riding rigidly; the handoff says so, and TWIN-7 should label them as approximations in the viewer."
  ],
  "summary": "Ran --check (up to date), checked 191/191 unique coverage, checked the lever 85.00 mm / -119.64 deg, midarm 114.75 mm / 40.07 deg, carriage tilt -2.28 deg, rear stop (-184.12 in the preset) and limb-tip origin by hand from the parts.json bboxes and the preset; all recorded facts match the map file. No C1 defect: PASS-WITH-NOTES."
}
```
