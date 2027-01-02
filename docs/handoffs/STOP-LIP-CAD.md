# STOP-LIP-CAD: the small lip is in his rubber stop block; it holds the 600 N shot down to friction 0.20 with his x1.25

## Result (session 2, 2027-01-02)
Status: ready. Gabriel said "Yes, put it in". **The lip is in `Components/StopBlock98A.SLDPRT`**, drawn in the sketch that makes the block's back, no new feature, his 0.2 rounds kept and three added. No limit changed.
- **Read back from the saved file:** 0 rebuild errors, 1 body, fully defined, 166.667 -> 173.401 mm3. Lip 0.70 thick, 1.20 high, 0.25 from the block's edge. Nothing else in his CAD changed (267 files compared with the backup).
- **In `A. Slider`:** sear nearest 0.36 mm over its travel (0.3 wanted), spacer A and spring as before. The round at the lip's foot overlaps the sharp-drawn bar edge by 0.05 mm3, as the hook's rounds already did; the real edge is broken 0.25.
- **Shot energy held, 600 N, bench line 65 MPa** (`simulated`, on the draft lip): x1.46 / 1.39 / 1.32 / **1.23** at friction 0.30 / 0.25 / 0.20 / 0.15. Without the lip x1.37 / 1.21 / 0.23 / 0.13. Row 15's x1.25 is kept down to 0.20; at 0.15 (greased, forbidden in the bench sheet) it is 1 to 2 % short.
- Bench sheet section 5: friction check (7c) and lip fit check (item 9).
- **The twin still shows the old block:** CAD-RESYNC-BAR brings it in, as the spec says. Until then `cad_stale` rightly lists the block's derived files.

Auditor first: the saved lip (0.25 / 0.70) is not the solved one (0.245 / 0.68); the no-lip rows at 0.20 and 0.15 are from the coarse mesh.

## Numbers
Solved on the draft lip (step 0.245, thickness 0.68, foot sharp); the saved one is 0.25 / 0.70, foot R0.2. Not solved again: every corner is within 0.05 mm.

Shot energy held up to a squash of 0.60 (600 N) or 0.40 (408 N) or the end of the sear's room, whichever comes first. Coupon squeezed dry (friction 0.3), only the block slippery: the careful reading. No hook in the model. `simulated`; rubber curve and friction `assumed`. All in `docs/fe/stop_block/lip.json`.

| Friction | No lip, 600 N | No lip, 408 N | Lip, 600 N | Lip, 408 N | Lip: bench reading for x1.25, MPa (line 65) | Lip: squash 408 / 600 N (caps 0.40 / 0.60, `assumed`) |
|---|---|---|---|---|---|---|
| 0.30 | x1.37 | x1.75 | x1.46 | x1.67 | 55.7 | 0.297 / 0.408 |
| 0.25 | x1.21 | x1.98 | x1.39 | x1.72 | 58.3 | 0.295 / 0.402 |
| 0.20 | x0.23 (coarse) | x0.40 (coarse) | x1.32 | x1.66 | 61.6 | 0.297 / 0.411 |
| 0.15 | x0.13 (coarse) | x0.22 (coarse) | x1.23 | x1.47 | 65.9 | 0.318 / 0.440 |

If the coupon is as slippery as the block, the lip at 0.15 gives x1.48. Against the 0.25 cap STOP-98A-CAP proposed, the squash is as before: the lip does not help that.

| Quantity | Value, mm | Limit | Label | Source |
|---|---|---|---|---|
| Lip to sear, sear latched | 0.35 | 0.3 | simulated, rigid | `docs/fe/stop_block/lip_room.json` |
| Lip to sear while the lug presses | 1.27, less 0.36 of movement | 0.3 | simulated | same; movement from the solves |
| Lip to Tensioner, today / TENS-TOPO final | 5.31 / 5.90 | 0.3 | simulated | same |
| Block's outer side to Tensioner, today / final | 1.06 / 1.50 | the block's bulge | simulated | same |
| Bulge there, 408 / 600 N, lip, friction 0.20 | 0.94 / 1.33 | 1.06 / 1.50 | simulated | `lip.json` |
| Lip to sear, saved CAD, sear turned -6 to 33 deg | 0.36 | 0.3 | simulated, rigid | `docs/cad/STOP-LIP-CAD/sw_check.py` |
| Lip to bar, saved CAD | 0.01 | | computed | `edit.py`'s sizes against the 4.00 bar |
| Added rubber, saved CAD | 6.73 mm3 (166.667 to 173.401) | | read back | `data/cad_snapshots/2027-01-02_STOP-LIP-CAD.json` |

