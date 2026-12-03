# CAD-S change log: agent-made sketches fully defined (2026-12-03)

Backup before the first edit, for every part below: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-S_run2.zip` (179 files, testzip None, sha256 c2d4541b…bfea; no SolidWorks file was newer than the zip at the start).
Snapshot: `data/cad_snapshots/2026-12-03_CAD-S_sketches.json` (full lists, MidPocket coordinates, volumes). Tool: `tools/sw/define_sketch.py` as merged in the MCP `sw_helpers.py` (same code, default `include_unused=True`). Volumes are SolidWorks mass properties (simulated). Nothing was deleted except the emptied feature Boss-FrontPinArm.

## Summary

| Part | Sketches defined (status 3) | Snaps kept | Fold | Volume change (mm3) |
|---|---|---|---|---|
| SliderBody_SlotMaster | Slots, FrontOutline, PinPaths, FrontBolts, FrontBlock, MidRearRelief, SlotsMidOnly (redrawn), MidPocket (redrawn) | MidPocket D7 216.449773→216.45 (0.000227 mm) | – | no body (sketch master) |
| SliderBody_MidPlateV2 | Sketch1, Sketch3, Sketch7 | Sketch3 D1 53.850332→53.85 (0.00078 mm, unused sketch) | – | 14460.603 → 14452.738 (−7.865): SlotsMidOnly + MidPocket redraws |
| MirrorSliderBody_MidPlateV2 | (derived) | – | – | 14461.196 → 14452.738 (−8.458; its saved body was 0.59 stale) |
| IgliCoating | LinerRear, Sketch1 | none (5 candidates moved points > 0.001 mm, reverted) | – | 1480.439 → 1479.476 (−0.962): its own Cut-MidPocket and Cut-SlotsMidOnly |
| SliderBody_OutPlateV2 | Sketch1, Sketch9 | Sketch1 D17 80.280615→80.28 (0.00062 mm, isolated point); Sketch9 D11 155.679544→155.68 (0.00046 mm, unused) | – | 0 |
| FrontLock, FrontSpacer, MirrorSliderBody_OutPlateV2 | (derived) | – | – | 0 |
| PlateSliderV3 | Sketch_FrontPinArm, Sketch_FrontPinBar, Sketch1 (fold target) | FrontPinBar D4 0.000417→0, D5 6.110243→6.11; arm start onto plate corner (0.47 um) | Boss-FrontPinArm → Sketch1 | 669.460061 → 669.461733 (+0.0017, the 0.47 um corner snap) |
| PlateSliderV3_M / SliderSpacer | (derived) | – | – | +0.0017 / 0 |
| PlateArm | Sketch1, Sketch_StowClearance | StowClearance R11.250004→11.25, R3.650001→3.65; Sketch1 D19, D20 (construction ends, ≤0.00073 mm) | not folded (decision below) | saved 15460.872 → rebuilt 15459.708 (−1.163, stale saved body, not this task) → 15459.708102 (−0.000365, R11.25 snap) |
| ArmSpacer / PlateArm_ M | PlateArm_ M Sketch1 | – | – | −0.00034 / +0.00009 (follow the R11.25 snap) |
| PlateMidarmV2 | Sketch1; Sketch15 already fully defined | none (D17 0.659149→0.66 moved 0.0015 mm, reverted) | – | 0; PlateMidarmV2_M 0 |

Max point move from defining: 8.3e-16 m (SlotMaster MidPocket), every other sketch ≤ 1.2e-14 m. Max point move from snapping: 0.00093 mm (PlateArm, total of its kept snaps). Zero rebuild errors, red or yellow, in every part and derived child above (and TriggerSpringSupport). Assembly: after a clean reopen of PX2.SLDASM, no component moved in Preload or Load (worst 2.1e-13 against the start-of-task transforms, tol 1e-7).

Not fixed, present before this task and not in scope: PX2 warning on MirrorA. Cam-3 (ReferencePattern, swFeatureErrorUnknown); MirrorA. Cam mates Concentric1, 2, 4, 5, 6, 7 broken (DESIGN_LOCK 6: Gabriel's UI repair). Seen on the way: switching Load→Preload several times in one session moves the 8 unmated mirrored fasteners of MirrorA. Cam-3 by up to 15.9 mm; a clean reopen restores them.

## Decisions and findings

- **SlotMaster slots are not offsets of PinPaths (decision 4).** Slots: the walls are y = 6 ± 2.1 and 17 ± 2.1 on the straight runs, but every end cap is 1.45 mm past the path end, and the front outer arc is R19.166048 against 17 + 2.1 = 19.1 (0.066 mm off). SlotsMidOnly: its curved channel crosses the front path (distance 0.04 to 8 mm). Both deviate by far more than 0.02 mm, so Slots got a plain `sketch_define` (two 4.2 slot-width dimensions, D1 and D2) and SlotsMidOnly a spline redraw at 0.01 mm (18 arcs, max deviation 0.00999 mm). CAD-C widens the slots by changing D1/D2 of Slots and D1 of SlotsMidOnly, plus the cap radii and the R19.166/R14.9 arcs.
- **MidPocket redraw (decision 5):** 4 lines + 6 tangent arcs (10 segments, more than the ~6 aimed for: the old blob has two straight runs, a nose, a tip and a kink that each need their own segment to stay within 0.2 mm). Radii R30.70 (outer edge, fitted), R3.3 nose, R0.6 tip, R6 kink, R30.04 inner edge (fitted), R0.5 left corner; top line y 23.5 and left line x 226.88 lie where the plate is already open (plate edge y 23.0). It contains the old pocket (largest old point outside: 0.0007 mm margin at the nose; shrink area 4e-6 mm2, sampling), grows at most 0.163 mm in material, area +2.09 mm2 in material.
- **MidPocket wall to the slot: 1.966 mm, kept as it was.** The old pocket already sat 1.966 mm from the outer slot arc R19.166 at (237.287, 13.065), under the 2.0 mm floor. Reaching 2.0 would shrink the pocket, which decision 5 forbids; the new kink arc R6 is centred on the slot radial through that point, so the wall is exactly 1.966 there and ≥ 1.966 everywhere; bolt-hole wall 2.116 mm (old 2.152). Flagged for CAD-C (wider slots eat this wall).
- **Cut-StowClearance not folded (decision 6 rethought).** Its walls run z −8.33…+2.00 mm: it cuts Boss-Extrude2/3/4 under the 1.9 mm plate too, and it comes after 12 fillets and chamfers. Folding it into Sketch1 cannot give an identical body. It stays as its own through-cut (a real separate machining operation across several bosses); its sketch is fully defined with R11.25, R5.783002, R3.65.
- **Emptied sketch kept.** Decision 6 says delete the emptied patch sketches; the frozen acceptance says no sketch is deleted. Boss-FrontPinArm is deleted, Sketch_FrontPinArm is kept (unused, fully defined, identical to the folded geometry) for Gabriel to clean up.
- **Snaps (decision 2)** were applied one dimension at a time and kept only if no sketch point moved more than 0.001 mm and the sketch stayed fully defined with no rebuild error; for sketches that drive a body after the first PlateSliderV3 pass, a snap that changed a body was reverted unless it was the noisy agent value itself (R11.250004, R3.650001). Fitted SlotsMidOnly values were snap candidates but each moved points 0.002–19.9 mm along the tangent chain: all reverted.

## Refused and near-miss lines from the tool, and what was done

- SliderBody_MidPlateV2 / Sketch1: refused `relation horizontale (Line36) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_MidPlateV2 / Sketch3: refused `relation coincidente (Point(-14.117;217.173), Arc4) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch1: refused `relation horizontale (Line3) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation verticale (Line9) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation horizontale (Line10) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation horizontale (Line11) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation verticale (Line12) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation tangente (Arc17, Line12) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation tangente (Arc18, Line12) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation coincidente (Arc17.fin, Arc19) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation coincidente (Arc18.debut, Arc21) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation coincidente (Line9.debut, Arc20) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- SliderBody_OutPlateV2 / Sketch9: refused `relation coincidente (Line9.fin, Arc22) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- IgliCoating / Sketch1: refused `relation tangente (Arc19, Line38) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- PlateArm / Sketch1: refused `relation horizontale (Line1) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- PlateMidarmV2 / Sketch1: refused `relation parallele (Line18, Line20) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- PlateSliderV3 / Sketch_FrontPinBar: near miss `Arc2.centre presque sur l'axe vertical de l'origine (ecart 0.4167 um)`. Snapped (decision 2: D4 0.000417 → 0), point moved 0.42 um.
- PlateSliderV3 / Sketch1: refused `relation tangente (Arc11, Arc14) : non ajoutee par SolidWorks`. The relation already exists in the sketch (SolidWorks will not add a duplicate); the sketch reached status 3 without it. Nothing else done.
- The tool flagged isolated points and free construction lines as "a supprimer ?" in MidPlateV2 Sketch1 / Sketch3 and OutPlateV2 Sketch1: dimensioned, not deleted (decision 3).

## Fold: Boss-FrontPinArm into PlateSliderV3 Sketch1

