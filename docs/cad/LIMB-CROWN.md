# LIMB-CROWN: CAD change log (CylLimbRetainerStock crown, 2026-12-11)

Backup before the first edit: `OneDrive/PX2/_backups/PX2_backup_2026-12-11_LIMB-CROWN_run2.zip` (made by the run at
18:35, before any change). Record: `data/cad_snapshots/2026-12-11_LIMB-CROWN_retainer_crown.json`. Why and the numbers:
`docs/handoffs/LIMB-CROWN.md`. The edit was rehearsed first on a scratch copy (`C:\PX2work\cad_scratch\limb_crown`,
closed unsaved), then replayed on the live part.

## What changed

| Part | Feature | Was | Now |
|---|---|---|---|
| CylLimbRetainerStock | Sketch4 (profile of Boss-Extrude1, the crown boss) | two R 40 arcs (D1) from the apex to y ±5.708, sharp corners on the 10° side lines (D2 = 20° included) | symmetric rocker of tangent arcs: **R 10** over the apex (centre on the axis, D1) to slope **2.0°** (D6); **R 140** (D3) to **3.7°** (D7 = 176.3° to the axis line); **R 15** (D4) to 5.938°; **R 0.6** (D5) tangent to the side lines, which now end at y ±5.610. Apex unchanged at 4.85 above the post axis (root n −2.150), so the 0.35 mm crown squeeze is unchanged. Fully defined: radii, the two junction slopes, existing D2 and relations kept |
| same | Fillet2 (asymmetric 5.0 / 1.0, 2 edges) | blended the R 40 arcs into the side lines | **deleted**: its two corners no longer exist (the R 0.6 arcs are tangent to the side lines). The blend is now drawn in the sketch, so no patch feature is stacked on top |
| same | Fillet1 (R 2.6, crown to flange) | 2 edges | 2 edges, re-applied by role (`fillet_reapply`) |
| same | CrownEndBreak (R 0.5, crown width end) | 1 edge | 7 edges: the same width-end edge, now split across the 7 crown faces (re-applied by role) |
| TopCylLimbRetainer, BottomCylLimbRetainer | derived from the stock (Stock feature, not mirrored) | – | follow the stock; rebuilt and saved; own cuts unchanged |

Masses (6061-T6, unchanged material): stock 12.128 → 12.378 g; Top 9.623 → 9.874 g; Bottom 10.805 → 11.056 g (the new
crown is fuller than R 40 plus the 5 mm blend).

## Checks

- Rebuild: 0 errors on all three parts; no under-defined sketch (Sketch4 `totalement contrainte`).
- `inventory_diff` against the before-inventory, every line explained:
  - stock: `Fillet Fillet2 disappeared (2 edges, 5.0 mm)` = intended deletion above; `blend faces 4 -> 0` and
    `bspline faces 2 -> 0` = Fillet2's faces; `convex R40.000 faces 1 -> 0` = the R 40 crown replaced by the rocker.
  - Top: the same three face lines (inherited from the stock).
  - Bottom: `convex R1.000 faces 2 -> 0` and `convex R40.000 faces 1 -> 0`: Bottom's derived body was older than Top's
    (it still showed the R 1.0 side of the blend as an arc face); it now matches the stock like Top.
- `flat_mill_check` not run: this is a turned part with one milled profile, not a plate or one of the flat-milled
  aluminium parts (DESIGN_LOCK 6: read it as a list, not a verdict).
- Saved with `save_verified` (mtime changed, nothing dirty). STEP exported after the last save:
  `STEP/CylLimbRetainerStock.step`, `STEP/TopCylLimbRetainer.step`, `STEP/BottomCylLimbRetainer.step`.
- PX2.SLDASM was not saved by this task. The boss outline (within y ±5.61 instead of ±5.708, same height), the apex and
  the holes are unchanged, so no mate or position can move.
- Drawn geometry read back from the saved part (`scratch/limb_crown_drawn.json`, copied into the snapshot) and re-run
  in the 2D model as `b3_drawn` (`docs/fe/limb_crown/crowns.py`).

## How Gabriel cuts it

The post and flange stay turned (Revolve1). The crown is a 2D profile running straight along the post axis over the
30.1 mm post, so it is milled, not turned:
- hold the turned blank by the flange in a collet block or soft jaws, post axis along the machine X;
- rough the boss profile with a Ø3–4 flat end mill;
- finish with a **Ø6 ball end mill, parallel passes along X, 0.05–0.1 mm step-over across the profile** (cusp under
  0.5 µm on the R 140 face); the R 0.6 edge breaks and the R 10 apex fall out of the same toolpath (all convex);
- deburr the width ends (CrownEndBreak R 0.5) by hand and polish the crown with 600 grit on a flat block along X.
The R 140 face is nearly flat (0.07 mm drop over ±4.5 mm), so the toolpath must follow the CAD profile, not an
approximation. Check: the limb must rock on it without a visible flat or ridge. A profile gauge or a feeler under a
straight edge is enough; no precision metrology is needed.