So at 600 N the rubber touches today's Tensioner, with or without the lip, and clears the new one. At 408 N and friction 0.15 it just touches today's (1.06).

**Largest stretch, at the lip's foot:** 1.4 (408 N) and 2.2 (600 N) at friction 0.20; the reel's sheet says it breaks at 3.18. It depends on the mesh. The corner was solved sharp; the saved one has R0.2.

**A loose lip gives some of it back:** with 0.2 mm between lip and bar (solved: 0.04, drawn now: 0.01) the 600 N shot is held x1.21 at friction 0.20 and x1.13 at 0.15 (`loose` rows). It still does not slide out, but x1.25 then needs a reading of 67 and 72 MPa. So the fit is worth a look at the bench.
**Printing** (reasoned): standing on its -y end, as now, the lip is the same outline in every layer: no overhang, no support. 0.70 mm takes two lines of a 0.4 nozzle at 0.35, and the lines run along the lip's bending.
**Fitting** (hand estimate): the bar still slides in lengthwise. Opening between hook and lip 4.01 for a 4.00 bar. A print 0.1 mm too tight bends the lip with about 2 to 5 N: a push by hand, or shave the lip's inner face.

## CAD checks (`docs/cad/STOP-LIP-CAD/CHANGE_LOG.md`)
| Sketch | Defined | Segments | Dimensions | Odd, no reason | Odd, explained | Bare points | Default names | Editable | Agent standard |
|---|---|---|---|---|---|---|---|---|---|
| Sketch_Block | yes | 8 | 7 | 0 | 2 | 0 | 0 | yes | yes |

| `edit_test` | Old -> tried | Volume change, mm3 | Errors | Came back |
|---|---|---|---|---|
| Lip_T | 0.70 -> 0.80 | +0.97 | none | yes |
| Lip_H | 1.20 -> 1.50 | +1.70 | none | yes |
| Block_W | 3.75 -> 3.85 | +3.32 | none | yes |

`patch_audit`: 3 features before and after, 0 rows. `ClipSketch` (12-23, not edited) still has one odd size with no reason written, BarPastBlock 0.3655.

## Decisions
- 2027-01-02 Decided: geometry from mesh set `px2_2027-01-01_rear` instead of opening SolidWorks; why: the nine files around the lip have the same SHA-256 today.
- 2027-01-02 Decided: no deeper lip for the last 2 % at friction 0.15; why: that is a greased block, the bench sheet forbids it, and the difference is inside the 5 % mesh rule.
- 2027-01-02 Decided: the friction check is made on offcuts and a 7075 scrap with 200 g; why: the real flat is 4 mm wide and the lug sits in the bow. A light load flatters rubber: the sheet says so.
- 2027-01-02 Decided: lip 0.70 thick, 0.25 from the edge (draft 0.68, 0.245); why: round sizes, two printed lines of 0.35, and less play on the bar, which the loose-lip solves favour.
- 2027-01-02 Decided: the landing line's 15 leftover pieces became one line; why: the sketch was edited anyway and could not be read; the face is the same.
- 2027-01-02 Decided: the lip's foot on the sear's side stays sharp; why: the 0.25 step has no room for a second R0.2, and it is the squeezed side when the block pushes out.

## Next steps
- CAD-RESYNC-BAR: take in the new `StopBlock98A` (`data/cad_snapshots/2027-01-02_STOP-LIP-CAD.json`).
- Coordinator: row 16 in `run2/lock/0_rules_and_sources.md` (workers may not edit `run2/`): "No source found for a printed 98A; makers allow 5 to 25 % for similar rubbers; bench items 7 and 7b settle it (STOP-98A-CAP)."