- Line17 (x=3.5, y 9.61..12.4433) deleted (it carried only a vertical relation)
- Line16 lower end moved from (3.5, 12.443280) to X (-1.019454, 17.700857), the intersection with the arm top line (Line16 kept: Parallel11 in A. Slider sits on its face)
- added: line (3.5, 9.61)->(12.748074, 8.529931), arc R4 centre (13.212075, 12.502928), line (13.543741, 16.489154)->X, circle D3 centre (13.212075, 12.502928)
- arm start snapped from (3.500450, 9.610138) to the plate corner (3.5, 9.61): 0.47 um (decision 2); tangent point re-solved, moved 0.08 um
- Boss-FrontPinArm deleted; Sketch_FrontPinArm kept (acceptance: no sketch deleted), now unused, fully defined
- Repair: Sketch7 (M3 Tapped Hole1): dangling coincident (Line1 end on the old x=3.5 edge) replaced by a coincident on the new x=3.5 edge; point unmoved
- Repair: A. Slider Concentric43, Concentric44 (3x33 Dowel-1 on the arm pin bore) and Concentric45 (same dowel on PlateSliderV3_M-2) re-pointed to the coaxial R1.5 face (ModifyDefinition), no component moved
- Body: 669.460061 → 669.461733 mm3 (+0.001672), faces 27 → 26 (the 0.47 um sliver face is gone), bounding box identical (3.5e-15 mm).

## Per sketch: dimensions and relations before and after

Coordinates in the sketch frame, mm. "Before" for MidPocket is the redrawn geometry before definition; the old MidPocket was one closed 55-point spline with no dimension or relation, and the old SlotsMidOnly had 2 splines, no dimension, no relation.

### SliderBody_SlotMaster

**Slots**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 6, 'line': 5}
- Added relations (16):
  - horizontale : Line1  [ligne horizontale]
  - horizontale : Line2  [ligne horizontale]
  - horizontale : Line3  [ligne horizontale]
  - horizontale : Line5  [ligne horizontale]
  - tangente : Arc1, Line2  [raccord tangent]
  - tangente : Arc1, Line1  [raccord tangent]
  - tangente : Arc2, Line1  [raccord tangent]
  - tangente : Arc2, Line2  [raccord tangent]
  - tangente : Arc3, Line4  [raccord tangent]
  - tangente : Arc3, Arc4  [raccord tangent]
  - tangente : Arc4, Arc5  [raccord tangent]
  - tangente : Arc5, Line5  [raccord tangent]
  - tangente : Arc6, Line5  [raccord tangent]
  - tangente : Arc6, Line3  [raccord tangent]
  - egale : Arc1, Arc2  [meme rayon dans le meme contour]
  - points alignes horizontalement : Arc3.centre, origine  [aligne sur origine]
- Added dimensions (11):
  - D1 = 4.2 mm (lineaire) : Line2, Line1  [largeur de rainure]
  - D2 = 4.2 mm (lineaire) : Line5, Line3  [largeur de rainure]
  - D3 = 19.166048 mm (rayon) : Arc3  [rayon]  << valeur non ronde
  - D4 = 14.9 mm (rayon) : Arc5  [rayon]
  - D5 = 220.677 mm (horizontale) : origine, Arc3.centre  [centre de Arc3 depuis origine]
  - D6 = 169.76 mm (horizontale) : Arc3.centre, Arc1.centre  [centre de Arc1 depuis Arc3.centre]
  - D7 = 6 mm (verticale) : Arc3.centre, Arc1.centre  [centre de Arc1 depuis Arc3.centre]
  - D8 = 20 mm (horizontale) : Arc1.centre, Arc6.centre  [centre de Arc6 depuis Arc1.centre]
  - D9 = 167.24 mm (horizontale) : Arc1.centre, Arc2.centre  [centre de Arc2 depuis Arc1.centre]
  - D10 = 3 mm (horizontale) : Arc3.centre, Line3.fin  [Line3.fin depuis Arc3.centre]
  - D11 = 4.823169 mm (verticale) : Arc3.centre, Arc4.fin  [Arc4.fin depuis Arc3.centre]  << valeur non ronde
- After: 11 dimensions, 16 relations

**FrontOutline**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 4, 'line': 5}
- Added relations (12):
  - verticale : Line11  [ligne verticale]
  - horizontale : Line12  [ligne horizontale]
  - verticale : Line13  [ligne verticale]
  - horizontale : Line15  [ligne horizontale]
  - tangente : Arc9, Line12  [raccord tangent]
  - tangente : Arc9, Line13  [raccord tangent]
  - tangente : Arc10, Line13  [raccord tangent]
  - tangente : Arc10, Line14  [raccord tangent]
  - tangente : Arc11, Line14  [raccord tangent]
  - tangente : Arc11, Arc12  [raccord tangent]
  - points alignes horizontalement : Arc12.centre, origine  [aligne sur origine]
  - coincidente : origine, Line15  [ligne passant par l'origine]
- Added dimensions (10):
  - D1 = 11.9 mm (rayon) : Arc12  [rayon]
  - D2 = 5.133024 mm (rayon) : Arc11  [rayon]  << valeur non ronde
  - D3 = 5 mm (rayon) : Arc9  [rayon]
  - D4 = 3 mm (rayon) : Arc10  [rayon]
  - D5 = 220.677 mm (horizontale) : origine, Arc12.centre  [centre de Arc12 depuis origine]
  - D6 = 14.21 mm (lineaire) : Line11, Arc12.centre  [position de Line11 depuis Arc12.centre]
  - D7 = 23 mm (lineaire) : Line12, Arc12.centre  [position de Line12 depuis Arc12.centre]
  - D8 = 15 mm (lineaire) : Line13, Line11  [position de Line13 depuis Line11]
  - D9 = 3.852061 mm (verticale) : Arc12.centre, Arc11.fin  [Arc11.fin depuis Arc12.centre]  << valeur non ronde
  - D10 = 2.833807 mm (horizontale) : Arc11.centre, Arc11.debut  [Arc11.debut depuis Arc11.centre]  << valeur non ronde
- After: 10 dimensions, 12 relations

**PinPaths**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 1, 'line': 2}
- Added relations (4):
  - horizontale : Line1  [ligne horizontale]
  - horizontale : Line2  [ligne horizontale]
  - tangente : Arc1, Line2  [raccord tangent]
  - points alignes horizontalement : Arc1.centre, origine  [aligne sur origine]
- Added dimensions (7):
  - D1 = 17 mm (rayon) : Arc1  [rayon]
  - D2 = 220.677 mm (horizontale) : origine, Arc1.centre  [centre de Arc1 depuis origine]
  - D3 = 6 mm (lineaire) : Line1, Arc1.centre  [position de Line1 depuis Arc1.centre]
  - D4 = 164.34 mm (lineaire) : Line1  [longueur de Line1]
  - D5 = 168.31 mm (horizontale) : Arc1.centre, Line1.debut  [Line1.debut depuis Arc1.centre]
  - D6 = 20 mm (horizontale) : Line1.debut, Line2.debut  [Line2.debut depuis Line1.debut]
  - D7 = 4.112672 mm (verticale) : Arc1.centre, Arc1.fin  [Arc1.fin depuis Arc1.centre]  << valeur non ronde
- After: 7 dimensions, 4 relations

**FrontBolts**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'circle': 2}
- Added relations (0):
- Added dimensions (6):
  - D1 = 3.2 mm (diametre) : Arc1  [diametre du percage]
  - D2 = 3.2 mm (diametre) : Arc2  [diametre du percage]
  - D3 = 245.387 mm (horizontale) : origine, Arc2.centre  [centre de Arc2 depuis origine]
  - D4 = 1 mm (verticale) : origine, Arc2.centre  [centre de Arc2 depuis origine]
  - D5 = 0.8 mm (horizontale) : Arc2.centre, Arc1.centre  [centre de Arc1 depuis Arc2.centre]
  - D6 = 17 mm (verticale) : Arc2.centre, Arc1.centre  [centre de Arc1 depuis Arc2.centre]
- After: 6 dimensions, 0 relations

**FrontBlock**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 3, 'line': 5}
- Added relations (9):
  - horizontale : Line65  [ligne horizontale]
  - verticale : Line66  [ligne verticale]
  - verticale : Line68  [ligne verticale]
  - verticale : Line69  [ligne verticale]
  - colineaire : Line68, Line69  [meme arete interrompue par Arc3]
  - tangente : Arc1, Line65  [raccord tangent]
  - tangente : Arc1, Line66  [raccord tangent]
  - tangente : Arc2, Line66  [raccord tangent]
  - tangente : Arc2, Line67  [raccord tangent]
