# LIMB-CROWN2: more margin under the retainer crown (session 1 of 2: options, orientation; CAD and fields next)

Labels: loads `simulated` (twin p2_sized states, LIMB-ROOT `loads.json`), limb E `measured` (35), other limb properties
and TPU `assumed`, stresses `simulated`, assembly orientation `CAD read` (SolidWorks 33.5, read-only, 2026-12-12).
Nothing is validated. Nothing was changed in CAD in this session.

## Plain verdict for Gabriel

- **Not finished yet: the options are known, the crown is not drawn.** This session found what the crown can and
  cannot do, and one trap in the assembly. The next session draws the pick and regenerates the root fields.
- **Under the crown, about 0.675 % of the squeeze is the limb bending itself, whatever the crown looks like**
  (every option, simulated). Only the remaining part, the local dent from the contact pressure, depends on the crown.
  The 0.70 % target leaves 0.025 % for that dent. Today's rocker spends 0.076 %.
- **A one-sided rocker inside today's boss gets close but not to 0.70 %:** R 200 gives −0.730 %, R 250 −0.716 %
  (simulated, see the table). R 300 and R 350 are the largest that fit. They could not be solved this session (the PC
  was saturated, section 1), and the trend points to about −0.70 to −0.71 %, i.e. at the target, not safely under it.
  It also brings the rear-stop (cocking) squeeze **under 0.77 % for the first time** (−0.754 / −0.739 %).
- **The trap: a one-sided crown faces backwards on two of the four retainers.** The four retainers are one Top and
  one Bottom part, copied to the other limbs by SolidWorks "mirror components" that rotate the part instead of making
  a left-hand copy. Read from the assembly: the stock part's +y side points forward on the left lower and right upper
  retainers and **backward on the left upper and right lower** ones. A one-sided crown would need left-hand copies of
  both parts and changes to the mirror features in A. Riser.
