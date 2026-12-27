# LEVER-LAND: inputs gathered, landing not solved yet

## Result (session 1, 2026-12-27)
Status: continue. Stopped after reading, at the coordinator's request, to free the slot for an urgent audit.
- **No solve was run and there is no new margin.** The only strength figure is still the rough one from the work done ahead: 300 to 570 MPa of 460 at the bottom of the middle plates' front curved slot (simulated, one density, front held rigid, no damping).
- No CAD, limit or test was changed. Nothing is left running.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| First touch | lever 0.45 deg past folded, x -7.7 to -6.3, z 0, on middle plates, outer plates and liner, both sides | - | - | from CAD, 12-07 export; not repeated on today's | `docs/established/TOY-STOP.md` |
| Energy at touch, let go at the rear stop with the sear in | 1.25 J (1.02 to 1.48); 1.714 without friction | - | - | simulated, reduced model | same |
| Same, later lever model | 1.159 J | - | - | simulated, reduced model | `docs/handoffs/TOY-LATCH.md` |
| Middle plate, front held, per 1000 N | 736 MPa at (2.59, 6.43, -6.82) | 460 yield, 338 fatigue | - | simulated, one density | ahead `results.json`, key `cdd059a52dd483cc` |
| Middle plate, front free, held at x -28 to -22, per 1000 N | 273.65 MPa at (-7.41, 7.5, 0.44) | same | - | simulated, one density | same, key `887d3b412959fe18` |

Ahead = `C:/PX2work/scratch/ahead/LEVER-MAGNET/`.

Stack on one side, |y| in mm (bounding boxes, `data/meshes/px2_2026-12-25`): FrontLock 0 to 3.5, middle plate 3.5 to 7.5, FrontSpacer 7.5 to 10.5, outer plate 10.5 to 12.5. The liner is 0.5 thick: 10.0 to 10.5 on one side, 7.5 to 8.0 on the other. FrontLock and FrontSpacer span x 6.4 to 14.0; two M3x25 run through the front at about x 10, z 1 and 18. The lever arm spans 4.5 to about 14.5 at the landing, so it covers y 4.5 to 7.5 of the middle plate and all of the outer plate.

Files on disk today: `SliderBody_MidPlateV2` 3ff41b6cce14, its mirror 54cc4519f132 (both as in the ahead page), `SliderBody_OutPlateV2` 68751e4c650e, `PlateArm` 9d3751a97e45, `ArmSpacer` 603f79a9a2ad. The mesh set above is older than the middle plates' save of 12-26 16:32: use the ahead page's `solids/` for them.

## Decisions
- None yet.

## Next steps
1. Check that `OneDrive/PX2/STEP/SliderBody_OutPlateV2.step` matches today's outer plate (date and hash not checked). Middle plate: `solids/mid_fda9a3528d90.brep` in the ahead folder.
2. Repeat the first touch on today's shapes; say which plates touch first and how the liner's 0.5 mm changes it.
3. Build the landing case from the ahead page's `run.py` and `ahead_geo.py`: four plates, FrontLock, FrontSpacers, shared pins and screws. One density first, a second where u is 0.6 or more. Judge against 460 and 338 MPa.
4. Force from `impact.py` there, with the assembly's stiffness instead of one plate's; vary energy 1.02 to 1.714 J and the contact stiffness.
5. Over 0.85: larger slot end or more metal under it, moved contact spot, or thin pad (check the folded place and the magnets' 0.5 mm gap). Then the old-against-new picture and the edit script.

`docs/fe/lever_land/sections.py` draws the outlines round the landing to `scratch/` (from the mesh set, for looking only).
