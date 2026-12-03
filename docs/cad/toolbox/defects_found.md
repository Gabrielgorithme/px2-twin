# CAD defects found by the toolbox scan (CAD-TOOLS, 2026-12-03): input to CAD-FIX

**How it was found:** read-only scan of scratch copies of the 41 parts saved on 12-03 (all parts the Run 2 CAD agents touched), each compared with its copy in `PX2_backup_2026-12-02_2246_before_run2_CAD_full.zip` (36 parts present there).
- Driver: `tools/sw/toolbox_scan.py`. Helpers: `inventory`, `inventory_diff` and `flat_mill_check(d, "all")` from GG-SolidWorks-MCP `cad_tools.py`, commit `b2b4a00`.
- Raw results: `C:\PX2work\cad_scratch\scan\results.jsonl`, not committed.
- No PX2 file was changed.

All values are **measured** in SolidWorks on the copies.

## 1. LeftCam (and MirrorLeftCam by derivation): the groove fillets were silently suppressed by CAD-A
- **What's wrong:** `Fillet4` (R1.49, the concave fillets of the primary string groove `Cut-Sweep2` and the H1 groove `Cut-Revolve2`, 14 edges) is **suppressed**.
  - Concave R1.49 faces: **58 before Run 2, 4 now**. The 4 remaining come from the R1.49 corners drawn in the new revolve sketches.
  - MirrorLeftCam inherits the loss: 58 → 4.
- **Cause (from the CAD-A transcript, session e120775f, 13:51 local):**
  - After editing Fillet4 down to its 14 non-cable-groove edges (deliberate, logged), the agent measured `Cut-Revolve1`'s volume by suppressing it and unsuppressing it: `f.SetSuppression2(0, 2, None)` then `f.SetSuppression2(1, 2, None)`.
  - Suppressing a parent also suppresses its children, here Fillet4. Action 1 (`swUnSuppressFeature`) brings back only the feature itself. The children need action 2 (`swUnSuppressDependent`).
  - The volume dropped 6170.32 → 5985.79 mm³ (−184.5 mm³). That was read as Cut-Revolve1's own effect.
  - `whats_wrong()` came back empty, because a suppressed feature reports no error.
  - The part was saved 20 s later (13:51:41), and the change log and the audit never mention Fillet4's state.
- **It was not** a rebuild that dropped a fillet, nor a sketch edit that broke references.
- **Fix, checked on a copy:**
  - Unsuppress Fillet4: concave R1.49 faces go back to 37, and the volume rises to 6170.66 mm³ (+184.5).
  - Fillet4 then carries one **warning**, `swFeatureErrorFilletNoFace` (code 11). Its face selection (1 face) points at a face of the deleted `Cut-Sweep1`. Drop that face from the definition, or re-point it, then check that What's Wrong is clean.
  - Re-check the cam's mass: **17.34 g** with Fillet4, against 16.82 g logged by CAD-A. AS-SIZE / BAL inputs that used 16.82 g move by +3.1 %.
  - The cable groove (`Cut-Revolve3`) needs nothing: its R1.49 corners are in its sketch.

## 2. LimbClamp, MirrorLimbClamp: the tip clamp's U-slot bottom is a "circle between two walls"
- **What's wrong:** the 5.10 mm gap between the two clamp walls ends in a **concave R2.55 half-round whose axis runs along the slot** (`Boss-Extrude1`, at x = 10.75, z = −15 mm in the part).
  - Before CAD-B the gap was a through slot along x. It could be cut as a through profile with a Ø5 end mill along x, from either end.
  - CAD-B added **EndWall / EndWallLower**: a 3.0 mm stadium-shaped boss refilling the slot at one end, the "end cap". Since then, the U can only be reached along x as a 17 mm-deep blind slot from one side. From the open top (z), the half-round bottom needs a Ø5.1 ball mill.
- `flat_mill_check(d, "all")` finds **no set-up without a FAIL**: x 1, y 3, z 2.
  - The x set-up keeps the R3.025 axle half-bore (`Cut-Extrude1`, axis z) as a concave round not along the tool.
  - The y and z set-ups have the R2.55 U-bottom.
- **Why nothing flagged it:** CAD-B checked only the 2D corners of the new sketch ("its convex end is tangent to the walls, so it adds no internal corner", `docs/cad/CAD-B.md`). It did not check which direction a cutter reaches the face from. The audit repeated the same 2D reading.
- **For CAD-FIX to decide** (geometry, not done here): a flat slot bottom with R ≥ 1.1 corners, cut from the top; or no end cap (axial stop by another part); or accept a second set-up with a Ø5 end mill along x and state it.