- Added dimensions (10):
  - D1 = 5.8 mm (rayon) : Arc3  [rayon]
  - D2 = 4.8 mm (rayon) : Arc1  [rayon]
  - D3 = 2.8 mm (rayon) : Arc2  [rayon]
  - D4 = 238.087 mm (horizontale) : origine, Arc3.centre  [centre de Arc3 depuis origine]
  - D5 = 15 mm (verticale) : origine, Arc3.centre  [centre de Arc3 depuis origine]
  - D6 = 4.2 mm (lineaire) : Line68, Arc3.centre  [position de Line68 depuis Arc3.centre]
  - D7 = 7.8 mm (lineaire) : Line65, Arc3.centre  [position de Line65 depuis Arc3.centre]
  - D8 = 11.6 mm (lineaire) : Line66, Arc3.centre  [position de Line66 depuis Arc3.centre]
  - D9 = 22.792254 mm (verticale) : Arc3.centre, Line67.fin  [Line67.fin depuis Arc3.centre]  << valeur non ronde
  - D10 = 16.388359 mm (verticale) : Arc3.centre, Arc2.centre  [Arc2.centre depuis Arc3.centre]  << valeur non ronde
- After: 10 dimensions, 9 relations

**MidRearRelief**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'line': 4}
- Added relations (4):
  - horizontale : Line1  [ligne horizontale]
  - verticale : Line2  [ligne verticale]
  - horizontale : Line3  [ligne horizontale]
  - verticale : Line4  [ligne verticale]
- Added dimensions (4):
  - D1 = 60 mm (lineaire) : Line1, origine  [position de Line1 depuis origine]
  - D2 = 46.387 mm (lineaire) : Line2, origine  [position de Line2 depuis origine]
  - D3 = 60 mm (lineaire) : Line3, origine  [position de Line3 depuis origine]
  - D4 = 140.5 mm (lineaire) : Line4, Line2  [position de Line4 depuis Line2]
- After: 4 dimensions, 4 relations

**MidPocket**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 6, 'line': 4}
- Added relations (10):
  - horizontale : Line1  [ligne horizontale]
  - verticale : Line4  [ligne verticale]
  - tangente : Arc1, Arc2  [raccord tangent]
  - tangente : Arc2, Line2  [raccord tangent]
  - tangente : Arc3, Line2  [raccord tangent]
  - tangente : Arc3, Line3  [raccord tangent]
  - tangente : Arc4, Line3  [raccord tangent]
  - tangente : Arc4, Arc5  [raccord tangent]
  - tangente : Arc5, Arc6  [raccord tangent]
  - tangente : Arc6, Line4  [raccord tangent]
- Added dimensions (16):
  - D1 = 30.700757 mm (rayon) : Arc1  [rayon]  << valeur non ronde
  - D2 = 30.038879 mm (rayon) : Arc5  [rayon]  << valeur non ronde
  - D3 = 6 mm (rayon) : Arc4  [rayon]
  - D4 = 3.3 mm (rayon) : Arc2  [rayon]
  - D5 = 0.6 mm (rayon) : Arc3  [rayon]
  - D6 = 0.5 mm (rayon) : Arc6  [rayon]
  - D7 = 216.449773 mm (horizontale) : origine, Arc1.centre  [centre de Arc1 depuis origine]  << valeur non ronde
  - D8 = 0.713649 mm (verticale) : origine, Arc1.centre  [centre de Arc1 depuis origine]  << valeur non ronde
  - D9 = 226.88 mm (lineaire) : Line4, origine  [position de Line4 depuis origine]
  - D10 = 23.5 mm (lineaire) : Line1, origine  [position de Line1 depuis origine]
  - D11 = 4.122936 mm (horizontale) : Arc1.centre, Arc5.centre  [Arc5.centre depuis Arc1.centre]  << valeur non ronde
  - D12 = 4.388252 mm (verticale) : Arc1.centre, Arc5.centre  [Arc5.centre depuis Arc1.centre]  << valeur non ronde
  - D13 = 9.526717 mm (verticale) : Arc6.centre, Arc4.fin  [Arc4.fin depuis Arc6.centre]  << valeur non ronde
  - D14 = 3.236761 mm (horizontale) : Arc4.centre, Arc4.debut  [Arc4.debut depuis Arc4.centre]  << valeur non ronde
  - D15 = 1.886762 mm (verticale) : Arc4.centre, Arc2.centre  [Arc2.centre depuis Arc4.centre]  << valeur non ronde
  - D16 = 0.254016 mm (horizontale) : Arc2.centre, Arc3.fin  [Arc3.fin depuis Arc2.centre]  << valeur non ronde
- After: 16 dimensions, 10 relations

**SlotsMidOnly**: sous-contrainte → totalement contrainte; 2 splines → 18 tangent arcs, max deviation 0.00999 mm, radii 12.118–177.843 mm
- Added relations (28):
  - horizontale : Line1  [ligne horizontale]
  - horizontale : Line2  [ligne horizontale]
  - verticale : Line3  [ligne verticale]
  - tangente : Arc1, Line2  [raccord tangent]
  - tangente : Arc1, Line1  [raccord tangent]
  - tangente : Arc2, Line1  [raccord tangent]
  - tangente : Arc2, Line2  [raccord tangent]
  - tangente : Arc3, Arc13  [raccord tangent]
  - tangente : Arc3, Arc21  [raccord tangent]
  - tangente : Arc4, Line4  [raccord tangent]
  - tangente : Arc4, Arc5  [raccord tangent]
  - tangente : Arc5, Arc6  [raccord tangent]
  - tangente : Arc6, Arc7  [raccord tangent]
  - tangente : Arc7, Arc8  [raccord tangent]
  - tangente : Arc8, Arc9  [raccord tangent]
  - tangente : Arc9, Arc10  [raccord tangent]
  - tangente : Arc10, Arc11  [raccord tangent]
  - tangente : Arc11, Arc12  [raccord tangent]
  - tangente : Arc12, Arc13  [raccord tangent]
  - tangente : Arc14, Line5  [raccord tangent]
  - tangente : Arc14, Arc15  [raccord tangent]
  - tangente : Arc15, Arc16  [raccord tangent]
  - tangente : Arc16, Arc17  [raccord tangent]
  - tangente : Arc17, Arc18  [raccord tangent]
  - tangente : Arc18, Arc19  [raccord tangent]
  - tangente : Arc19, Arc20  [raccord tangent]
  - tangente : Arc20, Arc21  [raccord tangent]
  - egale : Arc1, Arc2  [meme rayon dans le meme contour]
- Added dimensions (46):
  - D1 = 4.2 mm (lineaire) : Line2, Line1  [largeur de rainure]
  - D2 = 177.84258 mm (rayon) : Arc21  [rayon]  << valeur non ronde
  - D3 = 86.368868 mm (rayon) : Arc5  [rayon]  << valeur non ronde
  - D4 = 65.722986 mm (rayon) : Arc20  [rayon]  << valeur non ronde
  - D5 = 61.587338 mm (rayon) : Arc14  [rayon]  << valeur non ronde
  - D6 = 53.146316 mm (rayon) : Arc6  [rayon]  << valeur non ronde
  - D7 = 37.674711 mm (rayon) : Arc15  [rayon]  << valeur non ronde
  - D8 = 36.489394 mm (rayon) : Arc13  [rayon]  << valeur non ronde
  - D9 = 34.93205 mm (rayon) : Arc4  [rayon]  << valeur non ronde
  - D10 = 31.576494 mm (rayon) : Arc11  [rayon]  << valeur non ronde
  - D11 = 29.80925 mm (rayon) : Arc7  [rayon]  << valeur non ronde
  - D12 = 27.129011 mm (rayon) : Arc16  [rayon]  << valeur non ronde
  - D13 = 23.896957 mm (rayon) : Arc8  [rayon]  << valeur non ronde
  - D14 = 22.751753 mm (rayon) : Arc12  [rayon]  << valeur non ronde
  - D15 = 16.956866 mm (rayon) : Arc17  [rayon]  << valeur non ronde
  - D16 = 16.932703 mm (rayon) : Arc9  [rayon]  << valeur non ronde
  - D17 = 14.16692 mm (rayon) : Arc10  [rayon]  << valeur non ronde
  - D18 = 13.753537 mm (rayon) : Arc18  [rayon]  << valeur non ronde
  - D19 = 12.118348 mm (rayon) : Arc19  [rayon]  << valeur non ronde
  - D20 = 2.143251 mm (rayon) : Arc3  [rayon]  << valeur non ronde
  - D21 = 56.237 mm (horizontale) : origine, Arc1.centre  [centre de Arc1 depuis origine]
  - D22 = 17 mm (verticale) : origine, Arc1.centre  [centre de Arc1 depuis origine]
  - D23 = 19.65 mm (horizontale) : Arc1.centre, Arc2.centre  [centre de Arc2 depuis Arc1.centre]
  - D24 = 129 mm (lineaire) : Line3, Arc2.centre  [position de Line3 depuis Arc2.centre]
  - D25 = 2.561494 mm (horizontale) : Arc2.centre, Arc21.centre  [Arc21.centre depuis Arc2.centre]  << valeur non ronde
  - D26 = 99.720837 mm (verticale) : Arc1.centre, Arc21.centre  [Arc21.centre depuis Arc1.centre]  << valeur non ronde
  - D27 = 72.343763 mm (verticale) : Arc21.centre, Arc13.centre  [Arc13.centre depuis Arc21.centre]  << valeur non ronde
  - D28 = 126.401339 mm (horizontale) : Arc21.centre, Arc13.centre  [Arc13.centre depuis Arc21.centre]  << valeur non ronde
  - D29 = 3.261489 mm (verticale) : Arc13.centre, Arc11.centre  [Arc11.centre depuis Arc13.centre]  << valeur non ronde
  - D30 = 3.79158 mm (horizontale) : Arc13.centre, Arc11.centre  [Arc11.centre depuis Arc13.centre]  << valeur non ronde
  - D31 = 4.2 mm (lineaire) : Line3  [longueur de Line3]
  - D32 = 2.1 mm (verticale) : Arc1.centre, Line3.debut  [Line3.debut depuis Arc1.centre]
  - D33 = 4.677407 mm (verticale) : Arc12.centre, Arc14.debut  [Arc14.debut depuis Arc12.centre]  << valeur non ronde
  - D34 = 2.469087 mm (horizontale) : Arc11.centre, Arc14.debut  [Arc14.debut depuis Arc11.centre]  << valeur non ronde
  - D35 = 0.017865 mm (horizontale) : Arc14.centre, Arc4.debut  [Arc4.debut depuis Arc14.centre]  << valeur non ronde
  - D36 = 0.457771 mm (verticale) : Arc12.centre, Arc4.debut  [Arc4.debut depuis Arc12.centre]  << valeur non ronde
  - D37 = 0.473508 mm (verticale) : Arc12.centre, Arc4.fin  [Arc4.fin depuis Arc12.centre]  << valeur non ronde
  - D38 = 1.175566 mm (horizontale) : Arc4.centre, Arc15.centre  [Arc15.centre depuis Arc4.centre]  << valeur non ronde
  - D39 = 0.069296 mm (horizontale) : Arc4.centre, Arc6.centre  [Arc6.centre depuis Arc4.centre]  << valeur non ronde
  - D40 = 2.086679 mm (horizontale) : Arc15.centre, Arc16.centre  [Arc16.centre depuis Arc15.centre]  << valeur non ronde
  - D41 = 0.464018 mm (horizontale) : Arc16.centre, Arc7.centre  [Arc7.centre depuis Arc16.centre]  << valeur non ronde
  - D42 = 1.700339 mm (verticale) : Arc11.centre, Arc8.centre  [Arc8.centre depuis Arc11.centre]  << valeur non ronde
  - D43 = 4.133 mm (verticale) : Arc11.centre, Arc17.centre  [Arc17.centre depuis Arc11.centre]
  - D44 = 1.845915 mm (horizontale) : Arc17.centre, Arc18.centre  [Arc18.centre depuis Arc17.centre]  << valeur non ronde
  - D45 = 0.784992 mm (horizontale) : Arc18.centre, Arc9.centre  [Arc9.centre depuis Arc18.centre]  << valeur non ronde
  - D46 = 0.316604 mm (verticale) : Arc9.centre, Arc19.centre  [Arc19.centre depuis Arc9.centre]  << valeur non ronde

