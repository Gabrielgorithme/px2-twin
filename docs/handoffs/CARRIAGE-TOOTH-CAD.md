# CARRIAGE-TOOTH-CAD: the folded carriage tooth has its gap back

## Result (session 1, 2026-12-29)
Status: ready.
- **Saved in his CAD, 0 errors:** 0.10 off the outer face of the tooth on `PlateSliderV3`; `PlateSliderV3_M` follows as its mirror. The 213 other CAD files are byte-identical. PX2 and `A. Slider` open with 0 errors, both cams in place, without being saved.
- **Tooth to folding pocket, worst position (folded, pushed 0.10): 0.123**, was 0.026. Centred 0.21, was 0.12.
- **The string stays put:** its R1.5 round did not move; string to the window's post 0.753, as before.
- **Strength (simulated):** right plate u 0.777, left plate u 0.618, target 0.85. Tooth's notch 0.45 on both (was 0.42 / 0.41).
- **Another gap is now the smallest there, 0.073:** the right plate's 1.0 round (thin to thick part) to the rim of the inner plate, at the very end of the fold with the carriage pushed 0.10. It is not the tooth and did not change here; the 0.026 hid it. A 0.05 error leaves 0.02. Not fixed: pocket and lane are frozen in this task.
- `patch_audit` marks the new cut "yes" (it trims an older boss). Kept: thinning the tooth itself moves the string 0.10 inward and takes string to post to 0.660.
- Bench sheet section 9 step 7: ink check stays, stoning gone.
- Auditor first: that cut, then the 0.073.

Picture: `docs/cards/CARRIAGE-TOOTH-CAD_done.png`. CAD details: `docs/cad/CARRIAGE-TOOTH-CAD/CHANGE_LOG.md`.

## Numbers
Gaps in mm, simulated (SolidWorks solids, `gaps_copy.json` on the copy, the two pocket rows read again on his saved files in `gaps_saved.json`). Files are in `docs/cad/CARRIAGE-TOOTH-CAD/`.

| Gap | Before | Now | With a 0.05 error |
|---|---|---|---|
| Tooth to pocket, folded and pushed 0.10, both plates | 0.026 | **0.123** (aim 0.10) | 0.07 |
| Left tooth to pocket, folded, centred | 0.123 | 0.208 | 0.16 |
| Tooth's flat face to the pocket floor, centred / pushed | 0.15 / 0.05 | 0.25 / 0.15 | 0.20 / 0.10 |
| Right plate's 1.0 round to the pocket's rim, end of the fold (104.1 degrees), centred / pushed | hidden by the tooth, same shape | 0.152 / **0.073** | 0.10 / 0.02 |
| same, at the drawn folded place (104.0) | same | 0.175 / 0.094 | 0.12 / 0.04 |
| String to the window's post, rear stop | 0.753 | 0.753 | 0.70 |
| same, string 1 degree flatter | 0.513 | 0.513 | 0.46 |
| Tooth to nut | 0.688 | 0.688 | 0.64 |

String: at the rear stop it leaves the round at 20.8 degrees and the round now ends at 21.0, so the 0.3 edge break takes over the last 2 degrees. That moves the string 0.0015 there, and 0.006 if it stood 3 degrees flatter (`cord.json`, simulated geometry): nothing.

| Stress at the design load, 208.7 / 144.0 N a side | MPa | u (fatigue 338 MPa, target 0.85) | Before | Label |
|---|---|---|---|---|
| Right plate, lane corner (governs) | 262 | **0.777** | 0.781 | simulated, two densities within 0.7 % |
| Right plate, screw recess | 254 | 0.750 | 0.750 | simulated |
| Right plate, tooth's notch | 152 | 0.449 | 0.422 | simulated |
| Left plate, lane corner (governs, cut with r 0.75) | 209 | **0.618** | 0.622 | simulated, two densities within 0.3 % |
| Left plate, tooth's notch | 152 | 0.451 | 0.409 | simulated |

The solver's own flag says `converged: false` for the left plate, as it did in CARRIAGE-TAPE-CAD; the change between meshes is 0.24 %, inside the lock's 5 %. Same load, supports and mesh settings as there (`fe_final.py`), on STEP files of the edited parts (`fe_final.json`).

## Decisions
- 2026-12-29 Decided: a 0.10 cut on the tooth's whole outer face, before the foot round; alternatives: a thinner tooth (string moves 0.10, string to post 0.660), only near the foot (the flat face and the end of the string's round would keep 0.05 when pushed); why: the only one that gives 0.10 everywhere and leaves the string alone.
- 2026-12-29 Decided: the shallow edge where the string's round ends joins the existing 0.3 edge break; why: the string leaves right there.
- 2026-12-29 Decided: PX2 and `A. Slider` not saved; why: they open clean with every part in place, so the save helper had nothing to save (the cams were still compared).
- 2026-12-29 Decided: the 0.073 at the right plate's round is reported, not fixed; why: it needs the pocket's rim or the lane, both outside this task. The bench ink check now covers it.

## Next steps
None for this task. The twin's carriage mesh follows at CAD-RESYNC-BOW with the rest of CARRIAGE-TAPE-CAD.