## 3. Other fillet and chamfer losses since 12-02 (inventory_diff)
| Part | Lost | Task | Verdict |
|---|---|---|---|
| PlateSliderV3 | `Fillet1` R3.5: **3 → 1 edges**; convex R3.5 faces 2 → 0 | CAD-C (Sketch1: bottom line deleted, R4.75 end arc) | Probably the side effect of the reshaped end, but **not in `docs/cad/CAD-C.md`**. CAD-FIX: confirm the two corners no longer exist, or re-apply with `fillet_reapply` |
| Sear | Chamfer1, Fillet1, Fillet2 deleted; 1 → 3 bodies | CAD-D2 | Deliberate, logged (CAD-D2.md line 21) |
| NutV2 | Fillet1 R0.5, Fillet5 R1.5 deleted | CAD-D1 | Deliberate, logged (CAD-D1.md line 38): corners moved into the wire-EDM sketch |
| LeftCam | Fillet8, Fillet9 deleted; Fillet1 14 → 10 edges | CAD-A | Deliberate, logged (CAD-A.md lines 32, 38, 40) |

Changes in face counts and radii elsewhere (25mm Limb R258/R1040, LimbClampSpacer R2.5, retainers R100, slider bodies R2.1) follow logged dimension edits. They are not losses.

## 4. Flat-milling findings on the plate parts (best set-up; DESIGN_LOCK section 6)
These belong to **CAD-R** (radii on sliders and plates), not CAD-FIX, unless CAD-FIX takes them on. Positions are in mm, part frame.
| Part | Set-up | Finding |
|---|---|---|
| PlateSliderV3, PlateSliderV3_M | z | sharp internal corner (83°) at (−9.61, 3.5); two R1.0 internal corners < R1.1 (WARN) at (2.86, ±3.556) |
| SliderBody_OutPlateV2, Mirror… | z | 2 sharp 90° internal corners (Boss-Extrude2 / Cut-Extrude3 at (−13.2, 0); Boss-FrontOutline at (0, 232.6)) |
| SliderBody_MidPlateV2, Mirror…, IgliCoating | z | R0.5 internal corner < R0.6 (Cut-MidPocket, (−22.6, 226.9)); 1–2 sharp 90° corners (IgliCoating is a 0.5 mm liner, not milled: ignore) |
| PlateMidarmV2, _M | z | Fillet7 R1.5 and Fillet10 R0.6 are concave rounds **not along the tool** (edge rounds on a slanted or side face: ball mill or skip); Fillet_EyeJunction R1.0 < R1.1 |
| TriggerLeft, TriggerRight | z | `Cut-Extrude3` R2.1 concave round not along the tool, at (−8.29, −0.95): the Ø4.2 spot face already listed by the CAD-D3 audit (open item 5); 4 × R1.05 corners < R1.1 (TRIG-MFG chose R1.05 knowingly: WARN only); "Block recess" R0.6 |
| LeftCam | z | four tiny sharp edges, 0.02–0.30 mm long, at the post roots and the Cut-Revolve3 ends: sketch-level slivers; check them when fixing Fillet4 |

Parts that are not plates (lathe, wire-EDM or bought): NutV2 (wire-EDM, its R0.15 is an EDM corner), RearLimbHolder, the cylindrical limb retainers, Tensioner, the dowels and rollers. Their findings are in `results.jsonl` for reference only (DESIGN_LOCK section 6: "on other parts, list the corner, don't edit blindly").

## 5. Why the audits missed 1 and 2, and the proposed checklist item
- **Fillet4:** audits check `whats_wrong` and volume against the change log. A suppressed feature is silent in both, and the 184.5 mm³ drop sat inside a change that also cut material on purpose. No audit compared the feature tree's suppression states or fillet edge counts with the backup.
- **LimbClamp:** the corner rule was applied to the sketch in 2D. Nobody asked from which direction a cutter reaches each concave face.
- **Proposed audit checklist item** (for the CAD auditor prompt):

  > Open a copy of each edited part and of its backup. Run `inventory_diff(inventory(backup), inventory(now))`. Every line it prints must be explained in the change log: a fillet or chamfer feature gone, suppressed, in error or with fewer edges, or a concave radius that disappeared. On plate parts and on Gabriel's aluminium parts, run `flat_mill_check(d, "all")`. The best set-up must have no FAIL, or the change log must name the second set-up or cutter.