Snap attempts:
- MidPocket D1: 30.700757 → 30.7 mm, point move 0.001263 mm, reverted
- MidPocket D7: 216.449773 → 216.45 mm, point move 0.000227 mm, kept
- SlotsMidOnly D8: 36.489394 → 36.49 mm, point move 19.936709 mm, reverted
- SlotsMidOnly D11: 29.809250 → 29.81 mm, point move 0.002190 mm, reverted
- SlotsMidOnly D12: 27.129011 → 27.13 mm, point move 0.014199 mm, reverted
- SlotsMidOnly D26: 99.720837 → 99.72 mm, point move 2.187521 mm, reverted
- SlotsMidOnly D34: 2.469087 → 2.47 mm, point move 0.048175 mm, reverted
- SlotsMidOnly D39: 0.069296 → 0.07 mm, point move 0.004458 mm, reverted
- SlotsMidOnly D42: 1.700339 → 1.7 mm, point move 0.009557 mm, reverted

### SliderBody_MidPlateV2

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 9 dimensions, 5 relations, segments {'circle': 3, 'line': 4, 'line de construction': 1}
  - D2 = 6 mm (lineaire) : Arc51.centre, Line35
  - D5 = 3 mm (diametre) : Arc51
  - D8 = 3 mm (diametre) : Arc58
  - D9 = 3 mm (diametre) : Arc59
  - D10 = 20 mm (lineaire) : Arc59.centre, Line35
  - D11 = 6 mm (lineaire) : Arc59.centre, Line34
  - D12 = 43.9 mm (horizontale) : Arc58.centre, Arc51.centre
  - D7 = 236 mm (lineaire) : Line35.fin, Line36.fin
  - D23 = 16 mm (verticale) : Arc58.centre, Line34.debut
  - coincidente : Point(0.000;0.000), Line34.debut
  - horizontale : Line34
  - horizontale : Line36
  - verticale : Line35
  - verticale : Line37
- Added relations (2):
  - coincidente : Point(18.237;0.000), Line34  [extremite posee sur le segment]
  - points alignes horizontalement : Point(18.237;0.000), origine  [aligne sur origine]
