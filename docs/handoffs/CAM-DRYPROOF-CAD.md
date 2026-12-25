# CAM-DRYPROOF-CAD: both cams in his CAD now just hold in a dry fire (u 1.01, no permanent strain); shot margin 1.93

## Result (sessions 1 and 2, 2026-12-23)
Status: ready. Decided: shape d13 = d12 with three small corrections (Decisions 1 to 3); both cams saved, 0 rebuild errors.
Session 2 only added the missing entry for this task's snapshot in `data/cad_snapshots/classification.json` (`test_drift.py` failed without it).

- **Dry fire at its own load (cable 3434 N, string 1706 N per side), real SolidWorks export (simulated):** post neck u 0.978 / 1.007 on yield 460 MPa
  (two densities), rib round 0.901 / 0.900. Elastic-plastic: zero permanent strain. The finer mesh reads 463 MPa at the surface, so
  **not strictly under 1**: what he said yes to, nothing to spare.
- **190 gr shot, Ts 1415.75 N:** u 0.504 / 0.519 on 338 MPa, **margin 1.93** (1.3 asked).
- **d12 as studied had a mistake:** its outlines put metal up to 1.0 mm inside the axle bore and 1.4 mm inside the cable post's hole. Fixed; the bore's area is unchanged.
- **Cutter D6 R1.5, shank 2.7:** the head must be 3.0 mm thick (two full R1.5 edges, grooves 3.0 wide). It no longer touches the rib round: 0.07 mm to the side.
- 19.55 g per cam (+1.81). Bolt energy not re-run: d12's price (-0.06 J, still over 11 J) was for a slightly heavier cam.
- **Differs from d12 by more than 0.05 mm at one place:** the window by the string's dead end, up to 0.42 mm (Decision 4). Elsewhere 0.024 mm at most.

Auditor first: `fe.json` rows `cad_*`, `boolean.json`, `swept.json`, `compare_d13.json`, and the changed fatigue test.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Post neck, dry fire | 450 / 463 MPa | 460 | u 0.978 / 1.007 | simulated, two densities | `docs/cam_dryproof/fe.json` |
| Rib round, dry fire | 414 / 414 MPa | 460 | u 0.901 / 0.900 | simulated, two densities | same |
| Permanent strain, dry fire | 0 | 0 | - | simulated, one density | same, `cad_own_ep` |
| Shot, 190 gr | 170 / 175 MPa | 338 | margin 1.98 / 1.93 | simulated, two densities | same |
| Head to new metal, side / 3D overlap | 0.07 / 0.000 mm (string post 0.09 / none) | > 0 | - | geometry | `shapes.py`, `cutter.json` |
| Shank gap: own flange / string post / cable post | 0.15 / 0.25 / 2.17 mm | > 0 | - | geometry | `cutter.json` |
| Cam to clamps, both sides | 0.4 mm, 0 interferences | 0.2 | as before | CAD, `A. Cam`, `MirrorA. Cam` | snapshot |
| Cords to new metal | string eye 0.19, cable eye 0.29, tail 0.60, cable run 0.69, free cable 0.73 mm | 0.2 guideline (#19) | string eye 0.01 under | simulated poses | `docs/cam_dryproof/clear.json` |
| Limbs, frame | new metal inside the old swept radius at every height | - | gaps unchanged | geometry | `swept.json` |

**For CAD-RESYNC-LAST** (CAD read-back, part frame; full inertia in `data/cad_snapshots/2026-12-23_CAM-DRYPROOF-CAD.json`):

| Cam | Volume mm3 | Mass g | Centre of mass mm | Inertia about the axle g mm2 | SHA-256 |
|---|---|---|---|---|---|
| LeftCam | 6311.718 -> 6957.078 | 17.736 -> 19.549 | (-5.947, 1.542, 0.809) | 6615 -> 7019.5 | 3b333055... |
| MirrorLeftCam | 6311.709 -> 6957.065 | 17.736 -> 19.549 | (-5.947, 1.542, -0.809) | 6615 -> 7019.5 | ca3efd33... |

**Test pins** (`test_bolt190_cad_cam_fatigue_factor`; the fail line, factor >= 1.0, is unchanged):

| Pin | Old | New |
|---|---|---|
| CAD snapshot, cam hash | CAM-STRONGER-CAD, 94c8d939 | CAM-DRYPROOF-CAD, 3b333055 |
| FE | `cad_r02` top6 / top4 and `cad_r02g`, 255 MPa | `cad_shot_mid` / `_fine`, 175 MPa |
| u | 0.760 | 0.519 |

## Decisions
- 12-23 Decided (step 2): the rib wall stands 3.57 mm off the cutter's last position (3.47 before) and leaves that arc tangent, because part of d12's wall came nearer. Costs nothing: rib round u 0.90.
- 12-23 Decided: the outlines' overlap points moved into solid metal, out of the axle bore and the cable post's hole; the bore must not change.
- 12-23 Decided: foot of the neck wall R0.75 instead of 0.7: his end mill cuts it directly (0.02 mm difference).
- 12-23 Decided: the window is an edit of his own sketch, not a fill and a new cut. It keeps his R1 edge rounds (d12 had square edges there) and his
  4.0 mm web to the next window (d12 thinned it by about 0.25). Nothing there is among the hot spots.
- 12-23 Decided: loads and price stay d12's (priced on d9: 19.63 g, 7033 g mm2; this cam is lighter on both).
- 12-23 Decided: the first solves of the corrected export were thrown away. `tools/fe` keyed them by the STEP's path, not its content, and returned the
  earlier shape's result. `run_fe.py` now stops when the node counts differ, and each export has its own name.
- 12-23 Decided: string eye 0.19 mm to the new metal is accepted: under the guideline by less than the 0.05 mm that counts, and the seated eye turns with the cam.
- 12-23 Decided: assemblies opened and checked, not saved; the full PX2.SLDASM not opened. The test still accepts the twin's rows on the 12-20 cam until
  CAD-RESYNC-LAST (its step 4), never a third.
- 12-23 Note: SolidWorks crashed about 20:27 with no call of this task running (graphics driver, by the coordinator's reading). Working copy re-read; his files were saved only after that.

## Next steps
None here. CAD-RESYNC-LAST brings the cam into the twin. Picture: `docs/cards/CAM-DRYPROOF-CAD_done.png`. Change log: `docs/cad/CAM-DRYPROOF-CAD/CHANGE_LOG.md`.