- **The way round it: keep the crown symmetric and widen the boss** (the spec's fallback). With the apex left on the
  post axis, a large radius on both sides keeps one stock part for all four retainers. Its cost is a wider boss (about
  19 mm for R 300, 27 mm for R 450, instead of 11.4 mm) under the limb, where the assembly shows nothing but the limb
  itself (the cushion and front holder are on the other face). It is modelled, not solved yet.

## 1. Options (LIMB-ROOT's 2D CalculiX model, LIMB-CROWN's method, nominal material, mu 0.2, base mesh)

Verdict value = bending part (quadratic fit of the face strain 1.5–4 mm either side of the contact) + contact part
(orthotropic half-plane term −(√(E1/E2) − ν12)·p/E1 on the FE pressure), LIMB-ROOT 5d, as LIMB-CROWN. "Apex shift" =
how far the apex moves rearward on the boss (the post stays): the brace contact moves rearward by that much.
"Smooth end" = end of the R 15 (5.94°), as LIMB-CROWN decision 4. Source: `docs/fe/limb_crown/tables2.py` →
`summary2.json`; profiles in `docs/fe/limb_crown/crowns.py`.

| Crown | Apex shift rearward, mm | Fits the 11.4 mm boss | State | Compression face, % (bending + contact) | FE grid min, % | Tension face, % | p max FE / flat, MPa | τ max, MPa | Contact s, mm | Tangent / smooth end, deg (spare) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| today: b3 drawn (LIMB-CROWN) | 0 | yes | full | −0.750 (−0.674 −0.076) | −0.746 | 0.685 | 16.1 / 18.0 | 10.2 | 17.10..18.70 | 3.08 / 5.94 (2.86) | over 0.70, PASS 0.77 |
| today: b3 drawn | 0 | yes | rear stop | −0.777 (−0.701 −0.076) | – | 0.711 | 16.1 / 18.0 | 9.9 | – | 3.24 / 5.94 (2.70) | WARN |
| c_R200 one-sided | 1.46 | yes | full | −0.730 (−0.675 −0.055) | −0.731 | 0.686 | 11.6 / 13.0 | 10.0 | 16.19..18.39 | 3.11 / 5.94 (2.83) | over 0.70, PASS 0.77 |
| c_R200 one-sided | 1.46 | yes | rear stop | −0.754 (−0.700 −0.054) | −0.757 | 0.712 | 11.4 / 12.8 | 10.4 | 16.79..19.09 | 3.31 / 5.94 (2.63) | under 0.77 |
| c_R250 one-sided | 2.85 | yes | full | −0.716 (−0.676 −0.040) | −0.721 | 0.686 | 8.7 / 9.7 | 9.8 | 15.24..18.14 | 3.15 / 5.94 (2.79) | over 0.70, PASS 0.77 |
| c_R250 one-sided | 2.85 | yes | rear stop | −0.739 (−0.701 −0.039) | −0.746 | 0.712 | 8.4 / 9.4 | 10.1 | 16.04..19.14 | 3.38 / 5.94 (2.56) | under 0.77 |
| c_R300 one-sided | 4.00 | yes | full / rear stop | not solved: CCX_TIMEOUT (see below) | | | | | | | |
| c_R350 one-sided | 4.47 | yes | full / rear stop | not solved | | | | | | | |
| f_R300, f_R450 symmetric wide | 0 | no (19 / 27.5 mm boss) | full | not solved (stopped at 5–10 % of the load) | | | | | | | |

**Why four rows are empty:** from about 02:20 a browser test run elsewhere on the PC took about 8 cores. The local
solves fell from 36 s to about 4 min per load increment, and `root2d.run_deck` kills a solve after 1800 s
(`CCX_TIMEOUT`, c_R300 full at 45 % of the load). The rest would have timed out too, so they were stopped by PID
before the session ended. Their failure entries in `results.json` are not results.

Profiles (front of the apex unless named; all tangent arcs, then an R 0.6 break into the side line):
- `c_R…` one-sided: R 10 to 2.0°, R 200/250/300/350 to 3.6/3.6/3.55/3.4°, R 15 to 5.94°, R 0.6; apex moved rearward
  so the front chain ends where today's crown ends (5.61 from the post axis); rear R 10 to 5° then R 0.6.
- `w_R450`: the same with R 450 to 3.6° (apex 8.4 mm rearward: the boss must grow 3.8 mm rearward). Not solved yet.
- `f_R…` symmetric wide: R 10 to 2.0°, R 300/450/600 to 3.6°, R 15 to 5.94°, R 0.6, mirrored; apex stays on the post
  axis, boss half-width 9.6 / 13.8 / 17.9 mm. The full-draw contact moves forward (about s 21–27 instead of 17–18).

What the numbers say (rule 2, sensitivity): the bending part is −0.674 to −0.676 % on every crown at full draw
(and −0.700/−0.701 at the rear stop): the crown shape does not move it. The contact part falls with the radius
(−0.076 → −0.055 → −0.040 for R 140 → 200 → 250, about R^−1.2, faster than the Hertz R^−0.5 because the limb's own
bending curvature, radius about 370 mm, makes the contact conform). LIMB-CROWN measured the material range at
−0.004/+0.005 points, E 40 −0.001, the preloaded cushion +0.005, mesh ×2 +0.001: all negligible, checked, and not
re-run here for the options (the pick gets its own mesh ×2 and material runs).

## 2. Orientation of the four retainers (read from PX2.SLDASM, Load configuration, 2026-12-12)

TopCylLimbRetainer and BottomCylLimbRetainer derive from CylLimbRetainerStock with a pure translation (Stock feature,
sketches at (7.6, −20.2, 4.4) mm, no rotation, no mirror): the stock's +y is each part's +y. In A. Riser, Top-2, Top-3
and Bottom-2 are MirrorComponent instances (`IsMirrored` true), not opposite-hand copies. Root frame per limb: s along
(cos 15°, ±sin 15°) from B(−286.43, ±72.74). Top-1's post axis reads s 15.38, n −7.03 (CAD-09: 15.343, −7.00).

| Instance | Limb | Part +y in frame B | Part +y · limb +s | One-sided crown drawn toward stock +y would face |
|---|---|---|---|---|
| TopCylLimbRetainer-1 | left (+y), upper | (−0.966, −0.259, 0) | −1.000 | backward |
| BottomCylLimbRetainer-1 | left, lower | (+0.966, +0.259, 0) | +1.000 | forward |
| TopCylLimbRetainer-2 (mirror instance, same place as Bottom-1) | left, lower | (+0.966, +0.259, 0) | +1.000 | forward |
| TopCylLimbRetainer-3 (mirror instance) | right (−y), upper | (+0.966, −0.259, 0) | +1.000 | forward |
| BottomCylLimbRetainer-2 (mirror instance) | right, lower | (−0.966, +0.259, 0) | −1.000 | backward |

So no single file, configuration or derivation of today's parts can face forward on all four: Top-1 and Top-3 are
the same file in opposite senses. A one-sided crown needs left-hand copies (mirrored derived parts) of Top and Bottom
and the A. Riser mirror features switched to opposite hand (an edit SolidWorks only allows in the UI). A symmetric
crown needs none of it.

Side finding (not touched): TopCylLimbRetainer-2 sits exactly on BottomCylLimbRetainer-1 (same transform, measured
overlap): the left lower limb has two retainers in the model.

Clearances read (IMeasure, A. Riser, today's boss): the retainer touches its riser and the limb (the crown squeeze),
3.15 mm to FrontLimbHolder and 3.66 mm to LimbCushion (both on the limb's tension face, the other side), 32 mm to
RearLimbHolder. The boss runs along the limb width (z 30–60 for the upper limb), under the limb's compression face,
where nothing else sits; a wider boss must still be checked by interference once drawn.

## Decisions

1. **One-sided rocker modelled by moving the apex rearward on the existing boss, not by moving the post.** The post is
   in the riser; the spec asks to give the forward side the room the rear used. The brace contact moves rearward by
   the shift (1.5–4.5 mm), the full-draw contact stays at about s 16–18 as today.
2. **Rear-stop rows are reported but the options were ranked on full draw**: the 0.77 % rule is the full-draw rule and
   the rear stop stays WARN-only (DESIGN_LOCK 2). Two rear-stop solves (c_R300, c_R350) were stopped to give the CPU
   to the symmetric wide options when the PC slowed to about 4 min per load increment.
3. **Orientation: prefer the symmetric wide boss over handed parts if it reaches −0.70 %.** It keeps one stock part
   and no assembly restructuring (DESIGN_LOCK 0: disturb the least). Handed parts would add two part files and change
   A. Riser's mirror features, which the API cannot do. To be confirmed with the pending numbers (next steps).

## Next steps

Done: the one-sided and wide-boss crown models (`crowns.py`: `onesided()`, `c_R200..c_R350`, `w_R450`,
`f_R300..f_R600`), batches in `run_options.py` (`crown2`, `crown2w`, `crown2w_more`), the table script `tables2.py`,
the orientation read above. Committed on `run2/LIMB-CROWN2`.

Left:
1. Solve the missing cases on a quiet PC (check `Get-Process` CPU first; a busy PC hits the 1800 s timeout in
   `root2d.run_deck`). c_R200 and c_R250 are cached in `scratch/limb_root` (finished `.frd`, `.sta` at 1.0); c_R300,
   c_R350 and the f_ decks were stopped part-way: their .frd files are incomplete and must be re-solved. Run
   `PYTHONPATH=. python docs/fe/limb_crown/run_options.py crown2w 4` (f_R450, f_R300 full) first, then `crown2w_more`
   (w_R450, f_R600 full, c_R300/c_R350 rear stop). Then add a c_R300/c_R350 full batch, or drop it if f_ passes. Read
   everything with `PYTHONPATH=. python docs/fe/limb_crown/tables2.py` → `summary2.json` (only finished solves are
   read). Since this session, `run_options._one` also stores the decomposition in `results.json` (`decomp`).
2. Pick: the smallest symmetric wide crown (`f_R…`) at or under −0.70 % at full draw. If none, the one-sided with
   handed parts, or `needs_human` with the best numbers. Then run on the pick: rear_stop, brace, shot, full_E40,
   rear_stop_E40, mesh ×2 (dens 2), soft/stiff material, cushion (copy LIMB-CROWN's `b3_sens` / `drawn` batches with
   the new geo name).
3. Draw it in CylLimbRetainerStock Sketch4 (edit the sketch: Arc6 R 10 stays, Arc7/10 to the new R and 3.6°, Arc8/11
   R 15 to 5.94°, Arc9/12 R 0.6, side lines moved out to the new half-width; fully defined; 0 rebuild errors), rebuild
   Top and Bottom, interference check in PX2 (retainer vs limb, cushion, holders, riser, screws), STEP, snapshot
   `data/cad_snapshots/2026-12-1x_LIMB-CROWN2_retainer_crown.json`, `docs/cad/LIMB-CROWN.md` machining note.
4. Add the drawn profile to `crowns.py` (`*_drawn`), set `ROOT_GEO` in `docs/fe/limb_root/export_fields.py`, run
   `PYTHONPATH=. python docs/fe/limb_root/export_fields.py root`, and `twin_compare.py` for draw / energy / speed.
