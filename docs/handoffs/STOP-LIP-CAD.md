# STOP-LIP-CAD: with a small lip the rubber stop block holds the 600 N shot down to friction 0.20 with his x1.25; waiting for his yes

## Result (session 1, 2027-01-02)
Status: needs_human (part 1 done). **His CAD is untouched**: SolidWorks was not used, the geometry is the mesh set whose files have today's SHA-256. No limit changed.
- **Without the lip there is a cliff** (600 N, block reads 65 MPa on the bench): x1.37 of the shot at friction 0.30, x1.21 at 0.25, x0.23 at 0.20, x0.13 at 0.15. At 0.20 even the 408 N shot is not held (x0.40). `simulated`.
- **With the lip:** x1.46 / 1.39 / 1.32 / **1.23** at the same four. His x1.25 (row 15, real limit) is kept down to 0.20. **At 0.15, a greased pair, it is 1 to 2 % short at the 65 line** and needs a 66 MPa reading; STOP-98A-CAP's coarser mesh gave 65.0. Grease stays forbidden in the bench sheet.
- **Room over the whole cycle:** the sear is nearest, 0.35 mm, next part 4 mm. The Tensioner is 5.3 mm from the lip (today's) and 5.9 (TENS-TOPO final). While the lug presses, the lip has 1.27 mm and moves at most 0.36 towards the sear.
- **The lip must sit close to the bar:** 0.2 mm of play gives x1.21 at 0.20 and x1.13 at 0.15. Still no cliff.
- **It prints and goes on by hand** (reasoned, not printed; below).
- Bench sheet §5 has the friction check (new item 7c, 17 degrees). The two `sear_stop_block_strain` rows say that their cap has no source; values unchanged.

Auditor first: the no-lip rows at 0.20 and 0.15 come from the coarse mesh, because the fine one stops converging once the block slides.

## Numbers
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
| Added rubber | 6.5 mm3 (166.7 to 173.1) | | computed | `docs/cad/STOP-LIP-CAD/draft.py` |

So at 600 N the rubber touches today's Tensioner, with or without the lip, and clears the new one. At 408 N and friction 0.15 it just touches today's (1.06).

**Largest stretch, at the lip's foot:** 1.4 (408 N) and 2.2 (600 N) at friction 0.20; the reel's sheet says it breaks at 3.18. It depends on the mesh. The corner was solved sharp, so a round there helps (Next steps).

**A loose lip gives some of it back:** with 0.2 mm between lip and bar (drawn: 0.04) the 600 N shot is held x1.21 at friction 0.20 and x1.13 at 0.15 (`loose` rows). It still does not slide out, but x1.25 then needs a reading of 67 and 72 MPa. So the fit is worth a look at the bench.
**Printing** (reasoned): standing on its -y end, as now, the lip is the same outline in every layer: no overhang, no support. 0.68 mm takes two lines of a 0.4 nozzle at 0.34, and the lines run along the lip's bending.
**Fitting** (hand estimate): the bar still slides in lengthwise. Opening between hook and lip 4.04 for a 4.00 bar. A print 0.1 mm too tight bends the lip with about 2 to 5 N: a push by hand, or shave the lip's inner face.

## Decisions
- 2027-01-02 Decided: geometry from mesh set `px2_2027-01-01_rear` instead of opening SolidWorks; why: the nine files around the lip have the same SHA-256 today.
- 2027-01-02 Decided: no deeper lip for the last 2 % at friction 0.15; why: that is a greased block, the bench sheet forbids it, and the difference is inside the 5 % mesh rule.
- 2027-01-02 Decided: the friction check is made on offcuts and a 7075 scrap with 200 g; why: the real flat is 4 mm wide and the lug sits in the bow. A light load flatters rubber: the sheet says so.

## Next steps
After a yes:
1. Lip in the block's first outline sketch (the one that makes the block's back), full length: no new feature. Corners (6.20, 2.99), (6.755, 3.383), (6.061, 4.362), (5.506, 3.968) within 0.05, as named round sizes; 0.35 to the sear is the tight side.
2. 0.2 mm rounds on the lip's two free edges like his others; 0.2 in the corner at its foot (the bar's edge is broken 0.25, so it clears).
3. `sketch_quality`, `edit_test`, `patch_audit`; rebuild clean; read back; clearance to sear, bar and spacer A in the assembly. Draft to compare with: `docs/cad/STOP-LIP-CAD/StopBlock98A_lip_draft.step` (173.14 mm3, without the foot's round).
4. Bench sheet item 9: with the lip printed, play between lip and bar under 0.1 mm (a 0.1 feeler or paper strip does not go in); else print again.
5. Backup: a fresh zip for that session.

For the coordinator, whatever he answers: row 16 in `run2/lock/0_rules_and_sources.md` (workers may not edit `run2/`). Text: "No source found for a printed 98A; makers allow 5 to 25 % for similar rubbers; bench items 7 and 7b settle it (STOP-98A-CAP)."

## Open for Gabriel
Are you okay for adding a small lip to the stop block (rubber, stops the sear after each shot), so it can't slide out? Picture: `docs/cards/STOP-LIP-CAD_lip.png`.
