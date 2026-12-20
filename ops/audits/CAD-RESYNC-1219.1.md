# Audit CAD-RESYNC-1219 #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T04:06:57+01:00, branch `run2/CAD-RESYNC-1219`.

I found no blockers. The verdict is **PASS-WITH-NOTES**.

**What I checked independently**
- **No protected files changed:** nothing under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `tests/` is in the diff.
- **Guard:** `cad_sync guard` on the new 12-20 record gives "COSMETIC GUARD: PASS (120 parts read, 120 in the reference)".
- **Pending refusals:** `cad_sync pending` reports 0 open. Both pending files are closed by CAD-RESYNC-1219.
- **Stale list:** `px2_twin.cad_stale`, run against today's CAD folder, gives 20 current, 6 pinned and 9 superseded, and every superseded row carries a reason. No live file is behind its CAD.
- **Latch re-run:** I re-ran one case myself (spring s −10.1, 517 N, μ 0.30). It matches `latch_recheck.json` exactly: break 3.562°, pull 21.00–29.44 N, R3 0.9166 mm, N_ns 896.5 N, no fails. A rough estimate supports the small shift: the spring change is 3.9 N·mm against a sear torque of about 1000 N·mm, which predicts under about 0.1 N of pull change, and the run shows 0.03 N.
- **STEP volumes:** I opened three of the new copies in gmsh: TriggerRight 3286.652, Tensioner 19772.795 and MidPlate2 8124.174 mm³. Each matches the handoff, and each is within 0.05 % of the SolidWorks volume.
- **Gabriel's CAD never saved:** I re-took the inventory just now. All 209 files have the same SHA-256 as the committed inventory, so no backup zip or change log was needed.
- **Recorded facts:** R6 end 132.079°, 29/29 sweep faces identical, PlateSliderV3 959.9656 mm³ (= CAD-CARW's 959.966) and `Fillet_NotchOuterEdge` are all in `cad11_compare_2026-12-20.json`.

**Notes (none block)**
1. **Builds not re-pointed:** the acceptance asked for new mesh sets for p2_sized and p2_pick. The builder built one set (px2_2026-12-20) and left both builds on their old sets (Decision 3). This is justified: `tests/test_fe_pick.py` and `tests/test_fe_export.py` tie those builds to the 12-17 and 12-14 sets, and moving them would show stale FE fields or need a test edit nobody authorised. Until the field re-bake follow-up, the front-page twin still shows the pre-SEAR-CAD sear stop.
2. **Summary wording:** "Nothing is left behind the CAD" slightly overstates it. The twin's display is on purpose still on the 12-17 CAD.
3. **New sear outline now live:** `hw_geom.sear_vs_nut_B()` now returns the new outline (107 → 91 mm²), where before it refused. Any TRIG-HW re-run will use the new outline, so the next such run should say so.
4. **Latch check route:** the latch re-check used SEAR-CAD's `bush_twin` route instead of TRIG-HW's `hw_twin.py`. Decision 1 explains why: `hw_twin.py` models the old sear without the roller, so this route is the right one.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Acceptance asked for new mesh sets for p2_sized and p2_pick; one set px2_2026-12-20 was built and both builds stay on 12-17 / 12-14 (Decision 3). Justified: tests/test_fe_pick.py and test_fe_export.py pin those builds and FE glb_sha256 to the old sets, so re-pointing needed an unauthorised test edit. The front-page twin still shows the pre-SEAR-CAD sear stop until the field re-bake follow-up.",
    "Handoff plain summary 'Nothing is left behind the CAD' slightly overstates it: the twin's displayed builds are on purpose still on the 12-17 CAD (pinned in derived.json with the reason).",
    "docs/trigger_hw/hw_geom.py sear_vs_nut_B() now returns the 12-20 slice (107 -> 91 mm2) where it used to refuse; a later TRIG-HW re-run will use the new outline and should say so.",
    "Latch re-validation used SEAR-CAD's bush_twin route instead of TRIG-HW's hw_twin.py (Decision 1, which models the old roller-less sear): the right model; the spec's hw_twin path itself was not re-run."
  ],
  "summary": "Ran guard (PASS 120/120), pending (0 open) and cad_stale (no live row behind, reasons on all superseded/pinned rows); re-ran one latch case (s -10.1, 517 N mu 0.30) and it matched latch_recheck.json exactly; gmsh volumes of 3 new STEP copies match the handoff within 0.05 % of SolidWorks; CAD inventory re-taken now has all 209 hashes identical; no protected paths or tests touched; recorded CAD-11 facts are in the compare file. PASS-WITH-NOTES: builds kept on old mesh sets (justified by FE-field tests), summary wording slightly overstated."
}
```
