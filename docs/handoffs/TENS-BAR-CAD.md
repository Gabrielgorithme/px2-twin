# TENS-BAR-CAD: the new cable bar is in his SolidWorks

## Result (session 2, 2027-01-02)
Status: ready.
- **In his CAD:** `Tensioner.SLDPRT` is the bar he approved, 51.5 g (was 78.7). The two trial configurations are out. Also saved: `A. Handles.SLDASM`, two mates put on the new bar. The other 265 CAD files are unchanged, `NutV2` too.
- **Gate met** before the edit: knob hole's edge 0.91 (accepted), corner 0.831 / 0.861, other rows at most 0.82 (simulated, TENS-TOPO).
- **Shape:** 0.021 mm at most from the target, volume +0.05 %. Exception: the knob holes' hidden floor corner, 0.22 mm, his own R0.5 where the target is sharp.
- **Bow:** Load and Preload, handle down and folded: 0 errors, 0 warnings, no part moved, no new clash.
- **Editable by a size:** mount, screw holes, corner round, edge break, knob holes and seats, cross screw, taps. **Not:** arms, tips, bridge, window (one fixed body).
- **Lists:** the bar needs plate of 16 mm or more; "ready" became "wait: our check" (BAR-TOP-LOAD).
- **Not mine, still there:** the two `SliderBody_MidPlateV2` plates cut 3.43 mm3 each into the bar's underside (4.07 with the old bar).
- **Rework after the audit:** the milling note put the knob holes' floor at 9.1 under the mount's top; it is 9.6 (5.6 under the arm's top at the knob). Every other size there was read again on the saved part: none wrong; the screw seats' depths were missing and are in. CAD untouched.
- SolidWorks crashed once, on copies only (Decisions).
- Picture: `docs/cards/TENS-BAR-CAD_before_after.png`. Auditor first: `compare.json`, `check.json`, and the one-body choice below.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Farthest from the target, both ways | 0.020 / 0.021 mm | 0.05 | ok | simulated | `docs/cad/TENS-BAR-CAD/compare.json` |
| Same, knob holes' floor corner | 0.151 / 0.216 mm | 0.05 | over, on purpose | simulated | same |
| Volume against the target, same mesher | +0.047 % | 0.1 % | ok | simulated | same |
| SolidWorks volume, mass | 18 344.4 mm3, 51.5 g | none | | simulated | `data/cad_snapshots/2027-01-02_TENS-BAR-CAD.json` |
| Surface direction off, median / 99 % / worst | 0.04 / 0.98 / 6.3 degrees | none | target against itself 0.04 / 0.95 / 6.4 | simulated | `normals.json` |
| Gap to M3x8 under the bar | 0.42 mm (was 1.52) | none quoted | no touch | simulated | `check.json` |
| Gap to the cables | 0.52 mm (unchanged) | none quoted | no touch | simulated | same |
| Gap to outer / rear middle plates, at rest | 0.23 / 0.20 mm (unchanged) | none quoted | as before | simulated | same |
| Over the cycle: outer plates, rear middle plates, M3x8, sear, cable | 0.31, 0.27, 0.42, 0.78, 0.53 mm | as TENS-TOPO | not run again | simulated | `docs/tens_topo/whole/gaps.json` |
| Overlap with each `SliderBody_MidPlateV2` | 3.43 mm3 (was 4.07) | 0 | older clash | simulated | `check.json` |

`sketch_quality` (fully defined, 0 errors):

| Sketch | Editable | Agent standard |
|---|---|---|
| `Sketch_Mount`, `Sketch_CornerPass`, `Sketch_KnobSlot`, `Sketch_CrossScrew`, `Sketch_KnobSeat` | yes | yes |
| `Sketch5`, `Sketch8`, `Sketch12` (his, untouched) | not the point here | no: default names |

`edit_test`, on the copy, each put back:

| Dimension | Tried | Result |
|---|---|---|
| `Flare_R` | 6 -> 6.5 | ok |
| `Corner_Z` | 17.55 -> 17.6 | ok |
| `Mount_H` | 9.5 -> 9.4 | ok |
| `Hole_X` | 57 -> 57.1 | ok |
| `SpigotHole_L` | 5.6 -> 5.7 | ok |
| `Edge_W` | 1.0 -> 0.9 | ok |
| `Joint_X` | 21.8 -> 21.7 | **fails**: leaves a gap to the fixed body, as expected |

| `patch_audit` | Rows |
|---|---|
| patches ("yes") | none |

## Decisions
- 2027-01-02 Decided: the sculpted body goes in whole, not one half mirrored as the spec says; the target's two halves differ by up to 0.126 mm, so a mirror would miss 0.05 and change the corner that was solved.
- 2027-01-02 Decided: mount and arms meet at x 21.8; at 24.9 the edge bevel ran on along the arm, up to 0.7 mm off.
- 2027-01-02 Decided: the window stays in the fixed body; straight lines and arcs missed it by 0.089 mm.
- 2027-01-02 Decided: the R0.5 corner in the knob holes stays, it is what his end mill leaves.
- 2027-01-02 Decided: old `Sketch1` and `Sketch9` were edited and renamed, not replaced; the knob's mate sits on his `Plane_ArmTop`.
- 2027-01-02 Decided: `PX2.SLDASM` not saved, it opens clean with the new bar.
- 2027-01-02 Decided: stock 16 mm or more; the holding in `MACHINING_NOTES.md` is a proposal (`assumed`), no toolpath made. Nothing bought.
- 2027-01-02 Noted: SW crash 08:29 (SLDMODU.dll c0000005): fifth `LoadFile4` of the same STEP in one session, only copies open. Since then the STEP is read once and kept as a scratch part. The watchdog restarted SolidWorks.
- 2027-01-02 Noted: the Excel copy of the shopping list in OneDrive was already behind the CSV and is not in this task's files; `make_xlsx.py` brings it up to date.

## Next steps
None here. BAR-TOP-LOAD before he mills it. The twin, `derived.json` and `geometry.json` still hold the old bar's hash: that is for the twin's resync, not a restamp, since the shape changed.
