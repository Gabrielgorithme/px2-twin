# KNURL-REAL: change log (2027-01-01)

Files saved: `Components/HandleWoodLeft.SLDPRT`, `Components/HandleWoodRight.SLDPRT`. Nothing else (267 files compared with the tested backup `PX2/_backups/PX2_backup_2027-01-01_KNURL-REAL_run2.zip`). Record: `data/cad_snapshots/2027-01-01_KNURL-REAL.json`. Script, same for both: `knurl_round.py`.

## The tree, each wood
| | Features |
|---|---|
| Gone | `Move_KnurlFloor`, `Cut_PassBorder`, `Cut_PassesDown`, `Cut_PassesUp` (flat-bottomed cuts and their floor) |
| Made again | `Surface_Skin`: lofted through the grip's own section sketches instead of copied, so its seam lies off the knurl. 0.001 mm from the wood's skin (left, 50 places) |
| Kept as they were | `Plane_Passes`, `Sketch_PassBorder`, `Sketch_PassesDown`, `Sketch_PassesUp`: middle lines and Pitch |
| New | `Surface_BallPath` (skin moved 0.2 out: where the ball's centre runs), `Curve_Border`, `Curve_Down`, `Curve_Up` (the pass lines laid on it), `Path_Border` (3D sketch of the border curve), 51 rods `Pass_...` of 2 mm, 51 rounds `Ends_...` R0.98, four cuts `Cut_DownBack`, `Cut_UpBack`, `Cut_DownFront`, `Cut_UpFront` |

All of it is in the folder `Knurl`, but the kept sketches and plane. No imported body.

## What drives it
Three shared values (Tools > Equations): `Ball_D` 2, `Depth` 0.8, `Pitch` 4.4. 105 more equations hand them to the rods. Change these three, not the rods' own sizes.

## What SolidWorks refuses
- Joining two edges of a projected curve into one path: hence the skin with its seam moved.
- A round at the foot of crossed cuts where two pass ends overlap: hence separate rods, rounded before the cut.
- An exact R1.0 at the end of a 2 mm rod: R0.98, a flat spot 0.04 wide at the very tip.
- All crossed rods of one piece in one cut at pitch 4.5 (four minutes, then an error): hence one cut per direction.

## SolidWorks faults
Two, both on `HandleWoodLeft.SLDPRT` after both woods were saved, both while reading face triangles: `IFace2.GetTessTriangles` right after a rebuild, then `IFace2.GetTessTriangleCount` on the file just opened. Nothing lost. Count triangles from a STEP outside SolidWorks (`check.py`).
