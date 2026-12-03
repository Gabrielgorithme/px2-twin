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

## 2. LimbClamp, MirrorLimbClamp: no single flat-end-mill set-up, already before Run 2
- **Measured on copies, `flat_mill_check(d, "all")`:** pre-Run-2 copy `scr0_LimbClamp` (12-02 22:46, before CAD-B) and today's copy give the **same findings**: FAILs x 1 / y 3 / z 2. Only positions and the R2.5 -> R2.55 slot dimension moved.
  - x set-up: 1 FAIL, the R3.025 axle half-bore (`Cut-Extrude1`, axis z). It was there before Run 2.
  - y set-up: the U-bottom (`Boss-Extrude1`, concave R2.55, axis x), `Fillet1` R3.0 and the half-bore.
  - z set-up: the U-bottom and `Fillet1` R3.0.
  - In the x set-up the U-bottom is **not** flagged, before or after: its axis runs along x, so a cutter along x profiles it.
  - Every concave round is cuttable in **x or z**: x takes the U-bottom and Fillet1, z takes the half-bore. That makes **two set-ups (x then z), unchanged by Run 2**.
- **CAD-B's `EndWall` (the end cap) adds no concave face.** Its faces on today's copy: one plane (normal +x) and one **convex** R2.55 half-cylinder along x (z = +12.45 mm). `EndWallLower` adds no face of its own. So the checker cannot attribute any FAIL to the end cap, and this scan does not identify what the end cap broke.
- **Checker blind spot, which may be what Gabriel saw:** `flat_mill_check` only judges concave faces. The end cap's convex rounded top lies between the two walls. A flat end mill can only form it as a profile along x (x set-up). From the top (z) it needs 3D contouring or a ball mill. This was not checked further.
- **Why nothing flagged it:** CAD-B checked only the 2D corners of its new sketch (`docs/cad/CAD-B.md`). No audit asked from which direction a cutter reaches each face.
- **For CAD-FIX to decide** (geometry, not done here). Removing the end cap alone clears **none** of the FAILs above: they come from the half-bore, the U-bottom and Fillet1. Gabriel's rule ("no second set-up") therefore needs one of these:
  - re-orient the part so that the half-bore and the U run along the same tool axis;
  - replace the U-bottom and Fillet1 with flat bottoms that have R >= 1.1 corners, cut from z, while keeping the half-bore along z;
  - or state the x + z two-set-up plan and ask Gabriel.
  - Separately, the end cap's rounded top: square it off, or cut it only in the x set-up.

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
- **LimbClamp:** the corner rule was applied to the sketch in 2D. Nobody asked from which direction a cutter reaches each face. The missing single set-up is older than Run 2 (section 2).
- **Proposed audit checklist item** (for the CAD auditor prompt):

  > Open a copy of each edited part and of its backup. Run `inventory_diff(inventory(backup), inventory(now))`. Every line it prints must be explained in the change log: a fillet or chamfer feature gone, suppressed, in error or with fewer edges, or a concave radius that disappeared. On plate parts and on Gabriel's aluminium parts, run `flat_mill_check(d, "all")`. The best set-up must have no FAIL, or the change log must name the second set-up or cutter.
