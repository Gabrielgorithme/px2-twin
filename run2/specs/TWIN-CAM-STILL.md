# TWIN-CAM-STILL: the cams turn again on the twin's page

## What is wrong (found by the coordinator, 2027-01-02, main b72381cdd)
Since the merge of CAD-RESYNC-REAR both cams stand still in the 3D page, on the default build. `px2_twin/web/3d/test_animate.py::test_anim_selftest_passes` is red for that reason and no other: `cam_brace.diff_deg` -46.44, `cam_right_brace.diff_deg` +46.44; every other row passes.
- `px2_twin/web/3d/twin/partmap_px2_2027-01-01_rear.json` has `cam_left` and `cam_right` `"animated": false`, "worst reference point 21.163 mm off the mesh feature", pose -132.831 deg. The set before (`..._trim`) has 174.9024 deg, residual 0.0003.
- Cause: `tools/twin_partmap.py` was run without `--cam-faces`. Its default is the cam of 1 December (two 7 mm post holes). The cam has had one since; the earlier sets were made with `--build p2_sized --cam-faces data/cad_exports/2026-12-04_TWIN-13_raw/twin13_cams_allfaces.json` (`docs/handoffs/CAD-RESYNC-HANDLE.md`). In the mesh both holes then snap to the same circle. The cam's holes in the mesh did not move.

## Do
1. Make the map of `px2_2027-01-01_rear` again with the right cam faces, then everything made from it, in the order `docs/handoffs/CAD-RESYNC-HANDLE.md` gives (cushions, fold rule, movers, slider outlines, cam outline). Show a diff against the committed files: only the cams and what follows from them may change. `cam_outline_px2_2027-01-01_rear.json` was surely made from the wrong pose.
2. List every check, accept, solve or picture of CAD-RESYNC-REAR and HANDLE-KEY-STATE that read the wrong pose (string and cable clearances, cam outline, mass, stress colours on the cam). Run each again and give old against new. A verdict that changes is reported in the handoff's first lines.
3. So that it can't come back: the tool's default is the cam's current export, and the tool ends with an error, naming the part and its residual, when a part that must move (cams, nut, sear, trigger, lever, midarm, carriage, limb tips) comes out as not moving. An option may allow it, with a reason written into the map. Two holes may not snap to the same circle.
4. A quick test (not slow, no browser) that every part that must move is `animated` in the map of the set the twin shows. Say why no quick test caught this.
5. Correct the command in the resync instructions if they leave `--cam-faces` out.

## Don't
His CAD, any limit, any existing test's threshold, the look of the twin. No SolidWorks needed.