- Added dimensions (9):
  - D3 = 7 mm (lineaire) : Line36, Arc58.centre  [position de Line36 depuis Arc58.centre]
  - D4 = 10 mm (verticale) : Arc58.centre, Arc51.centre  [centre de Arc51 depuis Arc58.centre]
  - D6 = 0.784555 mm (horizontale) : Arc51.centre, Point(6.785;12.728)  [Point(6.785;12.728) (point isole : a supprimer ?) depuis Arc51.centre]  << valeur non ronde
  - D13 = 3.272078 mm (verticale) : Arc58.centre, Point(6.785;12.728)  [Point(6.785;12.728) (point isole : a supprimer ?) depuis Arc58.centre]  << valeur non ronde
  - D14 = 18.237248 mm (horizontale) : origine, Point(18.237;0.000)  [Point(18.237;0.000) (point isole : a supprimer ?) depuis origine]  << valeur non ronde
  - D15 = 2 mm (verticale) : Arc58.centre, Point(-48.443;18.000)  [Point(-48.443;18.000) (point isole : a supprimer ?) depuis Arc58.centre]
  - D16 = 54.443367 mm (horizontale) : Arc51.centre, Point(-48.443;18.000)  [Point(-48.443;18.000) (point isole : a supprimer ?) depuis Arc51.centre]  << valeur non ronde
  - D17 = 75.735042 deg (angle) : Line43, Line34  [angle de Line43 avec Line34 (droite libre : a supprimer ?)]  << valeur non ronde
  - D18 = 210.026761 mm (lineaire) : origine, Line43  [distance de l'origine a Line43 (droite libre : a supprimer ?)]  << valeur non ronde
- After: 18 dimensions, 7 relations

**Sketch3**: sous-contrainte → totalement contrainte
- Before: 2 dimensions, 3 relations, segments {'circle de construction': 1, 'arc': 1, 'circle': 1}
  - D2 = 3.1 mm (diametre) : Arc5
  - D3 = 12.3 mm (diametre) : Arc1
  - coincidente : Arc4, Point(-14.117;217.173)
  - tangente : Line2, Arc1
  - tangente : Line5, Arc1
- Added relations (0):
- Added dimensions (8):
  - D1 = 53.850332 mm (rayon) : Arc4  [rayon]  << valeur non ronde
  - D4 = 45.144082 mm (horizontale) : Arc1.centre, Arc4.centre  [centre de Arc4 depuis Arc1.centre]  << valeur non ronde
  - D5 = 45.861484 mm (verticale) : Arc1.centre, Arc4.centre  [centre de Arc4 depuis Arc1.centre]  << valeur non ronde
  - D6 = 48.756132 mm (horizontale) : Arc4.centre, Arc4.fin  [Arc4.fin depuis Arc4.centre]  << valeur non ronde
  - D7 = 2.73341 mm (horizontale) : Arc1.centre, Point(-14.117;217.173)  [Point(-14.117;217.173) (point isole : a supprimer ?) depuis Arc1.centre]  << valeur non ronde
  - D8 = 40.874024 mm (horizontale) : Arc4.centre, Arc4.debut  [Arc4.debut depuis Arc4.centre]  << valeur non ronde
  - D9 = 13.133001 mm (verticale) : Arc4.fin, Point(-13.578;219.984)  [Point(-13.578;219.984) (point isole : a supprimer ?) depuis Arc4.fin]
  - D10 = 3.272002 mm (horizontale) : Arc1.centre, Point(-13.578;219.984)  [Point(-13.578;219.984) (point isole : a supprimer ?) depuis Arc1.centre]  << valeur non ronde
- After: 10 dimensions, 3 relations

**Sketch7**: sous-contrainte → totalement contrainte
- Before: 5 dimensions, 1 relations, segments {'circle': 2}
  - D1 = 16 mm (verticale) : Arc1.centre, Point(-12.724;54.125)
  - D3 = 3.1 mm (diametre) : Arc1
  - D4 = 3.1 mm (diametre) : Arc2
  - D5 = 4 mm (lineaire) : Arc2.centre, Line2
  - D6 = 20 mm (lineaire) : Arc2.centre, Line3
  - fixe : Point(-12.724;54.125)
- Added relations (0):
- Added dimensions (1):
  - D2 = 6.6 mm (horizontale) : Arc2.centre, Arc1.centre  [centre de Arc1 depuis Arc2.centre]
- After: 6 dimensions, 1 relations

Snap attempts:
- Sketch3 D1: 53.850332 → 53.85 mm, point move 0.000781 mm, kept

### SliderBody_OutPlateV2

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 9 dimensions, 5 relations, segments {'circle': 3, 'line': 4}
  - D4 = 6 mm (lineaire) : Arc3.centre, Line2
  - D9 = 3 mm (diametre) : Arc3
  - D13 = 3 mm (diametre) : Arc13
  - D14 = 3 mm (diametre) : Arc14
  - D15 = 20 mm (lineaire) : Arc14.centre, Line2
  - D16 = 6 mm (lineaire) : Arc14.centre, Line1
  - D19 = 43.9 mm (horizontale) : Arc13.centre, Arc3.centre
  - D10 = 236 mm (lineaire) : Line2.fin, Line3.fin
  - D24 = 16 mm (verticale) : Line1.debut, Arc13.centre
  - coincidente : Point(0.000;0.000), Line1.debut
  - horizontale : Line1
  - horizontale : Line3
  - verticale : Line2
  - verticale : Line4
- Added relations (0):
- Added dimensions (8):
  - D3 = 7 mm (lineaire) : Line3, Arc13.centre  [position de Line3 depuis Arc13.centre]
  - D5 = 10 mm (verticale) : Arc13.centre, Arc3.centre  [centre de Arc3 depuis Arc13.centre]
  - D6 = 8 mm (verticale) : Arc13.centre, Point(63.500;24.000)  [Point(63.500;24.000) (point isole : a supprimer ?) depuis Arc13.centre]
  - D7 = 13.6 mm (horizontale) : Arc13.centre, Point(63.500;24.000)  [Point(63.500;24.000) (point isole : a supprimer ?) depuis Arc13.centre]
  - D8 = 2.727922 mm (verticale) : Arc13.centre, Point(118.728;18.728)  [Point(118.728;18.728) (point isole : a supprimer ?) depuis Arc13.centre]  << valeur non ronde
  - D11 = 68.827922 mm (horizontale) : Arc13.centre, Point(118.728;18.728)  [Point(118.728;18.728) (point isole : a supprimer ?) depuis Arc13.centre]  << valeur non ronde
  - D12 = 10 mm (verticale) : Arc13.centre, Point(130.181;6.000)  [Point(130.181;6.000) (point isole : a supprimer ?) depuis Arc13.centre]
  - D17 = 80.280615 mm (horizontale) : Arc13.centre, Point(130.181;6.000)  [Point(130.181;6.000) (point isole : a supprimer ?) depuis Arc13.centre]  << valeur non ronde
- After: 17 dimensions, 5 relations

**Sketch9**: sous-contrainte → totalement contrainte
- Before: 1 dimensions, 19 relations, segments {'arc de construction': 10, 'arc': 2, 'circle de construction': 4, 'line de construction': 8, 'line': 2}
  - D1 = 1.8 mm (diametre) : Arc22
  - coincidente : Arc19, Arc17.fin
  - coincidente : Arc20, Line9.debut
  - coincidente : Arc21, Arc18.debut
  - coincidente : Arc22, Line9.fin
  - colineaire : Line9, Line13
  - colineaire : Line9, Line14
  - coradiale : Arc17, Arc23
  - coradiale : Arc18, Arc24
  - egale : Arc19, Arc21
  - egale : Arc20, Arc19
  - egale : Arc21, Arc22
  - horizontale : Line10
  - horizontale : Line11
  - point milieu : Arc17.debut, Line11
  - point milieu : Arc18.fin, Line10
  - tangente : Line12, Arc17
  - tangente : Line12, Arc18
  - verticale : Line12
  - verticale : Line9
- Added relations (30):
  - verticale : Line5  [ligne verticale]
  - verticale : Line6  [ligne verticale]
  - verticale : Line7  [ligne verticale]
  - verticale : Line8  [ligne verticale]
  - verticale : Line13  [ligne verticale]
  - verticale : Line14  [ligne verticale]
  - tangente : Arc9, Line8  [raccord tangent]
  - tangente : Arc9, Line7  [raccord tangent]
  - tangente : Arc10, Arc12  [raccord tangent]
  - tangente : Arc10, Arc11  [raccord tangent]
  - tangente : Arc11, Line5  [raccord tangent]
  - tangente : Arc12, Line6  [raccord tangent]
  - tangente : Arc13, Arc15  [raccord tangent]
  - tangente : Arc13, Line6  [raccord tangent]
  - tangente : Arc14, Arc15  [raccord tangent]
  - tangente : Arc14, Line5  [raccord tangent]
  - tangente : Arc16, Line7  [raccord tangent]
  - tangente : Arc16, Line8  [raccord tangent]
  - tangente : Arc17, Arc23  [raccord tangent]
  - tangente : Arc18, Arc24  [raccord tangent]
  - concentrique : Arc11, Arc17  [meme centre]
  - concentrique : Arc11, Arc23  [meme centre]
  - concentrique : Arc13, Arc18  [meme centre]
  - concentrique : Arc13, Arc24  [meme centre]
  - coincidente : Arc11.centre, Line13  [centre sur l'axe de construction]
  - coincidente : Arc17.debut, Line11  [extremite posee sur le segment]
  - coincidente : Arc17.centre, Line13  [centre sur l'axe de construction]
  - coincidente : Arc18.fin, Line10  [extremite posee sur le segment]
  - egale : Arc9, Arc16  [meme rayon dans le meme contour]
  - egale : Arc10, Arc15  [meme rayon dans le meme contour]
- Added dimensions (11):
  - D2 = 4.2 mm (lineaire) : Line8, Line7  [largeur de rainure]
  - D3 = 16.2 mm (rayon) : Arc13  [rayon]
  - D4 = 14.1 mm (rayon) : Arc18  [rayon]
  - D5 = 13.1 mm (rayon) : Arc12  [rayon]
  - D6 = 2.9 mm (horizontale) : origine, Arc13.centre  [centre de Arc13 depuis origine]
  - D7 = 60 mm (verticale) : origine, Arc13.centre  [centre de Arc13 depuis origine]
  - D8 = 146 mm (verticale) : Arc13.centre, Arc11.centre  [centre de Arc11 depuis Arc13.centre]
  - D9 = 9.134321 mm (verticale) : Arc13.centre, Arc16.centre  [centre de Arc16 depuis Arc13.centre]  << valeur non ronde
  - D10 = 10.545787 mm (horizontale) : Arc11.centre, Arc15.centre  [centre de Arc15 depuis Arc11.centre]  << valeur non ronde
  - D11 = 155.679544 mm (verticale) : Arc16.centre, Arc9.centre  [centre de Arc9 depuis Arc16.centre]  << valeur non ronde
  - D12 = 8.034 mm (horizontale) : Arc18.debut, Arc10.centre  [centre de Arc10 depuis Arc18.debut]
- After: 12 dimensions, 49 relations

Snap attempts:
- Sketch1 D17: 80.280615 → 80.28 mm, point move 0.000615 mm, kept
- Sketch9 D11: 155.679544 → 155.68 mm, point move 0.000456 mm, kept

### IgliCoating

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 45 dimensions, 168 relations, segments {'arc': 14, 'arc de construction': 9, 'line': 13, 'line de construction': 18}
  - D1 = 2.5 mm (rayon) : Arc28
  - D2 = 1.5 mm (rayon) : Arc29
  - D3 = 0.5 mm (rayon) : Arc30
  - D4 = 6 mm (rayon) : Arc19
  - D5 = 4.5 mm (rayon) : Arc20
  - D6 = 3.5 mm (rayon) : Arc21
  - D7 = 5.5 mm (rayon) : Arc22
  - D8 = 5 mm (rayon) : Arc23
  - D9 = 13.5 mm (rayon) : Arc32
  - D10 = 7.771797 mm (horizontale) : Point(0.000;0.000), Arc21.fin
  - D11 = 32.318636 mm (horizontale) : Point(0.000;0.000), Arc20.centre
  - D12 = 42.403545 mm (horizontale) : Point(0.000;0.000), Line41.fin
  - D13 = 42.971797 mm (horizontale) : Point(0.000;0.000), Line48.debut
  - D14 = 53.346132 mm (horizontale) : Point(0.000;0.000), Arc19.centre
  - D15 = 0.476839 mm (horizontale) : Point(0.000;0.000), Arc22.centre
  - D16 = 0.5 mm (horizontale) : Point(0.000;0.000), Line51.debut
  - D23 = 9.593267 mm (horizontale) : Point(0.000;0.000), Arc28.fin
  - D24 = 160.3447 mm (horizontale) : Point(0.000;0.000), Line56.debut
  - D25 = 160.494129 mm (horizontale) : Point(0.000;0.000), Line56.fin
  - D28 = 185.229192 mm (horizontale) : Point(0.000;0.000), Arc53.debut
  - D29 = 185.595169 mm (horizontale) : Point(0.000;0.000), Line58.fin
  - D30 = 193.028203 mm (horizontale) : Point(0.000;0.000), Arc24.debut
  - D17 = 6.106718 mm (horizontale) : Point(0.000;0.000), Arc30.centre
  - D18 = 6.58968 mm (horizontale) : Point(0.000;0.000), Arc30.fin
  - D19 = 7.179706 mm (horizontale) : Point(0.000;0.000), Arc29.fin
  - D20 = 7.428203 mm (horizontale) : Point(0.000;0.000), Arc28.centre
  - D21 = 172.528203 mm (horizontale) : Point(0.000;0.000), Arc32.centre
  - D22 = 0.258819 mm (verticale) : Point(0.000;0.000), Line56.fin
  - D26 = 7.269906 mm (verticale) : Point(0.000;0.000), Arc19.centre
  - D27 = 13.2 mm (verticale) : Point(0.000;0.000), Line41.fin
  - D31 = 2.1 mm (rayon) : Arc41
  - D32 = 13.1 mm (rayon) : Arc42
  - D33 = 12 mm (rayon) : Arc46
  - D34 = 7.893882 mm (horizontale) : Point(0.000;0.000), Arc45.debut
  - D35 = 12.94948 mm (horizontale) : Point(0.000;0.000), Arc47.fin
  - D36 = 13.478203 mm (horizontale) : Point(0.000;0.000), Arc47.centre
  - D37 = 163.028203 mm (horizontale) : Point(0.000;0.000), Arc42.centre
  - D38 = 163.573426 mm (horizontale) : Point(0.000;0.000), Arc44.fin
  - D39 = 171.653786 mm (horizontale) : Point(0.000;0.000), Arc41.fin
  - D40 = 2.9 mm (verticale) : Point(0.000;0.000), Arc46.centre
  - D41 = 11.103979 mm (rayon) : Arc51
  - D42 = 2.2 mm (rayon) : Arc52
  - D43 = 169.268032 mm (horizontale) : Point(0.000;0.000), Arc51.centre
  - D44 = 180.362395 mm (horizontale) : Point(0.000;0.000), Arc51.fin
  - D45 = 2 mm (rayon) : Arc55
  - coincidente : Arc22.fin, Line45
  - coincidente : Arc22.fin, Line61
  - coincidente : Arc22.fin, Line66
  - coincidente : Arc22.fin, Line68
  - coincidente : Arc22.fin, Line77
  - coincidente : Arc23.debut, Line45
  - coincidente : Arc23.debut, Line59
  - coincidente : Arc23.debut, Line66
  - coincidente : Arc23.debut, Line68
  - coincidente : Arc23.debut, Line77
  - coincidente : Arc24.fin, Line47
  - coincidente : Arc24.fin, Line60
  - coincidente : Arc24.fin, Line64
  - coincidente : Arc29.fin, Line67
  - coincidente : Arc30.debut, Line45
  - coincidente : Arc30.debut, Line61
  - coincidente : Arc30.debut, Line66
  - coincidente : Arc30.debut, Line77
  - coincidente : Arc32.fin, Arc53
  - coincidente : Arc32.fin, Line63
  - coincidente : Arc51.debut, Line59
  - coincidente : Arc51.debut, Line61
  - coincidente : Arc51.debut, Line66
  - coincidente : Arc51.debut, Line68
  - coincidente : Arc51.fin, Arc54
  - coincidente : Arc53.debut, Arc32
  - coincidente : Arc53.fin, Arc32
  - coincidente : Arc54.debut, Arc52
  - coincidente : Arc54.fin, Arc53
  - coincidente : Line39.fin, Line42
  - coincidente : Line45.debut, Line52
  - coincidente : Line45.debut, Line59
  - coincidente : Line45.debut, Line61
  - coincidente : Line45.debut, Line66
  - coincidente : Line45.debut, Line77
  - coincidente : Line47.debut, Line57
  - coincidente : Line47.debut, Line60
  - coincidente : Line47.debut, Line62
  - coincidente : Line48.debut, Line40
  - coincidente : Line48.debut, Line47
  - coincidente : Line48.debut, Line62
  - coincidente : Line48.debut, Line64
  - coincidente : Line51.debut, Line62
  - coincidente : Line51.debut, Line64
  - coincidente : Line56.debut, Line47
  - coincidente : Line56.debut, Line60
  - coincidente : Line58.fin, Line45
  - coincidente : Line58.fin, Line59
  - coincidente : Line58.fin, Line68
  - coincidente : Line58.fin, Line77
  - coincidente : Line65.fin, Line45
  - coincidente : Line65.fin, Line59
  - coincidente : Line65.fin, Line61
  - coincidente : Line65.fin, Line68
  - colineaire : Line45, Line59
  - colineaire : Line45, Line61
  - colineaire : Line45, Line66
  - colineaire : Line45, Line68
  - colineaire : Line45, Line77
  - colineaire : Line47, Line60
  - colineaire : Line47, Line62
  - colineaire : Line47, Line64
  - colineaire : Line52, Line67
  - colineaire : Line57, Line63
  - concentrique : Arc32, Arc53
  - concentrique : Arc42, Arc43
  - concentrique : Arc46, Arc48
  - concentrique : Arc52, Arc54
  - coradiale : Arc32, Arc53
  - coradiale : Arc52, Arc54
  - egale : Arc23, Arc24
  - egale : Arc32, Arc53
  - egale : Arc41, Arc44
  - egale : Arc44, Arc45
  - egale : Arc45, Arc47
  - egale : Arc52, Arc54
  - egale : Line67, Line68
  - egale : Line73, Line74
  - egale : Line75, Line76
  - horizontale : Line39
  - horizontale : Line41
  - horizontale : Line44
  - horizontale : Line45
  - horizontale : Line47
  - horizontale : Line59
  - horizontale : Line60
  - horizontale : Line61
  - horizontale : Line62
  - horizontale : Line64
  - horizontale : Line66
  - horizontale : Line68
  - horizontale : Line73
  - horizontale : Line74
  - horizontale : Line75
  - horizontale : Line76
  - horizontale : Line77
  - intersection : Arc32, Arc52, Arc54.fin
  - perpendiculaire : Line52, Line57
  - perpendiculaire : Line52, Line63
  - perpendiculaire : Line57, Line67
  - perpendiculaire : Line63, Line67
  - points alignes horizontalement : Arc42.centre, Arc45.centre
  - points alignes horizontalement : Arc44.centre, Arc42.centre
  - points alignes horizontalement : Line48.debut, Point(0.000;0.000)
  - tangente : Arc21, Arc22
  - tangente : Arc28, Arc29
  - tangente : Arc32, Line65
  - tangente : Arc41, Arc42
  - tangente : Arc41, Arc43
  - tangente : Arc46, Arc47
  - tangente : Arc47, Arc48
  - tangente : Arc51, Arc52
  - tangente : Arc55, Arc32
  - tangente : Arc55, Arc52
  - tangente : Line38, Arc19
  - tangente : Line39, Arc19
  - tangente : Line42, Arc20
  - tangente : Line44, Arc21
  - tangente : Line45, Arc22
  - tangente : Line45, Arc23
  - tangente : Line45, Arc30
  - tangente : Line45, Arc51
  - tangente : Line46, Arc23
  - tangente : Line46, Arc24
  - tangente : Line47, Arc24
  - tangente : Line51, Arc28
  - tangente : Line52, Arc29
  - tangente : Line52, Arc30
  - tangente : Line57, Arc32
  - tangente : Line57, Arc53
  - tangente : Line59, Arc22
  - tangente : Line59, Arc23
  - tangente : Line59, Arc30
  - tangente : Line59, Arc51
  - tangente : Line60, Arc24
  - tangente : Line61, Arc22
  - tangente : Line61, Arc23
  - tangente : Line61, Arc30
  - tangente : Line61, Arc51
  - tangente : Line62, Arc24
  - tangente : Line63, Arc32
  - tangente : Line63, Arc53
  - tangente : Line64, Arc24
  - tangente : Line65, Arc53
  - tangente : Line66, Arc22
  - tangente : Line66, Arc23
  - tangente : Line66, Arc30
  - tangente : Line66, Arc51
  - tangente : Line67, Arc29
  - tangente : Line67, Arc30
  - tangente : Line68, Arc22
  - tangente : Line68, Arc23
  - tangente : Line68, Arc30
  - tangente : Line68, Arc51
  - tangente : Line73, Arc44
  - tangente : Line73, Arc45
  - tangente : Line74, Arc44
  - tangente : Line74, Arc45
  - tangente : Line75, Arc43
  - tangente : Line75, Arc46
  - tangente : Line76, Arc42
  - tangente : Line76, Arc48
  - tangente : Line77, Arc22
  - tangente : Line77, Arc23
  - tangente : Line77, Arc30
  - tangente : Line77, Arc51
  - verticale : Line40
  - verticale : Line46
- Added relations (0):
- Added dimensions (6):
  - D46 = 38 deg (angle) : Line38, Line48  [angle]
  - D47 = 11.452495 mm (horizontale) : Arc20.centre, Line43.fin  [Line43.fin depuis Arc20.centre]  << valeur non ronde
  - D48 = 1.837273 mm (verticale) : Arc51.centre, Arc20.debut  [Arc20.debut depuis Arc51.centre]  << valeur non ronde
  - D49 = 0.186617 mm (verticale) : Arc52.centre, Arc19.debut  [Arc19.debut depuis Arc52.centre]  << valeur non ronde
  - D50 = 0.98476 mm (verticale) : Arc55.centre, Arc53.fin  [Arc53.fin depuis Arc55.centre]  << valeur non ronde
  - D51 = 1.174599 mm (verticale) : Arc52.centre, Arc54.debut  [Arc54.debut depuis Arc52.centre]  << valeur non ronde
- After: 51 dimensions, 168 relations

**LinerRear**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'line': 4}
- Added relations (5):
  - horizontale : Line1  [ligne horizontale]
  - verticale : Line2  [ligne verticale]
  - horizontale : Line3  [ligne horizontale]
  - verticale : Line4  [ligne verticale]
  - coincidente : origine, Line2  [ligne passant par l'origine]
- Added dimensions (3):
  - D1 = 44.047 mm (lineaire) : Line1, origine  [position de Line1 depuis origine]
  - D2 = 23 mm (lineaire) : Line4, origine  [position de Line4 depuis origine]
  - D3 = 190.84 mm (lineaire) : Line3, Line1  [position de Line3 depuis Line1]
- After: 3 dimensions, 5 relations

Snap attempts:
- Sketch1 D28: 185.229192 → 185.23 mm, point move 0.002384 mm, reverted
- Sketch1 D18: 6.589680 → 6.59 mm, point move 0.181722 mm, reverted
- Sketch1 D19: 7.179706 → 7.18 mm, point move 0.007191 mm, reverted
- Sketch1 D26: 7.269906 → 7.27 mm, point move 0.001648 mm, reverted
- Sketch1 D35: 12.949480 → 12.95 mm, point move 0.003493 mm, reverted

### PlateArm

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 12 dimensions, 24 relations, segments {'circle': 2, 'arc': 3, 'arc de construction': 1, 'line de construction': 7, 'line': 9}
  - D3 = 3 mm (diametre) : Arc2
  - D6 = 86.4 mm (lineaire) : Arc3.centre, Arc2.centre
  - D10 = 4.5 mm (lineaire) : Line4, Line7
  - D13 = 10 mm (rayon) : Arc4
  - D7 = 5 mm (lineaire) : Line4.debut, Arc4.fin
  - D9 = 67 deg (angle) : Line31, Line10
  - D2 = 9 mm (lineaire) : Line10, Line8
  - D12 = 173 deg (angle) : Line7, Line8
  - D5 = 10 mm (diametre) : Arc6
  - D8 = 2 mm (lineaire) : Arc3.centre, Line34
  - D14 = 60 deg (angle) : Line33, Line34
  - D4 = 233 mm (verticale) : Line10.debut, Arc2.centre
  - coincidente : Line16, Line19.fin
  - coincidente : Line33.debut, Arc6
  - coincidente : Line7, Arc6.debut
  - coincidente : Point(0.000;0.000), Point(0.000;0.000)
  - colineaire : Line10, Line30
  - colineaire : Line19, Line27
  - coradiale : Arc6, Arc7
  - egale : Arc2, Arc3
  - egale : Arc4, Arc5
  - egale : Line9, Line1
  - fixe : Arc2.centre
  - horizontale : Line1
  - parallele : Line10, Line35
  - parallele : Line33, Line36
  - parallele : Line34, Line35
  - parallele : Line34, Line8
  - parallele : Line8, Line10
  - perpendiculaire : Line8, Line9
  - tangente : Arc4, Line35
  - tangente : Arc6, Line33
  - tangente : Arc6, Line36
  - verticale : Line32
  - verticale : Line4
  - verticale : Line7
- Added relations (2):
  - perpendiculaire : Line9, Line30  [coin droit]
  - coincidente : Line9.fin, Line10  [extremite posee sur le segment]
- Added dimensions (7):
  - D11 = 143.142001 mm (lineaire) : Line1, Arc4.debut  [position de Line1 depuis Arc4.debut]
  - D15 = 4.5 mm (horizontale) : Arc2.centre, Line1.fin  [Line1.fin depuis Arc2.centre]
  - D16 = 5.146804 mm (horizontale) : Arc3.centre, Line1.debut  [Line1.debut depuis Arc3.centre]  << valeur non ronde
  - D17 = 11.596087 mm (horizontale) : Arc3.centre, Line9.fin  [Line9.fin depuis Arc3.centre]  << valeur non ronde
  - D18 = 27.855829 mm (horizontale) : Arc3.centre, Line16.fin  [Line16.fin depuis Arc3.centre]  << valeur non ronde
  - D19 = 143.289619 mm (verticale) : Arc3.centre, Line16.fin  [Line16.fin depuis Arc3.centre]  << valeur non ronde
  - D20 = 30.480724 mm (horizontale) : Arc3.centre, Line19.fin  [Line19.fin depuis Arc3.centre]  << valeur non ronde
- After: 19 dimensions, 26 relations

**Sketch_StowClearance**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 3, 'line': 4}
- Added relations (7):
  - perpendiculaire : Line6, Line9  [coin droit]
  - perpendiculaire : Line8, Line9  [coin droit]
  - tangente : Arc4, Line6  [raccord tangent]
  - tangente : Arc4, Arc5  [raccord tangent]
  - tangente : Arc5, Line7  [raccord tangent]
  - tangente : Arc6, Line7  [raccord tangent]
  - tangente : Arc6, Line8  [raccord tangent]
- Added dimensions (10):
  - D1 = 11.250004 mm (rayon) : Arc4  [rayon]  << valeur non ronde
  - D2 = 5.783002 mm (rayon) : Arc5  [rayon]  << valeur non ronde
  - D3 = 3.650001 mm (rayon) : Arc6  [rayon]  << valeur non ronde
  - D4 = 19.366447 mm (horizontale) : origine, Arc4.centre  [Arc4.centre depuis origine]  << valeur non ronde
  - D5 = 102.38565 mm (verticale) : origine, Arc4.centre  [Arc4.centre depuis origine]  << valeur non ronde
  - D6 = 2.360565 mm (horizontale) : Arc4.centre, Arc4.fin  [Arc4.fin depuis Arc4.centre]  << valeur non ronde
  - D7 = 1.327118 mm (horizontale) : Arc4.centre, Arc4.debut  [Arc4.debut depuis Arc4.centre]  << valeur non ronde
  - D8 = 6.190167 mm (verticale) : Arc5.centre, Line6.debut  [Line6.debut depuis Arc5.centre]  << valeur non ronde
  - D9 = 3.739148 mm (verticale) : Arc5.centre, Arc5.fin  [Arc5.fin depuis Arc5.centre]  << valeur non ronde
  - D10 = 1.713231 mm (horizontale) : Arc4.centre, Arc6.centre  [Arc6.centre depuis Arc4.centre]  << valeur non ronde
- After: 10 dimensions, 7 relations

Snap attempts:
- Sketch1 D19: 143.289619 → 143.29 mm, point move 0.000531 mm, kept
- Sketch1 D20: 30.480724 → 30.48 mm, point move 0.000726 mm, kept
- Sketch_StowClearance D1: 11.250004 → 11.25 mm, point move 0.000004 mm, kept
- Sketch_StowClearance D3: 3.650001 → 3.65 mm, point move 0.000002 mm, kept
- Sketch_StowClearance D6: 2.360565 → 2.36 mm, point move 0.001758 mm, reverted
- Sketch_StowClearance D8: 6.190167 → 6.19 mm, point move 0.001413 mm, reverted
- Sketch_StowClearance D9: 3.739148 → 3.74 mm, point move 0.003193 mm, reverted

### PlateArm_ M

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 2 dimensions, 2 relations, segments {'circle': 2}
  - D1 = 6.15 mm (horizontale) : Arc83.centre, Arc8.centre
  - D2 = 0.8 mm (verticale) : Arc83.centre, Arc8.centre
  - concentrique : Arc81, Arc8.centre
  - egale : Arc8, Arc83
- Added relations (0):
- Added dimensions (1):
  - D3 = 3.1 mm (diametre) : Arc8  [diametre du percage]
- After: 3 dimensions, 2 relations

### PlateMidarmV2

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 13 dimensions, 47 relations, segments {'circle': 2, 'arc': 12, 'arc de construction': 3, 'circle de construction': 1, 'line de construction': 10, 'line': 5}
  - D3 = 3.1 mm (diametre) : Arc1
  - D2 = 8 mm (diametre) : Arc3
  - D4 = 7 mm (diametre) : Arc5
  - D7 = 80 deg (angle) : Line20, Line17
  - D11 = 17 mm (rayon) : Arc18
  - D8 = 17 mm (rayon) : Arc12
  - D13 = 44 mm (rayon) : Arc15
  - D9 = 3 mm (rayon) : Arc22
  - D6 = 28 mm (verticale) : Arc2.centre, Arc12.debut
  - D10 = 8 mm (lineaire) : Arc11.fin, Arc16.fin
  - D5 = 40 mm (rayon) : Arc24
  - D12 = 23.633603 deg (angle) : Line30, Line17
  - D14 = 125.4 mm (lineaire) : Arc1.centre, Arc2.centre
  - coincidente : Arc11.fin, Line25
  - coincidente : Arc5.debut, Line29
  - coincidente : Line17, Line18.fin
  - coincidente : Line17, Line20.fin
  - coincidente : Line25, Arc13.centre
  - coincidente : Line25, Arc22.centre
  - coincidente : Point(0.000;0.000), Line14.debut
  - coincidente : Point(0.000;0.000), Point(0.000;0.000)
  - colineaire : Line18, Line27
  - colineaire : Line20, Line26
  - colineaire : Line22, Line28
  - concentrique : Arc1, Arc10
  - concentrique : Arc18, Arc23
  - concentrique : Arc22, Arc25
  - concentrique : Arc22, Arc32
  - egale : Arc1, Arc2
  - fixe : Arc10
  - fixe : Arc22.centre
  - fixe : Arc33.centre
  - fixe : Line17
  - horizontale : Line24
  - horizontale : Line8
  - parallele : Line14, Line21
  - parallele : Line17, Line22
  - parallele : Line18, Line20
  - point milieu : Arc2.centre, Line24
  - tangente : Arc12, Line21
  - tangente : Arc13, Arc11
  - tangente : Arc13, Arc12
  - tangente : Arc13, Line22
  - tangente : Arc15, Line23
  - tangente : Arc16, Arc15
  - tangente : Arc18, Line29
  - tangente : Arc22, Line22
  - tangente : Arc23, Arc3
  - tangente : Arc23, Line18
  - tangente : Arc24, Arc23
  - tangente : Arc25, Arc24
  - tangente : Arc3, Arc18
  - tangente : Arc3, Line18
  - tangente : Arc3, Line20
  - tangente : Arc33, Arc22
  - tangente : Arc5, Line21
  - tangente : Line20, Arc11
  - verticale : Line14
  - verticale : Line21
  - verticale : Line23
- Added relations (0):
- Added dimensions (3):
  - D15 = 34.702784 mm (rayon) : Arc28  [rayon]  << valeur non ronde
  - D16 = 11.314581 mm (rayon) : Arc32  [rayon]  << valeur non ronde
  - D17 = 0.659149 mm (horizontale) : Arc12.centre, Arc28.centre  [centre de Arc28 depuis Arc12.centre]  << valeur non ronde
- After: 16 dimensions, 47 relations

Snap attempts:
- Sketch1 D17: 0.659149 → 0.66 mm, point move 0.001540 mm, reverted

### PlateSliderV3

**Sketch_FrontPinBar**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 2, 'circle': 2, 'line': 2}
- Added relations (6):
  - parallele : Line1, Line2  [flancs d'une rainure inclinee]
  - tangente : Arc1, Line1  [raccord tangent]
  - tangente : Arc1, Line2  [raccord tangent]
  - tangente : Arc2, Line2  [raccord tangent]
  - tangente : Arc2, Line1  [raccord tangent]
  - egale : Arc1, Arc2  [meme rayon dans le meme contour]
- Added dimensions (7):
  - D1 = 9 mm (lineaire) : Line1, Line2  [largeur de rainure]
  - D2 = 3 mm (diametre) : Arc4  [diametre du percage]
  - D3 = 3 mm (diametre) : Arc3  [diametre du percage]
  - D4 = 0.000417 mm (horizontale) : origine, Arc2.centre  [centre de Arc2 depuis origine]  << quasi nulle : alignement voulu ? (voir presque / snap_um)
  - D5 = 6.110243 mm (verticale) : origine, Arc2.centre  [centre de Arc2 depuis origine]  << valeur non ronde
  - D6 = 13.211658 mm (horizontale) : Arc2.centre, Arc1.centre  [centre de Arc1 depuis Arc2.centre]  << valeur non ronde
  - D7 = 6.392685 mm (verticale) : Arc2.centre, Arc1.centre  [centre de Arc1 depuis Arc2.centre]  << valeur non ronde
- After: 7 dimensions, 6 relations

**Sketch_FrontPinArm**: sous-contrainte → totalement contrainte
- Before: 0 dimensions, 0 relations, segments {'arc': 1, 'circle': 1, 'line': 3}
- Added relations (2):
  - tangente : Arc1, Line1  [raccord tangent]
  - tangente : Arc1, Line2  [raccord tangent]
- Added dimensions (8):
  - D1 = 3 mm (diametre) : Arc2  [diametre du percage]
  - D2 = 4 mm (rayon) : Arc1  [rayon]
  - D3 = 13.212075 mm (horizontale) : origine, Arc1.centre  [centre de Arc1 depuis origine]  << valeur non ronde
  - D4 = 12.502928 mm (verticale) : origine, Arc1.centre  [centre de Arc1 depuis origine]  << valeur non ronde
  - D5 = 2.89279 mm (verticale) : Arc1.centre, Line1.debut  [Line1.debut depuis Arc1.centre]  << valeur non ronde
  - D6 = 9.711624 mm (horizontale) : Arc1.centre, Line1.debut  [Line1.debut depuis Arc1.centre]  << valeur non ronde
  - D7 = 5.299374 mm (verticale) : Arc1.centre, Line2.fin  [Line2.fin depuis Arc1.centre]  << valeur non ronde
  - D8 = 15.450781 mm (horizontale) : Arc1.centre, Line2.fin  [Line2.fin depuis Arc1.centre]  << valeur non ronde
- After: 8 dimensions, 2 relations

**Sketch1**: sous-contrainte → totalement contrainte
- Before: 9 dimensions, 21 relations, segments {'circle': 3, 'arc': 4, 'circle de construction': 1, 'line de construction': 5, 'line': 11}
  - D2 = 3 mm (diametre) : Arc1
  - D3 = 7 mm (lineaire) : Line2.fin, Line3.fin
  - D4 = 12.22 mm (lineaire) : Arc2.centre, Arc1.centre
  - D5 = 3.5 mm (lineaire) : Arc1.centre, Line1
  - D10 = 0.5 mm (lineaire) : Line11, Line12
  - D13 = 0.8 mm (lineaire) : Line10.fin, Line11.fin
  - D14 = 1.5 mm (rayon) : Arc14
  - D15 = 3 mm (diametre) : Arc15
  - D6 = 13 mm (lineaire) : Arc14.centre, Line15.fin
  - coincidente : Line7, Point(0.000;0.000)
  - coincidente : Point(0.000;0.000), Line5
  - coincidente : Point(0.000;0.000), Line6
  - coincidente : Point(0.000;0.000), Point(0.000;0.000)
  - egale : Arc1, Arc2
  - egale : Arc13, Arc14
  - fixe : Arc14.centre
  - fixe : Line11.fin
  - horizontale : Line1
  - horizontale : Line3
  - parallele : Line11, Line14
  - perpendiculaire : Line11, Line13
  - point milieu : Arc11.centre, Line12
  - point milieu : Line7, Point(0.000;0.000)
  - tangente : Arc11, Arc14
  - tangente : Arc13, Line13
  - tangente : Arc13, Line14
  - tangente : Arc14, Line14
  - verticale : Line2
  - verticale : Line4
  - verticale : Line7
- Added relations (3):
  - tangente : Arc19, Line18  [raccord tangent]
  - tangente : Arc19, Line19  [raccord tangent]
  - coincidente : Arc11.centre, Line12  [centre sur l'axe de construction]
- Added dimensions (8):
  - D7 = 3 mm (diametre) : Arc20  [diametre du percage]
  - D8 = 4 mm (rayon) : Arc19  [rayon]
  - D9 = 0.820264 mm (rayon) : Arc11  [rayon]  << valeur non ronde
  - D11 = 23.734389 mm (horizontale) : Arc13.centre, Arc19.centre  [centre de Arc19 depuis Arc13.centre]  << valeur non ronde
  - D12 = 0.60396 mm (verticale) : Arc11.centre, Arc19.centre  [centre de Arc19 depuis Arc11.centre]  << valeur non ronde
  - D16 = 9.50286 mm (horizontale) : Arc13.centre, Line16.fin  [Line16.fin depuis Arc13.centre]  << valeur non ronde
  - D17 = 4.593969 mm (verticale) : Arc11.centre, Line16.fin  [Line16.fin depuis Arc11.centre]  << valeur non ronde
  - D18 = 5.508217 mm (horizontale) : Arc13.centre, Line15.fin  [Line15.fin depuis Arc13.centre]  << valeur non ronde
- After: 17 dimensions, 24 relations

Snap attempts:
- Sketch_FrontPinBar D4: 0.000417 → 0.0 mm, point move 0.000417 mm, kept
- Sketch_FrontPinBar D5: 6.110243 → 6.11 mm, point move 0.000243 mm, kept
- Sketch_FrontPinArm D7: 5.299374 → 5.3 mm, point move 0.000626 mm, reverted
- Sketch_FrontPinArm D8: 15.450781 → 15.45 mm, point move 0.000781 mm, kept
- Sketch1 D9: 0.820264 → 0.82 mm, point move 0.000719 mm, reverted
