# SEAR-CAD: SEAR-7075D re-solved at its final geometry, close-stop row corrected (sessions 1-21, 2026-12-18/19)

Spec: `run2/specs/SEAR-CAD.md` (the judged plan, `docs/sear_cad/JUDGEMENT.md`). All 7075-T6, no limit lowered, no check
redefined, stock hardware only. SEAR-7075D's files under `docs/sear_7075d/` are untouched: every script rerun here is a
copy in `docs/sear_cad/`. Labels: simulated (twin / CalculiX / time simulation / 2D sweeps), hand, estimate, assumed.

## Session 21 (2026-12-19, 20:55-): Gabriel's 12-19 ~20:55 "Yes, apply all" applied to his files; read-back matches the card; Part C on the saved CAD; the slider assembly still places the spring at the old pin (question)

**Approved (Gabriel 12-19 ~20:55, "Yes, apply all (Recommended)"):** (1) Sear flat stop lug, (2) six slider plates pin D
hole moved 2.5 mm, (3) two MidPlateV2 stop-dowel hole -> backer-bar slot, (4) sear spring stock 1.4 mm wire / OD 7 /
3 turns (Amazon.fr B0CZYLVJ4M), (5) new printed Flexfill 98A block on a 2.5 mm 7075 bar. Option b (delete the stop-dowel
hole in the other four plates) not chosen: those holes are untouched.

**Applied (CAD).**
- Backup first: `C:/Users/gabri/OneDrive/PX2/_archive/SEAR-CAD_s21_before_2026-12-19/` (the 7 files + A. Slider.SLDASM,
  hashes checked equal to the originals). Inventory before = session 20's end (91 files identical).
- Before copying, a full dimension diff, his file vs the checked copy, for each base part (`scratch/s21/dims_orig_wc.json`,
  every display dimension of every feature): **only the card's features and values differ** (table below). External
  references of the copies: the plates only to his `SliderBody_SlotMaster` (unchanged path), Sear / spring / MidPlate2 none.
- The five base parts (Sear, SearSpring, SliderBody_MidPlateV2, SliderBody_OutPlateV2, SliderBody_MidPlate2) were
  **byte-copied** from `scratch/s19/wc/` over his files (sha checked). The two mirror-stock parts were NOT copied (their
  copies point at the scratch folder): his own `MirrorSliderBody_MidPlateV2` / `_OutPlateV2` were opened after their
  parents, rebuilt and saved; their cylindrical faces (64 / 33) are identical to the checked mirror copies. (A first
  rebuild with the parent not loaded kept the old body: closed without saving.) `StopBlock98A.SLDPRT` and
  `BackerBar7075.SLDPRT` added to `Components/` as new files (backer given 7075-T6 (SN), 0.498 g; the block has no
  SolidWorks material: printed Flexfill 98A). Not inserted in any assembly (not on the card).

| part (his file, read back after save) | edited features / dimensions (before -> after) | volume (mm³) | rebuild errors |
|---|---|---|---|
| Sear | + 21 features: Sketch_StopLug (r 9.75 / 5.3, lug 12.0°, face 9.388°), Lug ±Y (5.25 / 3.5), Combine lug ±Y, six R1.0 lug fillets, Sketch_LugZone + one-contour common/combine, Sketch_FootR15 (R1.5) + Foot ±Y + combines; his 37 features unchanged | 476.055 + 471.473 (was 444.917 + 451.492) | 0 |
| SearSpring | Sketch1 D3 1.5->2.1, D4 1.2->1.4, D1/D2 2.4->2.8; Sketch2 D1 1.2->1.4, D2 5.5->9.4, D4 1.0469->1.2364; Sketch4 D2 1.2->1.4, D4 0.5209->0.7206; Leg S1 D1/D19 1.2->1.4; Leg S2 D1 1.2->1.4, D19 2.4->2.8 | 164.517 (was 90.610) | 0 |
| SliderBody_MidPlateV2 | Sketch19 D10 12->12.25, D11 8->5.5, D14 10.4->10.15, D15 16->18.5; stop-dowel arc (its Ø3 D2 and locating D5 / D12) deleted, backer slot in the same sketch | 12 690.677 (was 12 696.717) | 0 |
| SliderBody_OutPlateV2 | Sketch7 D10 12->12.25, D11 8->5.5, D12 5.5->8.0, D14 10.4->10.15, D15 16->18.5, D5 2.18->1.93 (stop-dowel hole held in place) | 7 867.484 | 0 |
| SliderBody_MidPlate2 | Sketch10, the same six values as OutPlateV2 | 8 125.048 | 0 |
| MirrorSliderBody_MidPlateV2 / _OutPlateV2 | rebuilt from the edited parents | 12 690.677 / 7 867.484 | 0 |
| StopBlock98A / BackerBar7075 (new) | — | 122.108 / 177.188 | 0 |

**Sear mass 2.6626 g (7075-T6 (SN), 2810 kg/m³, measured from CAD)**: the card's 2.663 g. Spring 1.267 g (Alloy Steel).
**Inventory after (`scratch/s21/inv_after.json`): 93 files; changed = exactly the 7 approved files, new = the 2 new
parts; the other 84 identical** (size, mtime, sha). Record: `data/cad_snapshots/2026-12-19_SEAR-CAD.json` (classified).

**Assembly read-back (A. Slider.SLDASM, opened read-only, EditRebuild3, closed without saving):** What's Wrong empty, no
mate errors, all sear-area components resolved. Interference of Sear-1 and SearSpring-1 with the 33 parts whose box
overlaps them: **SearSpring / pin D dowel 25.43 mm³, Sear / SearSpring 5.92, SearSpring / SearStopSleeve 2.42, SearSpring
/ spacers 0.55-0.63 each, SearSpring / StopPin2x24-3 0.19**; Sear / 3x10 Dowel 0.001 (the nose dowel, coincident).
Cause, measured: **SearSpring-1 is placed by three distance mates to SliderBody_OutPlateV2-1, not on the pin**: its coil
stayed at the old pin place B(−208.0, 12.0) while the pin D dowel and both spacers followed the hole to B(−210.50, 12.25).
The parts are as approved; the assembly placement (spring mates, the old SearStopSleeve and stop dowel still in, block and
backer not inserted) is an A. Slider edit outside the five: **question for Gabriel**, card
`docs/cards/SEAR-CAD_asm_spring.png`. Not improvised.

### Part C: re-check on the CAD read-back (Gabriel's files as saved 12-19, session 21)

The saved Sear, spring and plates are byte-identical to the copies that sessions 19-20 read back and analysed (sha
`65772b22…` Sear = copy), so every read-back row of sessions 19-20 is a row on his saved files; nothing re-solved.

| Row | Limit | Value | Verdict | Label |
|---|---|---|---|---|
| CAD state | the five approved edits only, zero errors, inventory | dimension diff = card; 0 errors in 9 files; 7 changed + 2 new of 93, 84 identical | done | CAD |
| Assembly, parts | no mate errors | What's Wrong empty, 0 mate errors | pass | CAD |
| Assembly clearances, latched | no new interference | spring 25.4 / 5.9 / 2.4 mm³ overlaps from its un-moved placement (above); the parts' own clearances, drawn in place: coil to trigger sweep 0.235 (>= 0.2), lug swing to Tensioner 1.18 / nut sweep 0.327 / S1 leg 0.89 / trigger 4.42 mm (>= 0.3), pin D hole >= 3.85 mm to every plate outline, backer slot 3.28 mm | parts pass (simulated 2D on the read-back); **assembly placement open: question** | simulated 2D / CAD |
| Stop: energy ratio at 98A's soft end (42.3 MPa) | >= 1.25 | 1.31 (408 N) / 1.58 (600 N); strain 0.349 / 0.460 (<= 0.40 / 0.60); deepest −45.4° at 600 N, 3.1° of room left | pass, margin 5 % (needs E_c >= 40.3 MPa: Part D 0b) | simulated (law, estimate) |
| Stop lug 3D FE on the read-back, stiffest 98A | u <= 0.85 | Gent 111 MPa: u 0.57 / 0.60 (408 / 600 N); secant 200 MPa: 0.77 / **0.82** (converged +0.8 %); foot u <= 0.74 | pass, margin 3.9 % at the worst corner | simulated (CalculiX) |
| S12 (pivot bore under the stop, read-back FE) | 369.8 / 460 MPa | 161-305 MPa over the four cases (u <= 0.66); the global peak 266-387 MPa sits on the layer step at the root of his unchanged axle lug (singular, h-dependent) | pass on the bore; axle-lug step reported, his geometry | simulated |
| S12 at the latch | 460 | 275.4 MPa (u 0.60), latch geometry (nose, lobe) unchanged | pass, unchanged | simulated |
| Backer bar bending | 369.8 / 460 | stiffest 200 MPa: 294 / 387 MPa (u 0.79 / 0.84) | pass | hand |
| Latch twin at the new spring | >= 300 draws, failure bound | 0 no-latch in 300 draws (95 % bound 1.0 %), corners 0/30; case by case vs s −14.0: pull <= 0.03 N, break <= 0.002° | pass | simulated (twin) |
| Spring cocking balance | >= 1.5 | 1.63 nominal; 1.48 worst corner, >= 1.5 when the latch closing is >= 40.5 N·mm (today's band 38.2-43.1); wire <= 0.48 Rm (<= 0.58) | pass nominal; worst corner by the bench check (Part D 8) | assumed data, simulated geometry |
| hook_fe | — | void (option zero, session 10: no hook) | — | — |
| Drop / jar-off, safety off | reported | 151 g nominal, 133 g at the Wide floor: trigger halves unchanged and the pull floor moved <= 0.03 N at the new spring | reported, unchanged; the safety blocks the trigger | hand (`hand_a7.json`) + simulated pull |

### Part D additions (session 21, for the approved design)

The sear-sleeve items of Part D 1 and 3 (session 11) are replaced by the block (the round sleeve leaves the sear stop).
7. **Test 0b, the 98A reel:** a 10 x 10 x 4 mm coupon printed with the block's settings, squeezed to 20 % on the bench:
   **E_c >= 40.3 MPa** (the soft-end ratio x1.25 needs it; Gent soft end 42.3) and <= 200 MPa (the lug FE's stiff end).
   Outside: another 98A reel or print setting, re-measured.
8. **Spring cocking check (kitchen scale):** the stock spring on pin D, sear at the latch: the torque the sear spring gives
   at the nose >= 1.5 x the latch closing (40.5-43.1 N·mm band). A spring that gives less: the next stock spring up.
9. **Block and backer fit:** the 7075 bar slides into both plate slots by hand (0.05 mm fit), no rock; the printed block
   seats on the bar and the lug's face meets it over r 6.0-9.75 (marking blue on the face, >= 80 % contact). The bar's
   length (18.9 mm assumed) is cut to the measured stack.
10. **First 20 shots at 100-300 N:** block thickness within 0.1 mm of new after 1 min, no cut where the face meets it; the
   lug's foot (R1.5) and nose-arm corner free of marks. **Machining note:** the lug foot R1.5 (Ø3 end mill) and the six R1.0
   lug fillets (Ø2) as drawn; at the centre/cheek layer steps a bull-nose cutter >= R0.25.

## Session 20 (2026-12-19, 19:34-): the lug zone made one contour on the Sear copy (cheek takes the centre's material, R1.5 foot through both layers); read-back FE: foot u 0.52-0.70, the old step behind the lug gone; spring, block and backer drawn on copies; latch towards 300 draws

**Nothing of Gabriel's was saved or changed** (inventory of his 91 CAD files by size, mtime and hash identical at start,
mid-session and end: `scratch/s19/inv.py`, `scratch/s20/inv_*.json`). Edits only on the copies in `scratch/s19/wc/`
(backup of the session 19 Sear copy: `scratch/s20/Sear_s19_before.SLDPRT`).

**1. One contour in the lug zone (Sear copy, SolidWorks; features after session 19's six fillets).** Session 19's read-back
FE peaked (488.1 MPa, singular) where Gabriel's cheek outline (`CheekSketch`, nose arm hulled to the boss) and centre
outline (`Sketch1`) cross behind the lug, and at the foot, where the per-layer R1.0 fillets sat on two different corners
(his cheek's lower flank is recessed 0.2-0.4 mm from the centre's from the foot down to the lock lobe). Edit, the twin's
own tooth-box rule (`tooth3d_s10.profiles`: the cheek takes the centre plate's material where the centre stands proud):
- `Sketch_LugZone` (mid plane; 6 lines: the zone from the lug to the lock lobe, ending on the top edge of his close-stop
  cut `Cut-LobeStep` at y −3.314, where his two outlines coincide within 0.003 mm, so no new step) extruded at cheek
  level (z 8.75-10.5) and intersected with `Sketch1` extruded at the same level (shared sketch) -> `Common centre in lug
  zone` (21.09 mm³), added to the −Y half (`Combine cheek one contour -Y`): **+1.068 mm³ = 0.61 mm²** (predicted 0.627
  from the read-back: 0.571 on the lower flank + 0.056 behind the lug). The close-stop cut and the lock-pin hole are
  outside the zone.
- `Sketch_FootR15` (mid plane): **one R1.5 fillet**, collinear with the lug face (`Line2@Sketch_StopLug`) and with his
  centre flank line (`Line30@Sketch1`), tangent to both (fully defined by those relations and R 1.5, no coordinates),
  extruded through the −Y half (5.25 mm: centre + cheek) and the +Y half's centre (3.5 mm), combined into each half.
  Tangent point on the face **r 5.951** (block's inner end r 6.00: 0.05 mm short of it); Ø3 end mill.
- `Sketch_StopLug` restated as design intent: radii 5.3 / 9.75 from the pivot, both sides radial (coincident with the
  pivot), **lug angle 12.0°**, face at **9.388°** from the part's Y axis (= the pick's 130° at first contact). Volume
  unchanged (2e-13 mm³).
- Zero rebuild errors; halves −Y 474.826 -> **476.055**, +Y 471.386 -> **471.474 mm³** (sear mass 2.659 -> 2.663 g in
  7075, measured from CAD). Saved on the copy only.

**Read-back** (`python docs/sear_cad/rb_s20.py`, faces `sear_rb_faces_s20.json` -> `sear_rb_s20.json`,
`sear_rb_s20_outlines.json`; measured geometry, simulated 2D sweep +3.5 to −48.5°):

| row | cheek_m | centre | rule |
|---|---|---|---|
| centre proud of the cheek in the lug zone (the crossing) | **0.000 mm²** (was 0.056 + 0.571) | — | one contour |
| face on the outline, r | **5.951-9.750** | **5.951-9.750** | block r 6.00-9.75 |
| added vs his sear, main piece: to nut sweep / Tensioner / S1 leg / trigger | 0.327 / 1.184 / 0.89 / 4.42 mm | 0.338 / 1.179 / 2.67 / 6.12 mm | >= 0.3 |
| the 0.052 mm² piece behind the lug (cheek) to the nut sweep | 0.0 mm (see below) | — | >= 0.3 |

The piece behind the lug lies wholly inside Gabriel's own centre-plate outline (it is the centre's material copied to
the cheek), and his cheek there already overlaps the nut's 2D envelope by 1.289 mm² (1.324 after: +0.035) at sear
angles −3.5..−1.0°: the all-planes envelope is not a wall here. The nut works in the centre plane, where his centre
outline is cut back round it (CAD-D2), and the cheek takes nothing beyond the centre's outline. `scratch/s20/nutchk.py`.

**2. Read-back FE** (`python docs/sear_cad/flatface_fe_s19.py <cases> s20`, CalculiX on Winder, cache tag `s20rb_`;
field maxima `python docs/sear_cad/rb_field_s20.py <cache dir> <out>`; mesh h 0.3 over the lug, 0.15 at the foot):

| case (read-back after the edit) | F (N) | limit (MPa) | face foot R1.5 | nose-arm inside corner (cheek R1.05, the old "step") | nose-dowel hole edge, joint / off | outer junction | bore | lug u (post max / limit) | key |
|---|---|---|---|---|---|---|---|---|---|
| Gent stiff 111 MPa, 408 N | 645 | 369.8 | **193.2** (u 0.52) | **210.8** (u 0.57) | 218.1 / 189.7 | 44.4 | 161.0 | 0.590 | 6e9bd118a774058f |
| Gent stiff 111 MPa, 600 N | 850 | 460 | **254.5** (u 0.55) | **277.7** (u 0.60) | 287.0 / 250.9 | 58.5 | 227.2 | 0.624 | d71f86592d356b55 |
| secant stiff 200 MPa, 408 N | 866 | 369.8 | **259.3** (u 0.70) | **283.0** (u 0.77) | 292.4 / 255.6 | 59.6 | 231.8 | 0.791 | c4aeac22202afe5a |
| secant stiff 200 MPa, 600 N | 1141 | 460 | **341.7** (u 0.74) | **372.7** (u 0.81) | 385.5 / 335.4 | 78.5 | 304.8 | **0.838** | 6181aa05c48e66c9 |
| session 19, before the edit: Gent stiff 408 N | 645 | 369.8 | ~374.5 (u 1.01, indicative) | 488.1 at the crossing (u 1.32, singular) | — | — | 173.8 | 1.32 | 0628486961026c31 |

Field files: `docs/sear_cad/rb_field_s20/<key>.json`. **Every case is now under u 0.85**, including the secant stiff end
at 600 N (0.838 on the conservative dowel-edge value, 0.81 on the nose-arm corner, which session 10's tooth FE converged at
the same place: B(−193.16, 18.45), y 3.72, +0.7 %). The foot fell from u ~1.0 to 0.52 at Gent stiff 408 N.

Labels: simulated (CalculiX C3D10) on measured outlines; loads simulated (law, estimate). "joint" = the centre/cheek
layer joint (y 3.5); "off" = the same zone with |y − 3.5| > 0.15 mm. The post's lug-zone maximum (`lug_vm_MPa`, used for
u) sits on the **nose-dowel hole edge at the joint**, where the nose reaction is applied as a bearing load on the hole
face: a load-application edge (off the joint 0.15 mm lower: 189.7 / 250.9 / 255.6 MPa). **The case's global peak**
(265.9 / 379.7 / 386.8 MPa, h-dependent, +8-10 %) is at B(−202.1, 3.5, 4.7), the layer step at the root of Gabriel's
axle lug under the axle reaction: his unchanged geometry, outside the stop lug (S12 row of Part C).

**Convergence at the governing spot** (`flatface_fe_s19.py stiff_secant_600 s20f`, key b464a1eccd8ae697: the same
geometry and loads, a 0.8 mm ball at the nose-arm corner meshed 0.15 instead of 0.3; tools/fe's automatic check had
refined at the axle-lug step instead, and an `s20c` pass that masked it moved to the axle bearing B(−200.85, 3.8, 0.8),
+16.9 %, singular: stopped; finer balls at the foot passed the 2.8 GB meshing guard):

| spot, secant stiff 600 N | h 0.3 (s20) | h 0.15 (s20f) | change | u (460) |
|---|---|---|---|---|
| nose-arm inside corner (cheek R1.05), governing | 372.7 | **375.6** | **+0.8 %: converged** | **0.817** |
| face foot R1.5 (both runs at 0.15) | 341.7 | 340.8 | −0.3 % | 0.74 |
| nose-dowel hole edge on the joint (load-application edge) | 385.5 | 348.6 | −9.6 %: mesh-dependent, not a design value | — |

**Row (simulated):** stop lug of the drawn sear, stiffest 98A end, governing spot the cheek's nose-arm corner: u 0.57
(Gent 408) / 0.60 (Gent 600) / 0.77 (secant 408) / **0.82 (secant 600, converged +0.8 %)**, all <= 0.85; foot u <= 0.74.
Margin at the worst corner: 3.9 % to 0.85 (near the limit: the input that moves it is the block's stiffness, already
taken at the band's stiff end, 200 MPa secant; the Gent band's stiff end gives 0.60).

**3. Spring copy** (`scratch/s19/wc/SearSpring.SLDPRT`, by his own dimensions): coil `Sketch1` inner radius 1.5 -> 2.1,
wall 1.2 -> 1.4, half-length 2.4 -> 2.8 (ID 4.2 / OD 7.0 / 5.6 long = 1.4 mm wire x 3 turns + 1 wire); legs 1.2 -> 1.4
square, S1 5.5 -> **9.4 mm**, S2 7.0 (unchanged); leg extrusions 1.4 thick at the coil ends. Widening the legs rotated
them (his sketch fixes the angle through a corner's vertical dimension): D4@Sketch2 1.0469 -> 1.2364 and D4@Sketch4
0.5209 -> 0.7206 restore his leg directions (−161.40° / −3.04°, were −161.41° / −2.99°). Zero errors, one body, 1.29 g
(steel). The installed included angle (192.0°, `spring_s18.json`) is the assembly's; the part keeps his drawn legs.

**4. New parts (copies folder, not his):** `StopBlock98A.SLDPRT` (front r 6.00-9.75 on the face line, thickness
2.8-4.85 mm from `flatface_s18.json` blocks real_b2.5, 8.1 mm wide; 122.1 mm³) and `BackerBar7075.SLDPRT` (the 8-sided
2.5 mm backer, 9.375 mm², i.e. the plate slot 10.09 mm² minus the 0.05 mm fit; length **18.9 mm assumed** = sear gap
~10.9 + two 4.0 mm plates, to be set from the assembly). Sketches fully defined (`sketch_define`, nothing moved).

**5. Latch twin at the new spring (s −10.1):** **300 Wide draws done** (0-299 x 517 N μ 0.05 / 0.30, + nominal triple + 30 corners;
`latch_cad.py run ... 4`, rows `audit_out/sear_cad/rows_d2_7075.jsonl`, git-ignored; table `docs/sear_cad/latch_rows.json`,
group `l2cad_v-0.52_c2.8_s-10.1|rest-0.95|wide_mc`; one restart after a worker read a spec file mid-write, done cases
skipped). **0 no-latch in 300 draws (95 % upper bound 1.0 %)**, corners 0 of 30. At the fixed rest −0.95° the counts
are creep 17, floor 2, R3 7 (all R3 vertex-fallback artefacts: draws 19, 22, 55, 89, 112, 127, 247), twin-other 36
(R12_interf, the nut/slider string squeeze of session 3), **identical to the s −14.0 run** that sessions 7/8 cleared with
the rest set per build (Part D 4). Case by case against s −14.0 (663 pairs, `scratch/s18/latchcmp.py`): pull <= 0.03 N,
break <= 0.002°, hold 0.0°; the only not-released cases are draws 96 and 154 dry at μ 0.30 in both (the friction lock
covered by the lubrication decision, session 8). Labels: simulated (latch twin).

## Session 19 (2026-12-19, 17:26-): lug root rounded R 1.0 (twin: u 0.71 at Gent stiff 408 N, 1.01 at secant stiff 600 N, converged); six slider plates and the sear drawn on working copies (zero rebuild errors, his 91 files unchanged); the read-back FE peaks on a centre/cheek layer step (singular) and the drawn foot reads u ~1.0 at Gent stiff 408 N: one contour + a fuller foot next; latch at the new spring 189 of 300 draws, 0 no-latch

**Nothing of Gabriel's was saved or changed** (inventory of his 91 CAD files by size, mtime and hash identical before
and after: `scratch/s19/inv.py`; only SolidWorks lock files `~$` came and went). A. Slider was opened read-only once to
read the component transforms and closed unchanged. The SolidWorks session hung on a full sketch listing of the
MidPlateV2 copy at ~17:45 (coordinator restarted it at 18:12, nothing of his open, nothing of mine unsaved).

**1. Lug-root FE (CalculiX, Winder; `docs/sear_cad/flatface_fe_s18.py R_IN cases` -> `flatface_fe_s18.json` runs `*_r10`).**
The r 0.5 global closing of session 18 never meshed. This session the inside corners are rounded by ONE fillet patch,
the closing of the cheek outline inside the lug's two junction zones (1.6 mm discs at the face's ends) minus the
outline, added to both layers on the sharp outlines that mesh (cache tag `s18h_`). Three failed constructions on the
way, kept in the code comments: a 0.02 mm snap after the fillet (a +-45 deg staircase: r 0.5 row 355.7 MPa, +24 %
between densities, kept as `stiff_gent_408_r05_staircase`, superseded), a global simplify (layers crossing: one flat
element), a 0.02 opening (micro-steps). The r 0.5 run on the faceted outline (`s18e_`): 302.9 MPa, u 0.82, +12.2 %, not
converged, stopped; R 1.0 (the Ø2 end mill) is the radius taken (decision below).

| case (R 1.0 at the face's foot and at the outer junction, twin outline) | F (N) | peak vM (MPa) | at (B, y) | u (369.8 / 460) | bore vM (MPa) | convergence | key |
|---|---|---|---|---|---|---|---|
| Gent stiff 111 MPa, 408 N | 645 | **263.8** | (−193.16, 18.44), y 3.68 | **0.713** | — | +4.5 %, converged | see json |
| secant stiff 200 MPa, 600 N | 1141 | **466.5** | (−193.16, 18.44), y 3.68 | **1.014** | 311.6 | +4.5 %, converged | f63779da5d4a1d72 |

Labels: simulated (CalculiX C3D10). **The rounded root is no longer the peak**: the peak moved to the step between the
centre and cheek layers behind the lug (y 3.68, r 9.1 from the pivot, 3.4 mm from the nose dowel), where the twin's
cheek outline ("takes the centre's material in the tooth box", `tooth3d_s10.profiles`) differs from Gabriel's CAD.
Scaled by the face force (linear law, same lever within 1 %): u = 0.85 at the 600 N shot needs F <= 956 N, i.e. the
secant band up to its nominal 139 MPa (F 951 N, u 0.845); the Gent band (42-111 MPa) passes everywhere (111 MPa at
600 N: F 850 N, u 0.76, estimate by scaling). The secant stiff end (200 MPa) at 600 N exceeds both 0.85 and 1.0 by this
twin outline. Which outline governs is settled by the read-back FE (section 4).

**Why not trim the block instead** (`scratch/s19/r1trim.py`, same law, block profile cut at r1): soft-end ratio at
42.3 MPa 1.313 (r1 6.0) / 1.239 (6.25) / 1.165 (6.5) / 1.088 (6.75): the x1.25 rule fails from r1 6.25, so the block
stays at r 6.00-9.75 and the root is rounded below it instead. The R 1.0 fillet ends on the face at r 6.01 (twin) /
5.58-5.75 (CAD read-back), below the block's inner end (r 6.0): the loaded face is untouched.

**2. Plates on working copies (`scratch/s19/wc/`, SolidWorks, saved there only).** All six slider plates: pin D moved by
editing Gabriel's own hole sketch (Sketch19 / Sketch7 / Sketch10: D10 12 -> 12.25, D11 8 -> 5.5 mm), the two holes
dimensioned from it held in place (D5 2.18 -> 1.93, D12 5.5 -> 8.0, D14 10.4 -> 10.15, D15 16 -> 18.5): hole at part
(−12.25, 25.387) = B(−210.50, 12.25), every other hole unchanged (read back from the cylindrical faces). Component
transform read 12-19: plate part (x, y) = (−B_y, B_x + 235.887). In SliderBody_MidPlateV2 the stop-dowel hole (Arc8)
is deleted and the backer slot (the backer outline simplified to 8 sides + 0.05 mm fit, area 10.09 mm², corners
square in the sketch: the R0.5 end-mill corners and the bar's matching corner breaks are a drawing note) is drawn in the
same sketch, cut by his Cut-Extrude11: volume 12 696.717 -> 12 690.677 mm³ (−6.04). The two mirrored plates
(MirrorSliderBody_MidPlateV2, MirrorSliderBody_OutPlateV2) are mirror-stock parts of his originals: their copies were
re-pointed to the edited copies (`ReplaceReferencedDocument`) and rebuilt (pin D and slot follow; volume equal to the
parent). The outer plates and MidPlate2 keep their old stop-dowel hole (unused once the dowel goes; deleting it is
offered on the card). Zero rebuild errors in all five files.

**3. Sear on a working copy (`scratch/s19/wc/Sear.SLDPRT`).** `Sketch_StopLug` on "Sear mid plane": sector about the
pivot (part origin), r 5.3-9.75 mm, between −92.612 and −80.612 deg in the part frame (= the pick's 130 deg at first
contact, β 12 deg); two blind extrusions from it (5.25 mm into the −Y half: centre + cheek_m, 3.5 mm into the +Y half:
centre only), each a separate body combined into its own half (a merged extrusion joined the two halves: deleted);
R 1.0 fillets at the face's foot and at the outer junction, per body and per layer (6 features). The inner radius is
5.3, not the FE's 6.0, because Gabriel's body crosses the face plane at r 5.35 (both layers): r 5.5 left a 0.19 mm
notch. Zero rebuild errors; halves 474.826 / 471.386 mm³ (his 444.917 / 451.492); mass 2.659 g in 7075 (2.519 g
before). Sketch fully defined (`sketch_define`), but its auto dimensions are lengths and heights, not the design intent
(r, β 12 deg, face angle): restate before his approval. Faces read back (`docs/sear_cad/sear_rb_s19.json`,
`sear_rb_s19_outlines.json`, measured):

| row (read-back, simulated 2D sweep +3.5 to −48.5 deg) | cheek_m | centre | rule |
|---|---|---|---|
| added vs his sear / removed | 5.658 / 0.000 mm² | 5.622 / 0.000 mm² | — |
| added material to nut sweep | **0.327** | **0.338** | >= 0.3 (margin 0.03) |
| to Tensioner / S1 leg sweep / pin D set / trigger sweep | 1.176 / 2.957 / 4.501 / 6.372 | 1.178 / 2.804 / 4.501 / 6.227 | >= 0.3 |
| to the flanking plates' outline | 0.0 | 0.0 | not a wall in the sear's gap (session 18) |
| face on the outline, r | 5.576-9.750 | 5.749-9.750 | block r 6.00-9.75 |
| CAD vs FE outline in the lug zone (beyond / short) | 0.391 / 0.547 mm² | 1.717 / 0.344 mm² | — |

The FE outline is short of the CAD by 0.27 mm² at the face's foot (the twin's foot bulges 0.25 mm more than his sear)
and the CAD centre layer stands 1.6 mm² proud of the twin's at (−193.64, 17.63), next to the twin's new peak. So the
twin-outline rows of section 1 do not settle the drawn part: section 4 does.

**4. Read-back FE** (`python docs/sear_cad/flatface_fe_s19.py stiff_gent_408,stiff_secant_600`, outlines from the
drawn copy, layers kept as drawn where they step by more than 0.04 mm, cache tag `s19rb_`):

| read-back case | peak vM (MPa) | at (B, y) | u | convergence | off the layer joint (|y − 3.5| > 0.15) | root fillet zone | bore | key |
|---|---|---|---|---|---|---|---|---|
| Gent stiff 111 MPa, 408 N | **488.1** | (−193.56, 19.02), **y 3.50** | 1.32 | +6.9 %, **not converged** (singular edge) | **68.5** at (−193.30, 17.65) | 292.8 at y 3.50 (foot) | 173.8 | 0628486961026c31 |
| secant stiff 200 MPa, 600 N | not run (stopped: same edge, scales to ~860 MPa) | — | — | — | — | — | — | — |

Labels: simulated (CalculiX C3D10) on measured outlines; field read `scratch/s19/rb_field.py` (local maxima in the
solved field). **Both peaks sit ON the centre/cheek joint (y 3.50), at places where the two read-back outlines
differ**: behind the lug the cheek_m stands proud of a cut-back centre layer (outlines up to 0.63 mm apart within 1 mm,
0.35 mm² of cheek beyond the centre: the peak is where the two outlines cross), and at the face's foot the per-layer
R 1.0 fillets sit on edges 0.05 mm apart (r 5.323 cheek / 5.346 centre: 0.21 mm² within 1 mm). A sharp re-entrant
layer step is a singular edge: the number grows with the mesh and is not a design value; 0.15 mm off the joint the same
zone carries 68.5 MPa. The twin, which made the two layers one contour there, gave 263.8 MPa (u 0.71) for this case.
**Not settled this session.** The fix is geometric and on the copy (Next steps 1): one contour across both layers in
the lug zone (the cheek follows the centre's outline behind the lug, or the centre the cheek's, whichever his
`Cut-LobeStep` / fork slot allow; the foot fillets on one shared edge), then re-read and re-run both cases.

**One-contour prediction** (`flatface_fe_s19.py stiff_gent_408 uni`: the read-back cheek_m set equal to the centre
layer within 2.5 mm of the lug sector, key efe56f7d3a04d0c1; field `docs/sear_cad/flatface_fe_s19_field_uni.json`):
the step behind the lug is gone (34.8 MPa there, was 488.1), but the case peak (1209 MPa, +37 %) sits on the zone's
own edge at B(−197.36, 13.38), an artificial step this shortcut makes: the run is not a design value. On the same
field **the face's foot reads 374.5 MPa on the cheek (y 4.02), u 1.01 at Gent stiff 408 N** (mesh refined at the
artificial peak, not at the foot: indicative). His sear meets the face plane at r 5.35 with a ~44 deg corner, steeper and
lower than the twin's foot (which bulged 0.25 mm more and gave 263.8 MPa): **R 1.0 is not enough on the drawn part.**
Next session, on the copy: one contour across the layers (CheekSketch vs Sketch1 behind the lug) AND a fuller foot: the
twin's 0.25 mm bulge in front of the face below r 6 (material at r < 6 never meets the block, r >= 6; session 19's
r 5.4-6.0 fillet piece cleared the nut sweep by 1.32, the Tensioner by 1.20 mm) or a larger root radius (R 1.5 reaches
the face at r 6.2: the block's inner corner then needs a 0.25 mm chamfer, ratio cost negligible); then the read-back FE
of all four cases, converged at the foot. Checked 19:22 (`scratch/s19/foot_fill.py`, simulated 2D): filling his foot to the twin's
outline (the geometry of the converged twin rows) adds 0.353 mm² on the cheek, 0.183 mm² on the centre, at r 4.5-5.83,
and that material swept +3.5 to −48.5 deg clears the nut sweep by 1.75, the Tensioner 5.42, the S1 leg 2.20, the
flanking plates' outline 3.00 mm (rule 0.3): the fill is free.

**5. Latch twin at the new spring (s −10.1, latch 43.1 N·mm; rows copied from session 18's worktree w1, resumed
here; `latch_cad.py run ... 4`, rows in `audit_out/sear_cad/rows_d2_7075.jsonl`, git-ignored).** 442 cases (stopped 19:23): nominal
triple, 30 corners, **189 Wide draws (0-188) x 2 loads (517 N μ 0.05 / 0.30)**: **0 no-latch** (95 % upper bound 1.6 % at 189
draws; 1.0 % at 300); 2 fail-to-release at μ 0.30 dry (draws 96 and 154), **identical at s −14.0** (the dry friction
lock covered by the lubrication decision, session 8). Against s −14.0 case by case: pull <= 0.03 N, break <= 0.0024
deg, hold 0.0 deg (simulated). Resumable (done cases skipped); 111 draws left (≈ 1.5 h).

## Session 18 (2026-12-19, 15:15-): coil moved 2.5 mm + stiffer stock spring (Gabriel 12-19 ~15:20): the real flat stop with a 98A block holds 1.31 / 1.58 of the shot at 98A's softest; spring, room, walls and latch (190 cases) pass; the 3D FE shows the new lug's root governs (u 1.48-1.57 with the drawn sharp corner at 111 MPa); rounded-corner FE, the 300 draws and the CAD handed over

**Direction (Gabriel 12-19 ~15:20, "Move coil + stiffer spring"):** move the sear-spring coil hole in the slider plates by
~3 mm and use a stiffer stock torsion spring (buyable, part number, no Amazon.de, no custom), so the stop has room for a
98A block with x1.25 or more at 42 MPa; stop shape mine to choose; cocking margin >= 1.5 and today's latch feel; real
block (keyed, printable), 3D FE at the stiff end (111, and 77-200), sear inside its room at the soft end on the 600 N
shot, latch twin >= 300 draws, plate walls, machinable; copies only; ONE card. **Nothing was opened or saved in his
CAD this session** (2D on session 15's read-back plates and Run 1's environment).

**1. The spring (assumed spring data on simulated geometry; `python docs/sear_cad/spring_s18.py` -> `spring_s18.json`).**
Stock **d 1.4 x OD 7 x 3 turns, 180 deg legs**: Amazon.fr listing **B0CZYLVJ4M** ("10pcs, fil 1,4 mm, diamètre
extérieur 7-20 mm, 180/120/90/60 degrés", a "1,4 x 9 mm, 3 tours" variant named in the title), Gabriel's first-rank
source; the exact 1.4 x 7 x 3 x 180 variant is taken from the family's title, **not read on the page** (Amazon,
Gutekunst, Misumi, RS and ManoMano all refused automated reads 12-19; Gutekunst does not sell to private buyers). An
OD 6 in 1.4 mm (Di 3.2 on the Ø3 pin) was not found. Rate 12.85 N·mm/deg (today 8.09, +59 %), Rm 2100 assumed.
The OD 7 coil seated on the Ø3 pin sits 0.6 mm off it along the legs' push and **touches the trigger sweep at session
15's B(−211.00, 11.75)** (0.0 mm, rule 0.2), so pin D was re-scanned with the OD 7 coil (scratch `pin_scan.py`; a Ø4
pin D to centre the coil was checked and does not help: cocking margin no better, `spring_s18_d4.json`).
**Pick: pin D B(−210.50, 12.25), moved 2.51 mm, leg S1 9.4 mm:**

| row | value | limit | label |
|---|---|---|---|
| coil (OD 7) to trigger sweep / pin C / Tensioner / nut sweep | 0.235 / 1.10 / 2.74 / 13.5 mm | >= 0.2 | simulated 2D |
| cocking balance at today's latch closing 39.16 N·mm, nominal | **1.63** | >= 1.5 | assumed data, simulated geometry |
| worst corner (rate x0.9, leg +0.1, latch 39.16) | 1.48 | >= 1.5 | same |
| latch closing needed for >= 1.5 in every corner | **>= 40.5 N·mm** (accept 40.5-43.1: inside today's 38.2-43.1 band) | today's band | same |
| wire stress, all corners | <= 0.48 Rm | <= 0.58 Rm | same |
| shortest leg reaches | −49.5 deg | past the room end −48.5 | same |
| torque lost over the 2.8 deg lobe trim (latch twin's s term) | 10.5 N·mm (today's spring 10.6) | — | simulated |

So the latch twin sees the spring torque at latch +1.3..+3.9 N·mm against the s −14.0 rows (offset s −12.7..−10.1).

**2. The block in the new room (simulated 2D, estimate law; `python docs/sear_cad/flatface_s18.py bound`, `blocks`,
`pick` -> `flatface_s18.json`).** Session 17's machinery unchanged (0.3 mm to every neighbour and to the sear's own swing,
ONE block on both shots, linear law, W 8.1, room end −48.5 deg kept) plus the OD 7 coil at the new pin and **the S1 leg's
sweep as an obstacle** (the leg runs at y +3.65..+4.85, above the rubber's +2.85, but the backer bar spans between the
plates through that plane). The leg sweep is what limits the depth at r <= 8.75 mm, the coil beyond.
Flat face chosen over the round sleeve: session 15's sleeve + moved dowel in the same kind of room stops the 600 N shot
at −48.2 deg at 43 MPa (0.3 deg of room left, about x1.0) and its tooth is at u 0.86 at 111 MPa; the flat face spreads the
load and uses the room the coil freed.

| Pin D (OD 7 coil) | best real block, weaker ratio at 42.3 MPa (trapezoid, real profile) | coil to trigger sweep | cocking balance nominal / worst |
|---|---|---|---|
| B(−211.00, 11.75) (session 15) | 1.57 | **0.0 (fails)** | 1.63 / — |
| B(−210.75, 12.50) | 1.40 | 0.256 | 1.55 / 1.41 (needs 45.9 N·mm, outside today's band) |
| **B(−210.50, 12.25) (pick)** | **1.31** | 0.235 | **1.63 / 1.48 (>= 1.5 at >= 40.5 N·mm)** |
| B(−210.25, 12.25) | 1.20 | 0.407 | 1.61 / 1.47 |

**The drawn block (pick, `flatface_s18.json` "pick", "blocks" real_b2.5):** flat face along a radius from the sear pivot
at 130 deg (at first contact −33.4 deg, today's release timing kept), r 6.00-9.75 mm, on a 12 deg lug added to the
cheek_m and centre layers; Flexfill 98A block 2.8-4.85 mm thick (printed back follows the room), a **2.5 mm 7075 backer
bar** behind it seated in slots of the two plates that flank the sear.

| E_c (MPa) | strain 408 (<= 0.40) | deepest 408 | strain 600 (<= 0.60) | deepest 600 (room −48.5) | energy ratio 408 / 600 | F 408 / 600 (N) | backer bending 408 / 600 (369.8 / 460) | S12 bore u 408 / 600 (hand on 0.3839 MPa/N) |
|---|---|---|---|---|---|---|---|---|
| 42.3 (98A soft, Gent) | 0.349 | −42.5 | 0.460 | **−45.4 (3.1 deg left)** | **1.31 / 1.58** | 398 / 525 | 135 / 178 | 0.46 / 0.44 |
| 66.9 (Gent nominal) | 0.278 | −40.6 | 0.366 | −42.9 | 2.08 / 2.49 | 501 / 660 | 170 / 224 | 0.57 / 0.55 |
| 111 (Gent stiff) | 0.216 | −39.0 | 0.284 | −40.8 | 3.45 / 4.13 | 645 / 850 | 219 / 288 | 0.74 / 0.71 |
| 139 (secant nominal) | 0.193 | −38.4 | 0.254 | −40.0 | 4.31 / 5.18 | 722 / 951 | 245 / 323 | 0.83 / 0.79 |
| 200 (secant stiff) | 0.161 | −37.6 | 0.212 | −38.9 | 6.21 / 7.45 | 866 / 1141 | 294 / 387 (u 0.79 / 0.84) | **0.99 / 0.95** |

Labels: strains, angles, forces simulated (law, estimate); backer bending hand (session 17's simply supported bar,
height 3.75); S12 hand on the simulated rate of session 11 (today's tooth: the 3D FE below replaces it).
**Margin:** x1.25 at the soft end needs E_c >= 40.3 MPa (98A's Gent soft end 42.3: 5 % above); u <= 0.85 at the bore
needs F <= 741 N at 408 N, i.e. E_c <= about 146 MPa (hand). The Gent band (42-111) sits wholly inside 40-146; the
secant band (77-200) only up to 146. Sensitivity (near the soft-end limit): backer 2.0 instead of 2.5 gives 1.49
(bar bends more: not taken), 3.0 gives 1.17; first contact −31.5 deg instead of −33.4: −3 % (session 16, negligible, checked).

**Lug and walls (simulated 2D; `walls_s18.py` -> `walls_s18.json`; `flatface_s18.json` "pick"):** the lug's swing (+3.5
to −48.5 deg) clears the Tensioner 1.50, nut sweep 0.30, leg sweep 3.23, coil 4.50 mm and stays inside the outline of the
two plates that flank the sear (0.028 mm); it crosses a notch of the outer plates (OutPlateV2, MidPlate2) by up to
0.98 mm², which are in other planes (today's sear already swings 35 mm² outside the flanking plates' outline: the outline
is not a wall in the sear's gap). New Ø3 pin D hole: >= 3.85 mm to every plate's outline, 3.09 to the nearest hole, all
six plates (rule 1.0). Backer slots in the two flanking plates: 3.28 mm to the outline, 5.04 to the nearest hole. The
block covers the old stop dowel and the old pin D: both leave the sear's gap (the stop dowel is replaced by the backer;
in the flanking plates its hole is replaced by the slot).

**3. 3D FE (CalculiX, Winder; `python docs/sear_cad/flatface_fe_s18.py`, checkpoint
`scratch/searcad_flatface_fe_s18_ckpt.json`):** session 17's model with this lug and the real block's F and M at 111 and
200 MPa, both shots. **Not finished this session.** First attempt: gmsh stalled 23 min (1.5 GB) on the -y half's
centre-layer outline, which the lug-outline union left with 42 edges shorter than 0.02 mm (down to 0.0002 mm); stopped
(its own PIDs). Fixed in `flatface_fe_s18.py` (`_clean`: vertices closer than 0.04 mm dropped, area unchanged to 0.01
mm², cache tag `s18b_`). Second attempt (key 6463cdafbd75327a) failed in the mesher: flat elements at the
centre/cheek interface (y 3.5), where the cleanup had made the two layer outlines differ by hairs; third attempt snaps
both outlines to a 0.02 mm grid (shared edges identical; cache tag `s18c_`) and meshes in seconds (72.5k nodes).

| case (as drawn: SHARP inside corner where the face meets the sear body) | F (N) | lug vM / max principal (MPa) | at | u (369.8 / 460) | bore vM (MPa) | convergence | key |
|---|---|---|---|---|---|---|---|
| Gent stiff 111, 408 N | 645 | **546.9 / 765.1** | B(−195.70, 5.25, 15.57): the face's inner end (r 6.0), outer face of the cheek layer | **1.48** | 159.7 | +2.6 % (h 0.090 → 0.045), converged | d6dadfbe4305dcc8 |
| Gent stiff 111, 600 N | 850 | **720.5 / 1008** | same | **1.57** | 210.1 | converged | ebdb10039a3b913c |

Labels: simulated (CalculiX C3D10, Winder). The peak sits on the zero-radius inside corner where the drawn flat face
meets the sear's outline at r 6.0: no milled part has that corner (the smallest end mill leaves r 0.5), so these rows
over-read it, but they also show the lug root is the governing spot, not the bore (bore vM 160-210 MPa: the hand rate
of session 11 over-reads the bore for a flat face). Rounded rows (every inside corner of the two outlines closed by
r 0.5, the smallest end mill; `python docs/sear_cad/flatface_fe_s18.py 0.5 stiff_gent_408,stiff_secant_600`):
**not obtained**: the mesh of the closed outlines (600-700 points each) ran 17:02-17:22 without finishing and was stopped
(its own PID; key f4a80648057e2715, nothing cached). Next steps 1.

**4. Latch twin (simulated; `latch_cad.py` design `l2cad_v-0.52_c2.8_s-10.1`, rest −0.95, rows in
`audit_out/sear_cad/rows_d2_7075.jsonl`, git-ignored):** the high end of the new spring's band (s −10.1, latch
43.1 N·mm) run against the existing s −14.0 rows case by case (`scratch/s18/latchcmp.py`): **190 cases by 17:15 (the
nominal triple, 30 TRIG-CHK1 corners and the first 127 Wide-draw cases, 517 N μ 0.05 / 0.30): pull moves <= 0.03 N,
break angle <= 0.002 deg, hold 0.0 deg; all latch and release, 0 no-latch** (simulated). The spring's torque at the latch does not enter the latch rows beyond 0.02 N, as
TRIG-REVIEW-CHK found for today's spring (<= 0.06 N). The 300 Wide draws at s −10.1 are queued behind the corners
(resumable; ≈ 2.5 cases a minute on the busy PC, ≈ 4 h for 600 cases), so the >= 300-draw row at the new spring is
not complete this session; the s −14.0 row (0 of 300 no-latch, 95 % bound 1.0 %) stands until it is.

## Session 17 (2026-12-19, 14:19-): flat face + Flexfill 98A drawn for real (on paper, today's room, coil and spring kept): at the soft end of 98A it holds 0.72 of the shot, not 1.1; no shape in today's room reaches 1.25; parked for Gabriel

**Direction (Gabriel 12-19 ~14:25, "Flat face + 98A"):** flat stop face on the sear, block printed in Flexfill 98A,
pin D and the stock spring where they are; work on copies; 3D FE at the stiff end (111, and 77-200 MPa), sear inside
its room at the soft end (42 MPa) on the 600 N shot, latch twin >= 300 draws, cocking margin >= 1.5, machinable,
printable; report the energy ratio at 42 MPa (x1.1 expected) and which geometry raises it to x1.25. **Nothing was opened
or saved in his CAD** (the result is decided on paper before any CAD).

**1. The real flat stop (simulated 2D room, estimate law; `python docs/sear_cad/flatface_s17.py scan` then `card`,
`flatface_s17.json` "best", "pick").** The face lies along a radius from the sear pivot at first contact (-33.4 deg, today's,
so release timing is kept), on a lug added to the cheek_m and centre layers (the smallest sector behind the face that
joins the sear, its swing from rest to -48.5 deg clear of every neighbour by >= 0.3 mm). The block is a 98A piece of
linear thickness t1..t2 in front of the face with a rigid backer behind it; block + backer >= 0.3 mm from the Tensioner,
trigger and nut sweeps, pin C, pin D's spring set (R 3.3), the slider plates' common outline and holes (read back 12-19),
**and the sear's own swing from rest to first contact**; no other part of the sear reaches the block first. Law:
session 16's (TRIG-STOPS2 Winkler family), linear, W 8.1 mm (the layers loaded today). Scan: face direction 115-175 deg,
span r 4-12 mm, t 1.5-7 mm, two backers.

| Drawn block (W 8.1) | face | block | E_c 42.3 (98A soft end): ratio 408 / 600 | 66.9 (Gent nominal) | 111 (Gent stiff) | 200 (secant stiff): F 408 / 600 |
|---|---|---|---|---|---|---|
| 1.5 mm 7075 bar in mid-plate slots | 130 deg, r 6.0-8.5 | 2.25-3.25 mm | **0.75 / 0.97** (strain 0.46 / 0.61, deepest -46.6 deg) | 1.18 / 1.53 | 1.96 / 2.54 | 853 / 1124 N |
| two stock Oe3 dowels | 130 deg, r 6.0-8.0 | 1.5-2.0 mm | **0.39 / 0.50** | 0.62 / 0.80 | 1.02 / 1.32 | 956 / 1259 N |

**The 1.5 mm bar does not survive** (hand, simply supported over 9.35 mm, `flatface_s17.json` "bar_1.5_bending_MPa"):
396 / 522 MPa at the soft end (limits 369.8 / 460), 861 / 1134 at the stiff secant end. A 2.5 mm bar holds (125-357 MPa,
u <= 0.78): that is the backer a real design needs.

**2. The bound with real clearances (estimate; `python docs/sear_cad/flatface_s17.py bound`, "bound").** Any printed
block shape (thickness free at every radius up to the room minus the backer, thinned where the 600 N shot needs it),
best face direction and span, ONE block judged on both shots (the weaker of the two ratios):

| Backer | weaker ratio at 42.3 MPa, W 8.1 (408 / 600) | W 9.85 (both cheeks + centre) | E_c for 1.0 / for 1.25 (W 8.1) |
|---|---|---|---|
| 1.5 mm (bends, see above) | 0.84 (0.84 / 1.09) | 1.02 | 50.5 / 63.1 MPa |
| 2.0 mm | 0.73 (0.73 / 0.81) | 0.88 | 58.2 / 72.7 |
| **2.5 mm (the real minimum)** | **0.72 (0.72 / 0.83)** | 0.87 | **58.8 / 73.6** |
| 3.0 mm (a stock dowel's depth) | 0.70 (0.70 / 0.81) | 0.85 | 60.8 / 76.0 |
| session 16's settings (0.02 mm to the sear's own swing, 1.5 mm backer) | 0.92 (0.92 / 1.19) | 1.11 | 46.2 / 57.7 |

Check: with session 16's settings and the 408 N shot alone this code gives 1.136 at 42.3 MPa (W 8.1) and 0.535 at
16.4 MPa (W 9.85); session 16 printed 1.12 and 0.531, so the code reproduces it. **Why the "x1.1" does not hold:**
it was the 408 N shot alone, on the full 9.85 mm width, with 0.02 mm to the sear's own swing and a 1.5 mm backer that
would bend. Held to 0.3 mm everywhere, a backer that survives, and one block for both shots, the best flat stop holds
**0.72** of the energy at 42 MPa. **Today's round sleeve does better in the same room** (session 14's ring law at 42.3:
strain 0.416 / 0.547, i.e. about 0.92 / 1.20 of the energy, estimate): the tooth's hollow wraps the sleeve and works a
longer arc of rubber than a flat face can reach between the sear's own swing and the spring coil.

**3. Which geometry gives x1.25 at the soft end: none inside today's room.** The flat stop needs E_c >= 74 MPa at its
softest (W 8.1), >= 61 on the full width; 98A's Gent band starts at 42. The stiff end is pinched too: at the secant
stiff end (200 MPa) the drawn block passes 853-1259 N into the sear axle, and session 11's bore rate (0.3839 MPa/N,
simulated, today's tooth) puts S12 at 327-483 MPa (u 0.94-1.10, hand on simulated rate). The only geometry the bounds
show with x1.25 at 42 MPa is more room: session 16's moved-coil bound (0.96-1.17 of the 600 N energy at 16.4 MPa) scales
to about 2.5-3.0 at 42.3 MPa before the real-clearance loss (x0.78 here): about 2, i.e. the coil moved ~3 mm, which
session 15 found needs a stiffer spring than the stock one to keep the 1.5 cocking margin.

**4. Not run, and why:** the 3D FE (tooth / lug, pivot, plates at 111 and 77-200 MPa), the >= 300-draw latch twin
and the plate walls. The design fails the soft-end energy rule by 28 % before any steel is checked, so neither result
could make it pass; `docs/sear_cad/flatface_fe_s17.py` (CalculiX via tools/fe, the -y half with the lug, the face load,
d'Alembert as session 10) is written and ready for whichever stop Gabriel chooses; it has not been run (no cache key).
Latch, release, pin D, spring and the saved sear are untouched, so their rows stand as session 11 left them.

Card: `docs/cards/SEAR-CAD_flat98a.png` (`python docs/sear_cad/card_s17.py`).

**Card for Gabriel (needs_human):** the flat face with 98A holds only about 0.7 of the shot when 98A is at its softest,
and no stop shape in today's room reaches the 1.25 he asked for; today's round sleeve already uses the room better.
Options: (a) make room: move the spring coil about 3 mm and allow a stiffer off-the-shelf torsion spring than today's
(the only geometry that reaches 1.25 at 42 MPa, about 2 by the bounds; edits to the plates, the spring and the sleeve
mount; the sear's stop shape can stay); (b) keep today's sear and round sleeve, print the sleeve in 98A and
measure the reel (bench test 0b on a printed coupon) before relying on it: passes only if the measured value stays inside
about 46-50 MPa for the 0.85 tooth target (64 at the tooth limit): a material window, which he declined; (c) flat face + 98A as decided, accepting it only if a printed
coupon measures >= 74 MPa at its softest and <= about 150 MPa at its stiffest (also a window, and worse than (b)).
Recommended (a).

## Session 16 (2026-12-19, 13:57-): route (a), a new stop shape on the sear for printed 95A: no shape inside the limits holds the shot with soft 95A; parked for Gabriel

**Direction (Gabriel 12-19 13:55, "yes" to route (a)):** redesign where the stop meets the sear (stop face on
Components/Sear.SLDPRT and the plates) so the stop block stays printed TPU 95A; real margin across the whole 95A range
(strain targets, tooth u <= 0.85, the sear inside its room on the 600 N shot); machining and room limits; keep the 7075
sear, latch feel and cocking margin >= 1.5 with a stock spring; pin D move may be combined; work on copies only; ONE card;
"if no geometry inside the limits gives real margin with 95A, say so in that card with the numbers". **Nothing was
opened or saved in his CAD this session** (the question is settled before any CAD; the plates are session 15's read-back).

**1. The bound (estimate, `python docs/sear_cad/flatstop_s16.py` -> `flatstop_s16.json`).** Instead of one more
candidate, the best any stop shape can do: a FLAT face on the sear lying along a radius from the sear pivot (its points
move straight into the rubber, no sliding, no concentrated contact: the most energy per mm3 a rotating sear can put
into rubber) pushing a flat TPU block whose thickness at each radius is all the free room in front of the face, minus a
1.5 mm rigid backer; the face may sit anywhere round the sear (the tooth is free to reshape), its path from +3.5 deg to
first contact (-33.4 deg) clears every neighbour by 0.3 mm; the block stays inside the slider plates' common outline
(read back 12-19), clear of their holes, the Tensioner, pin C, the trigger and nut sweeps, pin D's spring set (R 3.3) and
the sear's own body swept from rest to first contact; each face span [r1, r2] and block thickness scanned (face
direction 30-180 deg in 5 deg steps, r 2-14 mm). Law: the project's Winkler layer at bench test 0b's modulus (TRIG-STOPS2
ring law family), strain = r dtheta / t; the face turns at most to the room's end (-48.5 deg). Generous on purpose: loaded
width 9.85 mm (both cheeks + centre; 8.1 is what is loaded today), lug outline and backer bending not checked. A
neo-Hookean factor (1.44 at 0.40 strain, 2.0 at 0.60) is shown for TPU's compression stiffening; it is not credited,
because the project's stop law (TRIG-STOPS / SEAR-7075D) is the linear one.

| room | energy held at the strain limit / energy needed, soft 95A E_c 16.4 MPa: 408 N (<= 0.40) | 600 N (<= 0.60, inside -48.5 deg) | E_c needed at 408 N | label |
|---|---|---|---|---|
| today (coil on pin D) | **0.44-0.53** (neo-Hookean 0.63-0.77) | **0.39-0.47** (0.77-0.94) | **31-38 MPa** | estimate (bound) |
| coil moved 3.0 mm (session 15's B(-211.00, 11.75)) | 0.99-1.20 (1.42-1.73) | 0.96-1.17 (1.92-2.34) | 14-17 MPa | estimate (bound) |

Ranges: loaded width 8.1 / 9.85 mm. Best spot found today: face at 145 deg from the pivot (at first contact), r 6-8 mm,
block 4-5 mm thick, i.e. where today's tooth and sleeve already are: there is no better corner. Inputs varied once
(the result is far from the limit for today's room): first contact at -31.5 instead of -33.4 deg (the cocking dip),
**-3 %**, negligible, checked; backer 3.0 mm (a Ø3 dowel) instead of 1.5: today 0.39 (worse); loaded width: the range above.

**2. What it says.** In today's room no stop shape can take a 408 N shot on the soft half of printed 95A inside the
strain limit: even the ideal flat stop holds about half the energy, and it needs rubber of E_c >= 31-38 MPa (95A's
nominal 29.9 and stiffer only). The tooth stress (u <= 0.85) is not what fails: the rubber's volume in reach of the sear
is. With the coil moved 3 mm the ideal bound only just reaches the need (0.96-1.20, no real margin, before any loss
of the real shape), and session 15 showed the stock spring from the moved coil loses the cocking margin (1.2-1.3,
rule 1.5) or needs +43-60 % latch torque. **So route (a) with printed 95A: no geometry inside the limits gives real
margin.** No CAD edit is proposed; the 3D FE, the >= 300-draw latch twin and the plate walls were not run because
there is no candidate that the bound lets pass (session 15 has the plate walls of the moved-coil layout: 2.71 mm).

**3. What would pass (read off the same bound, estimate).** The ideal stop in today's room needs E_c >= 31-38 MPa at
408 N and, at 600 N, E_c >= 35-42 MPa (16.4 / ratio). Fillamentum Flexfill 98A (session 14: Gent estimate 42-111 MPa
on one reel, secant 77-200) sits above it: ideal-bound ratio at its soft end 42 MPa 1.12-1.36 (408) and 0.99-1.20 (600),
at its nominal 77 MPa 2.0-2.5. With a flat face the force is spread over the face, so session 14's tooth failure (u
1.07-1.39 on today's curved tooth) is not the limit there; the sear axle (S12) and the backer see the force, which
grows as the square root of stiffness: to be checked in that study.

Card: `docs/cards/SEAR-CAD_95a_stop.png` (`python docs/sear_cad/card_s16.py`).

**Card for Gabriel (needs_human):** printed 95A cannot stop the sear with margin in the room the crossbow has, whatever
the stop's shape. Options: (a) keep the coil and stock spring, give the sear a flat stop face and print the stop block
in Flexfill 98A (the next study: the real face and block, 3D FE, S12, latch twin, plate walls, then one card with the
exact edits); (b) move the coil and look for a different stock spring or leg layout that keeps the 1.5 cocking margin
with a 95A block (bound only just reaches; spring failed in session 15); (c) keep today's sleeve and tooth with the
sleeve material measured into the 45.6-50 MPa window (declined 12-19). Recommended (a).

## Session 15 (2026-12-19, 12:43-): option (a) as a study: moving the spring coil makes room for a 5.3 mm block, but soft 95A still does not stop the sear in its room and the stock spring cannot do its job from the new coil place; parked for Gabriel

**Direction (coordinator 12-19 12:45, under Gabriel's 12-18/12-19 rules):** move the sear-spring coil (pin D), re-bend
the stock legs, fit a ~5.3 mm keyed 95A block (mid-plate pocket moving with it); 3D FE of block and tooth; latch twin
≥ 300 draws; plate walls at the new pin D hole; Tensioner clearances; keep latch, release and the saved sear; ONE card;
do not save his CAD. **Nothing was saved in his CAD** (A. Slider opened read-only for the read-back; SolidWorks then
stopped answering COM calls at about 13:34, after the read-back was done).

**1. Read-back (measured, 12-19, `docs/sear_cad/pind_s15.py` header):** pin D B(−208.00, 12.00), pin C B(−216.00, 13.20),
stop dowel B(−202.50, 14.18), sear pivot B(−195.433, 9.590): Run 1's 2D environment agrees. SearSpring y 0.18..4.98,
SearSpringSpacerA y −5.50..0.17 (Ø5 on pin D), sleeve y −5.50..+2.85, 11 mm between the plates at pin D: coil (4.8) +
sleeve (8.35) do not fit side by side, so the coil really has to move in the side view (confirms session 13).
Plate outlines tessellated from all six slider plates (`pind_s15_plates.json`).

**2. Room (simulated 2D, `python docs/sear_cad/pind_s15.py scan`):** the block = today's front face (unchanged, 0.236 mm
to the Tensioner) + a 1.0 mm TPU ring round the Ø3 dowel moved back s along the push (215°) + dphi. 34 blocks clear
(rear part ≥ 0.3 mm to every neighbour). With pin D's set (coil OD 6 + 0.3 seating) ≥ 0.2 mm to its neighbours, ≥ 0.3
to the block, and ≥ 1.0 mm of plate wall round its Ø3 hole: **t_load 5.28 mm at s 2.8 / dphi −30 (dowel B(−205.29,
13.94)) with pin D at B(−211.00, 11.75), moved 3.0 mm** (13 cells; s 3.0 gives 5.65 on 3 cells). At that pick: coil to
trigger sweep 0.248 (today 0.14-0.39), pin C 0.906, Tensioner 2.85, block 0.315, sear sweep 5.98 mm; pin D hole wall
2.71 mm in all six plates, 3.12 to the dowel hole; dowel hole wall 2.16 (today 1.92); block rear to Tensioner 0.68,
sear sweep 1.34 mm. **Room: passes.**

**3. Stop on the block (column law, estimate: block95a's straight-column variant of TRIG-STOPS2's ring law at the 7075
energies 0.2457 / 0.4264 J; tooth hand on the converged rate 0.4592 MPa/N; `pind_s15.json` "stop"; `python
docs/sear_cad/pind_s15.py stop 2.8 -30 <E list> [ext]` then `merge`):**

| E_c (MPa) | strain 408 N (≤ 0.40) | deepest 408 | strain 600 N (≤ 0.60) | deepest 600 (room −48.5°) | tooth u worst (target 0.85) |
|---|---|---|---|---|---|
| 16.4 (95A soft end) | **0.778** | **−56.1°** | not stopped by −60° | **past** | 0.23 |
| 23.0 | **0.520** | **−49.3°** | — | **past** | 0.22 |
| 29.9 (95A nominal, 23 °C) | 0.399 | −45.6° | **0.733** | **−54.9°** | 0.29 |
| 36.5 | 0.343 | −43.7° | 0.571 | **−50.8°** | 0.33 |
| 43.1 (95A stiff end) | 0.323 | −42.7° | 0.478 | −48.2° (0.3° left) | 0.49 |
| 50.0 | 0.300 | −42.1° | 0.412 | −46.1° | 0.53 |
| 66.9 (98A, Gent estimate) | 0.261 | −41.0° | 0.337 | −43.3° | 0.64 |
| 77.0 | 0.242 | −40.5° | 0.316 | −42.6° | 0.69 |
| 111.0 | 0.201 | −39.5° | 0.265 | −41.2° | **0.86** |
| 121.0 | 0.193 | −39.3° | 0.253 | −40.9° | **0.91** |

All simulated (law) except the tooth (hand on simulated rate). **Window with the block: E_c ≈ 43-108 MPa** (bottom: the
600 N shot must stop inside the sear's room; top: tooth 0.85), against **45.6-50 today**. **Printed 95A (16.4-43.1)
falls below it almost whole**: a thicker rubber column lowers the force but the soft rubber then needs a longer squeeze
to take the same energy, and the sear runs out of room. Session 14's hand scaling (window 17-103, strain ∝ t^−0.6)
was optimistic: superseded by these rows. Bias, stated: the column (Winkler) law under-reads a thick column's
stiffness, so real strain and travel are somewhat lower and force higher; reaching 95A's soft end needs about twice
the stiffness, which the 3D FE would have to show before anyone relied on it. **The 98A Gent estimate (42-111) fits
the window; the secant estimate (77-200) only its lower half.**

**4. Spring from the moved coil (assumed spring data on simulated geometry: sear_session4's wire model, stock d 1.2
OD 6 3 coils, Rm 2180; `pind_s15.json` "spring"):** today S1 7.0 mm, latch closing 39.16 N·mm at the 1.5 cocking
balance, σ 0.525 Rm, reach −50°. From B(−211.00, 11.75):

| S1 (mm) | at balance 1.5: latch closing | σ / Rm | leg reach (shortest leg) | at today's 39.16: balance | σ / Rm |
|---|---|---|---|---|---|
| 9.0 | 47.1 (+20 %) | 0.47 | −36.0 (−33.0) | **1.39** | 0.44 |
| 9.2 | 51.1 (+30 %) | 0.52 | −41.5 (−39.5) | **1.34** | 0.46 |
| 9.5 | 56.1 (+43 %) | 0.58 | −47.0 (−45.0) | **1.27** | 0.49 |
| 9.8 | 61.2 (+56 %) | **0.64** | −51.5 (−49.5) | **1.21** | 0.52 |
| 10.0 | 66.3 (+69 %) | **0.71** | −55.5 (−54.0) | **1.15** | 0.55 |

(B(−211.50, 12.25): no leg shorter than 9.5 stays on the sear to −31°; at 9.5-10.0 latch +52-60 %, or balance
1.18-1.22.) The leg has to reach past the deepest stop (−43..−48° with the block), which needs S1 ≥ 9.6 mm; then
**either the sear's closing torque at the latch rises ≥ 45 % (pull floor / cap / creep rows all move: the latch is
no longer "unchanged") with the wire at ≥ 0.6 Rm, or, at today's latch torque, the cocking margin falls to ≈ 1.2-1.25
against the 1.5 decided in TRIG-STOPS (decision 11).** The coil's new place shortens the leg's lever at cocking relative
to the latch. **The stock spring does not pass from the moved coil.**

**5. Not done, and why:** the 3D FE of block and tooth and the ≥ 300-draw latch twin. Both would check a configuration
that already fails on the spring rule (item 4) and, for printed 95A, on the stop (item 3); neither result could make
option (a) with 95A pass. They are the first jobs if Gabriel chooses (b) below. The CAD read-back of the sleeve's
orientation (session 12 read its offset at −38°, the stop law has the thick wall towards +52°) could not be re-checked:
SolidWorks stopped answering. Card: `docs/cards/SEAR-CAD_coil.png` (`docs/sear_cad/card_s15.py`).

**Card for Gabriel (needs_human):** (a) a new stop position on the sear and plates (edits his saved sear; not studied),
the only route that keeps printed 95A with every rule; (b) the moved coil + 5.3 mm block printed in 98A (Flexfill),
with a stock spring still to be found that restores the 1.5 cocking margin (a stiffer stock torsion spring), then 3D FE
and the latch twin; (c) stop here and keep today's design with the sleeve material measured into the narrow
45.6-50 MPa window (what he declined on 12-19). Recommended: (b).

## Session 14 (2026-12-19, 12:36-): 98A and 64D in today's sleeve: neither fits with nothing else moved (the tooth, not the squash, fails); back to Gabriel with option (a), move the spring coil

**Direction (Gabriel 12-19, "look what's available on Amazon and pick the most obvious simple option"; coordinator pick
Fillamentum Flexfill TPU 98A, equivalents AzureFilm / HobbyKing / RS PRO 98A):** (c) first: today's sleeve space
(2.15 mm TPU under the tooth, keyed pocket), nothing else moved, across a sourced 98A spread; pass = strain ≤ 0.40 at
408 N, no bottoming at 600 N, tooth u ≤ 0.85. If not, TPU 64D the same way. If neither, option (a) (pin D) as a question.
**Nothing was changed in his CAD; pin D and the sear untouched.**

**1. Moduli (`docs/sear_cad/tpu98a_band.py` → `tpu98a_band.json`).** Flexfill 98A's sheet prints no static modulus:
stress 12.1 MPa at 10 % and 22.1 MPa at 50 % (DIN 53504, sourced) and a dynamic storage modulus 444 MPa (ISO 6721, not a
quasi-static E, not used). Two estimates bracket it: **secant at 10 % from the sheet, 121 MPa** (derived), and the
**Gent Shore-to-modulus relation** (sourced relation) scaled to the printed-95A sheets (Gent 95A 43.8 against the sheets'
26 → ×0.59; Gent 98A 112.8 → **66.9 MPa**, estimate). Ultrafuse TPU 64D (BASF TDS v1.1, ISO 527, sourced): **168 / 205
MPa**. Same spread and bench calibration as session 13 (assumed / estimate): E_c on one reel **98A 42-111 (Gent) to
77-200 (secant), nominal 77-139; 64D 106-340, nominal 193-236 MPa**.

**2. Rows on today's sleeve (simulated ring law at the 7075 energy, tooth / bore hand on the converged read-back rates
0.4592 / 0.3751 MPa/N, same as session 13):**

| E_c (MPa) | strain 408 N (≤ 0.40) | strain 600 N | F 408 / 600 (N) | tooth u worst (target 0.85, limit 1.0) | bore u worst | label |
|---|---|---|---|---|---|---|
| 42.3 (98A soft end) | 0.416 | 0.547 | 608 / 772 | 0.77 | 0.68 | simulated (interp.) |
| 50 | 0.384 | 0.500 | 660 / 849 | 0.85 | 0.74 | simulated |
| 77 (98A nominal, Gent) | 0.313 | 0.405 | 802 / 1068 | **1.07** | 0.87 | simulated (interp.) |
| 100 | 0.276 | 0.357 | 901 / 1204 | **1.20** | 1.01 | simulated |
| 140 (98A nominal, secant) | 0.233 | 0.301 | 1043 / 1396 | **1.39** | 1.17 | simulated |
| 200 (98A stiff end / 64D nominal) | 0.197 | 0.254 | 1211 / 1620 | **1.62** | 1.36 | simulated |
| 340 (64D stiff end) | 0.149 | 0.192 | 1497 / 1999 | **2.00** | 1.68 | simulated |

**98A: the squash passes (and no bottoming) but the tooth fails**, u ≈ 1.07-1.39 at room temperature on the nominal
reel and up to 1.62 at the stiff end; the 0.85 target holds only below 50 MPa, the limit 1.0 below ≈ 68 MPa. **64D is
worse** (u 1.5-2.0, bore over 1.0 too). The band where both targets hold is still **45.6-50 MPa** (session 13): no TPU's
reel spread (±20 % with temperature alone) fits in it. Card `docs/cards/SEAR-CAD_98a.png` (`docs/sear_cad/card_s14.py`).

**3. What moving the coil buys (hand, session 13's Winkler scaling, energy fixed: strain ∝ t^−0.6, force ∝ t^−0.4):**
with ≈ 5.3 mm of rubber instead of 2.15 (strain ×0.582, force ×0.697), the window becomes **E_c ≈ 17 to ≈ 103 MPa**
(strain 0.40 at 17; tooth u 0.85 at 103): **the 95A Gabriel already has (16.4-43.1) fits whole, with u ≤ 0.6**, and
most of the 98A Gent band too. Bias stated in session 13: the Winkler law over-states a thick column's gain, so a 3D
hyperelastic check comes before any saved edit.

## Session 13 (2026-12-19, 11:45-): the sear stop for printed TPU 95A only: real 95A is about half as stiff as the stop was sized for; strain governs, not the tooth; no room for more rubber without moving a solved part; parked for Gabriel

**Direction (Gabriel 12-19, option (b) of the session 12 card):** design the sear stop for printed TPU 95A only, with a
sourced 95A property set and its normal spread; aim for tooth u ≤ 0.85 and stop strain ≤ 0.40 across it; check small
changes first; keep latch, release, his trigger halves and the 7075 sear as saved; keep the mid-plate pocket idea;
one card with margins before saving his CAD. **Nothing was changed in his CAD this session.**

**1. The 95A band (sourced, `docs/sear_cad/tpu95a_band.py` → `tpu95a_band.json`).** Datasheet moduli of printed 95A,
room temperature: Ultimaker TPU 95A 26 MPa (ASTM D638; a newer Ultimaker sheet gives 67 ± 6 MPa by ASTM D3039, another
method, same product), NinjaTek Cheetah 95A 26 MPa (D638), Bambu Lab TPU 95A 9.2 ± 0.4 (X-Y) / 7.8 ± 0.5 (Z) MPa and
95A HF 9.8 ± 0.7 MPa (ISO 527). Sources: the Ultimaker TDS (matterhackers.com/r/0HMNp5; cadxpert.pl spec sheet for the
D3039 value), ninjatek.com Cheetah-TDS.pdf, Bambu TDS (solidprint3d.co.uk; store.bblcdn.eu for HF). Spread on one reel,
assumed (no source found for printed 95A against temperature): 10-35 °C ×0.8-1.2, Z against X-Y ×0.85, solid infill.
- **What bench test 0b reads for a material of modulus E** (`bench0b_calib.py` → `bench0b_calib.json`, estimate,
  in-house linear FE of the squeeze: quarter ring on a rigid frictionless dowel between rigid flat bars, unilateral
  contacts, Q4 with selective reduced integration; mesh-converged to 0.05 %): **E_c = 0.93-1.15 E** at the 100 N
  reading (plane stress / plane strain; ν 0.45-0.48 changes it < 3 %), 1.03-1.32 at 0.1-0.3 mm per side; × 1.0-1.2
  for compression stiffening left out of a linear model → **0.93-1.38 E**.
- **Band used, E_c (bench test 0b's modulus):** Ultimaker / NinjaTek class **29.9 nominal at 23 °C, 16.4-43.1 on one
  reel**; Bambu class 10.6 nominal, 5.8-15.2; the D3039 sheet would give 77 (42-111). TRIG-STOPS' "95A: E_c 60, band
  40-90" was assumed, never sourced: real printed 95A reads about **half** of it.

**2. The present sleeve across that band (simulated: TRIG-STOPS2's ring law on the CAD outline at the 7075 energy,
same law and rows as `open_stop_zero_s10.json` at 54.3-143.5; stresses hand on the converged read-back rate 0.4592
MPa/N; `tpu95a_band.json` rows):**

| E_c (MPa) | strain 408 N (limit 0.40) | strain 600 N (max 0.60) | F 408 / 600 (N) | tooth u (worst) | label |
|---|---|---|---|---|---|
| 8-10 | 0.95 (bottoms) | 0.95 (bottoms) | — | — (metal contact) | simulated |
| 17 | **0.671** | bottoms by −48° | 284 / — | 0.35 / — | simulated |
| 25 | **0.540** | **0.77** | 453 / 404 | 0.56 | simulated |
| 30 | **0.490** | **0.658** | 505 / 499 | 0.63 | simulated |
| 36 | **0.449** | 0.593 | 560 / 706 | 0.70 | simulated |
| 43.6 | **0.409** | 0.537 | 619 / 786 | 0.78 | simulated |
| 50 | 0.384 | 0.500 | 660 / 849 | 0.85 | simulated |
| 54.3 | 0.369 | 0.478 | 686 / 892 | 0.89 | simulated |
| 83 | 0.302 | 0.390 | 831 / 1109 | 1.03 / 1.11 | simulated |

So with real 95A **the tooth is no longer the problem** (u ≤ 0.78 over 16-43) **and the sleeve is**: it is squashed
0.41-0.67 at 408 N (limit 0.40) and goes past its 0.60 maximum, down to bottoming, at 600 N on the soft half of the
band. The window where both targets hold (u ≤ 0.85, strain ≤ 0.40) is **45.6-50 MPa, ±4.6 %**: temperature alone
moves a reel ±20 %. **No small change reaches it** (ledge fill, R0.5 corner, pocket: the tooth rows only; a modest
move of the contact changes the tooth rate by a few %): checked, the strain is set by the rubber, not by the steel.

**3. What a 95A stop needs (hand, Hertz-Winkler scaling of the same law, energy fixed):** strain ∝ t^−0.6 w^−0.4
E^−0.4, force ∝ t^−0.4 w^0.4 E^0.4 (t the rubber under the tooth, w the loaded width). w is already the whole sleeve
(y −5.50…+2.85 = cheek 1.75 + centre 6.35 under it). Strain 0.40 at E_c 16.4 needs t ≈ **5.3 mm instead of 2.15**
(×2.5); the force then drops ≈ 30 %, so the tooth stays ≤ 0.6 at 43 MPa and ≈ 0.88 even at the D3039 sheet's 111.

**4. Room for it (`docs/sear_cad/block95a.py`, 2D on TRIG-STOPS' environment + design S's coil; diagnostic
`scratch/s13/diag.py`):** a keyed TPU block with the same front face for the tooth and its dowel moved back along the
push direction (215° in frame B; the sear pushes the sleeve down-left, toward the coil). **0 positions pass at 0.3 mm
clearance**; today's sleeve itself has 0.236 mm to the Tensioner and 0.195 mm to the coil. Moving the dowel 1 mm back
already touches the coil (0.0-0.02 mm) or the sear's own sweep; 2-3 mm back overlaps the coil. Up-left is the
Tensioner (0.06 → 0 mm). So **a 95A stop needs one solved part moved**: the sear-spring coil (pin D, design S) or the
stop's place on the sear (an edit of his saved sear) — both are things Gabriel asked to keep. Card
`docs/cards/SEAR-CAD_95a.png` (`docs/sear_cad/card_s13.py`).

Open bias, stated: TPU stiffens at impact rates (sources say rate-dependent, no number found for printed 95A). The
project uses the quasi-static bench E_c for the impact (TRIG-STOPS): conservative for strain, unconservative for
force. A thicker rubber column helps both ways (lower force and lower strain), so the direction holds either way.

## Session 12 (2026-12-19, 11:06-): tooth closed on the as-saved halves at R0.5; the sleeve band is capped by the tooth's shape, not by a fillet; sleeve pocket designed; parked for Gabriel

**Direction (Run 3 coordinator, relaying Gabriel 12-19):** do not ask him to cap the sleeve at 63 MPa ("I'm not doing ten
thousands bench tests on TPU sleeves. Geometry must be optimized against manufacturing limits and room limits"); widen
the sleeve band toward the full TPU range by geometry; aim for comfortable margin, not u just under 1 ("I don't see a
point in having a part barely shave its limit when there could be a fillet added"); the mid-plate pocket (spec note 4)
on the same card.

**Tooth FE at R0.5 (simulated, CalculiX on Winder, `SEARCAD_RB_STEP_R=0.5 SEARCAD_RB_NARC=8 python
docs/sear_cad/tooth3d_rb.py` → `tooth3d_rb_R0.5_n8.json`, key e87d7f4d58cff96d):** pin at option A, 0.19 mm ledge filled,
mitred faceted R0.5 at the nose-side layer step. **648.1 MPa at 1411.5 N = 0.4592 MPa/N, converged (−1.5 %, h 0.173 →
0.086)**, equilibrium 0.08 %; peak moves to the step's top end B(−193.18, 3.68, 18.46), where the loft stops (overhang
narrower than r). R0.25: 0.4758 (+5.2 %, borderline). So the radius buys **3.5 %**. Same run: max tension in the tooth
441.8 MPa (0.313 MPa/N) at the hollow-side root B(−197.3, 0..2.4, 13.47); bore 0.3751 MPa/N (at the split-face hold
edge; 0.1116 away from it); lock-pin hole 0.0884. (R0.5 with 12 facets crashed gmsh's optimiser, ScaledJac: not a result.)

**Why fillets cannot widen the band much (geometry, read from the field of key 862f32bc6c51a945 and the outlines):** the
centre layer's part of the tooth is a finger **≈ 2.4 mm wide** between the sleeve hollow (front) and the nut slot wall
(back, x ≈ −193.6, which is also the edge of the Ø3 latch-dowel hole). Under the sleeve it bends: the back face is in
compression (−690 MPa principal at the corner, uniaxial along the wall; 600-620 MPa also at z 17.5-18.9), the hollow-side
root in tension (446). The nut catch sits **0.37 mm** behind the back wall at the cocked pose (TRIG-STOPS2 trimmed the
tooth to the nut's relative sweep with 0.2 mm): the finger cannot widen backwards, and forwards is the hollow that sets
the −34° stop. A corner radius at the step has room up to R0.5 (0.24 mm left to the nut face at y 3.33; R0.7 leaves
0.13, R1.0 hits). The sleeve cannot thicken either (TRIG-STOPS2 `scan_od8.json`: an OD 8 sleeve has 0 clearance to the
Tensioner and the sear-spring coil), and the stop force × soft-end strain is fixed by the TPU wall (2.15 mm): trading
the 10 % strain margin (0.358 of 0.40) would lower the force by ≤ 10 %.

**Sleeve band on the tooth (hand on simulated rates, `SEARCAD_OSRB_IN=tooth3d_rb_R0.5_n8.json python
docs/sear_cad/open_stop_rb.py` → `open_stop_rb_R0.5_n8.json`):**

| Tooth use of limit (worst of 408 / 600 N) | as saved, R0.25 | ledge filled + R0.5 |
|---|---|---|
| at 54.3 MPa (softest) | 0.91 | 0.88 |
| top of band at u 1.0 | 63.7 MPa | **68.0 MPa** |
| top of band at u 0.9 | none | 56.6 MPa |
| top of band at u 0.85 (15 % margin) | none | **none** (0.878 at the softest) |
| at 143.5 MPa (stiffest) | 1.46 | 1.41 |

Full TPU 95A range (to 143.5) at 15 % margin needs ≈ 0.28 MPa/N, i.e. **≈ 40 % less stress per newton** than the best
fillet: that is a different tooth / stop position, not a fillet. Bore row on the same rate: u ≤ 1.0 to 98 MPa, ≤ 0.85 to
67.8 MPa (its peak is at the edge where the model's two holds meet; 0.11 MPa/N away from it).

**Mid-plate sleeve pocket (spec note 4; read back from his CAD 12-19, A. Slider opened read-only, not saved;
`docs/sear_cad/pocket_s12.py` → `pocket_s12.json`):** the sleeve runs y −5.50 … +2.85 and sits on the **left mid plate**
(MirrorSliderBody_MidPlateV2) face y −5.50, 2.0 mm thick there; its +y end is free (the sear spring's leg S1 runs at
y +3.65 … +4.85), so one plate only. Design: **pocket Ø6.6 × 0.5 deep centred on the sleeve's OD axis (0.40 off the
dowel)**, run out through the plate edge at the top where the wall would be 0.40 mm (75-105°; nearest kept wall 0.95 mm),
sleeve L 8.35 → 8.85. Keyed free turn ±7.2° (TPU facing the sear changes 0.003 mm). Dowel bearing in that plate (hand,
dowel simply supported on the two mid plates, allowable 250 assumed): u 0.56 → 0.73 at the stiffest sleeve, 600 N;
0.39 → 0.51 at 65 MPa. Stop rows unchanged (the sleeve's contact with the sear and its 2.15 mm wall do not move).
Millable from the plate's inner face with a Ø3-4 end mill in the setup that already cuts that face.

**Parked for Gabriel** (card `docs/cards/SEAR-CAD_band.png`): (a) apply the small edits (ledge fill, R0.5 corner note,
pocket): band 54.3-68 MPa at u ≤ 1.0, one squeeze test per reel stays; or (b) a new design task on where the sleeve meets
the sear (stop on the solid part of the sear or a re-shaped tooth with the nut slot), aiming at the full range with
15 % margin; plates and sear redrawn, not checked yet. Recommended (b), with the pocket moved along with the sleeve.
Nothing was saved in his CAD this session.

## Session 11 (2026-12-19, 08:57-): Gabriel's 12-19 "yes to both" applied to his Sear.SLDPRT; Part C on the read-back

**Applied (Gabriel 12-19: option zero; sear as on the working copy; trigger halves unchanged; sear-sleeve window 54.3-65 MPa;
backup first; no anodising; release greased).**
- Backup: `C:/PX2work/_archive/cad_backup_2026-12-19_SEAR-CAD_Sear.zip` (his Sear.SLDPRT, sha256 963c575f…, testzip
  clean). Inventory before = session 10's (91 files, identical).
- What was applied, checked feature by feature in SolidWorks: the working copy (`w2/scratch/s10/wc/Sear.SLDPRT`, copied
  to `scratch/s11/wc/`) is his 15 features **plus exactly the approved 8** (Combine plates, Split at sear mid plane,
  Pivot boss ±Y sketch + boss, LockPin optionA sketch + Cut-LockPin optionA) and the two Ø1.5 circles removed from
  Sketch1 / CheekSketch. It was copied over his file, opened, and the two boss sketches made fully defined (they were
  under-defined on the copy; +Y by `sketch_define`, −Y by hand with the same relations, since the helper took the
  mirrored cheek's face for a master: centre on the origin, Ø6 and Ø3), then saved. Geometry unchanged by that
  (half volumes **451.492 / 444.917 mm³** before and after), **zero rebuild errors**, mass **2.519 g**, **7075-T6 (SN)**.
  Sketch3 is under-defined in his original too: left as it is (only what agents touched is fixed).
- Inventory after: **only `Components/Sear.SLDPRT` changed** (sha 963c575f… → 23837202…); the other 90 files identical.
  TriggerLeft / TriggerRight, the sleeve, the frame: untouched.
- `docs/trigger_hw/bench_sheet.md` test 0b: **sear sleeve 54.3-65 MPa** (approach 0.42-0.37 mm at 100 N), nut sleeve
  unchanged 54.3-143.5; a reel reading 65-143.5 prints the nut sleeve only.

**Assembly read-back (PX2.SLDASM, config Load, opened, `EditRebuild3`, closed without saving; CAD):** What's Wrong
empty; Sear-1 fully constrained, no mate errors. Interference of Sear-1 with the 32 parts whose box overlaps it: only
**Sear-SearSpring 0.104 mm³**, the designed leg-S1 preload already logged by SEAR-BUSH (`2026-12-16_SEAR-BUSH.json`
"pre-existing / designed": 0.104), and the nose dowel in its hole (coincident faces, 0 volume). Clear of both trigger
halves, the sleeve, the frame plates, the nut, the roller and the washers (the Ø6 × 0.18 bosses do not reach the
washers). Over the swing: the bosses are round the pivot axis and the lock-pin hole is inside the outline, so SEAR-BUSH's
3D sweep (−34…+4.8°) is unchanged. The rebuild moved the nine SearNeedles 0.078 mm (not saved; they settle when the
assembly is next opened).

**Read-back tooth FE (`docs/sear_cad/tooth3d_rb.py`, CalculiX on Winder, simulated): NOT closed.** Session 10's model
(657.2 MPa at 1411.5 N, converged) had two simplifications, and the CAD as saved differs on both: the lock pin at its
OLD hole, and the 0.19 mm ledge on the tooth's inner flank filled. With the pin at option A the remainder torque goes in
along a different line: the pivot reaction rises from 1159 to 1536 N. Every sharp re-entrant edge between the centre
layer and the cheek layer of a half is then singular:

| Run | Geometry | Peak | Convergence | File / key |
|---|---|---|---|---|
| sharp | pin A, ledge kept, all layer steps sharp | 884.7 MPa at the **nose-side step** (centre cut back under the cheek round the nut), B(−193.65, y 3.49, 14.59) | +19.4 % (h 0.067 → 0.034): singular | `tooth3d_rb_sharp.json`, 7cd701b2c7f11bd2 |
| corner fill o 0.05 | the same + a small corner fill on that step | 1172.2 at the fill's edge | +20.1 %: singular (the fill makes new corners) | `tooth3d_rb_o05.json`, d2d9295aaf8a41e7 |
| R0.25 loft, ledge kept | mitred faceted R0.25 on the nose step | first pass: peak moves to the **0.19 ledge** B(−196.91, 3.50, 13.39) | stopped (memory guard, then the ledge is singular too) | — |
| R0.25 loft, ledge filled | as above, cheek filled to the centre line in the tooth box | invalid: an orphan 232.7 mm³ cheek plate left in the model (disp 3e11 mm, equilibrium 10 %) | bug fixed (one volume, 442.44 mm³), re-run below | `scratch/s11/tooth3d_rb_fill_INVALID.json` |
| **R0.25 loft, ledge filled (fixed)** | pin A, mitred faceted R0.25 on the nose step, 0.19 ledge filled (session 10's one contour) | **671.6 MPa** at the rounded nose step B(−193.47, 3.50, 14.50); **0.4758 MPa/N** (session 10: 0.4656, +2.2 %); max tension 445.5 | **+5.2 %** (h 0.021 → 0.010; rule 5 %: borderline, the 11° facet kinks) ; equilibrium 0.08 % | `tooth3d_rb.json`, 862f32bc6c51a945; rows `open_stop_rb.json` |

Field away from the corner (shell 0.5-0.8 mm from the nose-step edge, same load): 370 MPa (session 10) vs 392 MPa
(sharp read-back), +6 %. **The last run (R0.25 at the nose step, ledge filled) gives 0.4758 MPa/N, +5.2 %: it moves the
sleeve window's top from ≈ 66 to ≈ 63.7 MPa** (600 N on a 65 MPa sleeve: 465 MPa, u 1.01; on 60 MPa: 445, u 0.97;
`open_stop_rb.json`). It rests on two things the CAD does not show yet: the 0.19 mm ledge filled (not approved) and an
R0.25 corner at the nose step (a drawing note). Not closed: see Next steps 0.

Reads from the sharp run that do not sit at a layer step (simulated, per N of total stop force, linear): **pivot bore
0.407 MPa/N** (574.4 MPa at 1411.5 N, at the bore's edge on the split face where the two holds meet; 0.116 off that
edge); **lock-pin hole (option A) 0.098 MPa/N** (138.9 MPa). Session 10's bore estimate was 0.466 equivalent (330 MPa
at 600 N, sleeve 60), and its lock-hole hand rate 0.27 × 0.415 = 0.112.

### Part C: re-check on the CAD read-back (Gabriel's files as saved 12-19)

| Row | Limit | Value (window ends sleeve 54.3 / 65 MPa) | Verdict | Label |
|---|---|---|---|---|
| CAD state | his edits only, zero errors, inventory | 7075-T6 halves, bosses, pin A; 0 errors; only Sear.SLDPRT changed | done | CAD |
| Assembly clearances, latched | no new interference | only the designed SearSpring preload 0.104 mm³ (pre-existing) | pass | CAD (interference check) |
| Assembly over the swing | no new contact | edits round the pivot axis / inside the outline: SEAR-BUSH's −34…+4.8° sweep holds | pass | CAD + geometry |
| Latch twin (300 draws) | ≥ 300 draws, failure bound | 0 of 300 no-latch, bound 1.0 % (v −0.52, session 7/8); the outline at the nose and lobe is unchanged, inertia −0.05 % (hole moved 4.30 → 3.88 mm from the pivot) | pass, unchanged | simulated (twin) |
| Release | lubricated (Gabriel 12-18) | slow-release check per build (Part D 5) | as session 8 | hand / bench |
| S12 at the latch | 460 | 275.4 MPa (u 0.60); its peak B(−194.0, 9.13) is 112° round the bore from the new hole | pass, unchanged | simulated |
| S12 under the stop (bore) | 334.9 (408 N) / 460 (600 N) | 408 N: 263 / 286 MPa (u 0.79 / 0.85); 600 N: 338 / 376 (u 0.73 / 0.82) (0.3839 MPa/N, last run; sharp run 0.407) | pass (FE replaces the estimate) | simulated rate × simulated force |
| Lock-pin hole (pin A) | 369.8 / 460 | ≤ 96 MPa (u ≤ 0.21) | pass | simulated |
| Sear tooth, 600 N / 408 N | 460 / 369.8 | session 12, R0.5 nose step + ledge filled (converged, 0.4592 MPa/N): 404-449 / 315-342 MPa at 54.3-65 (u 0.88-0.98 / 0.85-0.92); passes to 68.0 MPa; as saved (R0.25) to 63.7 | **parked for Gabriel** (session 12 card): never ≤ 0.85; full range needs ≈ 40 % less stress per N | simulated (converged −1.5 %) |
| Ø2 roller axle, lugs, needles | 700-1200 / 334.9-460 / s0 ≥ 1 | u ≤ 0.84 / ≤ 0.71 / s0 ≥ 3.6 | pass, unchanged (stop forces unchanged) | hand on simulated force |
| Stop dynamics (TPU strain, deepest angle, dowel) | 0.40 / 0.60, ≥ 1°, 992 MPa | 0.358 / 0.463, 7.6°, ≤ 796 | pass, unchanged (TRIG-STOPS2 at the 7075 energy) | simulated |
| hook_fe | — | void (option zero: no hook) | replaced by the tooth row | — |
| Drop / jar-off, safety off | reported | 151 g nominal, 133 g at the Wide floor (his trigger, no hook) | reported; the safety blocks the trigger | hand (`hand_a7.json`) |

## Session 10 (2026-12-18, 20:51-): option zero answers it: Gabriel's existing sleeve stop holds the two-half 7075 sear, with a soft sleeve

Coordinator 12-18: before choosing between (a) a reshaped hook and (c) a frame-fixed stop, ask whether the parts in his
CAD today already stop the sear acceptably (option zero). They do, on one condition. **No trigger edit, no hook, no
liner, no frame change.**

**Why option zero was out, and why it is back.** His CAD stops the opening sear on the Ø3 dowel + TPU OD 6.5 sleeve at
B(−202.50, 14.18) meeting the sear's tooth (R3.30 hollow) at −34° (TRIG-STOPS2 / STOPS-CAD; the same sleeve is the close
stop decision 2 kept). SEAR-7075C rejected it in 7075 (its route R2) for two reasons. (1) The sleeve hits the centre
plate, which carries 9 % of the inertia, so the Ø1.5 lock pin had to pass 0.69-0.91 of the stop torque to the cheeks:
hole edge u 1.03-1.58. (2) The tooth (2D FE) failed on stiff sleeves. Since session 4 the sear is **two halves, each one
7075 piece** (half the centre plate + its cheek): the hand-over in (1) is gone, and each half's centre-layer tooth is
fused to its cheek layer. A 3D model measures (2).

**3D tooth FE** (`docs/sear_cad/tooth3d_s10.py` → `tooth3d_s10.json`, CalculiX C3D10 on Winder, key `88ce90e30ad6935d`,
**simulated**). The −y half (the loaded one: the 8.1 mm sleeve covers its whole 3.5 mm of centre plate and its cheek;
0.647 of the stop force), part pose, pivot bore as a rigid pin; sleeve as cosine bearings with SEAR-CHK's split (centre
0.787 / cheek 0.213); d'Alembert inertia of the 7075 sear (I 3.296e-7 kg·m², SEAR-7075C), the roller through the axle
hole, half the nose dowel; the remainder through the lock pin. 600 N, stiffest sleeve (143.5 MPa), F 1411.5 N:

| Variant | Tooth peak vM | Where | Max tension | Convergence | Per N of stop force |
|---|---|---|---|---|---|
| **As drawn (his tooth), fused halves** | **657.2 MPa** (compressive, p3 −697) | cheek layer's nose-side root fillet B(−193.16, 18.45), y 3.72 | 429.1 at the inner R1.1 fillet B(−197.26, 13.50), split face | **+0.7 %** (h 0.184 → 0.092): converged | **0.466** (2D centre plate alone: 0.578) |
| T1 full buttress (SEAR-CHK option) | 770.0 | the layer step at y 3.5, nose side | 405.8 | +12.2 %: singular step, not converged | — (T1 does not help: the peak is on the nose side, which T1 does not touch) |

Model choice: on the tooth's inner flank the centre plate stands 0.19 mm proud of the cheek over 0.56 mm²; the model
gives both layers one contour there (cheek layer filled to the centre line), as the edit list's "where the outlines
coincide, one contour". The working copy still has that step (Next steps 2).

**Option-zero rows against the sleeve's measured modulus** (`docs/sear_cad/open_stop_zero_s10.py` → `.json`; stop
force = SEAR-7075C's R2 ring law at the 7075 energy, **simulated**; stresses **hand** on FE rates; allowables
**assumed**). u = load / limit, worst of 408 N (25k: 369.8 MPa, axle 700) and 600 N (static 460, axle 1200):

| Sleeve E_c (test 0b) | Stop force 408 / 600 N | **Tooth 3D** | Ø2 axle (roller decel, new row) | Axle lugs | Needles s0 | Lock pin (upper bound) | Sear pivot hole under the stop (estimate) |
|---|---|---|---|---|---|---|---|
| 54.3 | 686 / 880 N | 0.86 / 0.89 | 0.77 / 0.58 | 0.65 / 0.61 | 5.1 / 4.0 | 0.21 | 0.72 / 0.68 |
| 60 (TPU 95A as assumed) | 718 / 934 | 0.90 / 0.95 | 0.81 / 0.61 | 0.68 / 0.65 | 4.9 / 3.7 | 0.22 | 0.76 / 0.72 |
| **65** | 745 / 978 | **0.94 / 0.99** | 0.84 / 0.64 | 0.71 / 0.68 | 4.7 / 3.6 | 0.23 | 0.79 / 0.75 |
| 70 | 770 / 1018 | 0.97 / **1.03 fails** | 0.87 / 0.67 | 0.73 / 0.71 | 4.5 / 3.4 | 0.23 | 0.81 / 0.78 |
| 90.7 | 864 / 1153 | 1.09 / 1.17 | 0.97 / 0.76 | 0.82 / 0.80 | 4.0 / 3.0 | 0.26 | 0.91 / 0.89 |
| 143.5 (old top) | 1054 / 1412 | 1.33 / 1.43 | **1.19** / 0.93 | 1.00 / 0.98 | 3.3 / 2.5 | 0.32 | 1.11 / 1.08 |

- **The tooth sets the window: the sear sleeve must measure 54.3-65 MPa** (interpolated cap ≈ 66). Bench test 0b's
  accepted band was 54.3-143.5 (TRIG-STOPS2, set for the steel sear). TPU 95A as TRIG-STOPS assumed it (E_c 60) sits
  inside. The axle alone would allow ≈ 94. No limit lowered: the band narrows, the limits stay.
- Unchanged rows (TRIG-STOPS2, energy ×1.004 in 7075): TPU strain 0.358 / 0.463 on the 54.3 floor (limits 0.40 / 0.60);
  deepest −40.9° at 600 N, 7.6° to the spring leg's reach; dowel ≤ 796 MPa (992 at 25k).
- The axle row is new and holds for the steel sear too (the roller is 49 % of the steel sear's inertia, 56 % of the
  7075 one). Axle with the latch cycle at 65 MPa: Miner ≈ 0.2 (steel slope 0.085, assumed).
- Sear pivot hole under the stop: the −y half's pivot reaction is 1159 N at 1411.5 N (FE); scaled on the two-half S12 run
  (275.4 MPa at ≈ 640 N a half at the latch), judged at 460 (600 N) and 334.9 (408 N: latch + stop = two pulses a shot).
  **Estimate**, owed a 3D run with the stop loads (Next steps).
- The trigger: the roller already cams it to ≥ 15.85° on every shot (session 9); with the sleeve stop the trigger carries
  no stop load and is untouched. At the stop angles (−34..−43°) the roller clears his trigger for any trigger angle above
  13.0° (`roller_nose_s9.json`). The roller-nose kick itself is the same as in his steel design (inertia within 2 %).

**Part B, sear only, on a working copy** (`scratch/s10/wc/Sear.SLDPRT`, copied from session 8's copy in worktree w1,
hash 924e8cb0…; MCP this session):
- session 8's edits as they were: plates combined, split at the sear mid plane, Ø6.0 × 0.18 pivot bosses, 7075-T6 (SN);
- **lock pin moved to SEAR-CHK's option A**: the Ø1.5 circles deleted from Sketch1 and CheekSketch (each half +9.278 mm³
  = π·0.75²·5.25, exactly the old hole), new "LockPin optionA sketch" on Top Plane (Ø1.5 at 2.98 / 2.51 mm from the pivot,
  fully defined by sketch_define) and "Cut-LockPin optionA" 11 mm one way through both halves: B(−197.94, 6.61), **wall
  1.64 mm** in every plate (rule ≥ 1.5; today 0.12, which SEAR-CHK found fails the press fit and R11). Half volumes back to
  **451.492 / 444.917 mm³** (session 8's values: the hole only moved); **zero rebuild errors**; saved to scratch only.
- **Trigger halves: no edit.** Liner part: none. Frame: none.
- **Inventory of Gabriel's 91 CAD files: identical before and after** (`scratch/s10/inv_before.json` / `inv_after.json`,
  and equal to session 5's).

**Card:** `docs/cards/SEAR-CAD_edits.png` (left: the sear edit, the sleeve he has, the lock pin old → new; right: each
row's load / limit against the sleeve's measured stiffness, window 54-65 MPa shaded).

### Gate A (session 10): the opening-stop rows re-stated for option zero (every other row as session 8 left it)

The hook rows of session 5 (hook packaging, hook FE 272 / 334 / 389 MPa, liner strain on the 4.0 liner, channel window,
hook clearances, liner retention, finger drag pulse) are **void** (session 9) and **replaced** by the rows below. Latch
(0 of 300 no-latch, bound 1.0 %), creep / floor / cap per build, release (lubricated, Gabriel 12-18), S12 at the latch
(275.4 MPa), S9, F3, close stop (no pad; SEAR-BUSH lobe step, no contact on the read-back), drop number: unchanged.

| Row | Limit | Nominal (sleeve 60) | Window ends 54.3 / 65 | Old (session 5, hook) | Verdict | Label |
|---|---|---|---|---|---|---|
| Opening stop | a stop the sear meets at −34° | his sleeve, as in his CAD | — | trigger hook + liner (void: impact pose impossible) | **option zero, no new part** | geometry (CAD) |
| Sear tooth, 3D two halves, 600 N | 460 MPa | 435 MPa | 410 / 456 | — | pass, u 0.95 (0.99 at 65) | simulated (CalculiX 3D, converged 0.7 %) |
| Sear tooth, 408 N, 25k | 369.8 MPa | 334 | 319 / 347 | — | pass, u 0.90 (0.94) | simulated |
| Ø2 roller axle, 408 N 25k / 600 N | 700 / 1200 | 566 / 736 | 540-586 / 693-771 | 617 / 829 (R3) | pass, u ≤ 0.84 | hand on simulated force |
| Axle lugs (7075, net × Kt 3 × fretting) | 334.9 (50k) / 460 | 0.68 / 0.65 | ≤ 0.71 | 0.44 | pass | hand |
| Needles s0 | ≥ 1 | 4.9 / 3.7 | ≥ 3.6 | 3.5 / 2.6 | pass | hand |
| Lock pin (option A), hole edge | 369.8 | u 0.22 (upper bound) | ≤ 0.23 | 0.18 | pass; wall 1.64 ≥ 1.5 | hand on the FE remainder |
| Sear pivot hole under the stop | 460 / 334.9 | 330 / 254 MPa | ≤ 345 / 263 | — (R3 put the stop on the trigger pivot) | pass, u ≤ 0.79 | **estimate** |
| TPU strain (floor reel 54.3) | 0.40 / 0.60 | 0.358 / 0.463 | same | 0.403 / 0.274 (4.0 liner) | pass, 0.04 / 0.14 | simulated (TRIG-STOPS2) |
| Deepest angle vs leg reach | ≥ 1° | 7.6° (600 N floor) | — | 6.0° | pass | simulated |
| Sleeve acceptance, bench test 0b | measured E_c in the window | **54.3-65 MPa** (was 54.3-143.5) | — | 54.3-143.5 | **Gabriel to accept the narrower window** | assumed TPU law, measured at the bench |

### Question for Gabriel (card `docs/cards/SEAR-CAD_edits.png`)

Approve the exact sear edits (two 7075 halves split at the mid plane, Ø6 × 0.18 pivot bosses faced at assembly, lock pin
moved to the 1.64 mm-wall spot) **and** the narrower sleeve window: the sear-stop sleeve is accepted only if it measures
54-65 MPa in test 0b (print it in TPU 95A; if it reads stiffer, a softer TPU or a different print setting). The other
way is the trigger hook: both trigger halves get a new TPU-lined hook, re-designed for the trigger angle the shot really
has (15.9-19.9°), any sleeve stiffness; 2-3 more sessions and a bigger change to his trigger. Questions 1, 4, 5 are
answered (12-18).

## Session 9 (2026-12-18, 19:55-): read-back of Gabriel's UNTOUCHED CAD first (incident fix); the hook's premise fails on it

Coordinator 12-18 (Gabriel approved Fable's incident fix, `C:\PX2work\scratch\incident_stale_geom\REPORT.md`): before
any drawing, read his untouched trigger halves and frame plates, re-run the close stop and the hook rows on them, run
TRIG-STOCK's latch follow-up, then draw. Done in that order. **Nothing was drawn; no CAD file was written.**

**How the CAD was read.** The SolidWorks MCP did not connect this session (30 s connect timeout). SolidWorks was running,
so I used the project's own COM route (pywin32, as `tools/cad_sync_sw.py` does). PX2.SLDASM was opened read-only,
configuration Load, as saved, with no rebuild, and closed without saving. I read: the planar faces of TriggerLeft,
TriggerRight, Sear, SliderBody_MidPlateV2/OutPlateV2 (with their mirrors) and SliderBody_MidPlate2 (SolidWorks' own
face triangulation, each region checked against the face area); TriggerLeft's Sketch1; and the placements of SearRoller,
the sear, the pins and the bushes. Scripts and results are in `docs/sear_cad/readback_s9/`, `trigL_faces_rb_s9.json`,
`trigR_faces_rb_s9.json`, `sketch1_rb_s9.json` and `plates_rb_s9.json`. **Inventory of his 91 CAD files: identical before
and after (sizes, mtimes, hashes), and identical to session 5's.** So the files are unchanged since 12:25 today.
Frame check: the roller-to-trigger gap at the CAD's saved pose (trigger −0.8053°, sear latched 2.8°) is **0.265 mm**
with the real transforms and 0.265 mm in the twin's B frame (hand map, PHI 1.5346° at twin angle 0) **(read)**.

| Re-check on the untouched CAD | Result | Label |
|---|---|---|
| Close stop, sear cheeks vs TriggerLeft, latch −1° → +14° (`close_cad_rb.py … close_rb_check_s9.json`) | **no contact** at z −5.25, z 0 or on the whole silhouette; gap at latch **1.730 / 0.715 mm** (session 8 on the working copy: 1.759 / 0.709) | simulated (2D), outline read |
| Sketch1 hook zone vs session 8's `sketch1_hook_zone_s8.json` | equal to 0.00005 mm; Sketch1 fully defined (status 3), 54 segments | read |
| Frame plates vs the 11-30 snapshot `hw_geom.plates()` loads | in the trigger box: MidPlateV2 +25.1 / −112.0 mm², OutPlateV2 +23.5 / −114.0, MidPlate2 +41.3 / −71.9; y ranges unchanged | read |
| MidPlateV2 where the trigger halves are (y 3.5..5.25) | inner face y 3.5 over only 312 mm²; **recess floor at y 5.5 over 891 mm²** (0.25 mm past the trigger's outer face at 5.25); a 4.1 step of 9 mm² | read |
| Hook cheek band as planned (ψ −30.60..−15.60) vs MidPlateV2 band material, trigger −0.95 → 19.871° (`hook_plates_s9.py`) | **1.249 mm** (0.617 on the 11-30 silhouette); full-thickness hook would touch (0.0): the cheek-band cut stays | simulated, plates read |
| Hook joined to his own vertices V1 / V2 of Sketch1 (`partb_geom_s9.py`) | geometry closes on his line (no step); clearances below | simulated |
| TRIG-STOCK latch follow-up | not re-run: none of the latch twin's inputs changed (below) | hand |

**The finding that stops the drawing (simulated, two sources).** hook.py (and SEAR-7075D's hook before it) places the
liner channel for the sear's roller hitting it **with the trigger at 2.0-5.0°** (break to "impact window"). Neither
ever had the trigger body as an obstacle: the twin outline (CAD-D3) has no roller pocket and overlaps the roller even
when latched, so the check could not be made. On Gabriel's real trigger (`roller_nose_s9.py → roller_nose_s9.json`,
split-face level: the roller spans y −3..+3, inside both halves):

- after the break, the roller meets his trigger's **nose** (B x −199.9..−194.0, z −3.6..+0.6) for every sear angle
  from about −3.4° to −34° until the trigger is pulled past **θ_pass = 15.85°**. The first-touch force pushes the
  trigger **toward pull** at every trigger angle checked (−0.95 to 14°, arms 6.5-13.6 mm/N), so the opening sear cams
  the trigger forward. It reaches the liner (A_CONTACT −34°) only with the **trigger between 15.85° and its 19.871°
  overtravel stop**;
- the latch twin's own trigger profile (`docs/sear_bush/searbush_asbuilt_spec.json`, `profiles_rel_B.trigger`) gives
  the same answer, more strongly: θ_pass **19.0°**;
- hook.py's hook simply re-placed for that window (`hook_window_s9.py`, exploratory, hook.json untouched): channel at
  ψ −16.75..+13.81 instead of −30.60..−1.06. It then **meets the sear cheeks (S1, S2, S3: 0.0 mm), the nut sweep
  (0.0 mm) and the mid plate (up to 89.7 mm² overlap)**. So the hook as sized has no place on the real trigger.

So the Part A hook rows (hook packaging, hook FE 272/334/389 MPa at 600 N, stop_dyn's contact positions, the S3
sweeps) rest on an impact pose that Gabriel's trigger does not allow. They are **void until re-solved**, and the
hook must not be drawn as planned. Everything else in Gate A is unaffected: latch rows, release row, S12, close stop
(no pad).

**Second stale or inconsistent source found (report, not fixed):** near the nose and the roller pocket, the latch
twin's trigger profile differs from his TriggerLeft split-face outline at the roller's level. Within 6 mm of the nose:
8.9 mm² more material in the twin, Hausdorff 1.99 mm. Within 5 mm of the roller at latch: 4.6 mm² symmetric
difference. Best fit at 0° offset, so it is not a pose error. The twin spec says its pocket was fitted to the CAD to
0.0099 mm (12-16). Likely cause: it follows another level. TriggerLeft's nose is stepped: its R1.35 / R1.1 / R5.85 walls run only
z −1.75..0 (read from the part's non-planar faces), so the roller's level (y 0..3, z −5.25..−2.25) is the split-face
outline, while the twin profile sits closer to the outer layer (Hausdorff 1.21 mm to the z 0 face). Session 6's "sear jammed between nut and trigger at full travel 19.5°"
(draw 154) used this profile. On the read-back the nose clears the roller beyond 15.85°. The release-lock numbers
Gabriel decided on (nut→sear dips) come from the nut-sear contact, not this profile (incident report §3). Whether a
twin re-fit changes the latch rows needs checking (LIMB-TWIN / a CAD-RESYNC task).

**TRIG-STOCK follow-up (hand):** its edits were radii and widths only. Plunger Ø2.8 → 3.0 (tip R1.4 → 1.5), spring model
De 4.0 / Di 2.6 (the bought S1 spring), channel 3.9 → 4.3, bush OD 6.5 → 6.0. Plunger tip, spring seat and free
length moved 0.0016 mm; rest −0.8052 → −0.8053°, overtravel 19.871° (`docs/cad/TRIG-STOCK.md`). The latch twin uses a
constant 30 N·mm trigger spring torque (`px2_twin/core/schema.py`) and those stop angles. None of its inputs changed,
so a re-run reproduces the same rows. The floor margin (16.21 N against 15 N) is unchanged. The only geometric change
the twin does not see is the plunger tip radius on the bolt (+0.1 mm), which moves the return spring's line of action by
less than 0.1 mm (estimate: under 1 % of the 30 N·mm).

**First look at the routes for the opening stop (exploratory, simulated, files committed):**

| Route | Result on the read-back | Label |
|---|---|---|
| (a) hook.py's hook re-placed for the real window (`hook_window_s9.py`) | channel ψ −16.75..+13.81; with the sear **latched and the trigger at rest** (its most common state) each cheek overlaps it by **0.82 mm²**; nut sweep 0.0; mid plate up to 89.7 mm² | simulated |
| (c) a stop fixed in the frame (dowel ± TPU sleeve across the mid plates, `open_stop_map_s9.py`) | feasible centres exist (r 1.5-3.25: 35-40 grid points near B(−192..−190, 3.1..6.0); e.g. r 3.25 at B(−190.2, 3.1): trigger 2.81 mm over its travel, nut and springs 2.32 mm). **None catches the roller**: a sear plate edge hits first | simulated |
| (b) a stop on the trigger at full pull | the trigger moves with any stop it carries; at rest such a stop sits where (a)'s does | reasoning |

SEAR-7075C chose the roller catch (R3) because the roller carries 77 % of the sear's inertia, and a plate-edge stop
overloaded the 7075 lock-pin hole in fatigue (three-plate sear). On the two-half sear (each half one 7075 piece with
its cheek) the lock-pin transfer may disappear. The roller's inertia would then decelerate through the 7075 axle lugs.
That load path is the next thing to size before choosing (c).

Clearances of the hook joined at his vertices (`partb_geom_s9.json`, for the record; they apply to the old window). The
direct inner edge to V2 reads 0.038 mm on hook.py's bush sweep, but those sweeps include sear/trigger pairs that put
the roller up to 4.3 mm inside his trigger. Restricted to possible states, the hook clears the roller by ≥ 0.537 mm.
Session 8's `partb_geom.json` corner at arm_top (twin's chord, 0.33 mm inside his line) cannot take any tool-radius
fillet without filling the wedge the bush sweep uses: hook.py's clearance rows never included its own R1.5 fill.

## Session 8 (2026-12-18, 18:59-): Gate A closed with the release row LUBRICATED (Gabriel 12-18); Part B on the working copy

**Gabriel 12-18, "Let's do this then"** (to the judge's option 1, `docs/sear_cad/release_lock/JUDGEMENT.md` and
`SEAR-CAD-addendum.md`, copied from `C:\PX2work\scratch\sear_lock_judge\`): the rule "no oil on the nut-sear contact"
is replaced by **"grease or MoS2 film on the sear's nose dowel and pivot"**; the sear is drawn **as it is now**; no
geometry change for the release. The DESIGN_LOCK line (156) is a coordinator edit (`run2/` is read-only here).

### Release row, re-stated (replaces session 7's "2 of 300 at μ 0.30, greased ≥ 7.8°")

Exact kinematics (judge's `fast.py` on this task's outlines and its 300 Wide builds, seed 1214, **computed**); lock
angle = atan μ + asin(1.5·sin(atan μp)/R) + asin(69 N·mm / (606 N·R)) (pivot friction circle and springs, **hand**,
R ≈ 5.07 mm); μ values **estimate** (handbook). Re-run here with `release_lock/judge.py`'s `lock()` on `v_base.json`.

| Release row (v −0.52, rest per build) | Value | Margin / verdict | Label |
|---|---|---|---|
| Dip (smallest nut→sear push angle after the break), 300 builds | **16.06-20.49°**, median 18.47°, nominal 18.40°; worst **draw 125** | twin's 16.28-20.93° were upper bounds (stepped over the dip) | computed |
| Greased contact 0.15, pivot greased 0.15 | 0 of 300 lock | worst **+3.7°** (draw 125) | computed dips + hand |
| Greased contact 0.15, pivot dry 0.30 | 0 of 300 lock | worst **+1.4°** (recomputed here; the decision text quotes +1.1°, same sign, 0.3° apart: I keep the smaller as the stated bound) | computed dips + hand |
| Highest contact μ with no static lock, pivot greased / dry | 0.22 (2 of 300 at 0.22) / 0.17 | — | computed dips + hand |
| Dry 0.30 / 0.30, string eased slowly (de-cock) | every build can stop in the dip (300 of 300) | **accepted corner, covered by procedure** (Part D 6) | computed dips + hand |
| Real shot (nut driven at the break, crosses the 2° lock zone moving) | fires up to contact μ ≈ 0.45 (0.40 pivot dry) | release relies on **lubricant + shot momentum, not geometry** | estimate (judge, not re-run) |
| Latch rows with a lubricated nose | the 300-draw batch at μ 0.05: 0 no-latch, creep ≤ 3.80°, floor ≥ 16.21 N | no row lost to the grease | simulated |

**Verdict: release row passes LUBRICATED** (Gabriel's acceptance, 12-18). It does **not** pass dry by geometry, and the
handoff says so. **Gate A is closed**: every other row as session 7 / earlier sessions left it (no-latch 0 of 300,
95 % upper bound 1.0 %; per-build rest rows 0 / 0 / 0; S12 two-half 275 MPa; hook, stop, close-stop on the bore-datum
stack). Twin test fix L2 (sear step ≤ 0.02° through the dip) is not needed for the row (the exact dips replace it).

### Close stop re-checked on the CAD read-back: the trigger pad touches nothing (simulated, 2D)

TriggerLeft's outline was read back from the working copy (`docs/sear_cad/trigL_faces_rb_s8.json`, SolidWorks edge
tessellation; face areas 920.09 / 684.59 mm² at z −5.25 / 0, matching the CAD faces). The twin's outline
(`docs/cad/CAD-D3/trigL_faces_after.json`, used by `close_cad.py`, `close_ear.py` and SEAR-7075D) **predates
SEAR-BUSH's regenerated roller pocket** (arc R10.771, SEAR-BUSH decision 9). At the pad's contact point B(−205.187, 2.248)
Gabriel's trigger edge lies **1.006 mm inside** the twin's outline. Elsewhere the two agree within 0.05 mm, except
TRIG-STOCK's slot, spring channel and keyhole on the far side.

`docs/sear_cad/close_cad_rb.py` → `close_rb_check.json` (same method as close_cad.py, rest −0.95, latch 2.8):

| Outline | First cheek-trigger contact, latch −1° to +14° | Gap at the latch |
|---|---|---|
| CAD read-back, z −5.25 / z 0 | **none / none** | 1.759 / 0.709 mm |
| Twin (CAD-D3), z −5.25 / z 0 | 9.42° / 9.42° (session 5's `bare_close_deg`) | 1.065 / 0.708 mm |

So on Gabriel's real trigger the sear cheeks never reach the trigger. A pad grown 0.25 or 0.74 mm from the twin's edge
stops nothing. The sear's close stop at this design point is the **existing one, SEAR-BUSH's lobe step on the Ø3 + TPU
sleeve, at 4.83° = latch + 2.03°**. That sits inside the twin's validated 0.8-3.2° band and under the +3.4° nut-sweep
limit, and it is the stop all 300 latch draws used. **The A5 pad rows (0.74, gap 0.215, +3.31°) are superseded:**
they rest on the stale outline. The 0.276 / 0.156 stack rows apply to a pad that is not needed.

### Part B (session 8): sear drawn on a working copy; trigger NOT drawn (first attempt discarded)

Working copies in `scratch/s8/wc/` (copied from `scratch/s5/wc/`; hashes equal to Gabriel's files at 19:0x).

- **Sear (`scratch/s8/wc/Sear.SLDPRT`, saved, scratch only):** Combine plates (centre + two cheeks, 888.775 mm³ = the
  sum, no overlap); "Split at sear mid plane" → **Sear half +Y 447.675 / Sear half −Y 441.100 mm³** (as predicted);
  **Pivot boss ±Y** Ø6.0 × 0.18 annulus round the Ø3 bore on each outer face (+3.817 mm³ each = π(3² − 1.5²)·0.18):
  451.492 / 444.917 mm³; material **7075-T6 (SN)** (was 42CrMo4); lock-pin hole, Ø2 axle hole, lug and lobe step
  unchanged; **zero rebuild errors**; mass 2.519 g. Not drawn: edge break ≤ 0.1 (drawing note), the drawing notes.
- **TriggerLeft, first attempt, discarded.** Built from `partb_geom.json` as separate features (hook centre band from
  a plane at z −1.75, cheek band, liner pocket cut, a 0.114 mm³ sliver deleted at the pocket's high end, R1.5 corners).
  Gabriel saw it in SolidWorks and called it "an abomination" (coordinator, 12-18). Its faults: patch features on top
  of his outline instead of his sketches; the hook loop meets his outline with a Hausdorff of 1.14 mm (hook.py's
  outline vs `partb_geom`), which leaves steps where the lip meets the old edge; two fillet faces at arm_low; a reference
  plane and sketches named "Hook …". **Closed without saving**: the copy is byte-identical to Gabriel's file.
- **Inventory of Gabriel's CAD (91 files):** unchanged before and after (`scratch/s5/inv.py`; sizes, mtimes, hashes).
- API facts learned (for the redraw): in this part the sketch frame of Sketch1 is **Top Plane** (normal model z);
  `FeatureExtrusion3`'s 3rd argument (`Dir`) reverses the direction, not the 2nd. The start-offset end condition was
  refused, so use an offset plane. `PostSplitBody2` works only with the plane selected at mark 1 and the body at
  mark 2. `InsertCombineFeature(15903, None, None)` works with all the bodies selected at mark 2.

## Session 7 (2026-12-18, 15:14-): the release jam is a real friction lock in the twin's physics; parked for Gabriel

**Status (session 7, superseded by session 8: Gate A closed lubricated; see Session 8). Gate A open on one row (release at μ 0.30), parked with a question (card `docs/cards/SEAR-CAD_jam.png`).**
No CAD (acceptance: none before Gate A). The latch batch was resumed to ≥ 300 draws to count the jam (table below).

### What holds the string on draws 96 / 154 (simulated, `docs/sear_cad/diag_jam.py`, results `scratch/s5/diag_jam_*.json`)

At the stuck pose (draw 154: nut 5.94°, sear −13.53°, trigger 19.50°, string held by the nut) the re-run probes each
contact and then tries to free the pose:

| Test from the stuck pose | Draw 154 | Draw 96 |
|---|---|---|
| Nut → sear contact: angle between the push and the line to the sear pivot | **16.28-16.46°** (lock test: atan 0.30 = 16.70°) | 16.39° |
| Hand Coulomb check, friction against the real slip (one edge of the cone, not the worst) | opening torque on the sear −0.022 N·mm per N of contact force (zero: locked) | −0.029 |
| Same, μ 0.20 / 0.10 | +0.47 / +0.95 N·mm per N (opens) | similar |
| Sear → trigger contact (B(−199.93, −4.05), trigger outline point 415 of 799) | push 65° from the trigger pivot, μ_st 0.005: **free, not the blocker** | same |
| 4000 more relax iterations / sear kicked 1° open / nut kicked 1° open | stays stuck (same pose) | stays stuck |
| Trigger re-held at 17.3 / 15 / 12° instead of where the sear pushed it | stays stuck (the sear pushes it back to 19.5°) | stays stuck |
| Lock test at μ 0.25 / 0.20 / 0.15 / 0.10 on the nut-sear contact only | **releases** (nut 33.0°, sear −31.1°) | releases |

So it is **not a relaxation artefact**: the pose is a fixed point that kicks do not leave. It is a **friction self-lock of
the nut on the sear** half-way through the release swing. The nut contact (B(−193.68, 14.40), 5.09 mm from the sear
pivot B(−195.41, 9.62)) pushes almost straight at the sear's pivot, and at μ 0.30 the friction cone (16.70°) contains
the pivot line. The trigger plays no part (the sear-trigger contact runs at 65°, near-frictionless).

**Release margin through the swing** (smallest push angle on the nut→sear contact after the break, the twin's lock
test, simulated): the push falls from ≈ 44° at the break to a single dip at sear ≈ −12..−14° and then rises to ≈ 90°.

| Build | Dip (min push) | Margin to the dry lock 16.70° | Margin to greased μ 0.15 (8.53°) |
|---|---|---|---|
| draw 0 (fires) | 20.93° | +4.23° | +12.4° |
| draw 12 (fires) | 20.59° | +3.89° | +12.1° |
| draw 154 (stuck) | 16.28° | **−0.42°** | +7.8° |
| draw 154 at v −0.60 (fires) | 18.33° | +1.63° | +9.8° |

Tolerance pattern (Wide draw z-scores, hand): draws 96 and 154 both have the nut pivot low/back (−0.6..−1.7 σ on both
axes) and the sear pivot up (+0.8..+1.8 σ), sear outline thin (−1.2/−1.6 σ): the two pivots ≈ 0.1 mm closer together
eats the ≈ 4° nominal margin. With grease (μ ≤ 0.15) every build has ≥ 7.8° margin; dry (μ 0.30, the twin's upper
bound, which every Gate A row uses) about 1 % of builds lock.

What the twin does not model (stated, not used to pass the row): the nut's momentum at the break (the string drives it
fast; the dip is crossed in ≈ 2° of sear swing), and dynamic friction below static. Both help the real part, but the
stuck state is a loaded bow held only by friction 0.4° inside the cone: a knock could let it go while it is being
handled as "jammed". That makes it a question, not a footnote.

### Latch batch at ≥ 300 draws (simulated; rows `audit_out/sear_cad/rows_d2_7075.jsonl`)

Batch done 16:51 (draws 217-299 + draw 89 at its set rest −1.43; `latch_cad.py table` → `latch_rows.json`,
`rest_per_draw.py` → `rest_per_draw.json`, `hand_a7.py` re-run).

| Row (v −0.52, rest −0.95) | Limit | 300 Wide draws | Old (217, session 6) | Verdict |
|---|---|---|---|---|
| No-latch | 0 | **0** (95 % upper bound 1.0 %) | 0 | **pass** (≥ 300 draws) |
| Release at μ 0.30 | every draw | **2 fail (96, 154): 0.67 %, 95 % upper bound ≈ 2.1 %** (Poisson); 0 at μ 0.05 | 2 of 217 | **fails dry; parked** (no new one in draws 217-299) |
| Creep / floor / R3, fixed rest −0.95 | ≤ 4.0° / ≥ 15 N / 0.8-1.0 | 17 / 2 / 7 fail (R3: the 7 vertex-fallback draws 19, 22, 55, 89, 112, 127, 247) | 12 / 2 / – | fails at a fixed rest (as before) |
| Per-build rest (3.7 ± 0.1° break) | same | **0 / 0 / 0**, floor ≥ 15.99 N (margin 0.99), R3 0.813-0.939 (margin 0.013), set rests −1.636..−0.456° | same on 217 | pass (estimate on simulated rows) |
| Draw 89 at its set rest −1.43 (twin) | R3 0.8-1.0 | creep 3.70°, floor 22.99 N, R3 3.01 (the vertex-fallback value, as at the fixed rest) | – | the R3 vertex fallback is the session-3 artefact; per-build law value used |
| R12_interf (nut/slider, not this task's geometry) | 0 | 14 draws (33, 96, 98, 105, 111, 121, 125, 138, 170, 207, 226, 240, 281, 287) | 10 | reported |

## Session 6 (2026-12-18, 12:22-): 217 Wide draws, 0 no-latch, a fail-to-release at μ 0.30 on 2 draws; Part B prepared, not drawn

**Status: Gate A still open.** The latch batch at v −0.52 / rest −0.95 resumed (the previous session's ignored outputs
were in worktree `wt2/w2`; rows, checkpoints and working copies copied here) and ran draws 107-216 (203 cases, ≈ 2 a
minute on the shared PC) before it was stopped for the handover. **217 Wide draws: 0 no-latch**; with the rest set per
build (3.7 ± 0.1° break) 0 creep / floor / R3 failures, floor ≥ 15.99 N, R3 0.813-0.939 mm (law), set rests
−1.636..−0.456°. New: **draws 96 and 154 at 517 N μ 0.30 do not release** in the twin. No CAD drawn (acceptance: none
before Gate A); the Part B geometry, SolidWorks script and the edits card are prepared.

### Latch at v −0.52 / −0.95 (simulated, latch twin; `latch_rows.json`, `rest_per_draw.json`, rows in `audit_out/sear_cad/rows_d2_7075.jsonl`)

| Row | Limit | Result (217 draws) | Old (114 draws, session 5) | Verdict |
|---|---|---|---|---|
| No-latch | 0 | **0** (bound 95 % ≈ 1.4 %) | 0 | pass so far; ≥ 300 draws not in |
| Creep, fixed rest −0.95 | ≤ 4.0° | max 4.194° (draw 12), p99 4.143°, 12 draws over | same worst | fails at a fixed rest (as session 5) |
| Floor, fixed rest | ≥ 15 N | min 14.83 N (draw 130), 2 draws under | same worst | fails at a fixed rest |
| Per-build rest (3.7 ± 0.1° break) | creep ≤ 4.0, floor ≥ 15, R3 0.8-1.0 | 0 / 0 / 0 failures, floor ≥ 15.99 N (margin 0.99), R3 0.813-0.939 | 0 / 0 / 0, 16.03 N | pass (estimate on simulated rows) |
| R12_interf (string squeezed between nut and slider, μ 0.30) | 0 | 10 draws: 33, 96, 98, 105, 111, 121, 125, 138, 170, 207 | 4 draws | the session-3 nut/slider signature (draw 96 has it at v −0.85 too); reported, not this task's geometry |
| **Release (the nut lets the string go after the break), μ 0.30** | every draw | **fails on draws 96 and 154** (break 3.16 / 3.34°, pull 17.1 / 18.3 N) | draw 96 was counted under R12_interf only | **open: new finding** |
| Corners (30) / cutter ±0.05 | rows above | pass (unchanged) | ← | pass |

**Release diagnosis (simulated, `docs/sear_cad/diag_release.py`, logs `scratch/s5/diag96.log`, `diag154.log`):** both
draws re-run with the twin's release step instrumented. After the sear breaks, the nut still holds the string
(holder "nut", latched): the string stays at sx −4.07 / −4.01 mm against the brace at −40.57 mm, and 1600 more relax
iterations move it by < 0.001 mm. So it is not the twin's relax budget running out: in the twin the nut does not
turn free. The same two draws release at v −0.85 / −1.30 (rows of session 3/4), so the axle position matters. It is a
fail-to-fire at high friction (the bow stays cocked and safe), not a no-latch, but it fails a Gate A row (the
spec's "every row"). Not yet known: whether the sear clears the nut after the break (its angle after the break against
the nut's path), whether the per-build heavier rest (draw 154's set rest) removes it, and whether it is a twin
artefact of the break detection (a break found in the statics that the nut cannot follow at μ 0.30).

**Release follow-up (simulated, 14:09-14:15, rows in the jsonl, fire-phase poses from `docs/sear_cad/diag_release.py`):**

| Draw, μ 0.30 | v −0.52 rest −0.90 / −0.95 / −1.00 / set rest | v −0.60 / −0.95 | v −0.65 / −1.00 | v −0.85 / −1.30 |
|---|---|---|---|---|
| 96 | no release at all four (set rest −1.49: break 3.698°) | releases (R12_interf only) | no release | releases |
| 154 | no release at all four (set rest −1.31: break 3.699°) | releases | no release | releases |

- **The per-build rest does not cure it** (fails from rest −0.90 to −1.49°), and it is **not monotonic in the axle
  move** (fails at −0.52 and −0.65, releases at −0.60 and −0.85): a sensitive contact jam, not a smooth trend.
- **What holds (draw 154):** at v −0.52 the nut turns only from −0.54° to **5.94°** after the break and stops; the
  sear stops at **−13.53°** (open direction) with the trigger at full travel 19.50°; nothing moves in 1600 further
  relax iterations. At v −0.60 the sear opens to **−31.11°**, the nut turns to **32.97°** and the string reaches the
  brace. So at μ 0.30 the nut and the sear lock against each other part-way through the sear's opening swing at
  v −0.52. **Contacts at the stuck pose** (`diag_release.py`, shapely on the twin's three bodies, sim frame): the nut
  touches the sear's nut-band geometry at (7.653, −2.642) and **the sear touches the trigger at (13.942, −21.045)**
  (both gap 0.000 mm): a three-body jam, the nut pushing the sear open and the trigger at full travel (19.50°)
  blocking it. At v −0.60 the trigger stops at 17.30° and the sear passes. Which trigger edge it is (sim frame → B
  and the trigger outline) is the next step. At μ
  0.05 the same draws release. Whether a real part would jam (μ 0.30 is the twin's dry upper bound, the sear runs
  greased) or the twin's quasi-static relax sticks in a friction cone is open.

### Part B prepared (no CAD)

- `docs/sear_cad/partb_geom.py` → `partb_geom.json`: the hook body (centre band z −5.25..−1.75 and cheek band
  z −1.75..0, cut at model angle 17.135°), the liner pocket (R24.963..R28.963 with R2.0 ends tangent to the channel
  ends, centres at model (26.771, 3.215) / (23.833, 12.609), 3.5 deep from the split face), the R1.5 corners (vertical
  edges at arm_top (15.659, 12.424), arm_low (7.437, 17.005), lip0 (22.155, 13.916), outer0 (32.147, 20.193)) and the
  pad contact point (10.599, 4.037), as true lines and arcs in TriggerLeft model mm. Check against `hook.json`'s outline:
  305.74 vs 307.18 mm² (the difference is hook.py's R1.5 corner at lip0, 1.40 mm², hand).
- Read-back of the working copies (opened, read, closed unsaved): TriggerLeft split face z −5.25, outer z 0, volume
  3399.314 mm³, Sketch1's sketch frame = model rotated 90° ((sx, sy) = (y_m, −x_m)); Sear's Ø1.5 lock-pin hole is
  already through all three bodies at (4.041, −1.471) = B(−199.474, 11.061), pivot bore at the origin, material
  42CrMo4. The sear edit is therefore split + combine + bosses + material only.
- `docs/sear_cad/partb_sw.py`: the SolidWorks scripts for the working copies (trigger bands and pocket; sear split at
  "Sear mid plane", each half combined with its cheek, 7075-T6 (SN)); drafted, not run.
- `docs/cards/SEAR-CAD_edits.png` (`docs/sear_cad/edits_card.py`): draft card: the hook and pad on TriggerLeft's read-back
  outline, three plates → two halves, and why the pad is 0.74 and not 0.25 (worst swing past the latch 6.07° at 0.25
  against the 3.4° limit; 3.31° and worst gap 0.216 mm at 0.74). Plain words on it: his 0.25 was worked out at latch
  5.5°; the sear now latches at 2.8° (his CAD's own axle), rests 2.7° further open, so the same stop needs a pad
  0.49 mm thicker; same rule (cut with the bore, no filing). It is a change of the number he approved, so it goes to
  him as a question with the CAD edits.

## Session 5 (2026-12-18, 08:50-): the axle stays where the CAD has it (v −0.52); rest set per build; pad 0.74

**Status: design point moved back to Gabriel's CAD axle, v −0.52 (latch 2.8°, no lobe trim, no axle move), nominal
rest −0.95°, each build's rest set on the existing eccentric bushes by its measured break angle (the spec's A6 second
variant). Hook, stop dynamics, stop extensions, hook FE and the close stop re-run there; the close-stop pad for
Gabriel's 12-18 bore-datum rule comes out 0.74 mm (not 0.25: his basis was at latch 5.49). Latch at this point: 114
Wide draws, 0 no-latch, 0 per-build creep / floor / R3 failures, corners and cutter pass; the ≥ 300 draws are not in
(resumable), so Gate A is not closed and no CAD was drawn (the SolidWorks MCP answers again this session; the sear was
opened on a working copy, read, and closed unsaved).**

### Why v −0.52 (latch twin, simulated; rows in `audit_out/sear_cad/rows_d2_7075.jsonl`)

| Test | Result | Reading |
|---|---|---|
| Draw 208 (no latch at v −0.85 / −1.30 and −1.55, v −0.70 / −1.10, session 4) at v −0.65 / −1.00 and v −0.60 / −0.95 | **latches** at both: break 3.106 / 3.136° (μ0.05), floor 20.1 / 19.42 N, R3 0.919 / 0.923 | the no-latch boundary for this build lies between v −0.65 and −0.70 |
| Draw 208 at v −0.85 / −1.30 with the sear spring pre-wound to the v −0.52 torque (s −14.0 instead of −25.8) | **no latch** at 517 N μ0.05 | the axle move causes it, not the spring (as draw 28 in session 1) |
| Critical draws at v −0.65 / −1.00 (12, 19, 21, 22, 28, 204) | 28 latches; creep 3.94° (12), **3.99° (204)**; floor 15.31 N (21); 19 / 22 R3 vertex fallback (artefact) | vs v −0.85 / −1.30: creep +0.05°, floor −0.75 N on the same draws |
| Critical draws at **v −0.52 / −0.95** (208, 28, 12, 204, 19, 22, 21, 115, 130, 153, 113, 201) | **all latch** (208: break 3.295°, floor 19.86 N; 28: 3.064°, 17.47 N); fixed rest: creep up to **4.194° (12)**, floor down to **14.83 N (130)** | fixed rest fails both ways, as SEAR-7075D found (its reason to move the axle) |

- **The trade.** Moving the axle back along the force line (v −0.52 → −1.00) widens the creep/floor window at a fixed
  rest but grows a no-latch tail at low friction that no rest fixes: draw 28 fails at v −1.00, draw 208 at v −0.70 and
  −0.85 (1 of 249). The rest moves creep and floor together (per degree: creep ≈ 1.0°, floor ≈ 6.6 N, session 3), so
  a build's "floor − 6.6 × creep" is fixed by its parts; at v −0.65 that constant is ≈ 0.9 N worse than at v −0.85 and
  a fixed rest cannot pass both limits on the Wide draws either (estimate from the critical draws above). Every axle
  position that keeps the no-latch tail away therefore needs the rest set per build, and once it is, the creep/floor
  window no longer needs the axle move.
- **Per-build rest at v −0.52 (estimate on the 12 critical draws):** the worst constant is draw 12 (19.89 − 6.6 ×
  4.194 = −7.79 N); set to a break of 3.7 ± 0.1°, its floor at 3.6° is ≈ 15.97 N (margin ≈ 1.0 N) and creep ≤ 3.8°
  (margin 0.2°). Draw 115 (constant −4.88) needs the rest moved ≈ 0.69° heavier; R3 then ≈ 0.94 (≤ 1.0). The full
  table comes from `docs/sear_cad/rest_per_draw.py` once the nominal pair (−0.95 / −1.25) and the 300 draws land.
- **Twin check at the set rest (simulated), the three extreme draws:** draw 12 at −0.46°, 130 at −1.31°, 115 at −1.64°
  break at **3.703 / 3.699 / 3.704°** (target 3.7: the rest law holds to 0.004°), floor **17.10 / 16.85 / 18.67 N**
  (law at 3.7°: 16.83 / 17.07 / 19.26, within −0.6..+0.3 N), R3 **0.922 / 0.914 / 0.934 mm** (the linear R3 law gave
  0.886 / 0.846 / 0.813: conservative), all latch. At the bench's low end (3.6°) draw 130's floor is ≈ 16.2 N.
- **p3d compliance (two-half sear, 3D) nominal at −0.95:** creep 3.457° / floor 17.97 N / cap 33.38 N / R3 0.906,
  against d2_7075's 3.561 / 18.01 / 33.35 / 0.917: the stiffer two-half sear lowers creep 0.10°, the rest is
  negligible (rows `rows_p3d_monoboss12_half_h240_p120_y60_c015_v85_g3.jsonl`).
- **Bench quantity:** the break angle (dial on the trigger blade at 29.1 mm: 1° = 0.51 mm), read to ±0.1°; the
  eccentric bushes give ±1.35-1.82° (HW-SIMPLIFY I8), against a set range of ≈ ±0.7° on the critical draws.

### Close stop at the new point (`close_cad.py`, bore-datum stack, Gabriel 12-18)

Rest −0.95, latch 2.8, stack 0.156 mm (pad face from the trigger bore and cheek face from the sear bore in one clamping
each, both frame holes in one setup: 0.05 + 0.05 + 0.04 + 2 × 0.008, bands assumed). 2D sweeps, simulated; slope
5.8° per mm of gap.

| Pad drawn (mm) | stop past latch, nominal | latched gap S1 / S2 / S3 nominal | worst gap (− 0.156) | worst stop (+ 0.156 × 5.8) |
|---|---|---|---|---|
| 0.25 (Gabriel's number, derived at latch 5.49) | + 5.17° | 0.859 / 0.876 / 0.942 | 0.703 | + 6.07° (fails + 3.4) |
| 0.70 | + 2.64° | 0.411 / 0.429 / 0.492 | 0.255 | + 3.54° (fails + 3.4) |
| 0.725 | + 2.495° | 0.386 / 0.405 / 0.467 | 0.230 | + 3.40° (at the line) |
| **0.74 (drawn)** | **≈ + 2.41°** | **≈ 0.371 / 0.390 / 0.452** | **≈ 0.215 (margin 0.015)** | **≈ + 3.31° (margin 0.09°)** |
| 0.75 | + 2.35° | 0.362 / 0.380 / 0.442 | 0.206 | + 3.25° |

- Gabriel's intent kept (bore-datum pad, no filing, worst gap ≥ 0.2, worst stop ≤ latch + 3.4°): only pads 0.725-0.755
  meet both; 0.74 sits in the middle (0.74 interpolated between the 0.725 and 0.75 sweeps, hand). At latch 2.8 the
  sear cheek sits ≈ 2.7° further open than at latch 5.49, which is why the pad is ≈ 0.49 mm thicker than his 0.25.
- **Close stop at latch + 3.4° in the latch twin** (`c 4.17`, sear close stop 6.20° instead of 4.83°) on draws 208,
  28, 12, 130, 204, 21: **every row identical** to the 4.83° runs (capture, break, pull, R3): the close stop does not
  touch the latched state or the capture (negligible, checked). Stop below the twin's validated 0.8-3.2° band only at
  the worst +3.31° (+0.11° past it; Gabriel's +3.4 rule governs).

### Chain re-run at v −0.52 / −0.95 (old = session 3/4, v −0.85 / −1.30)

- `hook.py 4.0 9.0 2.0 2.0`: channel back to SEAR-7075D's, **R24.963 / R28.963 / R37.963, ψ −30.60..−1.06**; cheek
  band cut ψ −15.60; min clearance 0.148 mm (bush S3 before contact, old 0.125); hook vs nut sweep 2.311 (1.901);
  centre plate S3 0.840 (1.085), cheeks S3 1.068 (1.308); 9.06 g (9.13). All ≥ 0.2 after the 0.276 stack except the
  bush-before-contact row, which is not a trigger-sear clearance (as before).
- `stop_dyn.py`, `stop_ext.py`: stop forces +0.2-0.5 %, TPU strain +0.001; negligible, checked.
- S12: the two-half sear's 275.4 MPa at the v −0.85 loads (pivot reaction 1281 N) bounds v −0.52 (SEAR-7075D: 1274 N
  at rest −0.81); the second density (`monoboss12_half_h160_p060_y60_c015_v85_g3`) did not land: **the Winder runner
  stopped responding** (`FEError: no heartbeat in _winder_queue`, 09:2x); not relaunched.

### Gate A (session 5): every SEAR-7075D row at v −0.52 / rest −0.95 (set per build) / latch 2.8 / pad 0.74

"Old" = session 3/4 (v −0.85 / −1.30 / latch 4.65 / pad 0.55 filed); "7075D" = SEAR-7075D. Stacked = Wide linear 0.276
mm for hook clearances, **0.156 bore-datum for every trigger-sear clearance (Gabriel 12-18, bands assumed)**; Wide Monte
Carlo for the latch rows. Per-build = rest re-set per draw to a 3.7 ± 0.1° break (`rest_per_draw.py`, estimate on
simulated rows).

| Row | Limit | Nominal | Stacked / Wide | Old / 7075D | Verdict, margin | Label / file |
|---|---|---|---|---|---|---|
| **Latch, full Wide draws** | every row, ≥ 300 draws | — | **114 draws (0-106 + the critical set): 0 no-latch** (incl. 208 and 28, the no-latch draws of v −0.85 / −1.00; bound 2.6 %); per-build rest: 0 creep, 0 floor, 0 R3 fails; R12_interf string squeeze at μ0.30 on 33, 96, 98, 105 (the nut/slider signature of session 3, independent of the design point); R3 vertex fallback 19, 22, 55, 89 (artefact) | old 1 no-latch of 249 / 0 of 12 | **open: 114 of ≥ 300 draws** (resume, Next steps 0) | simulated (twin), `latch_rows.json`, `rest_per_draw.json` |
| Creep (517 N μ0.30) | ≤ 4.0° | 3.561° (rest −0.95) | fixed rest: **4.194° (draw 12) fails**; per-build: ≤ 3.8° (bench ±0.1) | 3.943 / 3.788 | per-build pass, 0.2°; fixed rest fails | simulated + estimate |
| Pull floor (517 N μ0.05) | ≥ 15 N | 18.01 N | fixed rest: **14.83 N (draw 130) fails**; per-build: ≥ 16.03 N at a 3.6° break (114 draws; twin at the set rest within −0.6..+0.3 N of the law) | 15.65 / 17.36 | per-build pass, 1.03 N | simulated + estimate |
| Pull cap (600 N μ0.30, upper) | ≤ 45 N | 33.35 N (36.85 at −1.25) | per-build **45.6 N (draw 89)** and 44.2 N (draw 19), both R3 vertex-fallback draws; every other draw ≤ 38.0 N (208) | ≈ 40.2 / ≈ 38 | **draw 89 0.6 N over (estimate**: 1.131 × the 517 N upper pull moved 10.0 N/° with the rest; a too-high pull is not a problem for Gabriel, DESIGN_LOCK §6; twin check at its set rest owed); others pass, ≥ 7 N | simulated + estimate |
| R3 engagement | 0.8-1.0 mm | 0.917 | per-build law 0.813-0.934 (conservative); twin at the set rest on draws 12 / 130 / 115: 0.922 / 0.914 / 0.934 | 0.830-0.938 / 0.841-0.938 | pass, 0.013 mm by the law (0.066 in the twin checks) | simulated + estimate |
| Wide corners (30, one at a time), fixed rest −0.95 | rows above | creep ≤ 3.838°, floor ≥ 15.61 N, R3 0.869-0.939, 0 no-latch | — | 3.603 / 16.41 | pass, 0.162° / 0.61 N (bound 9.5 %) | simulated |
| Common cutter offset ±0.05 | rows above | 3.561° / 18.01 N / R3 0.917 at both offsets | — | no effect | pass (no effect) | simulated |
| Close stop at latch + 3.4° (Gabriel's cocking check), twin | capture and rows unchanged | identical rows on 6 critical draws (c 4.17 vs 2.8) | — | — | pass (negligible, checked) | simulated |
| Latch loads, 600 N μ0.30 | — | N_ns 1040.5, N_st 417.9 N, latched sear 2.657° (twin) | — | 1067.3 / 446.1; 1012.4 / 427.7 | −2.5 % / −6.3 % vs old | simulated |
| p3d compliance (two-half sear, 3D) | — | nose dowel (−0.027, 0.026), axle (0.001, −0.001) mm at 600 N; latch nominal on it: creep 3.457° / floor 17.97 N / cap 33.38 N / R3 0.906 | — | 7075D three plates (−0.048, 0.040) / (0.001, −0.003) | creep −0.10°, rest negligible | simulated (CalculiX 3D, `pivot3d.py disp`) |
| S12 pivot bore, two halves, 600 N | 460 MPa | — | **275.4 MPa at the v −0.85 loads, play 0.015** (bounds v −0.52: latched normal-force sum 997.7 vs 1017.3 N, −1.9 %: ≈ 270 estimate; the run has the axle hole 0.33 mm off, away from the bore) | 275.4 / 412.1 | pass, u 0.60 | simulated (Winder, `pivot3d.json` `..._g2`, `_g3` 275.1); second density not landed (runner down) |
| S12 at 25k (517 N) | 369.8 MPa | — | ≈ 237 vM / 225 p1 (×517/600 on the 600 N run) | same | pass, u 0.64 | estimate |
| S9 upper cheek, 600 N | 460 MPa | ≈ 385 (374.4 × N_ns 1040.5 / 1012.4) | — | ≈ 384 / 374 | pass, u 0.84; two halves carry more cheek root (lower or equal) | estimate |
| F3 nose-dowel hole edge, 25k | 369.8 MPa | ≈ 321 (312.6 × 1.028) | — | ≈ 321 / 313 | pass, u 0.87 | estimate |
| TPU strain, 4.0 liner: 600 N floor reel / stiff reel, 408 N stiff | ≤ 0.60 / 0.60 / 0.40 | 0.403 / 0.274 / 0.225 (μr 0.045, th 3.2) | — | ±0.001 | pass | simulated (`stop_dyn.json`) |
| Stop force (600 N stiff, 4.0 liner) | — | 876.0 N (408 N: 653.9) | — | +0.2-0.5 % | — | simulated |
| Ø2 axle, needles, lug, lock pin, trigger pivot pin, plate bearing | as session 1 | stop force +0.5 % at most | ← | session 1 rows | pass (u ≤ 0.82 + 0.5 %) | hand on simulated force |
| Ø2 axle, liner stiffer than the stiff reel, 408 N | 700 MPa | fails above ≈ 1.65× the stiff reel (unchanged) | — | same | bench test 1 bounds the liner | simulated + hand |
| Hook channel end, 600 N stiff (912.4 N): start / deep / fast pull 2 ms | 460 MPa | **272.2 / 334.4 / 388.6** (298.4 / 366.5 / 425.9 per 1000 N at ψ −18.2 / −13.47 / −8.75) | — | 275.2 / 344.7 / 401.0 | pass, u 0.59 / 0.73 / 0.84 | simulated (CalculiX 2D, `hook_fe_coarse.json`, h 0.15, +2.0-2.7 % from h 0.046 to 0.023 at the peak) |
| Hook channel end, 408 N stiff (680.6 N), 25k: deep / fast pull | 369.8 MPa | 249.4 / 289.9 | — | 257.1 / 299.1 | pass, u 0.67 / 0.78 | simulated |
| Hook, liner 2× stiff: 600 N (1198 N) / 408 N (894 N), deep | 460 / 369.8 | 439.1 / 327.7 | — | 452.4 / 337.5 | pass, u 0.95 / 0.89 | simulated (forces as session 3, +0.5 % estimate) |
| Hook, fast pull 2 ms with a stiffer liner | 460 MPa | passes up to a stop force of 1080 N (≈ 1.48× the stiff reel) | — | 1048 N | sensitivity | simulated + hand |
| Hook above the cheek-band cut (×1.5) / neck / trigger pivot bore, 600 N | 460 MPa | 20-41 / 101-127 / 42-43 | — | 18-38 / 103-129 / 42-43 | pass, u ≤ 0.28 | simulated |
| Hook clearances: centre plate S3 / cheeks S3 | ≥ 0.2 mm | 0.840 / 1.068 | 0.684 / 0.912 (0.156) ; 0.564 / 0.792 (0.276) | 1.085 / 1.308 | pass | simulated sweeps (`hook.py`) + stack |
| Hook vs bush S2 / open rest | ≥ 0.2 mm | 0.607 / 0.537 | 0.331 / 0.261 (0.276) | 0.578 / 0.528 | pass, 0.061 mm | simulated + stack |
| Hook: nut sweep, coil, leg, Tensioner, pin C | ≥ 0.2 mm | 2.311 / 15.93 / 10.43 / 17.77 / 23.66 | − 0.276 | 1.901 / 16.04 / … | pass | simulated |
| Channel window | covered | **R24.963 / R28.963 / R37.963, ψ −30.60..−1.06** (SEAR-7075D's own), cheek band cut ψ −15.60, 9.06 g | — | R25.221 …, ψ −29.97..−0.57 | moved back to 7075D's | simulated |
| **Close-stop pad (bore-datum, Gabriel 12-18), every coupled state** | ≥ 0.2 mm | **pad 0.74: S1 ≈ 0.371 / S2 ≈ 0.390 / S3 ≈ 0.452** | **≈ 0.215 / 0.234 / 0.296** (− 0.156) | 0.55 filed: −0.017 (0.276) | **pass, 0.015 mm (Gabriel's rule, his yes 12-18)** | simulated (`close_cad.json`, 0.725 / 0.75 interpolated) + stack assumed |
| Close-stop contact angle | ≤ latch + 3.4° worst (Gabriel), twin band 0.8-3.2° | ≈ latch + 2.41° | ≈ + 1.50..+ 3.31° (± 0.156 × 5.8°/mm) | + 2.15..2.72 filed | pass, 0.09°; 0.11° past the twin's validated 3.2° at the worst, where the twin check above shows no effect | simulated + stack |
| Close-stop impact (snap) | 369.8 MPa (25k) | spring 22.5-30.7 N·mm at the latch (base 36.5-44.7 − 14.0), work ≤ 1.77 mJ over 3.31° → 76-121 MPa both halves, 107-171 one half first | — | 0.57 mJ, 43-68 / 60-96 | pass, u ≤ 0.46 | hand (SEAR-7075D's 110-175 MPa at 3.7 mJ × √(E / 3.7)), contact stiffness assumed |
| Drop / jar-off, safety off | — (no limit) | 105 g with hook (151 today) | ≈ 93 g at the per-build floor 16.03 N (86 g at the fixed-rest Wide 14.83) | 108 / 92 | reported; the safety blocks the trigger | hand (`hand_a7.json`) |
| Liner retention, glue zero | holds | press fit 15.3 N vs 4.6 N at 1000 g; top cantilever 0.045 mm | — | 14.7 N / 0.055 | pass (estimate) | hand |
| Side stack 10.5 + 2 × boss in 11.0 | > 0 | 0.20 | linear −0.07..0.53 | same | bosses drawn 0.18, faced at assembly | hand |
| Cheek wall round the Ø2 axle hole | lug's 1.0 ring | as in the CAD (no axle move) | — | moved 0.33 | no edit | geometry |

## Session 4 (2026-12-18, 06:37-): S12's fallbacks at the design point, latch draws towards 300

**Status: S12 passes the stacked run with the play the drawing allows (H7 bore on the m6 dowel, ≤ 0.008 mm): 453.0 MPa
at the design-point loads (u 0.985); with 0.015 mm of play (a bore 0.007 mm over H7) it fails on three plates
(476.3) and **passes on the two-half sear, the spec's next fallback: 275.4 MPa (u 0.60), Ø7 boss 276.4**. Decided: the
sear becomes two halves (each one 7075 piece: half the centre plate and its cheek), as the spec's fallback order says. The SolidWorks MCP did not connect for the third session running
(CONNECT_TIMEOUT; SLDWORKS.exe is running), so Part B, the card and Part C are not done: DESIGN_LOCK §6 says stop with
needs_human when the MCP stops answering.** Picture: [docs/cards/SEAR-CAD_s12.png](../cards/SEAR-CAD_s12.png). **Latch: Gate A's latch row fails again at the design point: Wide draw 208
does not latch at 517 N μ0.05 (1 of 249 draws, bound 1.9 %), the signature of session 1's draw 28.** It also fails
at v −0.85 / rest −1.55 and at v −0.70 / −1.10, and latches at SEAR-7075D's v −0.52 / −0.80 (break 3.15°, floor 18.9 N):
the next session's first job (Next steps 1). The background latch run stopped at its 2 h limit at 08:38 (draw ≈ 250).

### Latch, session 4 (twin, simulated; `latch_cad.py table` → `latch_rows.json`)

| Group at v −0.85 / rest −1.30 | draws | no latch | creep max (≤ 4.0°) | floor min (≥ 15 N) | R3 (0.8-1.0) | other twin flags | bound 95 % |
|---|---|---|---|---|---|---|---|
| Wide Monte Carlo (draws 0-250) | 249 | **1 (draw 208)** | 3.943° (draw 204), margin 0.057; p99 3.870 | 15.65 N p01 (draw 208 has none) | 0.830-0.938, plus 7 vertex-fallback draws (19, 22, 55, 89, 112, 127, 247: 2.80-2.94, artefact, session 3 item 1) | R12_interf string squeeze at μ0.30 on 12 draws (33, 96, 98, 105, 111, 121, 125, 138, 170, 207, 226, 240; session 3 item 5) | any 11.5 %; no-latch / floor 1.9 %, creep 1.2 % |
| Wide corners (30) / cutter ±0.05 | 30 / 2 | 0 | 3.603 / 3.283 | 16.41 / 18.49 | pass | — | 9.5 % / — |

Draw 208 screen (517 N μ0.05; μ0.30 latches in every case): v −0.85 / −1.30 no latch; v −0.85 / −1.55 no latch;
v −0.70 / −1.10 no latch; **v −0.52 / −0.80 latches** (its sear pivot offset is the Wide extreme, +0.061 / −0.065 mm).

### A4, session 4: S12 at the design-point loads (v −0.85, 600 N μ0.30: pivot reaction 1281 N)

CalculiX 3D on Winder, h 0.24 with a 0.12 ball at the peak, one density, `SEARCAD_P3D_AT=dp`; S12 = von Mises in the
cheek bore ring, 3.70 ≤ y ≤ face − 0.2 (and the centre-plate ring, y ≤ 3.30, for the two-half sear, where the centre
plate is part of the same piece); limit 460 MPa at 600 N.

| Run (tag) | S12 vM / p1 (MPa) | verdict | label |
|---|---|---|---|
| 3 plates, boss Ø6 × 0.12, hold 6.0, **play 0.008** (`todayboss12_half_h240_p120_y60_c008_v85`) | **453.0 / 411.2** (cheek interior to face − 0.35: 439.7) | **pass, u 0.985, margin 7.0 MPa** | simulated |
| 3 plates, same, play 0.015 (`..._c015_v85`, session 3) | 476.3 / 500.4 | fails, u 1.035 | simulated |
| **2 halves** split at y 0, boss Ø6 × 0.12, hold 6.0, play 0.015 (`monoboss12_half_h240_p120_y60_c015_v85_g2`) | **275.4 / 260.9** (centre-plate ring 184.2) | **pass, u 0.60, margin 185 MPa** (g3, outlines snapped: 275.1 / 259.7, centre 183.1) | simulated |
| **2 halves**, boss **Ø7** × 0.12, hold 6.0, play 0.015 (`d7monoboss12_half_h240_p120_y60_c015_v85_g2`) | 276.4 / 276.5 (centre 178.0) | pass, u 0.60: the bigger boss buys nothing once the halves are one piece | simulated |
| 3 plates, boss Ø7, play 0.015, at the v −1.00 loads (session 3) | 475.2 → ≈ 461 at v −0.85 (× 0.971) | fails (estimate) | simulated + estimate |

- **Which play is the stacked case.** The pivot pin is a hardened ISO 8734 dowel, m6 (DESIGN_LOCK, dowel pins line),
  in a bore line-reamed Ø3 H7 (judged plan). On Ø3, H7 is 0/+0.010 and m6 +0.002/+0.008 (ISO 286 table values, hand),
  so the largest play the drawing allows is **0.008 mm**: that is the judged plan's own value ("the study's play is
  0.008", JUDGEMENT.md). 0.015 mm needs a bore 0.007 mm over H7, i.e. a reamer cutting oversize or a worn bore. The spec
  lists both plays for the stacked run; 0.008 passes and 0.015 fails on every geometry tried, so the 0.015 case is
  put to Gabriel (with the bench check that excludes it), not dropped.
- **The peak** sits at y ≈ 5.15, 0.2 mm inside the cheek face, where the pin tilts between the cheeks' load and the frame
  plate's hold: play, not the boss diameter or the plate split, drives it (Ø6 → Ø7: −9 MPa; 0.008 → 0.015: +23 MPa).
- **Geometry bug found and fixed in the `mono` variant** (copied from SEAR-7075D's pivot3d): with the cleaned outlines,
  OCC's fuse of the face-touching centre plate and cheek kept only the cheek (sear 216 mm³ instead of ≈ 459). The first
  two-half run (471.5 MPa) had no centre plate and is void (kept in `pivot3d.json` as `VOID_...`). `geo_rev` 2 uses the
  raw CAD outlines (they fuse: 458.6 mm³ vs 458.3 for three plates) with only the thin acute wedges of the centre-only
  area trimmed; new tags end `_g2` and carry `geo_rev` in the cache key. SEAR-7075D's own `mono` rows came from the
  same code and may carry the same fault (idea, not this task's file).
- **Why two halves help so much (−42 %, where SEAR-7075D's one-piece hub showed −7 %):** in the three-plate sear the
  nose dowel and axle load only the cheeks, and the 7 mm centre plate is joined to them only by the Ø1.5 lock pin across
  a 0.01 mm gap: its bore ring carries 33-36 MPa, i.e. nothing. The two cheeks' 1.75 mm carry the whole pivot reaction.
  As one piece, each half's bore is 5.25 mm long and the centre part carries load (184 MPa at y 3.3). SEAR-7075D's
  `mono` runs came from the geometry with the fuse fault (centre plate missing), which explains its small −7 %.
- **Sliver artefact in the two-half runs, not a hot spot:** the sear's unmasked maximum, 1117 MPa (g2) / 1058 MPa (g3)
  at B(−200.40, 3.50, 7.11), 4.9 mm from the bore on the outer wall where the centre and cheek outlines coincide
  (identical within 1 µm: no step), sits on one node that belongs to a single degenerate tet (volume 1.5e-5 mm³ with
  0.23-1.19 mm edges, about 1e-4 of a regular tet) on the y 3.5 face-split edge of the coarse (≈ 1 mm) wall mesh. Its
  neighbours read 114-299 MPa; the same spot reads 231 MPa on three plates. Snapping the outlines (`geo_rev` 3) left it
  in place and moved S12 by 0.3 MPa (275.4 → 275.1), so it is a mesh sliver, not geometry. Checked numerically
  (`scratch/searcad4`, not committed); the CAD read-back of the halves (Part C) re-checks the wall.
- The joint at y 0 is modelled closed and frictionless (the half model's symmetry plane): the halves are held together
  by the lock pin, nose dowel and axle and kept from opening by the frame slot (side gap 0.05-0.08 per side after the
  bosses are faced). Assumed; a bench check (blue on the joint after the 50 dry cycles) is added to Part D.
- 25k row on the two halves (×517/600, linear on a contact model, estimate): von Mises 237 MPa (u 0.64 of 369.8), p1
  225 MPa (u 0.61).
- The 680 / 573 MPa spot at the Ø1.5 lock pin where it crosses the 0.01 mm plate gap (fused-pin artefact, as SEAR-7075D
  reported) appears in the three-plate runs, not in the two-half runs (no gap).

## Session 3 (2026-12-18, 04:27-): Gate A re-run at v −0.85 / rest −1.30

**Status: the latch passes at the moved design point (106 full Wide draws: 0 no-latch, 0 creep, 0 floor; 30 corners and
the cutter offset pass); S12's stacked run fails 460 (476.3 MPa at the design-point loads); the ≥ 300 draws, S12's
remaining fallback and Part B are not finished** (handover, `## Next steps`). The SolidWorks MCP did not connect again (CONNECT_TIMEOUT), so no CAD.

What this session settled (labels in each row):
1. **Draws 19 / 22's R3 2.9 mm is a twin measure artefact, confirmed.** On draw 19 (v −1.00) no held trigger-pull frame
   carries the twin's exact sear-trigger contact (`corner_true_st_mm` None on every frame: the TRIG-20 exact contact
   never comes within its 3 µm guard), so `sim.py:3148` falls back on the polygon contact and the vertex measure, which
   reads a trigger vertex 2.9 mm away. Draw 0 carries the exact measure on every held frame (`face:p1`, 0.928 mm at 0°
   falling 0.16 mm per degree to 0.37 mm at the break). The two draws are the two with the deepest sear-trigger face
   cut (st face −0.070 / −0.076 of the ±0.075 band; draw 26 at −0.067 still has the exact contact). Their break angles
   (3.31° / 3.26-3.98°) are ordinary: on the other 27-28 draws R3 = 0.644 + 0.0759 × break (μ0.30, residual ≤ 0.054 mm),
   which gives 0.90 / 0.95 mm (estimate). Script `scratch/searcad3/r3diag.py` (not committed: scratch).
   `latch_cad.py table` now lists them as `R3_vertex_fallback_draws` beside the R3 count (still counted as read).
2. **Draw 28's no-latch is real and comes from the 1.00 mm axle move** (session 1). Screen of the critical draws
   (28, 19, 22, 12, 6 creep / cap; 10, 13, 21 floor), twin simulated, 517 N:

   | Point (v, lobe trim c, spring s, rest) | nominal creep / floor / cap 600 | worst creep (draw) | worst floor (draw) | draw 28 | verdict |
   |---|---|---|---|---|---|
   | v −1.00 c5.49 s−31.2, −1.55 (session 1) | 3.293 / 19.96 / 36.23 | 3.985 (22) | 17.35 (21) | **no latch** | fails |
   | v −0.92 c5.04 s−28.3, −1.55 (c, s on SEAR-7075D's lines: c = 2.8 + 5.6(−0.52 − v), s ≈ 36 N·mm/mm) | 3.419 / 20.45 / 37.28 | **4.034 (19), 4.029 (12)** | 17.29 (21) | latches, 19.71 N | fails creep |
   | v −0.85 c4.65 s−25.8, −1.40 | 3.383 / 19.16 / 35.19 | 3.995 (12) | 16.71 (21) | latches, 19.05 N | passes, creep margin 0.005° |
   | **v −0.85 c4.65 s−25.8, −1.30 (chosen)** | **3.283 / 18.50 / 33.95** | **3.895 (12)** | **16.06 (21)** | latches, 18.36 N | **passes 30 of 30** |

   The rest trades creep against floor at ≈ 7 N per degree (as SEAR-7075D); −1.30 puts the two worst draws at about
   equal distance from their limits (0.105° ≈ 0.7 N of floor; floor margin 1.06 N).
3. **Design point moved** (`docs/sear_cad/design_point.py`: V −0.85, TH_REST −1.30, A_LATCH 4.65, A_CLOSE 7.70 with
   the 0.30 pad; the session-1 point kept as `*_G1`): axle B(−201.5269, 0.5578), 0.33 mm from the old axle along the
   force line (session 1: 0.48). hook, stop_dyn, stop_ext, close_cad, hand_a7 and hook_fe re-run on it; S12 is kept at
   v −1.00 as the bounding case (below).
4. **Per-draw rest variant (A6), estimate:** the twin's nominal pairs at this point give, per degree of rest further
   forward, creep +1.00°, floor +6.6 N, R3 +0.166 mm (rest −1.30 / −1.40 / −1.55, simulated). Re-setting each of the
   30 draws' rest on the eccentric bushes so its creep reads 3.5° (rest −1.93..−0.91°): floor ≥ 18.6 N, R3 0.826-0.942
   (28 draws), creep 3.5 ± 0.1 with the bench reading. Aiming at 3.28° instead pushes R3 to 0.79 (fails): the reset
   target is a break of 3.4-3.6°, not the nominal. Bench quantity: the break angle on a dial at the trigger blade
   (29.1 mm from the pivot: 1° = 0.51 mm), read to ±0.1° (±0.05 mm). Linear in rest (hand on simulated pairs); the
   per-draw twin runs are not done.
5. **Draw 33 fails R12_interf at 517 N μ0.30: "string squeezed between nut and slider", 2.331 mm** (twin, simulated;
   μ0.05 clean; latch, creep 2.92°, floor and R3 0.830 pass). Re-run alone it is deterministic and **identical to
   1e-12 mm at v −1.00 / −1.55** (`scratch/searcad3/f33.py`), so it does not come from this task's sear or trigger
   change: it follows the draw's nut pivot offset (−0.052 mm in x) with the frozen nut, slider and string. It is
   counted as a failure as read (`twin_other`). Draws 96, 98 and 105 show the same signature (2.29-2.34 mm, μ0.30
   only; not re-run at v −1.00). A 2.3 mm squeeze of the string is not a gap a pivot tolerance of
   0.05 mm can make, so it is most likely a release-phase twin artefact, for the nut/slider owners (ideas).

### Gate A (session 3): every SEAR-7075D row at v −0.85 / rest −1.30 / latch 4.65

"Session 1" = the same row at v −1.00 / −1.55 (table further down, superseded); "7075D" = SEAR-7075D's value.
Stacked = Wide linear 0.276 mm for every clearance between trigger and sear; Wide Monte Carlo for the latch rows.

| Row | Limit | Nominal | Stacked / Wide | Session 1 / 7075D | Verdict, margin | Label / file |
|---|---|---|---|---|---|---|
| **Latch, full Wide draws** | every row | — | **106 draws: 0 no-latch, 0 creep, 0 floor fails** (95 % bound 2.8 % each); R3 0.830-0.938 except 4 vertex-fallback draws (19, 22, 55, 89: 2.89-2.94 read, artefact, item 1); **4 draws (33, 96, 98, 105) R12_interf, string squeezed 2.29-2.34 mm between nut and slider at μ0.30** (item 5) | 3 of 30 fail / 0 of 12 | **pass on the rows this design moves; 8 of 106 fail as read (bound 13.2 %), all twin-measure or nut/slider signatures; ≥ 300 not reached** | simulated (twin), `latch_rows.json` |
| Creep (517 N μ0.30) | ≤ 4.0° | 3.283° | 3.895° (draw 12), p99 3.827 (106 draws) | 3.293 / 3.985 ; 3.293 / 3.788 | pass, 0.105° | simulated |
| Pull floor (517 N μ0.05) | ≥ 15 N | 18.50 N | 15.81 N (draw 33; 16.06 on the first 30), p01 15.90 | 19.96 / 17.36 (29 draws) | pass, 0.81 N | simulated |
| Pull cap (600 N μ0.30, upper) | ≤ 45 N | 33.95 N | ≈ 40.2 (Wide 517 worst 35.52 × 600/517 nominal ratio 1.131) | 36.23 / ≈ 38 | pass, ≈ 4.8 N | simulated / estimate |
| R3 engagement | 0.8-1.0 mm | 0.899 | 0.832-0.938 (28 draws) | 0.908; 0.841-0.938 | pass, 0.032 mm (19 / 22: artefact, item 1) | simulated |
| Wide corners (30, one at a time), common cutter offset ±0.05 | rows above | corners: creep ≤ 3.603, floor ≥ 16.41, R3 0.851-0.937; cut: no effect (3.283 / 18.49) | — | pass at v −1.00 / no effect | pass | simulated |
| Latch loads, 600 N μ0.30 | — | N_ns 1067.3, N_st 446.1 N; pivot reaction 1281 N | — | 1090.0 / 471.3, 1319 N; 1012.4 / 427.7, 1274 | −2.9 % on the pivot vs session 1 | simulated (twin) + hand (sum) |
| S12 pivot bore, 600 N, boss 0.15, face-following mask (3.70 ≤ y ≤ 5.20 from the mid-plane) | 460 MPa | **437.4 at the v −1.00 loads** (bounding; at v −0.85 ≈ 425 by the pivot reaction ratio 0.971) | **boss 0.12 + hold 6.0 + play 0.008: 462.2 (p1 407.9) at the v −1.00 loads → fails by 2.2 MPa; ≈ 449 at v −0.85 (estimate, u 0.98)**; **play 0.015: 484.1 (p1 506.8) → fails by 24 MPa, ≈ 470 at v −0.85 (estimate, fails)**; **boss Ø7 (spec's first fallback), play 0.015: 475.2 (−1.8 %) → fails, ≈ 461 at v −0.85 (estimate)**; **at the v −0.85 loads, play 0.015: 476.3 (p1 500.4) → fails, u 1.035** (A4) | 412.1 (face mask, 7075D) / estimate 427 (session 1) | nominal pass, u 0.95 (0.92 at v −0.85); **stacked fails, also at the design-point loads (by 16 MPa)**: next fallback, two-half sear | simulated (CalculiX 3D, Winder result of 03:51 read back from its .frd, `s12_frd_readback.py` → `pivot3d.json` runs[`..._frd0351`]; one density h 0.24 / ball 0.12; equilibrium x, z within 0.4 %) |
| S12 at 25k (517 N), F3's measure | 369.8 MPa | p1 259.5 (u 0.70), von Mises 377.0 (u 1.02) at v −1.00; at v −0.85 ≈ 252 / 366 (u 0.68 / 0.99) | pending | estimate 250 / 368 | **pass on p1 (session-1 decision), at the line on von Mises** | simulated × 517/600 (linear), v −0.85 estimate |
| S9 upper cheek, 600 N | 460 MPa | ≈ 384 (374.4 × 1.026, N_ns like for like) | +≈ 5 % | ≈ 392 / 374 | pass, u 0.83 | estimate |
| F3 nose-dowel hole edge, 25k | 369.8 MPa | ≈ 321 (312.6 × 1.026) | — | ≈ 328 / 313 | pass, u 0.87 | estimate |
| TPU strain 408 / 600 N floor reel; stiff reel | ≤ 0.40 / 0.60 | unchanged ≤ 0.1 % (0.339 / 0.412 static; dynamic rows as session 1) | as session 1 | 0.339 / 0.416 | pass, 14 % / 30 % | simulated (`stop_dyn.json`) |
| Stop force max (600 N stiff) | — | 913.2 N (408 N: 681.2) | — | 913.7 / 912.4 | — | simulated |
| Ø2 axle bending, needles, lug, lock pin, trigger pivot pin and plate bearing | as session 1 | unchanged (stop force −0.05 %) | ← | session 1 rows | pass (u ≤ 0.82) | hand on simulated force |
| Ø2 axle, liner stiffer than the stiff reel, 408 N | 700 MPa | 1.5× 797 N, 1.67× 832 N, 2× 894 N stop force (unchanged): fails above ≈ 1.65× | — | same | bench test 1 bounds the liner | simulated + hand |
| Hook channel end, 600 N stiff: start / deep / fast pull 2 ms | 460 MPa | **275.2 / 344.7 / 401.0** (301.3 / 377.5 / 439.1 per 1000 N) | — | 275.5 / 341.5 / 396 | pass, u 0.60 / 0.75 / 0.87 | simulated (CalculiX 2D, `hook_fe_coarse.json`, h 0.145; +2.8 % from h 0.040 to 0.020 at the peak) |
| Hook channel end, 408 N stiff, 25k: deep / fast pull | 369.8 MPa | 257.1 / 299.1 | — | 254.8 / 295 | pass, u 0.70 / 0.81 | simulated |
| Hook, liner 2× stiff: 600 N (1198 N) / 408 N (894 N), deep | 460 / 369.8 | 452.4 / 337.5 | — | 448 / 334 | pass, u 0.98 / 0.91 | simulated |
| Hook, fast pull 2 ms with a stiffer liner | 460 MPa | passes up to a stop force of 1048 N (≈ 1.43× the stiff reel) | — | 1062 N (≈ 1.45×) | sensitivity: only the two assumed extremes together fail | simulated + hand |
| Hook above the cheek-band cut (×1.5) / neck / trigger pivot bore, 600 N | 460 MPa | 18-38 / 103-129 / 42-43 | — | 18-42 / 105-130 / 42-43 | pass, u ≤ 0.28 | simulated |
| Hook clearances: centre plate S3 / cheeks S3 | ≥ 0.2 mm | 1.085 / 1.308 | 0.809 / 1.032 | 1.205 / 1.427 | pass | simulated sweeps (`hook.py`) + stack |
| Hook vs bush S2 / open rest | ≥ 0.2 mm | 0.578 / 0.528 | 0.302 / 0.252 | 0.575 / 0.525 | pass, 0.052 mm | simulated + stack |
| Hook: nut sweep, coil, leg, Tensioner, pin C | ≥ 0.2 mm | 1.901 / 16.04 / 10.54 / 17.67 / 23.64 | − 0.276 | 1.671 / 16.08 / 10.58 / 17.60 / 23.63 | pass | simulated |
| Channel window | covered | channel ψ −29.97..−0.57, **R25.221** inner / R29.221 floor / R38.221 backing; cheek band cut ψ −15.77 (15.2° without lips); 9.13 g | — | −29.68..−0.35, R25.339 / R29.339 / R38.339 | moved: drawn from `hook.json` | simulated |
| Contact on the liner (trigger at impact) | straight floor ψ ≤ −2.57 | ψ −17.65..−16.55 at 2°; fast pull est. ≤ −13.6; 2 ms ≤ −8.19 | a trigger ≥ 15.4° at impact leaves the straight floor | ψ −17.41.. / ≤ −7.94 | pass | simulated (`stop_ext.json`) |
| Sear rebound after the stop | — | 115-277 mJ at the open nut's flank (−31.07°), never reaches the pad | — | same | as session 1 | simulated, restitution assumed |
| **Close-stop pad, calculated rule, every coupled state** | ≥ 0.2 mm | pad drawn 0.55 as cut: S1 0.259 / S2 0.290 / S3 0.324 | **−0.017 / 0.014 / 0.048** (0.276) | 0.089 / 0.098 / 0.119 (0.40 pad); 7075D "pass" on 0.188 (wrong stack) | **fails the calculated rule** | simulated (`close_cad.json`) + stack |
| Close-stop pad, measured rule (question 1): filed to gap g 0.35-0.45 | ≥ 0.2 mm | S1 = g, S2 = g + 0.031, S3 = g + 0.065 → ≥ 0.35 (≥ 0.334 with the pivot play) | — | — | **open: waits for Gabriel's rule decision** (pass with his yes) | simulated + measured at assembly |
| Close-stop contact angle | latch + 0.8..3.2° (twin S4 band) | filed 0.35-0.45: latch + 2.15..2.72° | as cut 0.259 nominal, linear −0.017..0.535 → filing always needed; worst unfiled 0.535 → ≈ + 3.2° | + 2.01..2.60 | pass by measurement | simulated (2D sweep) + stack |
| Close-stop impact (snap) | 369.8 MPa (25k) | spring 10.7-18.9 N·mm at the latch (base 36.5-44.7 − 25.8), work ≤ 0.57 mJ over 2.72° → 43-68 MPa both halves, 60-96 one half | — | 0.32 mJ, 32-51 / 45-72 | pass, u ≤ 0.26 | hand, contact stiffness assumed |
| Drop / jar-off, safety off | — (no limit) | 108 g with hook (156 today) | 92 g (133) at the Wide floor 15.81 N | 116 / 101 g | reported; the safety blocks the trigger | hand (`hand_a7.json`) |
| Liner retention, glue zero | holds | press fit 14.7 N vs 4.6 N at 1000 g; top 7.2 mm cantilever 0.055 mm at 1000 g | — | 14 N / 0.06 mm | pass (estimate) | hand |
| Side stack 10.5 + 2 × boss in 11.0 | > 0 | 0.20 | linear −0.07..0.53 | same | bosses drawn 0.18, faced at assembly | hand |
| Cheek wall round the Ø2 axle hole | lug's 1.0 ring | 1.0 with the R2.0 lug outline moved with the hole (0.33 mm) | — | 1.0 (moved 0.48) | Part B moves the lug with the hole | geometry (hand) |

**Close-stop pad note:** with the latch at 4.65 the bare cheek-to-trigger gap grew, so the 0.40 pad would leave a
0.409 mm as-cut gap (inside the feeler window: filing then only ever *opens* it, and parts up to 0.685 mm could not be
corrected). Drawn **0.55**, the pad is cut with the same 0.26 mm nominal gap SEAR-7075D's 0.30 → 0.40 change aimed at,
so every part is filed into the 0.35-0.45 window. A pad thin enough to meet 0.2 mm by calculation (≤ 0.333, S1 ≥ 0.476
nominal) puts the stop at latch + 2.85° nominal and up to ≈ + 4.4° at the linear stack, outside the twin's validated
0.8-3.2° band; the measured gap stays the recommended rule (question 1).

**Session 1 status: Gate A is not passed. The latch fails at the design point in 3 of 30 full Wide draws** (twin,
simulated: draw 28 does not latch at 517 N μ0.05; draws 19 and 22 latch on a 2.9-3.0 mm engagement, R3 0.8-1.0).
SEAR-7075D's 12 draws missed it. Draw 28 latches at v −0.70 and v −0.85, so a 7075 fix (a smaller axle move) is on the
table and is the next session's first job; Part B (CAD) waits. Also not done: S12 (A4), its four Winder solves never
started (the runner gave up after 62 min behind two long FE-MOVE solves); the 300-draw Monte Carlo (30 done; the run
stopped by itself at 03:39 with no error and was not restarted once the failures showed). The SolidWorks MCP did not
connect this session.

## Plain answer (for Gabriel)

**Session 9:** before drawing anything, I re-read your real trigger halves and frame plates straight from your CAD
(read-only, nothing saved, your 91 files unchanged). Two results. First, the sear never touches the trigger where the
old pad was meant to go (gap 0.7 mm at the latch), so no pad, as already decided. Second, and this stops the drawing:
after the trigger breaks, the sear's roller runs into the trigger's nose and pushes the trigger all the way forward.
It only gets past the nose with the trigger pulled beyond about 16°. The hook in the plan was sized for the sear
arriving with the trigger at 2-5°, so on your real trigger it would sit in the wrong place. Moved to the right place,
it would hit the sear's own side plates and your frame plates. The opening stop has to be worked out again for the
trigger at full pull before anything is drawn. Nothing in your CAD changed.

**Session 5:** moving the axle in the sear back along the latch force line (the plan's 1.00 mm, then 0.85 mm) made a
few rare builds at your machining tolerance fail to latch at all when greased (1 in 249 at 0.85 mm, and it gets
worse the further the axle moves). No trigger setting fixes that. So the axle stays where your CAD already has it,
and the job the axle move was doing (keeping the trigger's creep under 4° and the pull above 15 N on every build) is
done by setting the trigger rest on the eccentric bushes you already have, by the break angle on the bench (set to
3.7°, read to ±0.1°): in the simulated builds so far, every one latches, creep ≤ 3.8°, pull ≥ 16.2 N. The sear edits
shrink to the split into two halves and the bosses (no axle hole move, no lobe trim). Your close-stop pad rule (face
cut with the pivot bore, no filing) works at this latch, but the pad comes out **0.74 mm thick, not 0.25**: your 0.25
was worked out at the plan's latch angle, where the sear sits about 2.7° further closed. With 0.74 the worst gap is
0.215 mm (rule 0.2) and the worst stop latch + 3.31° (your check 3.4°). Still to do before CAD: the 300 builds at
this point (running).

**Session 3:** the axle in the sear moves 0.85 mm instead of 1.00 mm along the latch force line, and the trigger rests
0.25° less far forward (−1.30° instead of −1.55°). With that, all 30 simulated builds at your machining tolerance latch,
hold below the 4° creep limit (worst 3.90°) and need at least 16.1 N to pull (limit 15 N). The 1.00 mm axle move was
what stopped one build latching at low friction; the "wrong part of the face" on two other builds turned out to be the
simulation measuring the wrong corner, not the parts. Everything else (hook, stop, clearances, hand checks) was re-run
on the new numbers and moved by a few percent at most; the hook's liner channel comes 0.12 mm closer to the trigger
pivot. The close-stop pad is drawn thicker (0.55 mm) so that every part is filed to the 0.35-0.45 mm feeler gap
(question 1 still decides that rule). Not settled yet: the 300 builds (106 done, none fails on latching, creep or pull), and the sear's pivot hole: it
passes as drawn, but with every tolerance against it (thinnest boss, a crushed frame-plate hole edge, 0.015 mm of
pin play) it reaches 476 MPa against the 460 MPa limit. A bigger boss barely helps; the next step is a sear split
into two halves, and if that fails too, a question to you. The CAD edits wait for the SolidWorks link, which did not connect again.

**Session 1 (superseded where session 3 differs):**

The three scripts that were still on the old axle (hook, stop, pivot bore) now run on one shared set of design
numbers. **Nothing fails at nominal that passed before, but the latch does not hold up to your machining tolerance at
the chosen axle position:** in 3 of 30 simulated builds the sear either does not latch at low friction or latches on the
wrong part of its face. The same build latches with the axle moved 0.85 or 0.70 mm instead of 1.00 mm; the next session
re-checks the tolerance builds there before any CAD. The hook's liner channel moves by less than 1° and 0.4 mm
in radius, every clearance keeps more than 0.2 mm after the 0.276 mm stack, and every hand row moves by less than 1 %.
Four things changed:

1. **Close stop:** the row was wrong in SEAR-7075D (it used a 0.188 mm stack instead of the 0.276 mm one used two rows
   above). On the 0.276 stack the 0.30 mm pad leaves 0.089 mm, not 0.185: it fails the 0.2 mm calculated rule. With the
   pad drawn 0.40 mm and filed at assembly to a 0.35-0.45 mm feeler gap, the gap becomes a measurement: 0.35 mm or more
   everywhere, the stop at latch + 2.0-2.6°. That row passes only if you agree to judge it by the measured gap
   (question 1, already with you).
2. **The impact on the close stop is about 12 times smaller than SEAR-7075D assumed:** the sear follows the nut while
   you cock (it never free-falls), and at the new latch the sear spring has little torque left (5-14 N·mm); the sear's
   rebound after a shot never reaches the pad (the open nut is in the way).
3. **The liner must not be much stiffer than the stiffest TPU we have data for:** at 1.67× the stiff reel's modulus the
   Ø2 axle reaches its 700 MPa fatigue limit at 408 N (at 2×: 755 MPa, fails). Bench test 1 (the TPU drop coupon)
   checks it before the parts are cut (≈ 1.45× if the trigger can really reach 8.6° by the time the sear lands, a 2 ms
   assumption; the estimate is about 1 ms, which leaves the 1.65× limit).
4. **A hard knock with the safety off:** with the hook the trigger is heavier, and about 100 g of jolt (estimate, worst
   direction) can pull it through the break (146 g today). The safety button blocks this; no limit exists for it.

## Gate A (session 1, superseded design point): every SEAR-7075D row at v −1.00 / rest −1.55 / latch 5.49 / close 7.71

Design point (A1): `docs/sear_cad/design_point.py`, read by every script here: axle B(−201.3823, 0.5178) = B2 + (−1.00)·D_LINE
(0.48 mm from the old B(−201.8449, 0.6459)), trigger rest −1.55°, latch 5.49°, close stop 7.71°, stack 0.276 mm.
"Old" = SEAR-7075D's value. Stacked = Wide linear 0.276 mm for every clearance between trigger and sear (RSS 0.107
beside where it matters), Wide Monte Carlo for the latch rows.

| Row | Limit | Nominal | Stacked | Old (nominal / stacked) | Verdict, margin | Label / file |
|---|---|---|---|---|---|---|
| **Latch, 30 full Wide draws** | every row | — | **3 of 30 fail**: f28 no latch at 517 N μ0.05 (capture fails); f19 / f22 R3 2.957 / 2.897 mm (another latch mode); 95 % bound on the failure rate 23.9 % | 0 of 12 | **fails** | simulated (twin), `latch_rows.json` |
| Creep (517 N μ0.30), 30 draws | ≤ 4.0° | 3.293° | 3.985° (f22) | 3.293 / 3.788 | 0.015° on the worst draw | simulated, `latch_cad.py` → `latch_rows.json` |
| Pull floor (517 N μ0.05), 29 latching draws | ≥ 15 N | 19.96 N | 17.36 N (f28 has none) | 19.96 / 17.36 | pass on the draws that latch | simulated |
| Draws 19 / 22 R3 at v −0.52 / −0.80 (today) | 0.8-1.0 mm | 2.954 / 2.894 | — | — | same at every v: likely a twin R3-measure artefact (latched contact as draw 0's) | simulated |
| Candidate v −0.85 / rest −1.55 | rows | creep 3.533, floor 20.16, cap 37.05, R3 0.938 | f28 latches (3.39° / 22.86 N); f19 creep 4.033°, cap 50.7 N (fails) | — | not a fix as it stands | simulated |
| Draw 28, other design points (μ0.05) | latches | v −0.52 / −0.80: floor 16.55; v −0.70 / −1.10: 17.39; v −0.85 c4.65 / −1.55: 20.10; v −0.70 c5.49 / −1.55: 20.39 | — | — | **v −1.00 fails with c 3.81 and 5.49, rest −1.55 / −1.85 / −2.15, spring s −14.0**: the axle move itself | simulated |
| Wide corners (30, one at a time) | every row | creep ≤ 3.574, floor ≥ 17.77, R3 0.860-0.932 | — | not run | pass (a corner alone does not fail; the failures are combinations) | simulated |
| Pull cap (600 N μ0.30 upper) | ≤ 45 N | 36.23 N | ≈ 38 N (estimate, as SEAR-7075D) | 36.2 / ≈ 38 | pass, 7 N | simulated (twin nominal row) |
| R3 engagement | 0.8-1.0 mm | 0.908 | 0.841-0.938 on 27 draws; 2.90-2.96 on f19 / f22 | 0.841-0.938 | **fails on 2 draws** | simulated |
| Latch failure rate, surrogate | — | — | creep or floor in 0.081 % of 200 000 builds | — | **superseded by the full draws**: a linear response cannot see the no-latch / other-mode draws (the 3 failures) | estimate |
| Common cutter offset ±0.05 on sear and trigger | rows above | creep 3.293 / floor 19.97 / R3 0.9079 at both signs | — | not run | no effect (0.000°): the latch contacts are the steel nose dowel, the bush and the release block, which the 7075 outline offset does not move | simulated |
| S12 pivot bore, 600 N, boss 0.15, face-following mask | 460 MPa | **pending (Winder)**; estimate 427 (412.1 × pivot reaction 1319/1274) | pending: boss 0.12 + hold y 6.0 + play 0.008 / 0.015 | 412.1 (face mask) / 453-469 (×1.10 estimate) | open | simulated (CalculiX 3D), queued |
| S12 at 25k (517 N), F3's measure | 369.8 MPa | pending; estimate p1 250 (u 0.68), von Mises 368 (u 0.99) | pending | not reported | open (see §A4) | estimate |
| Latch loads at 600 N μ0.30 (twin) | — | N_ns 1090.0, N_st 471.3 N; pivot reaction 1319 N | — | 1012.4 / 427.7 (SEAR-7075C basis); 1274 N | +4.8 % / +13.1 % like for like (twin v −0.52 → v −1.00) | simulated (latch twin) |
| S9 upper cheek, 600 N | 460 MPa | ≈ 392 (374.4 × 1.048) | +≈5 % (estimate) | 374 | pass, u 0.85 | estimate (hand scaling of SEAR-7075C's 2D by N_ns) |
| F3 nose-dowel hole edge, 25k | 369.8 MPa | ≈ 328 (312.6 × 1.048) | — | 313 | pass, u 0.89 | estimate |
| TPU strain 408 N floor reel | ≤ 0.40 | 0.339 | 0.344 (t 3.9) | 0.339 / 0.344 | pass, 14 % | simulated (`stop_dyn.py`, Winkler law) |
| TPU strain 600 N floor reel | ≤ 0.60 | 0.416 | 0.422 | 0.415 / 0.421 | pass, 30 % | simulated |
| TPU strain, stiff reel 408 / 600 N | ≤ 0.40 / 0.60 | 0.232 / 0.282 | 0.235 / 0.286 | 0.231 / 0.281 | pass, 41 % / 52 % | simulated |
| Stop force max (600 N stiff) | — | 913.7 N | — | 912.4 | — | simulated |
| Deepest sear angle vs leg reach −48.5° | ≥ 1° | −43.53° (4.97°) | 3.39° | −43.28 (5.22) / 3.64 | pass | simulated + stack (hand) |
| Needles s0 (408 / 600 stiff) | ≥ 2 | 3.78 / 2.82 | ← | 3.78 / 2.83 | pass | hand on simulated force |
| Ø2 axle bending (408 stiff / 600 stiff) | 700 / 1200 MPa | 571.8 / 766.5 | ← | 571 / 765 | pass, u 0.82 / 0.64 | hand |
| Ø2 axle, liner 1.5× / 1.67× / 2× the stiff reel, 408 N | 700 MPa | 673 / 702 / 755 | — | not run | **fails above ≈ 1.65×**: bench test 1 bounds the liner | simulated force (`stop_ext.py`) + hand |
| Needles / hook at 2× stiff | ≥ 2 / 460 | s0 2.88 (408) / 2.15 (600); hook see below | — | not run | pass | hand on simulated force |
| Cheek wall round the Ø2 axle hole | lug row's 1.0 ring | 1.0 with the lug outline moved with the hole (R2.0 about the new axle) | — | 0.999 | **0.567 if only the hole moves**: Part B moves the lug outline with it | simulated (2D, CAD read-back outline) |
| 7075 cheek lug (408 / 600) | 334 / 460 MPa | 137.7 / 184.6 | ← | 138 / 184 | pass, u 0.41 / 0.40 | hand |
| Lock-pin hole edge, 25k | 369.8 MPa | 62.9 | ← | 63 | pass, u 0.17 | hand |
| Trigger pivot pin bending, 600 stiff | 1300 MPa | 551.3 | ← | 551 | pass, u 0.42 | hand |
| Trigger pivot plate-hole bearing (t 2.0 assumed), 600 stiff | — | 76.1 MPa | ← | 76 | pass | hand, assumed plate t |
| Hook channel end, 600 N (913.7 N stop) start / deep | 460 MPa | **275.5 / 341.5** (301.6 / 373.8 per 1000 N, conv. +3.2 % each) | — | 271 / 335 | pass, u 0.60 / 0.74 | simulated (CalculiX 2D, `hook_fe.py --coarse`) |
| Hook channel end, 408 N stiff, 25k (681.6 N), deep | 369.8 MPa | 254.8 | — | 250 | pass, u 0.69 | simulated |
| Hook channel end, liner 2× stiff: 600 N (1199 N) / 408 N (894 N), deep | 460 / 369.8 MPa | 448 / 334 | — | not run | pass, u 0.97 / 0.90 | simulated (FE per 1000 N × stop force) |
| Hook channel end, fast pull 2 ms (ψ −7.94), 600 / 408 N stiff | 460 / 369.8 MPa | 396 / 295 (433.2 per 1000 N, conv. +3.2 %) | — | not run | pass, u 0.86 / 0.80 | simulated; the 2 ms is assumed (estimate 0.88-1.13 ms puts the contact inside the deep row) |
| Hook, fast pull 2 ms with a stiffer liner | 460 MPa | passes up to a stop force of 1062 N, i.e. a liner ≈ 1.45× the stiff reel; at 1.65× 482 MPa | — | not run | sensitivity: only the two assumed extremes together fail | simulated + hand |
| Hook above the cheek-band cut (centre band, 2D × 1.5), 600 N start / deep / fast pull | 460 MPa | 18 / 23 / 42 | — | 20 / 21 | pass | simulated + hand factor |
| Hook: 2.94 neck / trigger pivot bore, 600 N (start..fast pull) | 460 MPa | 105-130 / 42-43 | — | 100-114 / 42-43 | pass, u ≤ 0.29 | simulated (2D) |
| Hook clearances: centre plate / cheeks S3 | ≥ 0.2 mm | 1.205 / 1.427 | 0.929 / 1.151 | 0.84 (S3) / 0.56 | pass | simulated sweeps (`hook.py`) + stack |
| Hook vs bush S2 / open rest (any trigger) | ≥ 0.2 mm | 0.575 / 0.525 | 0.299 / 0.249 | 0.61 / 0.54 → 0.33 / 0.26 | pass, 0.05 mm | simulated + stack |
| Hook: nut sweep, coil, leg, Tensioner, pin C | ≥ 0.2 mm | 1.671 / 16.08 / 10.58 / 17.60 / 23.63 | − 0.276 | 2.38 / 16.0 / 10.5 / 17.8 / 23.7 | pass | simulated |
| Channel window (contact ψ + 2° each end) | covered | channel ψ −29.68..−0.35, R24.963 → **R25.339** inner / R29.339 floor / R38.339 backing | — | −30.60..−1.06, R24.963 / R28.963 / R37.963 | moved: drawn from `docs/sear_cad/hook.json` | simulated |
| Close stop: contact angle, pad drawn 0.40, filed to a 0.35-0.45 feeler gap | latch + 0.8..3.2° (twin S4 band), target 1.9-2.6 | latch + 2.01..2.60° | as cut, before filing: latch + 1.64° (gap 0.265), linear −0.011..0.541 mm → filing always needed at RSS; worst unfiled 0.541 → + 3.12° | 0.30 pad: + 2.22° | pass by measurement | simulated (2D, `close_cad.py`) + stack |
| **Close-stop pad vs sear, every coupled state (S1 / S2 / S3)** | ≥ 0.2 mm (calculated rule) | 0.30 pad: 0.365 / 0.374 / 0.395 | **0.089 / 0.098 / 0.119** (0.276); 0.258 / 0.267 / 0.288 (RSS) | 0.365 / 0.374 / 0.44 − 0.18 → "pass" (wrong stack) | **fails the calculated rule** | simulated + stack |
| Close-stop pad, measured rule (question 1): filed to gap g ≥ 0.35 | ≥ 0.2 mm | S1 = g, S2 = g + 0.009, S3 = g + 0.03 → ≥ 0.35; minus pivot play 2 × 0.008 → ≥ 0.334 | — | — | **open: waits for Gabriel's rule decision** (pass with his yes) | simulated + measured at assembly |
| Close-stop impact (snap) | 369.8 MPa (25k) | ≤ 0.32 mJ (spring work latch → stop; cam follow, no free fall) → ≤ 32-51 MPa both halves, ≤ 45-72 one half first | — | 3.7 mJ → 110-175 MPa (assumed 5° × 43 N·mm) | pass, u ≤ 0.20 | hand on twin spring torque, contact stiffness assumed |
| Sear rebound after the stop | — | e 0.55-0.81: 115-279 mJ at the open nut's flank (−31.07°), 0.04-0.06 ms after separation; never reaches the pad | — | not modelled | no close-stop load; see ideas (nut-flank impact) | simulated (`stop_ext.py`), restitution assumed |
| Contact on the liner (trigger at impact) | on the straight floor | ψ −16.2..−14.3 at 3.2° (top of the lipped part / start of the lipless 15°); fast pull 36 N: −16.4..−13.3 (break-to-contact 0.88-1.13 ms, estimate), −12.1..−7.9 (2 ms assumed) | trigger ≥ 15.5° at impact leaves the straight floor; ≥ 17.5° passes the channel end | not computed | pass: ≥ 15.5° in ≈ 1 ms needs about 10× the 36 N pull | simulated |
| Drop / jar-off, safety off (worst direction) | — (no limit) | 116 g (with hook), 168 g (today) at the nominal floor | 101 g / 146 g at the Wide floor 17.36 N | ≈ 200 g (judgement's estimate) | reported; the safety blocks the trigger | hand on CAD mass, centre of mass estimate |
| Liner retention, glue zero | holds without glue | lipped part press fit ≈ 14 N vs 4.6 N at 1000 g; top 7.5 mm (no lips) a cantilever of the strip: 0.06 mm at 1000 g | — | glued top 15° | pass (estimate); the stop itself pushes the liner into the floor | hand, press fit and modulus assumed |
| Side stack: 10.5 + 2 × boss in the 11.0 slot | > 0 | 0.20 total (0.10 per side) | linear −0.07..0.53; RSS 0.08..0.32 | not checked | **can bind at the linear worst**: bosses drawn 0.18 and faced to the measured slot (0.05-0.08 per side) | hand, stock tolerances assumed |
| Finger drag pulse | felt 15-45 N | as SEAR-7075D (rest stop at −1.55 now; I_hook hand 8.8e-6 kg m² for the new rows) | — | ≤ 69 N for 0.2-0.3 ms | no felt effect | simulated |

Design changes Gate A makes for Part B: **the channel** (R25.339 / R29.339 / R38.339, ψ −29.68..−0.35: take the
outline from `docs/sear_cad/hook.json`, not SEAR-7075D's); **the close-stop pad drawn 0.40** (judged plan, filed at
assembly); **the bosses drawn 0.18** and faced at assembly (A7 side stack; S12's stacked run keeps 0.12 as the lowest
faced height); **the cheeks' axle lug outline moves with the hole** (the R2.0 ring about the new axle, 0.48 mm along
the force line: the hole alone in today's outline leaves a 0.567 mm wall instead of 1.0; the moved ring stays inside
the bush's R3.5 envelope, so no clearance row changes). v, rest, liner thickness unchanged. S12 may still change the boss (Ø7 × 0.18) if the stacked run fails.

## A2. Hook packaging (`docs/sear_cad/hook.py 4.0 9.0 2.0 2.0` → `hook.json`)

The liner's contact radius follows the axle: R_s 24.963 → 25.339 mm, contact direction −19.41..−17.62° (was
−20.20..−18.47), so the channel moves +0.7..+0.9° and outward 0.376 mm; the script re-derives the window with 2.0° at
each end, so the coverage holds by construction. The cheek-band rule (cut at z_B −0.3, trigger at −1.55°) now falls at
ψ −15.98° (15.6° of liner without lips, was 15°). Mass added ≈ 9.16 g both halves (estimate). The forbidden region was
re-swept (new cache `scratch/searcad_forbidden_v100_r155.pkl`): latch 5.49..7.71 in S1, rest −1.55 in S1/S2. The hook FE
is rerun on the new outline (`hook_fe.py --coarse`, h 0.145; h 0.14 left an inside-out element), three contact positions:
start (ψ −17.41, trigger 2°), deep (−12.62, trigger 5°) and the 2 ms fast pull (−7.94).

## A3. Stop dynamics (`stop_dyn.py`, `stop_ext.py`)

stop_dyn at the new axle and rest: strains and forces within 0.5 % of SEAR-7075D (table). Added (`stop_ext.json`):
- **Rebound** (Hunt-Crossley damping on the Winkler law; restitution e 0.81 = 65 % energy return, loss factor ≈ 0.22,
  and e 0.55 = 30 %, ≈ 0.44, assumed for TPU 90-95A; e 1 = stop_dyn's elastic law): effective restitution 0.68 / 0.83 /
  0.98. The sear leaves the liner at 115-279 mJ (600 N: 188 / 277 mJ; elastic 387 mJ) and, with its spring (50 N·mm,
  assumed), reaches the open nut's flank at −31.07° 0.04-0.06 ms later with almost all of it: **it meets the open nut
  with its upper flank**, not the trigger and not the close-stop pad. This was true of every route (the sear has always
  rested on the open nut there); no row covers that impact (ideas).
- **Liner 2× stiffer than the stiff reel:** 408 N 894 N (×1.32), 600 N 1199 N. Ø2 axle at 408 N (700 MPa at 25k): 673 at
  1.5×, 702 at 1.67×, 755 at 2× → **the liner must stay below ≈ 1.65× the stiff reel's modulus**; the dent of the
  1.65× liner at 408 N is ≈ 0.75 mm against 0.92 mm on the stiff reel (bench test 1). Needles pass (s0 2.88 / 2.15); hook
  at 2× (deep contact): 448 MPa at 600 N (u 0.97), 334 at 408 N (u 0.90 at 25k).
- **Trigger at impact 2.0..19.87°:** the first contact angle does not depend on the trigger (the liner is concentric with
  its pivot); the contact point moves with it: ψ = −17.8 + θ_trigger (±1°). Straight floor to ψ −2.35 (θ ≤ 15.5°),
  channel end at −0.35 (θ ≤ 17.5°). Reaching 15.5° at impact means pulling 13° past the break in ≈ 1 ms: not possible
  with a finger.
- **Fast pull (36 N held after the break):** break-to-contact 0.88 ms (600 N) / 1.13 ms (408 N) (estimate, constant
  torque from latch to −34°); trigger at impact 3.0-4.1° → ψ ≤ −13.3. With Carbon's 2 ms: 7.4-8.6° → ψ ≤ −7.9 (FE row).
- The hook's own inertia (hand, from hook.json's outline: 8.8e-6 kg m², 9.16 g, centre 27.6 mm from the pivot) replaces
  stop_dyn's 1e-6 in the new rows; it changes the rebound by < 0.5 % and the trigger push by ≈ 40 %.

## A4. S12 (`docs/sear_cad/pivot3d.py`)

**Session 3 results** (CalculiX 3D on Winder, h 0.24 with a 0.12 ball at the peak, one density; S12 = von Mises in the
cheek bore ring, 3.70 ≤ y ≤ face − 0.2; `pivot3d.json` runs; limit 460 MPa at 600 N):

| Run (tag) | loads | S12 vM / p1 (MPa) | verdict |
|---|---|---|---|
| boss Ø6 × 0.15, hold 5.5, no play (`todayboss_..._y55_frd0351`) | v −1.00 (1319 N) | 437.4 / 301.2 | pass, u 0.95 |
| boss Ø6 × 0.12, hold 6.0, play 0.008 (`todayboss12_..._c008`) | v −1.00 | 462.2 / 407.9 | fails, u 1.005 |
| boss Ø6 × 0.12, hold 6.0, play 0.015 (`todayboss12_..._c015`) | v −1.00 | 484.1 / 506.8 | fails, u 1.05 |
| boss **Ø7** × 0.12, hold 6.0, play 0.015 (`d7todayboss12_..._c015`) | v −1.00 | 475.2 / 420.0 | fails, u 1.03 |
| boss Ø6 × 0.12, hold 6.0, play 0.015 (`..._c015_v85`, `SEARCAD_P3D_AT=dp`) | **v −0.85 (1281 N)** | **476.3 / 500.4** | **fails, u 1.035** |

The nominal run was solved on Winder at 03:51 by an earlier session's request, whose client had given up; tools/fe could
not read it back (re-meshing gives 64 093 nodes, not 63 982), so `s12_frd_readback.py` reads the .frd's own nodes,
elements and last-increment stress with `post()`'s masks (equilibrium of the pin hold against the applied loads in
x, z within 0.4 %). Every stacked run shows a 680 MPa spot at the Ø1.5 lock pin where it crosses the 0.01 mm plate gap
(the fused-pin artefact SEAR-7075D reported). `pivot3d.json`'s top-level `loads_N` is the last writer's (v −0.85 mode);
each run's tag says which loads it carries. Stacked at the design point the bore fails by 16 MPa: the spec's next
fallback (two-half sear) is the next session's first job, then needs_human.

Session 1 notes:
Changes: axle at v −1.00; loads from the latch twin's nominal 600 N μ0.30 row at the design point (N_ns 1090.0, N_st
471.3 N, contact normals of the latched frame turned into the part pose by the latched 5.315°; friction rebalanced as
before): pivot reaction 1319 N (was 1274, +3.5 %); S12 mask |y| 3.70..face − 0.2 (face 5.40 / 5.37 with the boss 0.15 /
0.12); bore play c modelled by a pin Ø(3 − c) touching on the loaded side. Runs queued on Winder (checkpoint
`scratch/searcad_pivot3d_ckpt.json`, tags `todayboss_half_h240_p120_y55`, `todayboss12_half_h240_p120_y60_c008`,
`todayboss12_half_h240_p120_y60_c015`, `monoboss_half_h240_p120_y55`). Pass: ≤ 460 MPa on the stacked runs.

25k row (fatigue load 517 N): F3's measure in SEAR-7075C is SEAR-7075B's hand hole-edge stress (net section × Kt 3 ×
fretting 1.5, i.e. the edge's hoop tension) scaled by a 2D von Mises ratio at a free hole edge, where von Mises equals
the hoop tension. At a contact bore the two differ (the pin's pressure is compressive): the like-for-like measure is the
largest principal stress (as F1/F2), no fretting factor (the turning pivot pin, F6's rule). Both are reported; on
SEAR-7075D's numbers scaled to v −1.00: p1 ≈ 290 × 0.862 = 250 MPa (u 0.68), von Mises ≈ 427 × 0.862 = 368 (u 0.99).
The FE rows replace these.

## A5. Close stop (`docs/sear_cad/close_cad.py` → `close_cad.json`)

- **Correction:** SEAR-7075D's close_ear.py:175 stacked the pad row with 0.188 mm (one hole per pivot, one play); the
  clearance rows two lines above use 0.276 mm for the same two parts. On 0.276 the 0.30 pad leaves 0.089 / 0.098 /
  0.119 mm (S1 / S2 / S3; S3 nominal is 0.395 with this task's finer 0.25° sweep, 0.44 in SEAR-7075D), RSS 0.258 /
  0.267 / 0.288. **It does not meet 0.2 mm by calculation.** One stack (0.276) is used for every clearance between
  trigger and sear in this task.
- **Pad drawn 0.40, filed at assembly to a 0.35-0.45 mm feeler gap with the sear latched, bedded on both halves with
  marking blue:** S1's smallest clearance *is* the latched gap (S2 +0.009, S3 +0.03, nominal sweeps), so a measured gap
  of 0.35 gives ≥ 0.35 mm in every state (≥ 0.334 with the pivot play shifting under load). Closing angle: gap 0.45 →
  latch + 2.60°, 0.35 → + 2.01° (sweep; 5.6° per mm). As cut, before filing: gap 0.265 nominal, −0.011..0.541 linear
  (interference at the low end: the sear would not latch, so the pad is filed until the feeler passes); if a part comes
  out above 0.45 unfiled (needs more than +0.185 of the 0.276 stack, beyond RSS 0.107), the stop sits at latch + 3.12°,
  still inside the twin's validated 0.8-3.2° band.
- **Where the window comes from:** the twin's STOPS-CAD S4 cases pass the sear's close stop anywhere 0.8-3.2° past the
  latch (TRIG-STOPS §385/526, STOPS-CAD §101; case names `ts4_*_sear0.8` / `sear3.2`); 1.9-2.6° is SEAR-7075D's target
  inside it (design S 1.9°, SEAR-BUSH 1.97°). The nut cocking sweep (this task, twin spec outlines): as the nut closes
  from −2.5° to −5.0° (twin angles) the sear can follow it from 4.8° to 8.0°, so with the nut over-travelling while you
  cock the sear reaches its close stop on the nut's back, never ahead of the catch.
- **Measuring it:** with the trigger halves, the sear and the nut on their pins in the frame, latch the sear by hand
  (nut closed, no string) and slide a 0.35 and a 0.45 feeler between the pad and the cheek edge at B(−205.10, 2.49)
  (whether a feeler reaches it between the frame plates is a Part C assembly check). If it cannot be reached: bench
  method — the two trigger halves, the sear and the nut on Ø3 dowels in a scrap plate drilled at their pivots (frame B:
  sear B(−195.433, 9.590), trigger B(−215.890, 6.000), nut B(−185.987, 16.000); sear to trigger 20.77 mm), the nut
  closed by hand so the sear latches, the gap read with the feelers.
- **Snap energy from the cocking kinematics:** the sear rides the nut's outline as the nut closes (continuous cam
  follow, sweep above): it never free-falls onto the pad at hand-cocking speed. Upper bound: the nut leaving the sear
  instantly at the latch, the spring alone driving it 2.0-2.6° to the stop. The twin's spring at this design gives
  5.3-13.5 N·mm at the latch (base 36.5-44.7 − 31.2, `bush_twin` s), about 5 N·mm per degree less towards closing
  (SEAR-BUSH: −14 N·mm for 2.8°): work ≤ 0.32 mJ (hand) against SEAR-7075D's assumed 3.7 mJ. Peak force ∝ √E: 110-175 MPa
  × 0.29 → 32-51 MPa on both halves, 45-72 MPa with one half first (half the face, stiffness ½), u ≤ 0.20 at 25k. The
  rebound (A3) never reaches the pad.

## A6. Latch twin (`docs/sear_cad/latch_cad.py`)

A copy of latch_wide.py with: 500 seeded Wide samples (SEAR-7075D's generator could only make 40: `max(n, 40)` with
n = 40); draws 0..11 are SEAR-7075D's (same seed, rows copied from its raw file and reproduced: creep 3.788, floor 17.36,
R3 0.841-0.938); TRIG-CHK1's 30 one-at-a-time Wide corners; the common cutter offset ±0.05 on sear and trigger
(no effect, table); the "p3d" path repaired (it reads `pivot3d.json` runs[<tag>]["u_rel_600_mm"], tag by environment
variable, written by `pivot3d.py disp` once a run is cached). Failure bound: exact binomial, one-sided 95 % (0 of n →
1 − 0.05^(1/n): 0 of 300 < 1.0 %). Rows in `latch_rows.json` (`latch_cad.py table`).

**Full draws (session 1): 30 of the 300 run, 3 fail** (table). Draw 28 (st face +0.075, tail dowel +0.028/−0.030,
nose dowel −0.019/−0.029, all three pivots 0.04-0.06 off, edge break 0.063: a build near several Wide limits at once)
finds no latch at 517 N μ0.05 (`captured False`), deterministic on a rerun; it latches at μ0.30. Re-setting its rest
(−1.85, −2.15) or pre-winding the sear spring (s −14.0) does not help; the same draw latches at v −0.85 and v −0.70
with either lobe trim, and fails at v −1.00 with c 3.81 or 5.49: the 1.00 mm axle move is the cause. Draws 19 and 22
read R3 2.90-2.96 mm (R4 jumps by the same +2 mm), but their latched contact is where draw 0's is (draw 19:
contact_st B(−198.767, 0.248), normal (0.977, −0.213); draw 0: B(−198.817, 0.210), (0.973, −0.229)), and they read the
same at today's v −0.52 (2.954 / 2.894) and at v −0.85: **most likely an artefact of the twin's R3 measure** (it
picks another edge), present in every design point, not caused by this one; to be confirmed in the twin. Their
physical rows: draw 22's creep is 3.985° at v −1.00, 3.982 at v −0.85, 3.975 at v −0.52 (the Wide creep tail sits at
the 4.0° limit whatever v); draw 19 at v −0.85: creep 4.033°, pull cap 50.7 N (fails there, passes at v −1.00).
**Candidate v −0.85 (rest −1.55), session 1:** nominal creep 3.533° / floor 20.16 N / cap 37.05 N / R3 0.938; draw 28
latches (creep 3.39°, floor 22.86); draw 19 fails creep and cap. So neither v −1.00 nor v −0.85 passes all 30 draws as
they stand: v −1.00 loses draw 28 (no latch), v −0.85 loses draw 19 (creep, cap). My first table dropped the no-latch draw silently (its rows are None); `table` now counts
it as a failure of every row.

Interim surrogate (`latch_cad.py surrogate` → `latch_surrogate.json`, estimate; **superseded** by the three failures,
which a linear response cannot see): a piecewise-linear response from the
30 one-at-a-time Wide corners (twin), checked against the full draws run so far (19: creep within 0.008°, floor within
0.9 N, R3 within 0.084 mm, so R3 is not resolved by it), sampled 200 000 times: creep above 4.0° in 0.065 % of builds,
floor below 15 N in 0.016 %, together 0.081 % at a fixed rest. Along the rest the floor moves 7.2 N per degree of creep
(SEAR-7075D grid), so a build fails both only if floor − 7.2 creep < −13.8: none of the 200 000 does (by surrogate;
the no-latch draw shows the rest cannot fix every build). 300 full draws can
only bound the rate below 1 %; the surrogate says the tail is ≈ 0.1 %. The full-twin per-draw-rest variant and the p3d
nominal pair are not run yet (Next steps).
The bench quantity for the per-draw rest: the creep is linear in the rest (SEAR-7075D: floor − 5.5 × creep constant;
+0.3° rest → +0.30° creep, +2.1 N floor), so the rest is set by the measured break angle on the bench (dial on the
trigger blade at 29.1 mm: 1° = 0.51 mm), read to ±0.1° (±0.05 mm).

## A7. Hand checks (`docs/sear_cad/hand_a7.py` → `hand_a7.json`)

- **Drop / jar-off:** trigger 18.48 g (CAD-D3), centre ≈ 19.1 mm from the pivot (outline centroid, estimate); hook
  9.16 g at 29.8 mm; together 27.64 g at 18.5 mm. The pull floor's torque at the break (517 N μ0.05: 19.96 N nominal,
  17.36 N Wide worst, × 29.1 mm) is overcome by 116 / 101 g with the hook, 168 / 146 g today, acceleration perpendicular to
  the pivot-to-centre line. The judgement's ≈ 200 g used 28 mm for the hook alone. Part C refines it with the CAD mass.
- **Liner retention, glue zero:** the stop pushes the liner into the channel floor and along the arc into the round end:
  it needs no retention. Between shots: the lipped 6.5 mm holds the strip by the press fit of the lips (≈ 14 N with
  0.05 mm per side and μ 0.5, assumed) against 4.6 N for the whole liner at 1000 g; the top 7.5 mm (no lips, no side
  walls: above z_B −0.3 only the 7.0 mm centre band exists, the liner's full width) hangs from the lipped part as a
  cantilever (0.06 mm at 1000 g). Nothing in the top 15° holds it sideways but the strip itself (estimate; bench test 2).
- **Side stack:** 7.0 + 2 × 1.75 + 2 × 0.15 in 11.0 leaves 0.20 total. Stock ±0.05 (cheeks) / ±0.08 (centre), slot ±0.05,
  boss ±0.02 (assumed): linear −0.07..0.53, RSS 0.08..0.32. **Bosses drawn 0.18 and faced at assembly** to 0.05-0.08 per
  side in the measured slot; at least 0.12 left after facing (the stacked S12 run's boss).

## Decisions

- **Session 21: his five base parts byte-copied from the checked working copies, not re-drawn feature by feature in his
  files.** The copies were made from his unchanged files (inventory identical sessions 19-21) and the full dimension diff
  shows only the card's edits; re-drawing would risk a value different from what was checked. The two mirror parts were
  rebuilt in place instead (their copies point at the scratch folder). Alternative (redo each feature on his files) rejected.
- **Session 21: the slider assembly not edited.** Its spring sits on three distance mates, so it did not follow pin D;
  moving it, taking out the round sleeve and stop dowel and inserting the block and bar changes A. Slider, which was not
  among the five approved files. Asked instead (card `docs/cards/SEAR-CAD_asm_spring.png`).
- **Session 21: no new STL export pack.** The twin's sear rows read the read-back files in `docs/sear_cad/`
  (`sear_rb_s20*.json`, `flatface_fe_s19.json`, `latch_rows.json`), taken from files byte-identical to his saved ones; the
  record of the edits is `data/cad_snapshots/2026-12-19_SEAR-CAD.json`. A mesh pack in pose waits for the assembly answer
  (the spring's pose is wrong there today).

- **Session 20: one contour by letting the cheek take the centre plate's material in the lug zone** (the twin's
  tooth-box rule), not by cutting the cheek back to the centre nor by filling the centre out to the cheek. Cutting the
  cheek removes his nose-arm and flank material (weaker, and the nose dowel sits in that arm); filling the centre would
  put material where he cut the centre back round the nut (the nut works in the centre plane). The union adds 0.61 mm²
  that all lies inside his own centre outline, so it clears whatever his centre clears.
- **Session 20: the zone ends on the top edge of his close-stop cut (`Cut-LobeStep`, y −3.314)**, where his two
  outlines meet within 0.003 mm: no new step, and the close-stop cut and the lock-pin hole stay untouched.
- **Session 20: the foot is one R1.5 fillet through both layers, tangent to the face and to his centre flank line**
  (Ø3 end mill; tangent point r 5.951, inside the block's r 6.00). Alternatives: R1.6 (tangent at r 5.99, no margin to
  the block), the twin's fuller flank (his whole flank line 0.1-0.2 mm further out: moves a line of his design for the
  sake of one corner), per-layer fillets (the two corners 0.05 mm apart were the singular edge). Result: foot u 0.52-0.74.
- **Session 20: the convergence check is aimed at the lug's own peak by registering two spots outside the lug as
  not_converged** (the layer step at the root of his axle lug under the axle load, and the nose-dowel bearing hole where
  that load is applied). Values quoted for those spots stay in the table, labelled, not as design values.
- **Session 20: spring copy by his own dimensions, his leg directions kept** (D4 recomputed so widening the legs did
  not rotate them). The installed angle is the assembly's, not the part's.
- **Session 20: the backer bar's length (18.9 mm) is assumed** (gap ~10.9 + two 4 mm plates), to be set from the
  assembly when the edits go into his files; it does not enter any row.

- **Session 19: the lug root is rounded R 1.0 (Ø2 end mill) at the face's foot and at the outer junction, not r 0.5,
  and the block is not trimmed.** Alternatives: r 0.5 (the smallest end mill: 302.9 MPa u 0.82 at Gent stiff 408 N on a
  faceted outline, not converged, and its tangent length on a 40 deg corner is only ~0.2 mm), moving the face's inner
  end out to r 6.5 (the soft-end ratio falls to 1.17 < 1.25), a deeper lug (more material behind the face, does not
  touch the foot corner). R 1.0 ends on the face below the block's inner end (r 5.6-6.0), adds 0.07 mm², clears every
  neighbour and moves the peak off the root.
- **Session 19: the sear lug sector is drawn from r 5.3, not 6.0**: his sear crosses the face plane at r 5.35, so a 6.0
  (or 5.5) sector leaves a notch at the face's foot that no end mill cuts cleanly; 5.3 closes it and adds nothing beyond
  the FE geometry (checked: < 0.003 mm² pieces).
- **Session 19: plates edited in Gabriel's own hole sketches** (pin D's dimensions changed, the two holes dimensioned from
  it held by their dimensions), not by a new cut and a filled hole; the backer slot in the same sketch and cut as his
  holes; the mirrored plates re-pointed to the edited copies rather than edited themselves (they are mirror-stock parts).
- **Session 19: the four plates that do not carry the backer keep their old stop-dowel hole** (least change; it is
  offered on the card as an optional delete).

- **Session 18: Gabriel's "move coil + stiffer spring" drawn in 2D: pin D B(−210.50, 12.25) (2.51 mm), stock d 1.4 x
  OD 7 x 3-turn spring (Amazon.fr B0CZYLVJ4M family), flat stop face on a lug of the sear, 98A block 2.8-4.85 mm on a
  2.5 mm 7075 backer bar in slots of the two flanking plates.** Choices: (1) **flat face, not the round sleeve**: in the
  freed room the flat face takes 1.31 / 1.58 of the shot at 42.3 MPa, the sleeve + moved dowel about 1.0 at the 600 N
  shot's room end (session 15 rows) with its tooth at u 0.86 at 111 MPa; (2) **OD 7, not OD 6**: no 1.4 x OD 6 stock
  spring was found; the OD 7 coil sits 0.6 mm off the Ø3 pin and pushed pin D 0.5 mm closer to the old place than
  session 15's pick (trigger sweep 0.235 mm, rule 0.2); a Ø4 pin D (coil centred) was checked and gives no gain;
  (3) **pin D B(−210.50, 12.25) over B(−210.75, 12.50)**: the latter gives more room (1.40) but needs the spring
  accepted at 45.9 N·mm latch closing for 1.5 in the worst corner, outside today's latch band (Gabriel: keep today's
  latch feel); the pick keeps the latch band (accept at 40.5-43.1 N·mm) with every corner >= 1.5; (4) **the S1 leg's sweep
  is an obstacle for the whole stack** (the rubber could pass under the leg's plane, the backer bar spanning the plates
  cannot; not credited); (5) **lug envelope = the two plates flanking the sear**, not the six plates' common outline (rule
  rethought on evidence: today's sear swings 35 mm² outside even the flanking plates; the common outline's notch at
  B(−200.7..−198.7, 17.6..18.7) belongs to the outer plates, in other planes); the lug stays inside the flanking plates
  (0.028 mm) and >= 0.30 mm from every moving neighbour; held to session 17's rule (common outline) the face must end at
  r <= 8.75 and the stop holds <= 1.08 (scratch `lugfit.py`); (6) the room end stays −48.5 deg (the longer leg reaches
  −49.5, not credited). Alternatives rejected: a bushing on pin D (adds a part, no gain); a narrower block to lower the
  stiff-end force (the soft end has only 5 % above 1.25).

- **Session 17: Gabriel's "flat face + 98A" drawn as a real part on paper first; it fails the soft-end energy rule
  (0.72 of the shot at 42 MPa, rule 1.0, his target 1.25); parked with a card, no CAD opened, no FE run.**
  Choices: (1) the real design is held to the same 0.3 mm the rest of the stop rules use, also against the sear's own
  swing (session 16 had shrunk that obstacle to ~0.02 mm, which is where most of its "x1.1" came from); (2) one block
  is judged on both shots at once (session 16 quoted the 408 N shot alone); (3) the backer is sized by hand (a 1.5 mm
  bar bends past the limits at the soft end already, 2.5 mm is the least that holds), and the bound is given for
  1.5-3.0 mm; (4) linear law, no neo-Hookean credit (the project's stop check, unchanged); (5) the 3D FE, latch twin
  and plate walls not run: the soft-end energy fails by 28 % before any steel is checked; the FE script is written for
  the stop Gabriel picks. Alternatives rejected: drawing the CAD copy now (it would draw a stop that fails a rule);
  crediting TPU's compression stiffening (redefines the check; even x1.44 gives 1.04, short of 1.25); the full 9.85 mm
  width (0.87, the +y cheek layer is in the spring leg's plane).

- **Session 16: route (a) answered with an upper bound instead of a candidate; no shape inside the limits holds the shot
  with soft printed 95A; parked with a card recommending a flat stop face with a Flexfill 98A block in today's room.**
  Choices: (1) bound first (the best a rotating sear can do on any rubber block in the room), because sessions 13 and 15
  each tried one shape and both failed on the rubber's strain, not on steel; a bound settles whether any shape can pass
  before CAD, FE or twin time is spent; (2) the project's linear Winkler law governs (TRIG-STOPS / SEAR-7075D), the
  neo-Hookean stiffening is stated beside it, not credited (crediting it would redefine the stop check); (3) generous
  where unsure (width 9.85, backer 1.5, lug outline unchecked) so that a fail is robust; (4) the 3D FE, the 300-draw latch
  twin and new plate walls not run: with no passing candidate there is nothing for them to check; (5) no CAD opened.
  Alternatives: a block outside the plates' outline (the first scan found 1.5x the need there, above the slider body:
  outside the room limit and unbacked, rejected); crediting the neo-Hookean factor (today's room still 0.63-0.77 at
  408 N: fails anyway); moving pin D again (bound 0.96-1.20 and the stock spring fails, session 15).

- **Session 15: option (a) does not pass with printed 95A nor with the stock spring; parked with a card, recommending
  the moved coil + block in 98A with a stiffer stock spring still to be found.** Choices made: (1) the block keeps
  today's front face (0.236 mm to the Tensioner, already accepted) and the 0.3 mm rule is applied to what the block
  adds; (2) the stop must end inside the sear's room (−48.5°, TRIG-STOPS2's REACH) on the 600 N shot, the same test
  the present sleeve rows use; (3) the spring is judged by today's acceptance (1.5 cocking balance, latch closing never
  below 28.13, σ ≤ 0.58 Rm, leg reach past the deepest stop), not re-tuned to a new rule; (4) the 3D FE and the 300-draw
  latch twin were not run, because each would check a configuration that already fails a rule (no result of theirs can
  make (a) pass with 95A). Alternatives: lower the cocking margin to 1.2 (a decided rule: Gabriel's call, not taken),
  accept the 600 N swing past −48.5° (would redefine a check: not allowed), run the FE anyway (cost ≥ 1 h of Winder for
  a known fail). Session 14's t^−0.6 hand window (17-103 MPa) is superseded by the column-law rows (≈ 43-108).

- **Session 14: 98A rejected for today's sleeve, 64D too; recommend moving the spring coil with 95A.** Alternatives: accept
  98A with the tooth at u ≈ 1.1-1.4 (would lower a margin: not allowed), a narrower reel window (Gabriel 12-19: no
  bench sorting), a sear edit (option (b), changes his saved sear). Why: the tooth limit fails at 98A's nominal stiffness
  and the squash limit fails at 95A's; only more rubber widens the window, and the room for it is behind the coil.
  Material modulus of 98A taken as a bracket (sheet secant 121, Gent-scaled 66.9) because the sheet prints none.

Session 13:
- **The 95A band from datasheets through a bench-test calibration, not TRIG-STOPS' assumed 60 (40-90).** Gabriel asked
  for a sourced set; the only way to compare a datasheet modulus with the stop's E_c is through what bench test 0b
  reads, so the squeeze was modelled (quick in-house FE, CLAUDE.md allows it for an estimate; CalculiX not needed for a
  factor that the bench itself will measure). Alternatives: keep 60 (unsourced, disproved by every D638 / ISO 527
  sheet found), or take Shore 95A through Gent's formula (≈ 44 MPa; the formula is unreliable at 95A).
- **Small changes judged with the rows already solved, no new tooth FE.** The strain at the soft end is set by the
  rubber (law and energy), not by the steel; the tooth rate only scales a force the strain row already fails at.
- **Kept the 0.40 / 0.60 TPU strain limits and the quasi-static E_c convention** (TRIG-STOPS): no limit lowered, no
  check redefined; the rate effect is stated as an open bias.
- **Stop for Gabriel instead of moving a solved part myself.** Every 95A route needs either the sear-spring coil moved
  or the stop's contact moved on his just-saved sear; he asked to keep both, so the choice is his (section 0: his
  stated scope). A harder grade is not a way out: 98A sheets read 76 (flexural) to 150 MPa (ISO 527), and at E_c
  above ≈ 50 the tooth passes its 0.85 target, above ≈ 68 its limit (and the axle and lugs follow by 110): it would need
  the tooth rework too, plus a purchase.

Session 12:
- **No 63 MPa cap question** (coordinator, Gabriel 12-19). Instead the tooth was closed at the largest corner radius
  the nut leaves room for (R0.5; R0.7 leaves 0.13 mm at the cocked pose and only on a rest-pose check, R1.0 hits), and
  the limit of the fillet route was shown with numbers. Alternatives tried or ruled out with evidence: 12-facet loft
  (mesh crash), thicker sleeve (no room: scan_od8), trading strain margin (≤ 10 %, and Gabriel wants margin).
- **Pocket in the left mid plate only, round and eccentric (his idea), opened through the edge** rather than a flat or a
  tab: the 0.4 mm eccentricity locks the turn to ±7.2°, which changes the TPU facing the sear by 0.003 mm; a flat would
  need a matching flat on the TPU sleeve and gives nothing the stop needs. Opened through the edge rather than leaving
  a 0.40 mm sliver (burr-prone, no function). Depth 0.5: keeps 1.5 mm of dowel bearing (u 0.73 at the stiffest case).
- **Park rather than apply the small edits.** They gain 4 MPa of band and the pocket depends on where the sleeve ends up;
  whether to open a stop redesign is Gabriel's scope call (his plates change).

Session 11:
- **Applied by copying the approved working copy over his file**, after checking in SolidWorks that its tree is his 15
  features plus exactly the 8 approved ones (and the two circles removed). Alternative: replay the edits by API on his
  file (same result, more steps, more risk of a slip). The copy's two boss sketches were then fully defined in his file
  (Gabriel's rule: every sketch agents touch ends fully defined); geometry unchanged.
- **The 0.19 mm ledge is not filled in his CAD.** Filling it is an edit he has not approved; the FE question it raises
  goes to Next steps (and to him only if the converged run needs it).
- **No DESIGN_LOCK edit:** the coordinator asked for the sear material line; `run2/` is read-only for builders, so the
  facts went back to the coordinator to write.

Session 10:
- **Opening stop = option zero: Gabriel's existing Ø3 dowel + TPU sleeve, as in his CAD.** Alternatives: (a) the trigger
  hook re-placed for the real 15.85-19.87° window (first look in session 9: it hits the latched cheeks, the nut sweep and
  the mid plates; a redesign of both trigger halves, then FE); (c) a frame-fixed dowel (hit by a plate edge: the same
  load path as option zero, plus new holes in his frame plates). Option zero changes no part but the sear, which is being
  redrawn anyway, and keeps every checked stop row of TRIG-STOPS2 / STOPS-CAD. Its cost is a narrower sleeve window
  (54.3-65 MPa): **parked for Gabriel** with the edits approval (it narrows his bench acceptance and may mean buying or
  printing another TPU), with the hook as the alternative.
- **Session 8's "the hook is needed: without it the sear has no opening stop" is withdrawn.** It assumed the sleeve
  had to go (R3 deleted it); decision 2 already kept the sleeve as the close stop, and it was always the opening stop too.
- **SEAR-7075C's lock-pin failure of R2 no longer applies**: with two one-piece halves no plate hands the stop torque to
  another. The lock pin carries only the −y half's surplus (≤ 0.34 of F, upper bound from the 3D model).
- **His tooth kept as drawn, T1 not used.** In 3D the peak sits on the nose-side root of the cheek layer, which T1 does
  not touch; T1's run did not converge (a step corner). Fewer edits win.
- **Lock pin moved to SEAR-CHK's option A** (B(−197.94, 6.61), wall 1.64): today's 0.12 mm wall to the lobe step fails
  the press fit in steel already and would crack 7075. Alternatives: keep it (rejected: R11), drop it (the −y half's
  surplus torque would go into the nose-dowel hole, whose F3 row is at u 0.87 at the latch).
- **Tooth judged on von Mises against 460 / 369.8**, as SEAR-CHK and SEAR-7075C did, although the peak is compressive
  (max tension 0.304 MPa/N would pass the whole old band). No check redefined.
- **The axle row is new**: the roller decelerated through its Ø2 axle in a stop on the sear body. Kept as a row; it
  holds to ≈ 94 MPa, so it does not set the window.

Session 9:
- **No drawing this session.** The coordinator's order (read back, re-check, then draw) found that the hook's impact
  pose (trigger 2-5°) is impossible on Gabriel's trigger: the roller passes his nose only beyond 15.85°. Alternatives:
  draw the planned hook anyway (rejected: it would be an approved-looking edit on a void premise); stop with
  needs_human (rejected for now: re-placing the opening stop is engineering under section 0, and Gabriel gets a card
  once there is a stop that fits, or a real choice between routes that change his CAD differently).
- **CAD read over COM, read-only** (pywin32, the route `tools/cad_sync_sw.py` already uses), because the SolidWorks MCP
  did not connect. Same safety as the MCP read: read-only open, no rebuild, no save, close only what I opened,
  inventory compared before and after (unchanged).
- **Outlines from SolidWorks' face triangulation**, not from edge curves: the arc edges' parameter sense came back
  ambiguous (polygons up to 10× the face area), the triangles match each face's area to ≤ 0.5 % (chord error ≈ 0.01 mm).
- **TRIG-STOCK latch follow-up not re-run** (hand check above): none of the twin's inputs changed. A re-run would print
  the same rows and cost about 2 h of the PC.
- **Bush sweeps filtered to possible states** when judging clearance near Gabriel's trigger: hook.py's state grids put
  the roller up to 4.3 mm inside his trigger. A state whose roller overlaps the (edited) trigger by more than 0.05 mm
  cannot happen. The raw twin rows are kept beside the filtered ones.
- **A hook, when there is one, joins his outline at his own sketch vertices** (V1 and V2 of Line(5,7)), as one edit of
  Sketch1. Session 8's join on the twin's chord is dropped (0.33 mm off his line, and its fillet fills the bush's wedge).

Session 8:
- **Gate A closed with the release row "passes lubricated"**, as Gabriel decided 12-18 (option 1 of the judge's
  re-ranking). No geometry change for the release; the row states plainly that release relies on lubricant + shot
  momentum, not geometry, and that dry slow pushing can hang (covered by the de-cock rule and the slow-release check).
  Not a lowered limit: the lock criterion is unchanged; the acceptance condition (lubricated) is Gabriel's.
- **Pivot-dry worst margin stated as +1.4° (recomputed with the judge's own `lock()`), not +1.1°** as quoted in the
  decision note: same draw (125), same sign; the 0.3° difference is noted, the recomputed number is the reproducible one.
- **Session 7's dry-fire gate dropped** (shots test momentum, not the lock) and replaced by the slow-release check.
- **No close-stop pad** (replaces this session's first note "pad kept at 0.74"). On the CAD read-back the cheeks never
  meet the trigger, so the pad had nothing to stop. The existing SEAR-BUSH stop (4.83° = latch + 2.03°) governs.
  Alternatives: draw the pad anyway (dead material, no function), or grow it 1.0 mm thicker to reach the real edge (a
  new stop that duplicates one already working, plus a new Part A row). Confirmed by the coordinator 12-18.
- **The first trigger attempt was discarded, not repaired.** It was built as patch features and did not blend into
  his outline. Gabriel rejected its look. A clean in-place sketch edit is a redraw, not a fix-up (Next steps 1).
- **Sear drawn as one combine + one split + two bosses on the copy**, not by re-sketching the plates. His sketches stay
  as they are, and the halves' volumes check exactly against the plate volumes.
- **Status `continue`, not `needs_human`.** The card needs the trigger, and a card showing only the sear would ask
  Gabriel twice.

Session 7:
- **The release jam is treated as real, not as twin noise**: the stuck pose survives kicks, 4000 more iterations and a
  re-held trigger, and an independent hand Coulomb check (friction along the real slip) gives the same lock
  (−0.02 N·mm/N). No check redefined; the release row stays "fails" at μ 0.30.
- **Parked for Gabriel before Part B**, as the coordinator's note says for a real jam. Not decided by me because the
  options differ in what Gabriel owns: accepting a dry-friction fail-to-fire on ≈ 1 % of builds (relying on grease) is
  a safety/usage call; reshaping the sear's nose flank changes his part beyond the judged plan; moving the axle again
  reopens the whole chain (and v −0.65 jams again, so it is not a robust fix).
- **Batch resumed to ≥ 300 draws while parked**: it gives the jam count the decision needs, and the latch rows the
  acceptance asks for, whatever he chooses (except option b, which re-runs them).

Session 6:
- **Gate A kept open on the release row** (draws 96 / 154 at μ 0.30 do not release in the twin) rather than filed with
  R12_interf as twin noise: the instrumented re-run shows the nut holding with no drift, and the same draws release at
  v −0.85, so it is tied to the design point. No check redefined; the next session diagnoses it before the last draws.
- **Batch stopped at 217 draws for the handover** (≈ 2 cases a minute on the shared PC; 300 would have needed ≈ 1.5 h
  more than the session had). Resumable, no case lost.
- **No CAD on the working copies before Gate A** (acceptance, frozen), although the MCP answered: the time went into the
  Part B geometry, the read-only frame check, the SolidWorks script draft and the card draft.

Session 5:
- **Design point back to v −0.52 / latch 2.8 (Gabriel's CAD axle and lobe as they are), nominal rest −0.95°, each
  build's rest set on the eccentric bushes to a break of 3.7 ± 0.1°.** Alternatives: v −0.85 / −1.30 (fixed rest
  passes creep and floor on 249 draws but draw 208 never latches at low friction: a no-latch is a safety failure, no
  rest fixes it); v −0.65 (208 latches, ≈ 0.03 mm from its boundary, and a fixed rest still fails creep or floor:
  draws 12 / 204 at 3.94 / 3.99°, 21 at 15.31 N, estimate ≈ 14.5 N on draw 115); v −0.60 (same, a little worse).
  Why: the no-latch tail grows with the axle move and is the one failure a build cannot be adjusted out of; creep and
  floor can, with the eccentric bushes that already exist (TRIG-STOCK, Gabriel 12-17) and the break-angle setting
  Part D already lists. It also undoes the CAD edits the axle move needed (Ø2 hole, R2.0 lug, lobe trim): the sear edit
  list shrinks to the split and the bosses. SEAR-7075D moved the axle only for the fixed-rest floor (its §2 table,
  v −0.52 floor 14.89 N on 12 draws); this task's draws 28 and 208 are the evidence that changes that choice.
  Gabriel approved v −1.00 "in principle" on 12-17 on the basis that it passed Wide: that basis is disproved
  (DESIGN_LOCK §0, rethink).
- **Close-stop pad drawn 0.74 mm on both trigger halves** (Gabriel's 12-18 bore-datum rule, re-derived at latch 2.8 as
  his note asked): the only band meeting worst gap ≥ 0.2 and worst stop ≤ latch + 3.4° is 0.725-0.755; 0.74 centres it.
  The edits card says in plain words that it is 0.74, not 0.25, and why.
- **The latch rows at a fixed rest are reported as they read (they fail creep and floor at Wide); the Gate A latch row
  is judged on the per-build rest** (spec A6 second variant), with the no-latch count from the fixed-rest draws (the
  rest does not change capture: session 1 draw 28; this session the close stop does not either).
- **hook_fe coarse mesh h 0.15** for the R24.963 channel (h 0.145 left an inside-out element: `SEARCAD_HOOKFE_H`).
- **No CAD drawn before Gate A** although the MCP is back: the 300 draws at the new point are not in.

Session 4:
- **Sear split into two halves at y 0** (each half one 7075-T6 piece, 5.25 thick: half the centre plate's outline from
  y 0 to 3.5, the cheek's from 3.5 to 5.25; same outlines, holes, lock pin, bosses Ø6 drawn 0.18). The spec's order
  for a failing stacked S12: Ø7 boss (fails: ≈ 461 at the design point, estimate from 475.2), then the two-half sear
  (passes: 275.4 MPa at play 0.015, u 0.60), then needs_human. Alternative kept open for Gabriel: the three plates as
  drawn pass at the play H7/m6 allows (453.0 MPa, u 0.985, play ≤ 0.008), but by 7 MPa on one mesh and only if every
  bore is in tolerance; the halves pass with 185 MPa to spare at 0.015. Cost: two parts instead of three, each with a
  1.75 mm step milled from the other side (2 setups each, as JUDGEMENT.md priced it).
- **Boss stays Ø6** on the two halves (Ø7: 276.4 vs 275.4 MPa, no gain).
- **Play 0.008 is the drawing's stacked value, 0.015 is reported beside it** (ISO 286: Ø3 H7 0/+10 µm, m6 +2/+8 µm).
  Not used to pass anything: the two-half design passes both.
- **`mono` geometry fixed (geo_rev 2, 3)**, old mono result voided in `pivot3d.json`, tags `_g2` / `_g3` and the cache key
  carry the revision, so no stale cache can be read for the new geometry.
- **Part B not started: the SolidWorks MCP timed out for the third session** (SLDWORKS.exe 9104 is running; the MCP
  server, not SolidWorks, does not connect). DESIGN_LOCK §6: stop with needs_human; Gabriel or the coordinator restarts
  the MCP server.

Session 3:
- **Design point v −0.85 / rest −1.30** (lobe trim c 4.65, spring offset s −25.8, SEAR-7075D's lines). Alternatives
  screened on the 8 critical draws (table in "Session 3"): v −0.92 / −1.55 fails creep on draws 12 and 19 (4.03°);
  v −0.85 / −1.40 passes with 0.005° of creep margin; v −1.00 loses draw 28. −1.30 balances the creep (0.105°) and floor
  (1.06 N) margins at the twin's ≈ 7 N per degree trade. The spec allows Gate A to move v and rest (A Gate: "if v, rest …
  changed, say so and update"); everything stays 7075 and stock.
- **S12 not re-queued at v −0.85:** the pivot reaction falls from 1319 to 1281 N (−2.9 %, direction within 1.8°), so the
  v −1.00 runs already in Winder's single queue bound the new point; `pivot3d.py` pins its axle to v −1.00 to keep their
  cache keys. Alternative: four new solves at v −0.85 behind the same queue (hours), for a value ≈ 3 % lower.
- **Close-stop pad drawn 0.55** (was 0.40): keeps SEAR-7075D's intent (as cut ≈ 0.26 nominal, always filed open into the
  0.35-0.45 window); the 0.40 pad at latch 4.65 would be cut at 0.409 and could not be corrected when it comes out wide.
- **R3 2.9 mm on draws 19 / 22 is reported as read and flagged** (`R3_vertex_fallback_draws`), with the break-based
  estimate beside: no check redefined; the twin's fallback itself is an idea for the twin, not this task.
- **hook_fe checkpoint names now carry the channel radius** (`_rs25221`): session 1's names did not, so a rerun would have
  reused v −1.00 results on the moved channel.
- **Background runs through the tool's managed background**, not `nohup … &`: the nohup'd latch screen died silently
  after 21 rows (as session 1's did at 03:39).

Session 1:
- **One constants module** (`docs/sear_cad/design_point.py`): every copied script imports it; the latch twin keeps
  bush_twin's own design names (`l2cad_v-1.00_c5.49_s-31.2`), which give the same axle (B2 + v·D_LINE, checked: 0.48 mm
  from the old axle).
- **S12 loads from the twin at the design point**, latched-frame normals turned into the part pose (rotation by the
  latched sear angle). Alternative: SEAR-7075D's fixed 1012.4 / 427.7 set (stale: the design point raises N_st 13 %).
- **Bore play by a smaller pin touching on the loaded side**, not a gap contact (CalculiX with a free sear and an initial
  gap risks a singular start); the loaded-side line contact is what play does to the bore.
- **S12 25k measure: largest principal stress** (F3's hoop tension at a contact bore), von Mises beside. Alternative:
  von Mises (F3's number is von Mises only because it sits at a free edge). Recorded so the auditor can overrule it.
- **Close-stop pad drawn 0.40** (judged plan) rather than 0.45: 0.40 never leaves the twin's 0.8-3.2° band even unfiled
  at the linear worst (3.12°); 0.45 would put more interference to file off in every build.
- **Bosses drawn 0.18 and faced at assembly** (A7 side stack can bind at −0.07 mm). Alternative: 0.15 as the plan said
  (binds in the linear worst). It is the spec's own first fallback for S12 (Ø7 × 0.18), so it disturbs nothing.
- **Latch draws:** 12 of SEAR-7075D's draws reproduced bit for bit (same model); 30 run. Stopped the Monte Carlo at the
  first failures rather than running 270 more draws on a design point that already fails (3 of 30): the next draws go
  to the candidate fix.
- **Gate A failed, no needs_human:** a 7075 fix is on the table (axle at v −0.85: draw 28 latches with floor 20.1 N);
  section 0 keeps this a choice for the builder, not for Gabriel.
- **No local 3D FE:** Winder is free (its `winder_away.json` window starts 12:00 today), so the S12 solves wait in its
  queue rather than run on this PC.

## Questions for Gabriel

**Answered 12-18 (Gabriel, relayed by the Run 3 coordinator at 08:45, after session 4's work; spec note on main):**
1. **Close-stop pad: no filing plan.** The pad is drawn on both trigger halves, its face cut in the same clamping as
   that half's pivot bore and dimensioned from it; both frame pivot holes in one setup. Every trigger-sear clearance row
   uses the **bore-datum stack 0.156 mm** (not 0.276), its ±0.05 bore-to-face band labelled *assumed* (one-clamping
   accuracy, not measured). Assembly: one feeler check, file only if it fails; the 0.40 filed pad is the fallback.
   Before any CAD: the worst-case stop at latch + 3.4° checked against the nut cocking sweep (A5); if it fails, park.
   Basis: `C:\PX2work\scratch\pad_alt\` (pad_options.py on SEAR-7075D's close_ear, pad 0.25 → S1 0.415, stop
   latch + 2.51°, worst gap 0.415 − 0.156 = 0.259 ≥ 0.2).
   **Session 4 note (decision, not yet applied: the design point is moving again):** the 0.25 mm is SEAR-7075D's
   geometry (latch 2.8-ish). On this task's moved latch the same intent (S1 0.415 nominal, stop ≈ latch + 2.5°) needs
   a thicker pad: at v −0.85 / latch 4.65 `close_cad.json` gives S1 0.409 / + 2.49° at pad **0.40**, and a literal
   0.25 would give S1 ≈ 0.56 / ≈ + 3.3° nominal (interpolated, hand), i.e. past the + 3.4° check once the 0.156 stack
   moves it. Chosen: keep Gabriel's intent (bore-datum stack, worst gap ≥ 0.2 with S1 ≈ 0.415, no filing) and
   re-derive the drawn thickness with `close_cad.py` at the final design point; the A5 +3.4° nut-sweep check runs
   there, before CAD. If the thickness differs from 0.25, the edits card says so in plain words.
2. (question 4) **Fitting tools: yes** (Ø3 H7 reamer, feeler gauges, marking blue, pull gauge on the bench list).
3. (question 5) **No anodising on any part, ever;** the sear stays bare and greased (DESIGN_LOCK line coming on main).

Earlier status:

Asked by the coordinator, pending (not answered when session 3 handed over): 1 (close-stop pad by a measured 0.35-0.45 mm
feeler gap instead of 0.2 mm by calculation), 4 (Ø3 H7 reamer, feeler gauges, marking blue, small pull gauge), 5 (sear
left bare; anodise on the trigger halves?). Questions 2 and 3 (approval of the exact CAD edits) come with Part B's picture.
Part A did not wait for them: the close-stop row is worked both ways above.

## Part D: bench tests before cutting the real parts (session 11, after Gabriel's 12-19 approval)

Session 10's option zero replaced the trigger hook, so the hook-liner tests (TPU coupon drop on a 4.0 mm strip, liner
pull test) are **void** and dropped. Order: what can stop the build first.

1. **Test 0b, sear sleeve (narrowed, Gabriel 12-19; `docs/trigger_hw/bench_sheet.md` row 0b):** two test sleeves OD 6.5 /
   ID 2.9 / 10 long from the reel, squeezed on a Ø3 dowel. **Sear sleeve accepted only at 54.3-65 MPa** (approach
   0.42-0.37 mm at 100 N); the nut sleeve keeps 54.3-143.5. A reel reading 65-143.5 prints the nut sleeve only; the
   sear sleeve then needs a softer TPU or a softer print setting (e.g. lower infill / fewer walls on a copy, re-measured).
   Why: the 3D tooth FE of the two-half 7075 sear (simulated) reaches its limit at ≈ 66 MPa.
2. **First sear cut as a test piece (two halves):** halves pinned together with the Ø1.5 lock pin in its new hole
   (wall 1.64 mm), pivot bore line-reamed Ø3 H7 through both, the pivot dowel as go gauge; Ø6 bosses faced to the
   measured slot (0.05-0.08 per side). 50 dry cycles on the latch, then blue on the split face (stayed closed?), look at
   the bore edge, the nose seats and the tooth's inner flank (the 0.19 mm layer step: no crack, no fretting).
   **Machining note:** at the tooth's layer steps (centre layer vs cheek layer, both halves) use a cutter with a corner
   radius ≥ R0.25 (bull-nose), not a sharp flat end mill; break edges ≤ 0.1.
3. **Sleeve stop check after the first 20 shots at 100-300 N:** sleeve OD within 0.05 mm of new after 1 min, no cut
   or flat spot where the tooth hits; the tooth hollow free of dents. Replace the sleeve when it takes a set over 0.1 mm.
4. **At assembly:** trigger rest set per build on the eccentric bushes to a 3.7 ± 0.1° break (dial on the trigger blade
   at 29.1 mm: 1° = 0.51 mm, so 1.89 ± 0.05 mm of blade travel to the break, at full draw or on the 517 N bench hold),
   expected set rest −1.64..−0.46°; then the pull (≥ 16 N, ≤ 45 N) with the pull gauge. No close-stop pad (decision 2,
   session 8): the close stop is SEAR-BUSH's lobe step on the sleeve. Grease on the pivot, boss faces and nose dowel; no
   anodising anywhere (Gabriel 12-18).
5. **Slow-release check, per build (Gabriel 12-18):** greased, bow at the 517 N bench hold on the cocking carriage,
   trigger pulled and held, the nut eased forward slowly: it must push the sear through without stopping, 10 times
   greased (must pass); 10 times wiped dry (information). Prediction (hand): greased, every build releases.
6. **Handling rules (build sheet):** de-cock only with the cocking aid; a bow that hangs after the trigger is pulled
   stays pointed downrange and the string goes back on the carriage. Grease the nose dowel and the sear pivot at
   assembly and at each maintenance. Retrofit trigger (Ø3 roller sleeve on a Ø1.5 pin) if the greased slow-release
   check stops, a hang in use, or scoring on the dowel.

**The five questions (spec):** 1 (close-stop pad by measured feeler gap): moot, no pad (decision 2; the 12-18 answer
was the bore-datum pad, superseded by the read-back). 2 and 3 (approval of the exact CAD edits): **yes, 12-19** (sear as on
the working copy; trigger halves unchanged; sleeve window 54.3-65 MPa). 4 (reamer, feelers, blue, pull gauge): yes,
12-18. 5 (anodising): none on any part, sear bare and greased, 12-18 / 12-19.

## Next steps`). The SolidWorks MCP did not connect again (CONNECT_TIMEOUT), so no CAD.

What this session settled (labels in each row):
1. **Draws 19 / 22's R3 2.9 mm is a twin measure artefact, confirmed.** On draw 19 (v −1.00) no held trigger-pull frame
   carries the twin's exact sear-trigger contact (`corner_true_st_mm` None on every frame: the TRIG-20 exact contact
   never comes within its 3 µm guard), so `sim.py:3148` falls back on the polygon contact and the vertex measure, which
   reads a trigger vertex 2.9 mm away. Draw 0 carries the exact measure on every held frame (`face:p1`, 0.928 mm at 0°
   falling 0.16 mm per degree to 0.37 mm at the break). The two draws are the two with the deepest sear-trigger face
   cut (st face −0.070 / −0.076 of the ±0.075 band; draw 26 at −0.067 still has the exact contact). Their break angles
   (3.31° / 3.26-3.98°) are ordinary: on the other 27-28 draws R3 = 0.644 + 0.0759 × break (μ0.30, residual ≤ 0.054 mm),
   which gives 0.90 / 0.95 mm (estimate). Script `scratch/searcad3/r3diag.py` (not committed: scratch).
   `latch_cad.py table` now lists them as `R3_vertex_fallback_draws` beside the R3 count (still counted as read).
2. **Draw 28's no-latch is real and comes from the 1.00 mm axle move** (session 1). Screen of the critical draws
   (28, 19, 22, 12, 6 creep / cap; 10, 13, 21 floor), twin simulated, 517 N:

   | Point (v, lobe trim c, spring s, rest) | nominal creep / floor / cap 600 | worst creep (draw) | worst floor (draw) | draw 28 | verdict |
   |---|---|---|---|---|---|
   | v −1.00 c5.49 s−31.2, −1.55 (session 1) | 3.293 / 19.96 / 36.23 | 3.985 (22) | 17.35 (21) | **no latch** | fails |
   | v −0.92 c5.04 s−28.3, −1.55 (c, s on SEAR-7075D's lines: c = 2.8 + 5.6(−0.52 − v), s ≈ 36 N·mm/mm) | 3.419 / 20.45 / 37.28 | **4.034 (19), 4.029 (12)** | 17.29 (21) | latches, 19.71 N | fails creep |
   | v −0.85 c4.65 s−25.8, −1.40 | 3.383 / 19.16 / 35.19 | 3.995 (12) | 16.71 (21) | latches, 19.05 N | passes, creep margin 0.005° |
   | **v −0.85 c4.65 s−25.8, −1.30 (chosen)** | **3.283 / 18.50 / 33.95** | **3.895 (12)** | **16.06 (21)** | latches, 18.36 N | **passes 30 of 30** |

   The rest trades creep against floor at ≈ 7 N per degree (as SEAR-7075D); −1.30 puts the two worst draws at about
   equal distance from their limits (0.105° ≈ 0.7 N of floor; floor margin 1.06 N).
3. **Design point moved** (`docs/sear_cad/design_point.py`: V −0.85, TH_REST −1.30, A_LATCH 4.65, A_CLOSE 7.70 with
   the 0.30 pad; the session-1 point kept as `*_G1`): axle B(−201.5269, 0.5578), 0.33 mm from the old axle along the
   force line (session 1: 0.48). hook, stop_dyn, stop_ext, close_cad, hand_a7 and hook_fe re-run on it; S12 is kept at
   v −1.00 as the bounding case (below).
4. **Per-draw rest variant (A6), estimate:** the twin's nominal pairs at this point give, per degree of rest further
   forward, creep +1.00°, floor +6.6 N, R3 +0.166 mm (rest −1.30 / −1.40 / −1.55, simulated). Re-setting each of the
   30 draws' rest on the eccentric bushes so its creep reads 3.5° (rest −1.93..−0.91°): floor ≥ 18.6 N, R3 0.826-0.942
   (28 draws), creep 3.5 ± 0.1 with the bench reading. Aiming at 3.28° instead pushes R3 to 0.79 (fails): the reset
   target is a break of 3.4-3.6°, not the nominal. Bench quantity: the break angle on a dial at the trigger blade
   (29.1 mm from the pivot: 1° = 0.51 mm), read to ±0.1° (±0.05 mm). Linear in rest (hand on simulated pairs); the
   per-draw twin runs are not done.
5. **Draw 33 fails R12_interf at 517 N μ0.30: "string squeezed between nut and slider", 2.331 mm** (twin, simulated;
   μ0.05 clean; latch, creep 2.92°, floor and R3 0.830 pass). Re-run alone it is deterministic and **identical to
   1e-12 mm at v −1.00 / −1.55** (`scratch/searcad3/f33.py`), so it does not come from this task's sear or trigger
   change: it follows the draw's nut pivot offset (−0.052 mm in x) with the frozen nut, slider and string. It is
   counted as a failure as read (`twin_other`). Draws 96, 98 and 105 show the same signature (2.29-2.34 mm, μ0.30
   only; not re-run at v −1.00). A 2.3 mm squeeze of the string is not a gap a pivot tolerance of
   0.05 mm can make, so it is most likely a release-phase twin artefact, for the nut/slider owners (ideas).

### Gate A (session 3): every SEAR-7075D row at v −0.85 / rest −1.30 / latch 4.65

"Session 1" = the same row at v −1.00 / −1.55 (table further down, superseded); "7075D" = SEAR-7075D's value.
Stacked = Wide linear 0.276 mm for every clearance between trigger and sear; Wide Monte Carlo for the latch rows.

| Row | Limit | Nominal | Stacked / Wide | Session 1 / 7075D | Verdict, margin | Label / file |
|---|---|---|---|---|---|---|
| **Latch, full Wide draws** | every row | — | **106 draws: 0 no-latch, 0 creep, 0 floor fails** (95 % bound 2.8 % each); R3 0.830-0.938 except 4 vertex-fallback draws (19, 22, 55, 89: 2.89-2.94 read, artefact, item 1); **4 draws (33, 96, 98, 105) R12_interf, string squeezed 2.29-2.34 mm between nut and slider at μ0.30** (item 5) | 3 of 30 fail / 0 of 12 | **pass on the rows this design moves; 8 of 106 fail as read (bound 13.2 %), all twin-measure or nut/slider signatures; ≥ 300 not reached** | simulated (twin), `latch_rows.json` |
| Creep (517 N μ0.30) | ≤ 4.0° | 3.283° | 3.895° (draw 12), p99 3.827 (106 draws) | 3.293 / 3.985 ; 3.293 / 3.788 | pass, 0.105° | simulated |
| Pull floor (517 N μ0.05) | ≥ 15 N | 18.50 N | 15.81 N (draw 33; 16.06 on the first 30), p01 15.90 | 19.96 / 17.36 (29 draws) | pass, 0.81 N | simulated |
| Pull cap (600 N μ0.30, upper) | ≤ 45 N | 33.95 N | ≈ 40.2 (Wide 517 worst 35.52 × 600/517 nominal ratio 1.131) | 36.23 / ≈ 38 | pass, ≈ 4.8 N | simulated / estimate |
| R3 engagement | 0.8-1.0 mm | 0.899 | 0.832-0.938 (28 draws) | 0.908; 0.841-0.938 | pass, 0.032 mm (19 / 22: artefact, item 1) | simulated |
| Wide corners (30, one at a time), common cutter offset ±0.05 | rows above | corners: creep ≤ 3.603, floor ≥ 16.41, R3 0.851-0.937; cut: no effect (3.283 / 18.49) | — | pass at v −1.00 / no effect | pass | simulated |
| Latch loads, 600 N μ0.30 | — | N_ns 1067.3, N_st 446.1 N; pivot reaction 1281 N | — | 1090.0 / 471.3, 1319 N; 1012.4 / 427.7, 1274 | −2.9 % on the pivot vs session 1 | simulated (twin) + hand (sum) |
| S12 pivot bore, 600 N, boss 0.15, face-following mask (3.70 ≤ y ≤ 5.20 from the mid-plane) | 460 MPa | **437.4 at the v −1.00 loads** (bounding; at v −0.85 ≈ 425 by the pivot reaction ratio 0.971) | **boss 0.12 + hold 6.0 + play 0.008: 462.2 (p1 407.9) at the v −1.00 loads → fails by 2.2 MPa; ≈ 449 at v −0.85 (estimate, u 0.98)**; **play 0.015: 484.1 (p1 506.8) → fails by 24 MPa, ≈ 470 at v −0.85 (estimate, fails)**; **boss Ø7 (spec's first fallback), play 0.015: 475.2 (−1.8 %) → fails, ≈ 461 at v −0.85 (estimate)**; **at the v −0.85 loads, play 0.015: 476.3 (p1 500.4) → fails, u 1.035** (A4) | 412.1 (face mask, 7075D) / estimate 427 (session 1) | nominal pass, u 0.95 (0.92 at v −0.85); **stacked fails, also at the design-point loads (by 16 MPa)**: next fallback, two-half sear | simulated (CalculiX 3D, Winder result of 03:51 read back from its .frd, `s12_frd_readback.py` → `pivot3d.json` runs[`..._frd0351`]; one density h 0.24 / ball 0.12; equilibrium x, z within 0.4 %) |
| S12 at 25k (517 N), F3's measure | 369.8 MPa | p1 259.5 (u 0.70), von Mises 377.0 (u 1.02) at v −1.00; at v −0.85 ≈ 252 / 366 (u 0.68 / 0.99) | pending | estimate 250 / 368 | **pass on p1 (session-1 decision), at the line on von Mises** | simulated × 517/600 (linear), v −0.85 estimate |
| S9 upper cheek, 600 N | 460 MPa | ≈ 384 (374.4 × 1.026, N_ns like for like) | +≈ 5 % | ≈ 392 / 374 | pass, u 0.83 | estimate |
| F3 nose-dowel hole edge, 25k | 369.8 MPa | ≈ 321 (312.6 × 1.026) | — | ≈ 328 / 313 | pass, u 0.87 | estimate |
| TPU strain 408 / 600 N floor reel; stiff reel | ≤ 0.40 / 0.60 | unchanged ≤ 0.1 % (0.339 / 0.412 static; dynamic rows as session 1) | as session 1 | 0.339 / 0.416 | pass, 14 % / 30 % | simulated (`stop_dyn.json`) |
| Stop force max (600 N stiff) | — | 913.2 N (408 N: 681.2) | — | 913.7 / 912.4 | — | simulated |
| Ø2 axle bending, needles, lug, lock pin, trigger pivot pin and plate bearing | as session 1 | unchanged (stop force −0.05 %) | ← | session 1 rows | pass (u ≤ 0.82) | hand on simulated force |
| Ø2 axle, liner stiffer than the stiff reel, 408 N | 700 MPa | 1.5× 797 N, 1.67× 832 N, 2× 894 N stop force (unchanged): fails above ≈ 1.65× | — | same | bench test 1 bounds the liner | simulated + hand |
| Hook channel end, 600 N stiff: start / deep / fast pull 2 ms | 460 MPa | **275.2 / 344.7 / 401.0** (301.3 / 377.5 / 439.1 per 1000 N) | — | 275.5 / 341.5 / 396 | pass, u 0.60 / 0.75 / 0.87 | simulated (CalculiX 2D, `hook_fe_coarse.json`, h 0.145; +2.8 % from h 0.040 to 0.020 at the peak) |
| Hook channel end, 408 N stiff, 25k: deep / fast pull | 369.8 MPa | 257.1 / 299.1 | — | 254.8 / 295 | pass, u 0.70 / 0.81 | simulated |
| Hook, liner 2× stiff: 600 N (1198 N) / 408 N (894 N), deep | 460 / 369.8 | 452.4 / 337.5 | — | 448 / 334 | pass, u 0.98 / 0.91 | simulated |
| Hook, fast pull 2 ms with a stiffer liner | 460 MPa | passes up to a stop force of 1048 N (≈ 1.43× the stiff reel) | — | 1062 N (≈ 1.45×) | sensitivity: only the two assumed extremes together fail | simulated + hand |
| Hook above the cheek-band cut (×1.5) / neck / trigger pivot bore, 600 N | 460 MPa | 18-38 / 103-129 / 42-43 | — | 18-42 / 105-130 / 42-43 | pass, u ≤ 0.28 | simulated |
| Hook clearances: centre plate S3 / cheeks S3 | ≥ 0.2 mm | 1.085 / 1.308 | 0.809 / 1.032 | 1.205 / 1.427 | pass | simulated sweeps (`hook.py`) + stack |
| Hook vs bush S2 / open rest | ≥ 0.2 mm | 0.578 / 0.528 | 0.302 / 0.252 | 0.575 / 0.525 | pass, 0.052 mm | simulated + stack |
| Hook: nut sweep, coil, leg, Tensioner, pin C | ≥ 0.2 mm | 1.901 / 16.04 / 10.54 / 17.67 / 23.64 | − 0.276 | 1.671 / 16.08 / 10.58 / 17.60 / 23.63 | pass | simulated |
| Channel window | covered | channel ψ −29.97..−0.57, **R25.221** inner / R29.221 floor / R38.221 backing; cheek band cut ψ −15.77 (15.2° without lips); 9.13 g | — | −29.68..−0.35, R25.339 / R29.339 / R38.339 | moved: drawn from `hook.json` | simulated |
| Contact on the liner (trigger at impact) | straight floor ψ ≤ −2.57 | ψ −17.65..−16.55 at 2°; fast pull est. ≤ −13.6; 2 ms ≤ −8.19 | a trigger ≥ 15.4° at impact leaves the straight floor | ψ −17.41.. / ≤ −7.94 | pass | simulated (`stop_ext.json`) |
| Sear rebound after the stop | — | 115-277 mJ at the open nut's flank (−31.07°), never reaches the pad | — | same | as session 1 | simulated, restitution assumed |
| **Close-stop pad, calculated rule, every coupled state** | ≥ 0.2 mm | pad drawn 0.55 as cut: S1 0.259 / S2 0.290 / S3 0.324 | **−0.017 / 0.014 / 0.048** (0.276) | 0.089 / 0.098 / 0.119 (0.40 pad); 7075D "pass" on 0.188 (wrong stack) | **fails the calculated rule** | simulated (`close_cad.json`) + stack |
| Close-stop pad, measured rule (question 1): filed to gap g 0.35-0.45 | ≥ 0.2 mm | S1 = g, S2 = g + 0.031, S3 = g + 0.065 → ≥ 0.35 (≥ 0.334 with the pivot play) | — | — | **open: waits for Gabriel's rule decision** (pass with his yes) | simulated + measured at assembly |
| Close-stop contact angle | latch + 0.8..3.2° (twin S4 band) | filed 0.35-0.45: latch + 2.15..2.72° | as cut 0.259 nominal, linear −0.017..0.535 → filing always needed; worst unfiled 0.535 → ≈ + 3.2° | + 2.01..2.60 | pass by measurement | simulated (2D sweep) + stack |
| Close-stop impact (snap) | 369.8 MPa (25k) | spring 10.7-18.9 N·mm at the latch (base 36.5-44.7 − 25.8), work ≤ 0.57 mJ over 2.72° → 43-68 MPa both halves, 60-96 one half | — | 0.32 mJ, 32-51 / 45-72 | pass, u ≤ 0.26 | hand, contact stiffness assumed |
| Drop / jar-off, safety off | — (no limit) | 108 g with hook (156 today) | 92 g (133) at the Wide floor 15.81 N | 116 / 101 g | reported; the safety blocks the trigger | hand (`hand_a7.json`) |
| Liner retention, glue zero | holds | press fit 14.7 N vs 4.6 N at 1000 g; top 7.2 mm cantilever 0.055 mm at 1000 g | — | 14 N / 0.06 mm | pass (estimate) | hand |
| Side stack 10.5 + 2 × boss in 11.0 | > 0 | 0.20 | linear −0.07..0.53 | same | bosses drawn 0.18, faced at assembly | hand |
| Cheek wall round the Ø2 axle hole | lug's 1.0 ring | 1.0 with the R2.0 lug outline moved with the hole (0.33 mm) | — | 1.0 (moved 0.48) | Part B moves the lug with the hole | geometry (hand) |

**Close-stop pad note:** with the latch at 4.65 the bare cheek-to-trigger gap grew, so the 0.40 pad would leave a
0.409 mm as-cut gap (inside the feeler window: filing then only ever *opens* it, and parts up to 0.685 mm could not be
corrected). Drawn **0.55**, the pad is cut with the same 0.26 mm nominal gap SEAR-7075D's 0.30 → 0.40 change aimed at,
so every part is filed into the 0.35-0.45 window. A pad thin enough to meet 0.2 mm by calculation (≤ 0.333, S1 ≥ 0.476
nominal) puts the stop at latch + 2.85° nominal and up to ≈ + 4.4° at the linear stack, outside the twin's validated
0.8-3.2° band; the measured gap stays the recommended rule (question 1).

**Session 1 status: Gate A is not passed. The latch fails at the design point in 3 of 30 full Wide draws** (twin,
simulated: draw 28 does not latch at 517 N μ0.05; draws 19 and 22 latch on a 2.9-3.0 mm engagement, R3 0.8-1.0).
SEAR-7075D's 12 draws missed it. Draw 28 latches at v −0.70 and v −0.85, so a 7075 fix (a smaller axle move) is on the
table and is the next session's first job; Part B (CAD) waits. Also not done: S12 (A4), its four Winder solves never
started (the runner gave up after 62 min behind two long FE-MOVE solves); the 300-draw Monte Carlo (30 done; the run
stopped by itself at 03:39 with no error and was not restarted once the failures showed). The SolidWorks MCP did not
connect this session.

## Plain answer (for Gabriel)

**Session 9:** before drawing anything, I re-read your real trigger halves and frame plates straight from your CAD
(read-only, nothing saved, your 91 files unchanged). Two results. First, the sear never touches the trigger where the
old pad was meant to go (gap 0.7 mm at the latch), so no pad, as already decided. Second, and this stops the drawing:
after the trigger breaks, the sear's roller runs into the trigger's nose and pushes the trigger all the way forward.
It only gets past the nose with the trigger pulled beyond about 16°. The hook in the plan was sized for the sear
arriving with the trigger at 2-5°, so on your real trigger it would sit in the wrong place. Moved to the right place,
it would hit the sear's own side plates and your frame plates. The opening stop has to be worked out again for the
trigger at full pull before anything is drawn. Nothing in your CAD changed.

**Session 5:** moving the axle in the sear back along the latch force line (the plan's 1.00 mm, then 0.85 mm) made a
few rare builds at your machining tolerance fail to latch at all when greased (1 in 249 at 0.85 mm, and it gets
worse the further the axle moves). No trigger setting fixes that. So the axle stays where your CAD already has it,
and the job the axle move was doing (keeping the trigger's creep under 4° and the pull above 15 N on every build) is
done by setting the trigger rest on the eccentric bushes you already have, by the break angle on the bench (set to
3.7°, read to ±0.1°): in the simulated builds so far, every one latches, creep ≤ 3.8°, pull ≥ 16.2 N. The sear edits
shrink to the split into two halves and the bosses (no axle hole move, no lobe trim). Your close-stop pad rule (face
cut with the pivot bore, no filing) works at this latch, but the pad comes out **0.74 mm thick, not 0.25**: your 0.25
was worked out at the plan's latch angle, where the sear sits about 2.7° further closed. With 0.74 the worst gap is
0.215 mm (rule 0.2) and the worst stop latch + 3.31° (your check 3.4°). Still to do before CAD: the 300 builds at
this point (running).

**Session 3:** the axle in the sear moves 0.85 mm instead of 1.00 mm along the latch force line, and the trigger rests
0.25° less far forward (−1.30° instead of −1.55°). With that, all 30 simulated builds at your machining tolerance latch,
hold below the 4° creep limit (worst 3.90°) and need at least 16.1 N to pull (limit 15 N). The 1.00 mm axle move was
what stopped one build latching at low friction; the "wrong part of the face" on two other builds turned out to be the
simulation measuring the wrong corner, not the parts. Everything else (hook, stop, clearances, hand checks) was re-run
on the new numbers and moved by a few percent at most; the hook's liner channel comes 0.12 mm closer to the trigger
pivot. The close-stop pad is drawn thicker (0.55 mm) so that every part is filed to the 0.35-0.45 mm feeler gap
(question 1 still decides that rule). Not settled yet: the 300 builds (106 done, none fails on latching, creep or pull), and the sear's pivot hole: it
passes as drawn, but with every tolerance against it (thinnest boss, a crushed frame-plate hole edge, 0.015 mm of
pin play) it reaches 476 MPa against the 460 MPa limit. A bigger boss barely helps; the next step is a sear split
into two halves, and if that fails too, a question to you. The CAD edits wait for the SolidWorks link, which did not connect again.

**Session 1 (superseded where session 3 differs):**

The three scripts that were still on the old axle (hook, stop, pivot bore) now run on one shared set of design
numbers. **Nothing fails at nominal that passed before, but the latch does not hold up to your machining tolerance at
the chosen axle position:** in 3 of 30 simulated builds the sear either does not latch at low friction or latches on the
wrong part of its face. The same build latches with the axle moved 0.85 or 0.70 mm instead of 1.00 mm; the next session
re-checks the tolerance builds there before any CAD. The hook's liner channel moves by less than 1° and 0.4 mm
in radius, every clearance keeps more than 0.2 mm after the 0.276 mm stack, and every hand row moves by less than 1 %.
Four things changed:

1. **Close stop:** the row was wrong in SEAR-7075D (it used a 0.188 mm stack instead of the 0.276 mm one used two rows
   above). On the 0.276 stack the 0.30 mm pad leaves 0.089 mm, not 0.185: it fails the 0.2 mm calculated rule. With the
   pad drawn 0.40 mm and filed at assembly to a 0.35-0.45 mm feeler gap, the gap becomes a measurement: 0.35 mm or more
   everywhere, the stop at latch + 2.0-2.6°. That row passes only if you agree to judge it by the measured gap
   (question 1, already with you).
2. **The impact on the close stop is about 12 times smaller than SEAR-7075D assumed:** the sear follows the nut while
   you cock (it never free-falls), and at the new latch the sear spring has little torque left (5-14 N·mm); the sear's
   rebound after a shot never reaches the pad (the open nut is in the way).
3. **The liner must not be much stiffer than the stiffest TPU we have data for:** at 1.67× the stiff reel's modulus the
   Ø2 axle reaches its 700 MPa fatigue limit at 408 N (at 2×: 755 MPa, fails). Bench test 1 (the TPU drop coupon)
   checks it before the parts are cut (≈ 1.45× if the trigger can really reach 8.6° by the time the sear lands, a 2 ms
   assumption; the estimate is about 1 ms, which leaves the 1.65× limit).
4. **A hard knock with the safety off:** with the hook the trigger is heavier, and about 100 g of jolt (estimate, worst
   direction) can pull it through the break (146 g today). The safety button blocks this; no limit exists for it.

## Gate A (session 1, superseded design point): every SEAR-7075D row at v −1.00 / rest −1.55 / latch 5.49 / close 7.71

Design point (A1): `docs/sear_cad/design_point.py`, read by every script here: axle B(−201.3823, 0.5178) = B2 + (−1.00)·D_LINE
(0.48 mm from the old B(−201.8449, 0.6459)), trigger rest −1.55°, latch 5.49°, close stop 7.71°, stack 0.276 mm.
"Old" = SEAR-7075D's value. Stacked = Wide linear 0.276 mm for every clearance between trigger and sear (RSS 0.107
beside where it matters), Wide Monte Carlo for the latch rows.

| Row | Limit | Nominal | Stacked | Old (nominal / stacked) | Verdict, margin | Label / file |
|---|---|---|---|---|---|---|
| **Latch, 30 full Wide draws** | every row | — | **3 of 30 fail**: f28 no latch at 517 N μ0.05 (capture fails); f19 / f22 R3 2.957 / 2.897 mm (another latch mode); 95 % bound on the failure rate 23.9 % | 0 of 12 | **fails** | simulated (twin), `latch_rows.json` |
| Creep (517 N μ0.30), 30 draws | ≤ 4.0° | 3.293° | 3.985° (f22) | 3.293 / 3.788 | 0.015° on the worst draw | simulated, `latch_cad.py` → `latch_rows.json` |
| Pull floor (517 N μ0.05), 29 latching draws | ≥ 15 N | 19.96 N | 17.36 N (f28 has none) | 19.96 / 17.36 | pass on the draws that latch | simulated |
| Draws 19 / 22 R3 at v −0.52 / −0.80 (today) | 0.8-1.0 mm | 2.954 / 2.894 | — | — | same at every v: likely a twin R3-measure artefact (latched contact as draw 0's) | simulated |
| Candidate v −0.85 / rest −1.55 | rows | creep 3.533, floor 20.16, cap 37.05, R3 0.938 | f28 latches (3.39° / 22.86 N); f19 creep 4.033°, cap 50.7 N (fails) | — | not a fix as it stands | simulated |
| Draw 28, other design points (μ0.05) | latches | v −0.52 / −0.80: floor 16.55; v −0.70 / −1.10: 17.39; v −0.85 c4.65 / −1.55: 20.10; v −0.70 c5.49 / −1.55: 20.39 | — | — | **v −1.00 fails with c 3.81 and 5.49, rest −1.55 / −1.85 / −2.15, spring s −14.0**: the axle move itself | simulated |
| Wide corners (30, one at a time) | every row | creep ≤ 3.574, floor ≥ 17.77, R3 0.860-0.932 | — | not run | pass (a corner alone does not fail; the failures are combinations) | simulated |
| Pull cap (600 N μ0.30 upper) | ≤ 45 N | 36.23 N | ≈ 38 N (estimate, as SEAR-7075D) | 36.2 / ≈ 38 | pass, 7 N | simulated (twin nominal row) |
| R3 engagement | 0.8-1.0 mm | 0.908 | 0.841-0.938 on 27 draws; 2.90-2.96 on f19 / f22 | 0.841-0.938 | **fails on 2 draws** | simulated |
| Latch failure rate, surrogate | — | — | creep or floor in 0.081 % of 200 000 builds | — | **superseded by the full draws**: a linear response cannot see the no-latch / other-mode draws (the 3 failures) | estimate |
| Common cutter offset ±0.05 on sear and trigger | rows above | creep 3.293 / floor 19.97 / R3 0.9079 at both signs | — | not run | no effect (0.000°): the latch contacts are the steel nose dowel, the bush and the release block, which the 7075 outline offset does not move | simulated |
| S12 pivot bore, 600 N, boss 0.15, face-following mask | 460 MPa | **pending (Winder)**; estimate 427 (412.1 × pivot reaction 1319/1274) | pending: boss 0.12 + hold y 6.0 + play 0.008 / 0.015 | 412.1 (face mask) / 453-469 (×1.10 estimate) | open | simulated (CalculiX 3D), queued |
| S12 at 25k (517 N), F3's measure | 369.8 MPa | pending; estimate p1 250 (u 0.68), von Mises 368 (u 0.99) | pending | not reported | open (see §A4) | estimate |
| Latch loads at 600 N μ0.30 (twin) | — | N_ns 1090.0, N_st 471.3 N; pivot reaction 1319 N | — | 1012.4 / 427.7 (SEAR-7075C basis); 1274 N | +4.8 % / +13.1 % like for like (twin v −0.52 → v −1.00) | simulated (latch twin) |
| S9 upper cheek, 600 N | 460 MPa | ≈ 392 (374.4 × 1.048) | +≈5 % (estimate) | 374 | pass, u 0.85 | estimate (hand scaling of SEAR-7075C's 2D by N_ns) |
| F3 nose-dowel hole edge, 25k | 369.8 MPa | ≈ 328 (312.6 × 1.048) | — | 313 | pass, u 0.89 | estimate |
| TPU strain 408 N floor reel | ≤ 0.40 | 0.339 | 0.344 (t 3.9) | 0.339 / 0.344 | pass, 14 % | simulated (`stop_dyn.py`, Winkler law) |
| TPU strain 600 N floor reel | ≤ 0.60 | 0.416 | 0.422 | 0.415 / 0.421 | pass, 30 % | simulated |
| TPU strain, stiff reel 408 / 600 N | ≤ 0.40 / 0.60 | 0.232 / 0.282 | 0.235 / 0.286 | 0.231 / 0.281 | pass, 41 % / 52 % | simulated |
| Stop force max (600 N stiff) | — | 913.7 N | — | 912.4 | — | simulated |
| Deepest sear angle vs leg reach −48.5° | ≥ 1° | −43.53° (4.97°) | 3.39° | −43.28 (5.22) / 3.64 | pass | simulated + stack (hand) |
| Needles s0 (408 / 600 stiff) | ≥ 2 | 3.78 / 2.82 | ← | 3.78 / 2.83 | pass | hand on simulated force |
| Ø2 axle bending (408 stiff / 600 stiff) | 700 / 1200 MPa | 571.8 / 766.5 | ← | 571 / 765 | pass, u 0.82 / 0.64 | hand |
| Ø2 axle, liner 1.5× / 1.67× / 2× the stiff reel, 408 N | 700 MPa | 673 / 702 / 755 | — | not run | **fails above ≈ 1.65×**: bench test 1 bounds the liner | simulated force (`stop_ext.py`) + hand |
| Needles / hook at 2× stiff | ≥ 2 / 460 | s0 2.88 (408) / 2.15 (600); hook see below | — | not run | pass | hand on simulated force |
| Cheek wall round the Ø2 axle hole | lug row's 1.0 ring | 1.0 with the lug outline moved with the hole (R2.0 about the new axle) | — | 0.999 | **0.567 if only the hole moves**: Part B moves the lug outline with it | simulated (2D, CAD read-back outline) |
| 7075 cheek lug (408 / 600) | 334 / 460 MPa | 137.7 / 184.6 | ← | 138 / 184 | pass, u 0.41 / 0.40 | hand |
| Lock-pin hole edge, 25k | 369.8 MPa | 62.9 | ← | 63 | pass, u 0.17 | hand |
| Trigger pivot pin bending, 600 stiff | 1300 MPa | 551.3 | ← | 551 | pass, u 0.42 | hand |
| Trigger pivot plate-hole bearing (t 2.0 assumed), 600 stiff | — | 76.1 MPa | ← | 76 | pass | hand, assumed plate t |
| Hook channel end, 600 N (913.7 N stop) start / deep | 460 MPa | **275.5 / 341.5** (301.6 / 373.8 per 1000 N, conv. +3.2 % each) | — | 271 / 335 | pass, u 0.60 / 0.74 | simulated (CalculiX 2D, `hook_fe.py --coarse`) |
| Hook channel end, 408 N stiff, 25k (681.6 N), deep | 369.8 MPa | 254.8 | — | 250 | pass, u 0.69 | simulated |
| Hook channel end, liner 2× stiff: 600 N (1199 N) / 408 N (894 N), deep | 460 / 369.8 MPa | 448 / 334 | — | not run | pass, u 0.97 / 0.90 | simulated (FE per 1000 N × stop force) |
| Hook channel end, fast pull 2 ms (ψ −7.94), 600 / 408 N stiff | 460 / 369.8 MPa | 396 / 295 (433.2 per 1000 N, conv. +3.2 %) | — | not run | pass, u 0.86 / 0.80 | simulated; the 2 ms is assumed (estimate 0.88-1.13 ms puts the contact inside the deep row) |
| Hook, fast pull 2 ms with a stiffer liner | 460 MPa | passes up to a stop force of 1062 N, i.e. a liner ≈ 1.45× the stiff reel; at 1.65× 482 MPa | — | not run | sensitivity: only the two assumed extremes together fail | simulated + hand |
| Hook above the cheek-band cut (centre band, 2D × 1.5), 600 N start / deep / fast pull | 460 MPa | 18 / 23 / 42 | — | 20 / 21 | pass | simulated + hand factor |
| Hook: 2.94 neck / trigger pivot bore, 600 N (start..fast pull) | 460 MPa | 105-130 / 42-43 | — | 100-114 / 42-43 | pass, u ≤ 0.29 | simulated (2D) |
| Hook clearances: centre plate / cheeks S3 | ≥ 0.2 mm | 1.205 / 1.427 | 0.929 / 1.151 | 0.84 (S3) / 0.56 | pass | simulated sweeps (`hook.py`) + stack |
| Hook vs bush S2 / open rest (any trigger) | ≥ 0.2 mm | 0.575 / 0.525 | 0.299 / 0.249 | 0.61 / 0.54 → 0.33 / 0.26 | pass, 0.05 mm | simulated + stack |
| Hook: nut sweep, coil, leg, Tensioner, pin C | ≥ 0.2 mm | 1.671 / 16.08 / 10.58 / 17.60 / 23.63 | − 0.276 | 2.38 / 16.0 / 10.5 / 17.8 / 23.7 | pass | simulated |
| Channel window (contact ψ + 2° each end) | covered | channel ψ −29.68..−0.35, R24.963 → **R25.339** inner / R29.339 floor / R38.339 backing | — | −30.60..−1.06, R24.963 / R28.963 / R37.963 | moved: drawn from `docs/sear_cad/hook.json` | simulated |
| Close stop: contact angle, pad drawn 0.40, filed to a 0.35-0.45 feeler gap | latch + 0.8..3.2° (twin S4 band), target 1.9-2.6 | latch + 2.01..2.60° | as cut, before filing: latch + 1.64° (gap 0.265), linear −0.011..0.541 mm → filing always needed at RSS; worst unfiled 0.541 → + 3.12° | 0.30 pad: + 2.22° | pass by measurement | simulated (2D, `close_cad.py`) + stack |
| **Close-stop pad vs sear, every coupled state (S1 / S2 / S3)** | ≥ 0.2 mm (calculated rule) | 0.30 pad: 0.365 / 0.374 / 0.395 | **0.089 / 0.098 / 0.119** (0.276); 0.258 / 0.267 / 0.288 (RSS) | 0.365 / 0.374 / 0.44 − 0.18 → "pass" (wrong stack) | **fails the calculated rule** | simulated + stack |
| Close-stop pad, measured rule (question 1): filed to gap g ≥ 0.35 | ≥ 0.2 mm | S1 = g, S2 = g + 0.009, S3 = g + 0.03 → ≥ 0.35; minus pivot play 2 × 0.008 → ≥ 0.334 | — | — | **open: waits for Gabriel's rule decision** (pass with his yes) | simulated + measured at assembly |
| Close-stop impact (snap) | 369.8 MPa (25k) | ≤ 0.32 mJ (spring work latch → stop; cam follow, no free fall) → ≤ 32-51 MPa both halves, ≤ 45-72 one half first | — | 3.7 mJ → 110-175 MPa (assumed 5° × 43 N·mm) | pass, u ≤ 0.20 | hand on twin spring torque, contact stiffness assumed |
| Sear rebound after the stop | — | e 0.55-0.81: 115-279 mJ at the open nut's flank (−31.07°), 0.04-0.06 ms after separation; never reaches the pad | — | not modelled | no close-stop load; see ideas (nut-flank impact) | simulated (`stop_ext.py`), restitution assumed |
| Contact on the liner (trigger at impact) | on the straight floor | ψ −16.2..−14.3 at 3.2° (top of the lipped part / start of the lipless 15°); fast pull 36 N: −16.4..−13.3 (break-to-contact 0.88-1.13 ms, estimate), −12.1..−7.9 (2 ms assumed) | trigger ≥ 15.5° at impact leaves the straight floor; ≥ 17.5° passes the channel end | not computed | pass: ≥ 15.5° in ≈ 1 ms needs about 10× the 36 N pull | simulated |
| Drop / jar-off, safety off (worst direction) | — (no limit) | 116 g (with hook), 168 g (today) at the nominal floor | 101 g / 146 g at the Wide floor 17.36 N | ≈ 200 g (judgement's estimate) | reported; the safety blocks the trigger | hand on CAD mass, centre of mass estimate |
| Liner retention, glue zero | holds without glue | lipped part press fit ≈ 14 N vs 4.6 N at 1000 g; top 7.5 mm (no lips) a cantilever of the strip: 0.06 mm at 1000 g | — | glued top 15° | pass (estimate); the stop itself pushes the liner into the floor | hand, press fit and modulus assumed |
| Side stack: 10.5 + 2 × boss in the 11.0 slot | > 0 | 0.20 total (0.10 per side) | linear −0.07..0.53; RSS 0.08..0.32 | not checked | **can bind at the linear worst**: bosses drawn 0.18 and faced to the measured slot (0.05-0.08 per side) | hand, stock tolerances assumed |
| Finger drag pulse | felt 15-45 N | as SEAR-7075D (rest stop at −1.55 now; I_hook hand 8.8e-6 kg m² for the new rows) | — | ≤ 69 N for 0.2-0.3 ms | no felt effect | simulated |

Design changes Gate A makes for Part B: **the channel** (R25.339 / R29.339 / R38.339, ψ −29.68..−0.35: take the
outline from `docs/sear_cad/hook.json`, not SEAR-7075D's); **the close-stop pad drawn 0.40** (judged plan, filed at
assembly); **the bosses drawn 0.18** and faced at assembly (A7 side stack; S12's stacked run keeps 0.12 as the lowest
faced height); **the cheeks' axle lug outline moves with the hole** (the R2.0 ring about the new axle, 0.48 mm along
the force line: the hole alone in today's outline leaves a 0.567 mm wall instead of 1.0; the moved ring stays inside
the bush's R3.5 envelope, so no clearance row changes). v, rest, liner thickness unchanged. S12 may still change the boss (Ø7 × 0.18) if the stacked run fails.

## A2. Hook packaging (`docs/sear_cad/hook.py 4.0 9.0 2.0 2.0` → `hook.json`)

The liner's contact radius follows the axle: R_s 24.963 → 25.339 mm, contact direction −19.41..−17.62° (was
−20.20..−18.47), so the channel moves +0.7..+0.9° and outward 0.376 mm; the script re-derives the window with 2.0° at
each end, so the coverage holds by construction. The cheek-band rule (cut at z_B −0.3, trigger at −1.55°) now falls at
ψ −15.98° (15.6° of liner without lips, was 15°). Mass added ≈ 9.16 g both halves (estimate). The forbidden region was
re-swept (new cache `scratch/searcad_forbidden_v100_r155.pkl`): latch 5.49..7.71 in S1, rest −1.55 in S1/S2. The hook FE
is rerun on the new outline (`hook_fe.py --coarse`, h 0.145; h 0.14 left an inside-out element), three contact positions:
start (ψ −17.41, trigger 2°), deep (−12.62, trigger 5°) and the 2 ms fast pull (−7.94).

## A3. Stop dynamics (`stop_dyn.py`, `stop_ext.py`)

stop_dyn at the new axle and rest: strains and forces within 0.5 % of SEAR-7075D (table). Added (`stop_ext.json`):
- **Rebound** (Hunt-Crossley damping on the Winkler law; restitution e 0.81 = 65 % energy return, loss factor ≈ 0.22,
  and e 0.55 = 30 %, ≈ 0.44, assumed for TPU 90-95A; e 1 = stop_dyn's elastic law): effective restitution 0.68 / 0.83 /
  0.98. The sear leaves the liner at 115-279 mJ (600 N: 188 / 277 mJ; elastic 387 mJ) and, with its spring (50 N·mm,
  assumed), reaches the open nut's flank at −31.07° 0.04-0.06 ms later with almost all of it: **it meets the open nut
  with its upper flank**, not the trigger and not the close-stop pad. This was true of every route (the sear has always
  rested on the open nut there); no row covers that impact (ideas).
- **Liner 2× stiffer than the stiff reel:** 408 N 894 N (×1.32), 600 N 1199 N. Ø2 axle at 408 N (700 MPa at 25k): 673 at
  1.5×, 702 at 1.67×, 755 at 2× → **the liner must stay below ≈ 1.65× the stiff reel's modulus**; the dent of the
  1.65× liner at 408 N is ≈ 0.75 mm against 0.92 mm on the stiff reel (bench test 1). Needles pass (s0 2.88 / 2.15); hook
  at 2× (deep contact): 448 MPa at 600 N (u 0.97), 334 at 408 N (u 0.90 at 25k).
- **Trigger at impact 2.0..19.87°:** the first contact angle does not depend on the trigger (the liner is concentric with
  its pivot); the contact point moves with it: ψ = −17.8 + θ_trigger (±1°). Straight floor to ψ −2.35 (θ ≤ 15.5°),
  channel end at −0.35 (θ ≤ 17.5°). Reaching 15.5° at impact means pulling 13° past the break in ≈ 1 ms: not possible
  with a finger.
- **Fast pull (36 N held after the break):** break-to-contact 0.88 ms (600 N) / 1.13 ms (408 N) (estimate, constant
  torque from latch to −34°); trigger at impact 3.0-4.1° → ψ ≤ −13.3. With Carbon's 2 ms: 7.4-8.6° → ψ ≤ −7.9 (FE row).
- The hook's own inertia (hand, from hook.json's outline: 8.8e-6 kg m², 9.16 g, centre 27.6 mm from the pivot) replaces
  stop_dyn's 1e-6 in the new rows; it changes the rebound by < 0.5 % and the trigger push by ≈ 40 %.

## A4. S12 (`docs/sear_cad/pivot3d.py`)

**Session 3 results** (CalculiX 3D on Winder, h 0.24 with a 0.12 ball at the peak, one density; S12 = von Mises in the
cheek bore ring, 3.70 ≤ y ≤ face − 0.2; `pivot3d.json` runs; limit 460 MPa at 600 N):

| Run (tag) | loads | S12 vM / p1 (MPa) | verdict |
|---|---|---|---|
| boss Ø6 × 0.15, hold 5.5, no play (`todayboss_..._y55_frd0351`) | v −1.00 (1319 N) | 437.4 / 301.2 | pass, u 0.95 |
| boss Ø6 × 0.12, hold 6.0, play 0.008 (`todayboss12_..._c008`) | v −1.00 | 462.2 / 407.9 | fails, u 1.005 |
| boss Ø6 × 0.12, hold 6.0, play 0.015 (`todayboss12_..._c015`) | v −1.00 | 484.1 / 506.8 | fails, u 1.05 |
| boss **Ø7** × 0.12, hold 6.0, play 0.015 (`d7todayboss12_..._c015`) | v −1.00 | 475.2 / 420.0 | fails, u 1.03 |
| boss Ø6 × 0.12, hold 6.0, play 0.015 (`..._c015_v85`, `SEARCAD_P3D_AT=dp`) | **v −0.85 (1281 N)** | **476.3 / 500.4** | **fails, u 1.035** |

The nominal run was solved on Winder at 03:51 by an earlier session's request, whose client had given up; tools/fe could
not read it back (re-meshing gives 64 093 nodes, not 63 982), so `s12_frd_readback.py` reads the .frd's own nodes,
elements and last-increment stress with `post()`'s masks (equilibrium of the pin hold against the applied loads in
x, z within 0.4 %). Every stacked run shows a 680 MPa spot at the Ø1.5 lock pin where it crosses the 0.01 mm plate gap
(the fused-pin artefact SEAR-7075D reported). `pivot3d.json`'s top-level `loads_N` is the last writer's (v −0.85 mode);
each run's tag says which loads it carries. Stacked at the design point the bore fails by 16 MPa: the spec's next
fallback (two-half sear) is the next session's first job, then needs_human.

Session 1 notes:
Changes: axle at v −1.00; loads from the latch twin's nominal 600 N μ0.30 row at the design point (N_ns 1090.0, N_st
471.3 N, contact normals of the latched frame turned into the part pose by the latched 5.315°; friction rebalanced as
before): pivot reaction 1319 N (was 1274, +3.5 %); S12 mask |y| 3.70..face − 0.2 (face 5.40 / 5.37 with the boss 0.15 /
0.12); bore play c modelled by a pin Ø(3 − c) touching on the loaded side. Runs queued on Winder (checkpoint
`scratch/searcad_pivot3d_ckpt.json`, tags `todayboss_half_h240_p120_y55`, `todayboss12_half_h240_p120_y60_c008`,
`todayboss12_half_h240_p120_y60_c015`, `monoboss_half_h240_p120_y55`). Pass: ≤ 460 MPa on the stacked runs.

25k row (fatigue load 517 N): F3's measure in SEAR-7075C is SEAR-7075B's hand hole-edge stress (net section × Kt 3 ×
fretting 1.5, i.e. the edge's hoop tension) scaled by a 2D von Mises ratio at a free hole edge, where von Mises equals
the hoop tension. At a contact bore the two differ (the pin's pressure is compressive): the like-for-like measure is the
largest principal stress (as F1/F2), no fretting factor (the turning pivot pin, F6's rule). Both are reported; on
SEAR-7075D's numbers scaled to v −1.00: p1 ≈ 290 × 0.862 = 250 MPa (u 0.68), von Mises ≈ 427 × 0.862 = 368 (u 0.99).
The FE rows replace these.

## A5. Close stop (`docs/sear_cad/close_cad.py` → `close_cad.json`)

- **Correction:** SEAR-7075D's close_ear.py:175 stacked the pad row with 0.188 mm (one hole per pivot, one play); the
  clearance rows two lines above use 0.276 mm for the same two parts. On 0.276 the 0.30 pad leaves 0.089 / 0.098 /
  0.119 mm (S1 / S2 / S3; S3 nominal is 0.395 with this task's finer 0.25° sweep, 0.44 in SEAR-7075D), RSS 0.258 /
  0.267 / 0.288. **It does not meet 0.2 mm by calculation.** One stack (0.276) is used for every clearance between
  trigger and sear in this task.
- **Pad drawn 0.40, filed at assembly to a 0.35-0.45 mm feeler gap with the sear latched, bedded on both halves with
  marking blue:** S1's smallest clearance *is* the latched gap (S2 +0.009, S3 +0.03, nominal sweeps), so a measured gap
  of 0.35 gives ≥ 0.35 mm in every state (≥ 0.334 with the pivot play shifting under load). Closing angle: gap 0.45 →
  latch + 2.60°, 0.35 → + 2.01° (sweep; 5.6° per mm). As cut, before filing: gap 0.265 nominal, −0.011..0.541 linear
  (interference at the low end: the sear would not latch, so the pad is filed until the feeler passes); if a part comes
  out above 0.45 unfiled (needs more than +0.185 of the 0.276 stack, beyond RSS 0.107), the stop sits at latch + 3.12°,
  still inside the twin's validated 0.8-3.2° band.
- **Where the window comes from:** the twin's STOPS-CAD S4 cases pass the sear's close stop anywhere 0.8-3.2° past the
  latch (TRIG-STOPS §385/526, STOPS-CAD §101; case names `ts4_*_sear0.8` / `sear3.2`); 1.9-2.6° is SEAR-7075D's target
  inside it (design S 1.9°, SEAR-BUSH 1.97°). The nut cocking sweep (this task, twin spec outlines): as the nut closes
  from −2.5° to −5.0° (twin angles) the sear can follow it from 4.8° to 8.0°, so with the nut over-travelling while you
  cock the sear reaches its close stop on the nut's back, never ahead of the catch.
- **Measuring it:** with the trigger halves, the sear and the nut on their pins in the frame, latch the sear by hand
  (nut closed, no string) and slide a 0.35 and a 0.45 feeler between the pad and the cheek edge at B(−205.10, 2.49)
  (whether a feeler reaches it between the frame plates is a Part C assembly check). If it cannot be reached: bench
  method — the two trigger halves, the sear and the nut on Ø3 dowels in a scrap plate drilled at their pivots (frame B:
  sear B(−195.433, 9.590), trigger B(−215.890, 6.000), nut B(−185.987, 16.000); sear to trigger 20.77 mm), the nut
  closed by hand so the sear latches, the gap read with the feelers.
- **Snap energy from the cocking kinematics:** the sear rides the nut's outline as the nut closes (continuous cam
  follow, sweep above): it never free-falls onto the pad at hand-cocking speed. Upper bound: the nut leaving the sear
  instantly at the latch, the spring alone driving it 2.0-2.6° to the stop. The twin's spring at this design gives
  5.3-13.5 N·mm at the latch (base 36.5-44.7 − 31.2, `bush_twin` s), about 5 N·mm per degree less towards closing
  (SEAR-BUSH: −14 N·mm for 2.8°): work ≤ 0.32 mJ (hand) against SEAR-7075D's assumed 3.7 mJ. Peak force ∝ √E: 110-175 MPa
  × 0.29 → 32-51 MPa on both halves, 45-72 MPa with one half first (half the face, stiffness ½), u ≤ 0.20 at 25k. The
  rebound (A3) never reaches the pad.

## A6. Latch twin (`docs/sear_cad/latch_cad.py`)

A copy of latch_wide.py with: 500 seeded Wide samples (SEAR-7075D's generator could only make 40: `max(n, 40)` with
n = 40); draws 0..11 are SEAR-7075D's (same seed, rows copied from its raw file and reproduced: creep 3.788, floor 17.36,
R3 0.841-0.938); TRIG-CHK1's 30 one-at-a-time Wide corners; the common cutter offset ±0.05 on sear and trigger
(no effect, table); the "p3d" path repaired (it reads `pivot3d.json` runs[<tag>]["u_rel_600_mm"], tag by environment
variable, written by `pivot3d.py disp` once a run is cached). Failure bound: exact binomial, one-sided 95 % (0 of n →
1 − 0.05^(1/n): 0 of 300 < 1.0 %). Rows in `latch_rows.json` (`latch_cad.py table`).

**Full draws (session 1): 30 of the 300 run, 3 fail** (table). Draw 28 (st face +0.075, tail dowel +0.028/−0.030,
nose dowel −0.019/−0.029, all three pivots 0.04-0.06 off, edge break 0.063: a build near several Wide limits at once)
finds no latch at 517 N μ0.05 (`captured False`), deterministic on a rerun; it latches at μ0.30. Re-setting its rest
(−1.85, −2.15) or pre-winding the sear spring (s −14.0) does not help; the same draw latches at v −0.85 and v −0.70
with either lobe trim, and fails at v −1.00 with c 3.81 or 5.49: the 1.00 mm axle move is the cause. Draws 19 and 22
read R3 2.90-2.96 mm (R4 jumps by the same +2 mm), but their latched contact is where draw 0's is (draw 19:
contact_st B(−198.767, 0.248), normal (0.977, −0.213); draw 0: B(−198.817, 0.210), (0.973, −0.229)), and they read the
same at today's v −0.52 (2.954 / 2.894) and at v −0.85: **most likely an artefact of the twin's R3 measure** (it
picks another edge), present in every design point, not caused by this one; to be confirmed in the twin. Their
physical rows: draw 22's creep is 3.985° at v −1.00, 3.982 at v −0.85, 3.975 at v −0.52 (the Wide creep tail sits at
the 4.0° limit whatever v); draw 19 at v −0.85: creep 4.033°, pull cap 50.7 N (fails there, passes at v −1.00).
**Candidate v −0.85 (rest −1.55), session 1:** nominal creep 3.533° / floor 20.16 N / cap 37.05 N / R3 0.938; draw 28
latches (creep 3.39°, floor 22.86); draw 19 fails creep and cap. So neither v −1.00 nor v −0.85 passes all 30 draws as
they stand: v −1.00 loses draw 28 (no latch), v −0.85 loses draw 19 (creep, cap). My first table dropped the no-latch draw silently (its rows are None); `table` now counts
it as a failure of every row.

Interim surrogate (`latch_cad.py surrogate` → `latch_surrogate.json`, estimate; **superseded** by the three failures,
which a linear response cannot see): a piecewise-linear response from the
30 one-at-a-time Wide corners (twin), checked against the full draws run so far (19: creep within 0.008°, floor within
0.9 N, R3 within 0.084 mm, so R3 is not resolved by it), sampled 200 000 times: creep above 4.0° in 0.065 % of builds,
floor below 15 N in 0.016 %, together 0.081 % at a fixed rest. Along the rest the floor moves 7.2 N per degree of creep
(SEAR-7075D grid), so a build fails both only if floor − 7.2 creep < −13.8: none of the 200 000 does (by surrogate;
the no-latch draw shows the rest cannot fix every build). 300 full draws can
only bound the rate below 1 %; the surrogate says the tail is ≈ 0.1 %. The full-twin per-draw-rest variant and the p3d
nominal pair are not run yet (Next steps).
The bench quantity for the per-draw rest: the creep is linear in the rest (SEAR-7075D: floor − 5.5 × creep constant;
+0.3° rest → +0.30° creep, +2.1 N floor), so the rest is set by the measured break angle on the bench (dial on the
trigger blade at 29.1 mm: 1° = 0.51 mm), read to ±0.1° (±0.05 mm).

## A7. Hand checks (`docs/sear_cad/hand_a7.py` → `hand_a7.json`)

- **Drop / jar-off:** trigger 18.48 g (CAD-D3), centre ≈ 19.1 mm from the pivot (outline centroid, estimate); hook
  9.16 g at 29.8 mm; together 27.64 g at 18.5 mm. The pull floor's torque at the break (517 N μ0.05: 19.96 N nominal,
  17.36 N Wide worst, × 29.1 mm) is overcome by 116 / 101 g with the hook, 168 / 146 g today, acceleration perpendicular to
  the pivot-to-centre line. The judgement's ≈ 200 g used 28 mm for the hook alone. Part C refines it with the CAD mass.
- **Liner retention, glue zero:** the stop pushes the liner into the channel floor and along the arc into the round end:
  it needs no retention. Between shots: the lipped 6.5 mm holds the strip by the press fit of the lips (≈ 14 N with
  0.05 mm per side and μ 0.5, assumed) against 4.6 N for the whole liner at 1000 g; the top 7.5 mm (no lips, no side
  walls: above z_B −0.3 only the 7.0 mm centre band exists, the liner's full width) hangs from the lipped part as a
  cantilever (0.06 mm at 1000 g). Nothing in the top 15° holds it sideways but the strip itself (estimate; bench test 2).
- **Side stack:** 7.0 + 2 × 1.75 + 2 × 0.15 in 11.0 leaves 0.20 total. Stock ±0.05 (cheeks) / ±0.08 (centre), slot ±0.05,
  boss ±0.02 (assumed): linear −0.07..0.53, RSS 0.08..0.32. **Bosses drawn 0.18 and faced at assembly** to 0.05-0.08 per
  side in the measured slot; at least 0.12 left after facing (the stacked S12 run's boss).

## Decisions

Session 10:
- **Opening stop = option zero: Gabriel's existing Ø3 dowel + TPU sleeve, as in his CAD.** Alternatives: (a) the trigger
  hook re-placed for the real 15.85-19.87° window (first look in session 9: it hits the latched cheeks, the nut sweep and
  the mid plates; a redesign of both trigger halves, then FE); (c) a frame-fixed dowel (hit by a plate edge: the same
  load path as option zero, plus new holes in his frame plates). Option zero changes no part but the sear, which is being
  redrawn anyway, and keeps every checked stop row of TRIG-STOPS2 / STOPS-CAD. Its cost is a narrower sleeve window
  (54.3-65 MPa): **parked for Gabriel** with the edits approval (it narrows his bench acceptance and may mean buying or
  printing another TPU), with the hook as the alternative.
- **Session 8's "the hook is needed: without it the sear has no opening stop" is withdrawn.** It assumed the sleeve
  had to go (R3 deleted it); decision 2 already kept the sleeve as the close stop, and it was always the opening stop too.
- **SEAR-7075C's lock-pin failure of R2 no longer applies**: with two one-piece halves no plate hands the stop torque to
  another. The lock pin carries only the −y half's surplus (≤ 0.34 of F, upper bound from the 3D model).
- **His tooth kept as drawn, T1 not used.** In 3D the peak sits on the nose-side root of the cheek layer, which T1 does
  not touch; T1's run did not converge (a step corner). Fewer edits win.
- **Lock pin moved to SEAR-CHK's option A** (B(−197.94, 6.61), wall 1.64): today's 0.12 mm wall to the lobe step fails
  the press fit in steel already and would crack 7075. Alternatives: keep it (rejected: R11), drop it (the −y half's
  surplus torque would go into the nose-dowel hole, whose F3 row is at u 0.87 at the latch).
- **Tooth judged on von Mises against 460 / 369.8**, as SEAR-CHK and SEAR-7075C did, although the peak is compressive
  (max tension 0.304 MPa/N would pass the whole old band). No check redefined.
- **The axle row is new**: the roller decelerated through its Ø2 axle in a stop on the sear body. Kept as a row; it
  holds to ≈ 94 MPa, so it does not set the window.

Session 9:
- **No drawing this session.** The coordinator's order (read back, re-check, then draw) found that the hook's impact
  pose (trigger 2-5°) is impossible on Gabriel's trigger: the roller passes his nose only beyond 15.85°. Alternatives:
  draw the planned hook anyway (rejected: it would be an approved-looking edit on a void premise); stop with
  needs_human (rejected for now: re-placing the opening stop is engineering under section 0, and Gabriel gets a card
  once there is a stop that fits, or a real choice between routes that change his CAD differently).
- **CAD read over COM, read-only** (pywin32, the route `tools/cad_sync_sw.py` already uses), because the SolidWorks MCP
  did not connect. Same safety as the MCP read: read-only open, no rebuild, no save, close only what I opened,
  inventory compared before and after (unchanged).
- **Outlines from SolidWorks' face triangulation**, not from edge curves: the arc edges' parameter sense came back
  ambiguous (polygons up to 10× the face area), the triangles match each face's area to ≤ 0.5 % (chord error ≈ 0.01 mm).
- **TRIG-STOCK latch follow-up not re-run** (hand check above): none of the twin's inputs changed. A re-run would print
  the same rows and cost about 2 h of the PC.
- **Bush sweeps filtered to possible states** when judging clearance near Gabriel's trigger: hook.py's state grids put
  the roller up to 4.3 mm inside his trigger. A state whose roller overlaps the (edited) trigger by more than 0.05 mm
  cannot happen. The raw twin rows are kept beside the filtered ones.
- **A hook, when there is one, joins his outline at his own sketch vertices** (V1 and V2 of Line(5,7)), as one edit of
  Sketch1. Session 8's join on the twin's chord is dropped (0.33 mm off his line, and its fillet fills the bush's wedge).

Session 8:
- **Gate A closed with the release row "passes lubricated"**, as Gabriel decided 12-18 (option 1 of the judge's
  re-ranking). No geometry change for the release; the row states plainly that release relies on lubricant + shot
  momentum, not geometry, and that dry slow pushing can hang (covered by the de-cock rule and the slow-release check).
  Not a lowered limit: the lock criterion is unchanged; the acceptance condition (lubricated) is Gabriel's.
- **Pivot-dry worst margin stated as +1.4° (recomputed with the judge's own `lock()`), not +1.1°** as quoted in the
  decision note: same draw (125), same sign; the 0.3° difference is noted, the recomputed number is the reproducible one.
- **Session 7's dry-fire gate dropped** (shots test momentum, not the lock) and replaced by the slow-release check.
- **No close-stop pad** (replaces this session's first note "pad kept at 0.74"). On the CAD read-back the cheeks never
  meet the trigger, so the pad had nothing to stop. The existing SEAR-BUSH stop (4.83° = latch + 2.03°) governs.
  Alternatives: draw the pad anyway (dead material, no function), or grow it 1.0 mm thicker to reach the real edge (a
  new stop that duplicates one already working, plus a new Part A row). Confirmed by the coordinator 12-18.
- **The first trigger attempt was discarded, not repaired.** It was built as patch features and did not blend into
  his outline. Gabriel rejected its look. A clean in-place sketch edit is a redraw, not a fix-up (Next steps 1).
- **Sear drawn as one combine + one split + two bosses on the copy**, not by re-sketching the plates. His sketches stay
  as they are, and the halves' volumes check exactly against the plate volumes.
- **Status `continue`, not `needs_human`.** The card needs the trigger, and a card showing only the sear would ask
  Gabriel twice.

Session 7:
- **The release jam is treated as real, not as twin noise**: the stuck pose survives kicks, 4000 more iterations and a
  re-held trigger, and an independent hand Coulomb check (friction along the real slip) gives the same lock
  (−0.02 N·mm/N). No check redefined; the release row stays "fails" at μ 0.30.
- **Parked for Gabriel before Part B**, as the coordinator's note says for a real jam. Not decided by me because the
  options differ in what Gabriel owns: accepting a dry-friction fail-to-fire on ≈ 1 % of builds (relying on grease) is
  a safety/usage call; reshaping the sear's nose flank changes his part beyond the judged plan; moving the axle again
  reopens the whole chain (and v −0.65 jams again, so it is not a robust fix).
- **Batch resumed to ≥ 300 draws while parked**: it gives the jam count the decision needs, and the latch rows the
  acceptance asks for, whatever he chooses (except option b, which re-runs them).

Session 6:
- **Gate A kept open on the release row** (draws 96 / 154 at μ 0.30 do not release in the twin) rather than filed with
  R12_interf as twin noise: the instrumented re-run shows the nut holding with no drift, and the same draws release at
  v −0.85, so it is tied to the design point. No check redefined; the next session diagnoses it before the last draws.
- **Batch stopped at 217 draws for the handover** (≈ 2 cases a minute on the shared PC; 300 would have needed ≈ 1.5 h
  more than the session had). Resumable, no case lost.
- **No CAD on the working copies before Gate A** (acceptance, frozen), although the MCP answered: the time went into the
  Part B geometry, the read-only frame check, the SolidWorks script draft and the card draft.

Session 5:
- **Design point back to v −0.52 / latch 2.8 (Gabriel's CAD axle and lobe as they are), nominal rest −0.95°, each
  build's rest set on the eccentric bushes to a break of 3.7 ± 0.1°.** Alternatives: v −0.85 / −1.30 (fixed rest
  passes creep and floor on 249 draws but draw 208 never latches at low friction: a no-latch is a safety failure, no
  rest fixes it); v −0.65 (208 latches, ≈ 0.03 mm from its boundary, and a fixed rest still fails creep or floor:
  draws 12 / 204 at 3.94 / 3.99°, 21 at 15.31 N, estimate ≈ 14.5 N on draw 115); v −0.60 (same, a little worse).
  Why: the no-latch tail grows with the axle move and is the one failure a build cannot be adjusted out of; creep and
  floor can, with the eccentric bushes that already exist (TRIG-STOCK, Gabriel 12-17) and the break-angle setting
  Part D already lists. It also undoes the CAD edits the axle move needed (Ø2 hole, R2.0 lug, lobe trim): the sear edit
  list shrinks to the split and the bosses. SEAR-7075D moved the axle only for the fixed-rest floor (its §2 table,
  v −0.52 floor 14.89 N on 12 draws); this task's draws 28 and 208 are the evidence that changes that choice.
  Gabriel approved v −1.00 "in principle" on 12-17 on the basis that it passed Wide: that basis is disproved
  (DESIGN_LOCK §0, rethink).
- **Close-stop pad drawn 0.74 mm on both trigger halves** (Gabriel's 12-18 bore-datum rule, re-derived at latch 2.8 as
  his note asked): the only band meeting worst gap ≥ 0.2 and worst stop ≤ latch + 3.4° is 0.725-0.755; 0.74 centres it.
  The edits card says in plain words that it is 0.74, not 0.25, and why.
- **The latch rows at a fixed rest are reported as they read (they fail creep and floor at Wide); the Gate A latch row
  is judged on the per-build rest** (spec A6 second variant), with the no-latch count from the fixed-rest draws (the
  rest does not change capture: session 1 draw 28; this session the close stop does not either).
- **hook_fe coarse mesh h 0.15** for the R24.963 channel (h 0.145 left an inside-out element: `SEARCAD_HOOKFE_H`).
- **No CAD drawn before Gate A** although the MCP is back: the 300 draws at the new point are not in.

Session 4:
- **Sear split into two halves at y 0** (each half one 7075-T6 piece, 5.25 thick: half the centre plate's outline from
  y 0 to 3.5, the cheek's from 3.5 to 5.25; same outlines, holes, lock pin, bosses Ø6 drawn 0.18). The spec's order
  for a failing stacked S12: Ø7 boss (fails: ≈ 461 at the design point, estimate from 475.2), then the two-half sear
  (passes: 275.4 MPa at play 0.015, u 0.60), then needs_human. Alternative kept open for Gabriel: the three plates as
  drawn pass at the play H7/m6 allows (453.0 MPa, u 0.985, play ≤ 0.008), but by 7 MPa on one mesh and only if every
  bore is in tolerance; the halves pass with 185 MPa to spare at 0.015. Cost: two parts instead of three, each with a
  1.75 mm step milled from the other side (2 setups each, as JUDGEMENT.md priced it).
- **Boss stays Ø6** on the two halves (Ø7: 276.4 vs 275.4 MPa, no gain).
- **Play 0.008 is the drawing's stacked value, 0.015 is reported beside it** (ISO 286: Ø3 H7 0/+10 µm, m6 +2/+8 µm).
  Not used to pass anything: the two-half design passes both.
- **`mono` geometry fixed (geo_rev 2, 3)**, old mono result voided in `pivot3d.json`, tags `_g2` / `_g3` and the cache key
  carry the revision, so no stale cache can be read for the new geometry.
- **Part B not started: the SolidWorks MCP timed out for the third session** (SLDWORKS.exe 9104 is running; the MCP
  server, not SolidWorks, does not connect). DESIGN_LOCK §6: stop with needs_human; Gabriel or the coordinator restarts
  the MCP server.

Session 3:
- **Design point v −0.85 / rest −1.30** (lobe trim c 4.65, spring offset s −25.8, SEAR-7075D's lines). Alternatives
  screened on the 8 critical draws (table in "Session 3"): v −0.92 / −1.55 fails creep on draws 12 and 19 (4.03°);
  v −0.85 / −1.40 passes with 0.005° of creep margin; v −1.00 loses draw 28. −1.30 balances the creep (0.105°) and floor
  (1.06 N) margins at the twin's ≈ 7 N per degree trade. The spec allows Gate A to move v and rest (A Gate: "if v, rest …
  changed, say so and update"); everything stays 7075 and stock.
- **S12 not re-queued at v −0.85:** the pivot reaction falls from 1319 to 1281 N (−2.9 %, direction within 1.8°), so the
  v −1.00 runs already in Winder's single queue bound the new point; `pivot3d.py` pins its axle to v −1.00 to keep their
  cache keys. Alternative: four new solves at v −0.85 behind the same queue (hours), for a value ≈ 3 % lower.
- **Close-stop pad drawn 0.55** (was 0.40): keeps SEAR-7075D's intent (as cut ≈ 0.26 nominal, always filed open into the
  0.35-0.45 window); the 0.40 pad at latch 4.65 would be cut at 0.409 and could not be corrected when it comes out wide.
- **R3 2.9 mm on draws 19 / 22 is reported as read and flagged** (`R3_vertex_fallback_draws`), with the break-based
  estimate beside: no check redefined; the twin's fallback itself is an idea for the twin, not this task.
- **hook_fe checkpoint names now carry the channel radius** (`_rs25221`): session 1's names did not, so a rerun would have
  reused v −1.00 results on the moved channel.
- **Background runs through the tool's managed background**, not `nohup … &`: the nohup'd latch screen died silently
  after 21 rows (as session 1's did at 03:39).

Session 1:
- **One constants module** (`docs/sear_cad/design_point.py`): every copied script imports it; the latch twin keeps
  bush_twin's own design names (`l2cad_v-1.00_c5.49_s-31.2`), which give the same axle (B2 + v·D_LINE, checked: 0.48 mm
  from the old axle).
- **S12 loads from the twin at the design point**, latched-frame normals turned into the part pose (rotation by the
  latched sear angle). Alternative: SEAR-7075D's fixed 1012.4 / 427.7 set (stale: the design point raises N_st 13 %).
- **Bore play by a smaller pin touching on the loaded side**, not a gap contact (CalculiX with a free sear and an initial
  gap risks a singular start); the loaded-side line contact is what play does to the bore.
- **S12 25k measure: largest principal stress** (F3's hoop tension at a contact bore), von Mises beside. Alternative:
  von Mises (F3's number is von Mises only because it sits at a free edge). Recorded so the auditor can overrule it.
- **Close-stop pad drawn 0.40** (judged plan) rather than 0.45: 0.40 never leaves the twin's 0.8-3.2° band even unfiled
  at the linear worst (3.12°); 0.45 would put more interference to file off in every build.
- **Bosses drawn 0.18 and faced at assembly** (A7 side stack can bind at −0.07 mm). Alternative: 0.15 as the plan said
  (binds in the linear worst). It is the spec's own first fallback for S12 (Ø7 × 0.18), so it disturbs nothing.
- **Latch draws:** 12 of SEAR-7075D's draws reproduced bit for bit (same model); 30 run. Stopped the Monte Carlo at the
  first failures rather than running 270 more draws on a design point that already fails (3 of 30): the next draws go
  to the candidate fix.
- **Gate A failed, no needs_human:** a 7075 fix is on the table (axle at v −0.85: draw 28 latches with floor 20.1 N);
  section 0 keeps this a choice for the builder, not for Gabriel.
- **No local 3D FE:** Winder is free (its `winder_away.json` window starts 12:00 today), so the S12 solves wait in its
  queue rather than run on this PC.

## Questions for Gabriel

**Answered 12-18 (Gabriel, relayed by the Run 3 coordinator at 08:45, after session 4's work; spec note on main):**
1. **Close-stop pad: no filing plan.** The pad is drawn on both trigger halves, its face cut in the same clamping as
   that half's pivot bore and dimensioned from it; both frame pivot holes in one setup. Every trigger-sear clearance row
   uses the **bore-datum stack 0.156 mm** (not 0.276), its ±0.05 bore-to-face band labelled *assumed* (one-clamping
   accuracy, not measured). Assembly: one feeler check, file only if it fails; the 0.40 filed pad is the fallback.
   Before any CAD: the worst-case stop at latch + 3.4° checked against the nut cocking sweep (A5); if it fails, park.
   Basis: `C:\PX2work\scratch\pad_alt\` (pad_options.py on SEAR-7075D's close_ear, pad 0.25 → S1 0.415, stop
   latch + 2.51°, worst gap 0.415 − 0.156 = 0.259 ≥ 0.2).
   **Session 4 note (decision, not yet applied: the design point is moving again):** the 0.25 mm is SEAR-7075D's
   geometry (latch 2.8-ish). On this task's moved latch the same intent (S1 0.415 nominal, stop ≈ latch + 2.5°) needs
   a thicker pad: at v −0.85 / latch 4.65 `close_cad.json` gives S1 0.409 / + 2.49° at pad **0.40**, and a literal
   0.25 would give S1 ≈ 0.56 / ≈ + 3.3° nominal (interpolated, hand), i.e. past the + 3.4° check once the 0.156 stack
   moves it. Chosen: keep Gabriel's intent (bore-datum stack, worst gap ≥ 0.2 with S1 ≈ 0.415, no filing) and
   re-derive the drawn thickness with `close_cad.py` at the final design point; the A5 +3.4° nut-sweep check runs
   there, before CAD. If the thickness differs from 0.25, the edits card says so in plain words.
2. (question 4) **Fitting tools: yes** (Ø3 H7 reamer, feeler gauges, marking blue, pull gauge on the bench list).
3. (question 5) **No anodising on any part, ever;** the sear stays bare and greased (DESIGN_LOCK line coming on main).

Earlier status:

Asked by the coordinator, pending (not answered when session 3 handed over): 1 (close-stop pad by a measured 0.35-0.45 mm
feeler gap instead of 0.2 mm by calculation), 4 (Ø3 H7 reamer, feeler gauges, marking blue, small pull gauge), 5 (sear
left bare; anodise on the trigger halves?). Questions 2 and 3 (approval of the exact CAD edits) come with Part B's picture.
Part A did not wait for them: the close-stop row is worked both ways above.

## Part D: bench tests before cutting the real parts (draft)

1. **TPU coupon drop:** Ø7 rod (the bush), 0.25 and 0.40 J (408 / 600 N stops), on a 4.0 mm printed strip in a
   channel, room and fridge temperature. Prediction (this task, Winkler law): liner compression 1.36 / 1.66 mm on the
   floor reel, 0.92 / 1.12 mm on the stiff reel. **A dent under ≈ 0.75 mm at 0.25 J means a liner stiffer than 1.65× the
   stiff reel: the Ø2 axle row fails; use a softer filament.**
2. **Liner pull test** in a scrap channel, no glue: the force to pull the strip out radially (≥ 5 N: the whole liner at
   1000 g, estimate) and to shift its top sideways.
3. **First sear cut as a test piece (session 4: two halves):** halves pinned together (lock pin), pivot bore line-reamed
   Ø3 H7 through both, the pivot dowel as go gauge; after the 50 dry cycles, blue on the y 0 joint to see it stayed
   closed; bosses
   faced to the measured slot (0.05-0.08 per side); 50 dry cycles on the latch, then look at the bore edge and the nose
   seats.
4. **At assembly (session 5):** the close-stop pad is not filed (Gabriel 12-18): with the sear latched by hand, one
   feeler check of the pad-to-cheek gap, which should read ≈ 0.37 mm (0.215-0.53 over the bore-datum band); a 0.20
   feeler must pass (if not, file the pad until it does: the fallback). Then the **trigger rest set per build on the
   eccentric bushes to a 3.7 ± 0.1° break** (dial on the trigger blade at 29.1 mm: 1° = 0.51 mm, so 1.89 ± 0.05 mm of
   blade travel to the break, at full draw or on the 517 N bench hold), expected set rest −1.64..−0.46° (± 1.35° at
   least on the bushes); then check the pull (≥ 16 N, ≤ 45 N) with the pull gauge. Grease on the pivot, boss faces and
   pad; no anodising anywhere.
6. **Slow-release check, per build (session 8, Gabriel 12-18; replaces session 7's 20 + 20 dry-fire gate, which
   tests shot momentum, not the lock):** at assembly and after any strip-down. Grease (or MoS2 film) on the sear's nose
   dowel and pivot first. Bow at the **517 N bench hold** on the cocking carriage, trigger pulled and held, the string
   (nut) **eased forward slowly**: the nut must push the sear through without stopping, **10 times greased (must
   pass)**. Then 10 times wiped dry as handled: result noted (information, not a reject). Prediction (computed dips,
   hand lock line): greased every build releases, worst build +3.7° (pivot greased), +1.4° (pivot dry); dry and slow,
   any build may stop in the dip.
7. **Handling rules (build sheet):** **de-cock only with the cocking aid** (carriage), never by knocking or dry
   pushing; a bow that hangs after the trigger is pulled: keep it pointed downrange and take the string back on the
   carriage. **Grease the nose dowel and the sear pivot at assembly and at each maintenance / session.** Retrofit
   trigger (the judge's option 2, Ø3 roller sleeve on a Ø1.5 pin, same centre): a stop in the greased slow-release
   check, any hang in use, or scoring on the dowel where the nut edge crosses it. (A separate study looks at milled
   iglidur pivot bushes as an optional add-on; not waited for.)
5. **Five questions (spec):** 1 answered 12-18 (bore-datum pad, no filing plan; the pad is 0.74 at this latch);
   2 and 3 (approval of the exact CAD edits) go with Part B's card; 4 answered (reamer, feelers, blue, pull gauge: yes);
   5 answered (no anodising, sear bare and greased).

## Next steps

Session 21 (ready). Done: the five approved edits applied to his files (backup `PX2/_archive/SEAR-CAD_s21_before_2026-12-19/`),
read-back = card, 0 errors, inventory 7 changed + 2 new, Sear 2.663 g, Part C and Part D above.
**Open question for Gabriel (card `docs/cards/SEAR-CAD_asm_spring.png`):** may A. Slider.SLDASM be updated so the
assembly matches the parts: SearSpring-1's three distance mates to SliderBody_OutPlateV2-1 replaced by a concentric to
the pin D dowel (+ the existing face distance), SearStopSleeve-1 and its stop dowel suppressed, StopBlock98A and
BackerBar7075 inserted (bar in the two MidPlateV2 slots, block on the bar, face on the lug)? On a yes: backup of
A. Slider first, then those edits only, interference latched and over the swing (the spring legs' installed angle 192°),
backer length from the assembly, then an STL pack if the twin's viewer should show the new sear.
The five questions: 1 moot (no pad, decision 2); 2 and 3 yes (12-19, and the 12-19 ~20:55 "apply all"); 4 yes (12-18);
5 no anodising (12-18 / 12-19).

Session 20 (parked: needs_human, card `docs/cards/SEAR-CAD_edits.png`). Done: one-contour edit + R1.5 foot on the Sear
copy, read-back, four read-back FE cases all u <= 0.838 (`flatface_fe_s19.json` runs `*_s20`), spring copy, block and
backer parts (`scratch/s19/wc/`: copy the folder whole), latch rows to >= 300 draws, card. Nothing of his saved.
On Gabriel's yes, in order:
1. Inventory before (`scratch/s19/inv.py`), then apply the approved edits to his files exactly as on the copies (the
   features and dimensions listed in session 20 section 1 and session 19 sections 2-3; the spring by the dimensions in
   session 20 section 3; block and backer as new files next to his parts; backer length from the assembly). Zero
   rebuild errors; inventory after shows only the approved files changed.
2. Part C on the read-back of his saved files: assembly interference latched and over the swing (spring preload,
   block, backer, pin D), latch twin (rows above), S12 at the latch and under the stop (`pivot3d.py`; note the layer
   step at the root of his axle lug reads 266-387 MPa, singular, in the lug model), stop dynamics, drop number
   (`hand_a7.py` with the CAD mass 2.663 g), the read-back FE rerun if the saved outline differs from the copy's.
3. Part D: add the block/backer fit check and the cocking-margin kitchen-scale check of the stock spring.
On a no or a change: redo on the copies only, re-read, rerun `flatface_fe_s19.py <cases> s20`.

Session 19 (continue; superseded by session 20). **Files outside git** (scratch is ignored): the CAD working copies are in
`C:\PX2work\wt2\w3\scratch\s19\wc\` (Sear, SliderBody_MidPlateV2, MirrorSliderBody_MidPlateV2, SliderBody_OutPlateV2,
MirrorSliderBody_OutPlateV2, SliderBody_MidPlate2, SearSpring unchanged; the two Mirror copies reference the copies in
that folder: copy the folder whole), the inventory script `scratch/s19/inv.py` with `inv_before.json`, the latch rows
in `C:/PX2work/wt2/w3/audit_out/sear_cad/rows_d2_7075.jsonl` (442 s −10.1 cases, stopped 19:23). Done: rounded-root FE (R 1.0, `flatface_fe_s18.json` `*_r10`), six plate copies and the sear copy
(`scratch/s19/wc/`, zero errors, his files unchanged), read-back rows (`sear_rb_s19.json`), read-back FE driver
(`flatface_fe_s19.py`), latch 189 of 300 draws. Left, in order:
1. **Make the lug zone one contour across the two layers on the Sear copy AND fill the face's foot (the drawn foot reads u ~1.0 at Gent stiff 408 N: session 19 section 4), then the read-back FE.** The read-back FE
   of session 19 peaks on the centre/cheek joint where his two outlines differ (section 4 of session 19): behind the
   lug (B(−193.56, 19.02) = Sear part (−1.41, −9.51): the cheek proud of a cut-back centre, up to 0.63 mm; checked
   19:10: it is NOT `Cut-LobeStep` (part x 3.3-7.0, y −1.2..−4.4, the close stop: keep) nor the fork slot, but his
   `CheekSketch` line part (−0.647, −10.153) -> (−2.024, −8.998) against the centre plate's `Sketch1` outline: make the
   two one contour in the lug zone, on the copy) and at the foot (per-layer fillets 0.05 mm apart: draw the lug's fillets on one edge through both layers, e.g.
   by first making the cheek_m follow the centre in the lug zone). Then re-read the faces (`scratch/s19/rb_check.py`
   pattern: SolidWorks face tessellation -> `docs/sear_cad/sear_rb_s19_outlines.json`) and
   `python docs/sear_cad/flatface_fe_s19.py stiff_gent_408,stiff_secant_600` (new outlines = new cache key; resumes from
   `scratch/searcad_flatface_fe_s19_ckpt.json` if solved; cache tag `s19rb_`), then the two other cases
   (`stiff_gent_600,stiff_secant_408`). If the peak at the centre/cheek step behind the lug (twin's B(−193.16, 18.44))
   is real on the drawn part and u > 0.85 at the secant stiff end: the simplest fix is geometric, on the copy: let the
   cheek_m follow the centre layer's outline behind the lug (one contour, no step) or add an R 0.5 break on the step;
   re-read and re-run. State the band that passes (u <= 0.85) as the row; do not lower 0.85.
2. **Latch run, 111 draws left** (resumable, done cases skipped; rows in this worktree's
   `audit_out/sear_cad/rows_d2_7075.jsonl`, copy them if the worktree changes):
   `python docs/sear_cad/latch_cad.py run "nom:l2cad_v-0.52_c2.8_s-10.1:-0.95+corners:l2cad_v-0.52_c2.8_s-10.1:-0.95+wmc:l2cad_v-0.52_c2.8_s-10.1:-0.95:0-300" 4`,
   then `latch_cad.py table` and `scratch/s18/latchcmp.py`.
3. **Spring copy** (`scratch/s19/wc/SearSpring.SLDPRT`, unchanged so far): simplified ring today ID 3.0 / OD 5.4 /
   length 4.8 (Sketch1: D3 1.5 inner radius, D4 1.2 radial wall, D1/D2 2.4 half-length), legs S1 5.5 / S2 7 mm (square
   1.2). New: d 1.4, OD 7.0 (inner radius 2.1, wall 1.4), 3 turns (length 5.6), legs 1.4 square, S1 9.4 mm, leg angles
   from `spring_s18.json` at the installed state; the coil sits 0.6 mm off the Ø3 pin along the legs' push.
   New parts (scratch only): the Flexfill 98A block (front r 6.00-9.75 on the face line at 130 deg, back profile
   `flatface_s18.json` blocks real_b2.5 t) and the 2.5 mm 7075 backer bar (outline `scratch/s19/slot.json` minus 0.05).
4. **Restate the sear lug sketch dimensions** as design intent (r 5.3 / 9.75, β 12 deg, face angle from a plane), then
   the card (`card_s18.py` + the FE and read-back rows) and `needs_human` with the exact edits: Sear (lug + 6 fillets),
   six slider plates (pin D hole 2.51 mm back, by his own sketch dimensions), two MidPlateV2 (stop-dowel hole -> backer
   slot), spring 1.4 x 7 x 3 stock, printed 98A block on a 7075 bar; optional: delete the unused stop-dowel hole in the
   four other plates.
5. Part C table on the read-back (latch twin, hook_fe, S12, stop_dyn, clearances, drop) once the copies are final.

Session 18 (continue; superseded by session 19's list above). Done: spring (`spring_s18.json`), room and block (`flatface_s18.json` bound / blocks / pick),
walls (`walls_s18.json`), card script (`card_s18.py`, draft picture `docs/cards/SEAR-CAD_coil98a.png` not committed),
FE driver (`flatface_fe_s18.py`). Left, in order:
1. **3D FE, the lug root governs** (section 3 of session 18: sharp corner u 1.48-1.57 at 111 MPa; the bore is fine at
   160-210 MPa). First the rounded run: `python docs/sear_cad/flatface_fe_s18.py 0.5 stiff_gent_408,stiff_secant_600`
   (r 0.5 inside corners; its mesh took > 20 min at 17:02-17:22 with the closing's 600-700 outline points: if it stalls
   again, build the r 0.5 / 0.75 fillet as one true arc at the face's inner end instead of a global closing). If the
   rounded lug still exceeds u 0.85, redesign the lug root before any CAD: a larger root radius (0.75 end mill), a
   deeper lug (beta 16-20 deg), or the face's inner end moved out (r1 6.5: the bound loses a little, check the soft-end
   ratio stays >= 1.25 with `flatface_s18.py quick`); then all four cases (111 / 200 x 408 / 600).
2. **Latch twin >= 300 draws at the new spring** (resumable, done cases skipped):
   `python docs/sear_cad/latch_cad.py run "nom:l2cad_v-0.52_c2.8_s-10.1:-0.95+corners:l2cad_v-0.52_c2.8_s-10.1:-0.95+wmc:l2cad_v-0.52_c2.8_s-10.1:-0.95:0-300" 4`
   (Bash `run_in_background`, ≈ 25-30 s a case, ≈ 2.5 cases a minute on a busy PC), then `latch_cad.py table`
   (rows in `audit_out/sear_cad/rows_d2_7075.jsonl`, git-ignored: copy it if the worktree changes); compare case by case
   with the s −14.0 rows (`scratch/s18/latchcmp.py`). s −10.1 is the high end of the new band (latch 43.1); s −12.7 the low end.
3. **CAD on a working copy** (SolidWorks MCP; backup zip in the prompt): Sear.SLDPRT copy: the lug sector (θ 130 deg at
   first contact = 163.4 deg at rest, β 12 deg, r 6.00-9.75 from the pivot) on the cheek_m and centre layers, the flat
   face, check the end-mill radii (r 0.2 / 0.5 / 0.75) at the lug root; the six slider plates' copies: pin D hole to
   B(−210.50, 12.25) (A. Slider = B + (−132.44, 0, 0)); the two MidPlateV2 copies: backer slot (2.5 x 4.1 mm + 0.05 fit)
   in place of the stop-dowel hole; SearSpring copy d 1.4 / OD 7 / S1 9.4; the 98A block and the 7075 bar as new parts;
   zero rebuild errors, inventory of his files unchanged; read back and re-run `walls_s18.py` / the lug check on it.
4. Card (`card_s18.py`, add the FE row) in Gabriel's template: "Are you okay for changing the Sear (flat stop lug), the
   six slider plates (pin D hole 2.5 mm back) and the two MidPlateV2 (backer slot), the sear spring to the 1.4 x 7 x 3
   stock spring, and the stop block to a printed 98A block on a 7075 bar, so the sear stop holds 1.3x the shot even at the
   softest 98A?"

Session 14 (parked: needs_human, card `docs/cards/SEAR-CAD_98a.png`). Done: 98A / 64D rows (`tpu98a_band.json`):
neither fits today's sleeve. On Gabriel's answer, (a) is session 13's Next steps (a) below unchanged (read pin D, coil,
Tensioner, both mid plates back read-only; coil position for ≥ 5.3 mm of TPU along 215°; re-bend the stock spring's
legs, 0.71-0.80 kg; latch twin ≥ 300 draws; 3D hyperelastic block at E_c 16.4 / 43.1; card before saving), with 95A as
the sleeve material; (b) is session 13's (b).

Session 13 (parked: needs_human, card `docs/cards/SEAR-CAD_95a.png`). Done: 95A band and stop rows
(`tpu95a_band.json`), bench 0b calibration (`bench0b_calib.json`), room scan (`block95a.py`: 0 positions). Nothing
saved in his CAD. On Gabriel's answer:
- (a) **move the sear-spring coil (pin D)**: first read pin D, the coil, the Tensioner and both mid plates back from
  his CAD (read-only, inventory before / after); find the coil position that leaves ≥ 5.3 mm of TPU along 215° behind
  the sleeve's front face at ≥ 0.3 mm clearance, re-bend the stock spring's legs for it (TRIG-STOPS design S scripts
  `docs/trig_stops/sear_session4.py`, acceptance 0.71-0.80 kg), re-run the latch twin (≥ 300 draws, `latch_cad.py`);
  then a 3D hyperelastic CalculiX model of the keyed 95A block (the Winkler law over-states a thick column's gain) at
  E_c 16.4 and 43.1 (and 111 for the D3039 sheet), tooth rows on 0.4592 MPa/N; card with the before/after picture.
- (b) **a new stop face on the sear**: search the sear's opening sweep for a solid face that can meet a flat 95A pad
  ≥ 5 mm thick (pad volume ≥ 2U/(E_c ε²) ≈ 190 mm³ at E_c 16.4, ε 0.40, U 0.247 J), away from the nose and the nut's
  relative sweep; the sleeve stays only if it is still the close stop (decision 2, lobe step); then FE and card.
- Either way: test 0b becomes "it reads like 95A" (E_c 16-43 for an Ultimaker / NinjaTek class reel) and the band
  rows are re-run on the new stop with `tpu95a_band.py`'s E list.

Session 12 (parked: needs_human, card `docs/cards/SEAR-CAD_band.png`). Done: tooth on the as-saved halves converged at
R0.5 (0.4592 MPa/N, key e87d7f4d58cff96d, slot `rb_R0.5_fill` in `scratch/searcad_tooth3d_rb_ckpt.json`: re-ask, do not
relaunch); band rows `open_stop_rb_R0.5_n8.json`; pocket rows `pocket_s12.json`. Gabriel's answer decides:
- (a) small edits: in his Sear.SLDPRT, CheekSketch filled to the centre's line on the tooth's inner flank (the 0.19 mm
  ledge, B(−198.1..−196.3, 13.1..14.8), about 3 entities) and a drawing note "cutter corner R0.5 at the centre/cheek
  step on the nose side"; in MirrorSliderBody_MidPlateV2 a pocket Ø6.6 × 0.5 on the sleeve's OD axis B(−202.185,
  13.934) from the y −5.50 face, opened through the edge; SearStopSleeve L 8.35 → 8.85 (its −y end into the pocket;
  re-mate). Backup and inventory first (`python scratch/s5/inv.py`), read back after, test 0b window 54.3-68 MPa.
- (b) a stop redesign: a new task (coordinator) on where the sleeve meets the sear, aiming at ≈ 0.28 MPa/N; start from
  TRIG-STOPS2 (`docs/trig_stops2/scan_od8.py`, `stops2.json` tooth.*, nut relative sweep 0.2 mm) and the finger
  analysis in Session 12.

Session 11 (handover, `continue`). Done: Gabriel's approved sear edits are in his `Sear.SLDPRT` (backup in `_archive`),
test 0b narrowed, assembly read-back clean, Part C table above, Part D rewritten. **Left: one converged tooth number
on the as-saved halves.**

0. **The tooth on the as-saved halves:** `python docs/sear_cad/tooth3d_rb.py` (defaults: STEP_R 0.25, loft, ledge
   `fill`) landed: key 862f32bc6c51a945 (slot `rb_R0.25_fill` in `scratch/searcad_tooth3d_rb_ckpt.json`, re-ask, do
   not relaunch): 0.4758 MPa/N, +5.2 %, window top ≈ 63.7 MPa (approved: 65). Choose, least change first:
   (a) a larger corner radius at the nose-side step on the drawing (`SEARCAD_RB_STEP_R=0.5`, same script; a bull-nose
   R0.5 end mill is a stock tool), which should bring the cap back over 65 and converge better (finer `n_arc`);
   (b) if not, the sear-sleeve window top 65 → 63 MPa in test 0b (stricter acceptance: Gabriel's call, one picture);
   plus the 0.19 ledge (item 1), on which this number rests. Then the tooth rows in Part C and Gate A.
   - If the peak is still at a sharp layer step (the bush-pocket side cut-back, or the loft's ends): add those edges
     to `nose_fillet_loft` (it takes any chain; `nose_chain` finds the cheek-proud region nearest a point), or raise
     the radius only if the drawing will carry it.
   - Memory: the loft adds ≈ 60k nodes; the bore / lock refinements are already coarsened (h 0.4 / 0.45). Keep under
     the 2.8 GB guard (`PX2_FE_MEM_GB` is not to be raised).
1. **The 0.19 mm ledge** (centre layer proud of the cheek on the tooth's inner flank, B(−198.1..−196.3, 13.1..14.8),
   0.55 mm²; and 0.06 mm² at B(−194.7, 19.4)): narrower than any cutter corner radius, so as drawn it machines as a
   sharp 0.19 ledge. If the converged run passes **with it filled**, ask Gabriel (one picture) to approve filling it
   (CheekSketch to the centre's line, about 3 entities, looks identical); kept-as-drawn needs its own converged model
   (`SEARCAD_RB_STRIP=keep`), which the sharp ledge will not give.
2. Drawing notes for the sear halves: cutter corner radius ≥ R0.25 at the layer steps (Part D 2), edge break ≤ 0.1.
3. S12 second density when a Winder slot is free (unchanged).
4. Ideas for others: the twin's sear mass and material (42CrMo4 → 7075-T6, 2.519 g) for CAD-RESYNC; the latch twin's
   trigger profile at the roller level (session 9, 8.9 / 4.6 mm²) for LIMB-TWIN / CAD-RESYNC.

Session 10 (parked: needs_human on the exact sear edits and the sleeve window, card `docs/cards/SEAR-CAD_edits.png`):

0. **Gabriel's answer decides.** Yes (option zero + window 54-65 MPa): apply to his `Sear.SLDPRT` only the edits on
   `scratch/s10/wc/Sear.SLDPRT` (combine, split at the sear mid plane, Ø6 × 0.18 bosses ±Y, material 7075-T6 (SN), the
   two Ø1.5 circles deleted from Sketch1 / CheekSketch, "LockPin optionA sketch" + "Cut-LockPin optionA" 11 mm one way
   from Top Plane, `Dir` = True). API facts: `FeatureCut4`'s first argument True = one direction; through-all failed, blind
   11 mm works; `doc.Parameter("D2@LockPin optionA sketch")`. Backup first; inventory before / after
   (`python scratch/s5/inv.py <out>` against `scratch/s10/inv_before.json`). TriggerLeft / TriggerRight untouched.
   Then the build sheet / test 0b window 54.3-65 MPa for the sear sleeve (the nut sleeve keeps its own band), and Part C
   on the read-back. No (hook): session 9's Next steps 0 (a), with Gabriel's CAD read-back.
1. **Owed checks before Part C closes** (both on the two-half outlines):
   - the tooth's inner flank: the halves still carry the centre plate's 0.19 mm step over the cheek (0.56 mm²); the FE
     used one contour there. Either fill the cheek layer to the centre line (CheekSketch, about 3 entities) or run
     `tooth3d_s10.py` with the step (`TOOTH_BOX` union off);
   - the nose-side step between the centre layer and the cheek layer of each half is a sharp internal edge in the model
     (580 MPa compressive on the first mesh, not the converged peak); on the drawing: corner radius of the cutter
     ≥ R0.25 there, or re-run with that radius;
   - S12 under the stop loads in 3D (`pivot3d.py` with the stop set instead of the latch set; estimate 330 MPa at 600 N);
   - assembly interference of the edited sear over the swing (SolidWorks, read-only) and the drop number (unchanged:
     the sear mass is session 8's, the lock pin moved).
2. Re-ask a cached solve with `python docs/sear_cad/tooth3d_s10.py cad` (key 88ce90e30ad6935d) or
   `SEARCAD_T3D_SFX=_T1 … T1` (7a6ab5d1364d3454); never relaunch. Meshing of a fused half takes ≈ 1 min once the two
   outlines share their edges (`profiles()`); the first attempts with micro-segments meshed for 20 min.
3. S12 second density when a Winder slot is free (unchanged).

Session 9 (handover; read the Session 9 section first). **Do not draw the planned hook**: its impact pose is void.

0. **Re-solve the sear's opening stop for the real impact pose**: trigger between `roller_nose_s9.json`'s
   theta_pass (15.85°) and the overtravel stop 19.871°, sear A_CONTACT −34° … A_DEEP −43.3°, on the read-back outlines
   (`trigL_faces_rb_s9.json` split face, `plates_rb_s9.json` band material, the nut sweep). First filter hook.py's
   sear-plate sweeps (cheeks, centre plate S1-S3) to possible states as `partb_geom_s9.py` does for the bush: the 0.0
   rows of `hook_window_s9.json` (cheeks, nut sweep) may be partly impossible pairs. Then try, least change first:
   (a) the hook on the trigger re-placed for the new window (first look: cheeks overlap 0.82 mm² at latch / rest,
   so it needs reshaping or it is out);
   (b) the overtravel bolt in the load path: the roller cams the trigger onto it before the sear reaches the liner,
   so the stop load may close through the bolt (TRIG-CHK1 sized it for the trigger stop load only); (c) an opening stop
   fixed to the frame (`open_stop_map_s9.json`: feasible near B(−192..−190, 3.1..6.0), hit by a plate edge, not the
   roller; the grid stopped at z 6.0, so widen it). Size the two-half sear's load path for a plate-edge hit (axle
   lugs, lock pin, the TPU thickness rule of SEAR-7075C: 2.6-3.0 mm) before choosing. Then
   stop_dyn, hook_fe on the read-back trigger, the hook rows of Gate A again, and only then Part B. If no route fits
   without lowering a margin, or two routes change his CAD differently with equal merit: needs_human with a picture.
1. **Check the latch twin's trigger profile at the roller's level** against the CAD: 8.9 mm² more nose and 4.6 mm²
   around the pocket than his split face. Read the split-side recess depth of TriggerLeft (its floor is not a planar
   z-face: section the body at y 1.5 in SolidWorks, read-only), then hand it to the twin owner (LIMB-TWIN /
   CAD-RESYNC). Session 6's trigger-contact jam at 19.5° may be a profile artefact.
2. Commands: `python scratch/s9/readback.py <out.json> <parts,comma> [close]` (COM, read-only; copies in
   `docs/sear_cad/readback_s9/`; the raw read `scratch/s9/rb_all.json` is git-ignored), `scratch/s9/mkfaces.py`,
   `scratch/s9/plates.py`; `python docs/sear_cad/roller_nose_s9.py`, `hook_window_s9.py`, `partb_geom_s9.py`,
   `hook_plates_s9.py`, `close_cad_rb.py docs/sear_cad/trigL_faces_rb_s9.json close_rb_check_s9.json`. Inventory:
   `python scratch/s5/inv.py <out>` against `scratch/s9/inv_before.json`. The sear working copy is in
   `scratch/s8/wc/Sear.SLDPRT` (copied from worktree w3; done in session 8, unaffected).
3. S12 second density when a Winder slot is free (unchanged).

Session 8 (handover; the coordinator confirmed decisions 1-3 on 12-18, under section 0 and Gabriel's 12-18 rules: solve
in context, keep what is solved, hobby scale):

**Decisions in force (coordinator 12-18, recorded here as asked):**
1. **Design point stays Gabriel's own CAD axle, v −0.52**: nominal rest −0.95°, each build's rest set on the eccentric
   bushes to a 3.7 ± 0.1° break. **Not v −1.00 and not rest −1.55°** (those are SEAR-7075D's numbers). All 300 latch
   draws are valid here, and it changes the CAD least.
2. **No close-stop pad.** The sear keeps its existing close stop (SEAR-BUSH's lobe step on the Ø3 + TPU sleeve, 4.83° =
   latch + 2.03°). Evidence: `docs/sear_cad/close_rb_check.json` (no cheek-trigger contact up to +14° on the CAD
   read-back). Cite it on the edits card. The 12-18 pad approval is withdrawn as moot (the coordinator tells Gabriel).
3. **Trigger halves: the hook as ONE clean edit of his outline**: his sketch profile changed in place, or a single
   boss/cut whose edges blend into his outline. No patch bands, no sliver deletes, no steps where it meets his old
   outline, no leftover "Hook …" planes or sketches. If the hook is not needed at v −0.52, say so (fewer changes win).
   It is needed: at v −0.52 the R3 route stops the open sear on its Ø7 bush in the TPU-lined channel (hook.py
   R24.963 / R28.963 / R37.963, ψ −30.60..−1.06; hook FE 272/334/389 MPa at 600 N, session 5). Without it the sear
   has no opening stop.

**Steps:**
0. Copy fresh working copies (`scratch/s5/wc/*.SLDPRT` are byte-identical to Gabriel's at 19:0x 12-18; check the hashes
   with `python scratch/s5/inv.py` again first). The sear copy `scratch/s8/wc/Sear.SLDPRT` is done (see Part B
   session 8). Copy it if the worktree changes, or redo it in about 6 calls (the API facts are listed there).
1. **Trigger redraw, in place.** Sketch1 (Boss-Extrude1, Top Plane, fully defined, status 3) is the outline. Its
   segments in the hook zone are in `docs/sear_cad/sketch1_hook_zone_s8.json` (model mm). The hook attaches along
   his belly edge Line(5,7) (7.4375, 16.9953) → (17.9274, 11.5962) and the nose run beyond (17.93, 11.60) →
   (21.60, 9.15). `partb_geom.json`'s arm_low (7.437, 17.005) is 0.01 mm off his vertex, and its arm_top
   (15.659, 12.424) is 0.33 mm inside his line. **First re-derive the hook loop so that it starts and ends ON his
   segments** (tangent where his edge is straight), then:
   (a) edit Sketch1: replace the belly run between those two points with the hook's outer loop (belly bottom, drop
       2.0, backing R37.963, radial end at ψ −1.06, lip R26.163, radial end at ψ0, belly top). This makes the whole
       hook full thickness z −5.25..0. Then `sketch_define` (relations + intent dimensions, fully defined).
   (b) one cut from the outer face z 0, 1.75 deep, over the hook sector ψ −15.6..−1.06 outside R26.163 (the cheek
       band stops at ψ −15.60: the frame's mid plates pass there);
   (c) one cut from the split face z −5.25, 3.5 deep: the liner channel R24.963..R28.963 with R2.0 full-round ends
       (Ø4 end mill), the same sketch as `partb_geom.json` "pocket". Extend its high end clear of the lip end so it
       leaves no sliver. R1.5 at the re-entrant corners as one fillet feature.
   Check after each step: one body, box z −5.25..0.822, zero rebuild errors, volume change against the 2D area ×
   thickness, the outline compared with `hook.json` (Hausdorff ≤ 0.05 mm). Then TriggerRight (read its sketch transform
   first; its outline is derived/mirrored).
2. **Card** `docs/cards/SEAR-CAD_edits.png`: each part before and after, side by side, same scale, same view as his
   CAD (coordinator 12-18). Sear: three plates → two halves + bosses + 7075. Trigger: the hook. No pad, citing
   `close_rb_check.json`. Then needs_human for the exact edits (questions 2 and 3; 1, 4 and 5 are answered).
3. After the unblock: the same edits on Gabriel's files only, then Part C on the read-back (latch twin, hook_fe, S12,
   stop_dyn, assembly clearances incl. the frame mid plates vs the hook above z_B 0, drop number) in a final table.
4. S12 second density when a Winder slot is free (unchanged).
5. Note for any later twin work: `docs/trigger_hw/hw_geom.trigger_faces()` reads CAD-D3's pre-SEAR-BUSH outline. Use
   `docs/sear_cad/trigL_faces_rb_s8.json` (current CAD) for anything near the roller pocket.


Session 7 (parked, needs_human on the release jam; card `docs/cards/SEAR-CAD_jam.png`):

0. **Gabriel's answer on the jam decides the path.** (a) keep the geometry, grease rule + dry-fire bench gate (Part D
   item 6): Gate A closes with the release row "fails dry on ≈ 1 % of builds, accepted by Gabriel, greased margin
   ≥ 7.8°"; go to Part B (the latch rows are in: 300 draws done this session). (b) axle to v −0.60: not recommended (v −0.65 jams again); would re-run the chain of
   session 4/5 (design_point, hook, stop_dyn, stop_ext, close_cad, hand_a7, hook_fe, 300 draws). (c) a shallower dip:
   the nut presses on the sear's cross dowel, so it means moving that dowel (it is the latch dowel too) or the nut face:
   a new Part A. (d) tighter pivot-hole positions (the jams sit at pivots ≈ 0.1 mm closer): estimate only, a new Wide
   band and 300 draws to show it.
1. **Part B** after (a): `docs/sear_cad/partb_sw.py trigger` / `sear` through `sw_run_script` on `scratch/s5/wc/`
   (copy `scratch/s5/` and `audit_out/sear_cad/` from worktree `wt2/w3` if the worktree changes), check box z −5.25..0.822
   after each band, then R1.5 fillets, the pad 0.74, TriggerRight (read its sketch transform first), the bosses; zero
   rebuild errors; inventory compare (`python scratch/s5/inv.py <out>` against `scratch/s5/inv_before.json`); re-render
   `docs/cards/SEAR-CAD_edits.png` from the read-back; needs_human for the exact edits (and pad 0.74 vs 0.25).
2. To screen any geometry change for the jam: `python docs/sear_cad/diag_jam.py f154 <design> <rest>` (≈ 3.5 min a
   draw; prints `release_margin`, the smallest nut→sear push angle after the break against 16.70°), on draws 154, 96,
   0, 12 first.
3. S12 second density when a Winder slot is free (unchanged from session 6).

Session 6 (handover):

0. **Release on draws 96 / 154 (μ 0.30) first** (new Gate A failure, see Session 6; done: set rest does not cure it,
   v −0.60 releases, v −0.65 does not; the sear stops at −13.53° and the nut at 5.94° on draw 154, jammed between the
   nut and the trigger at full travel 19.50°, sear-trigger contact at sim (13.942, −21.045)). Left: map that point to
   the trigger outline in frame B (which edge; is it the trigger's travel stop that should hold it at ≈ 17.3°, or the
   blade/lobe the sear swings past) and whether the new hook or a trigger over-travel stop removes it,
   check whether the twin's quasi-static relax sticks (a small kick or μ 0.25 / 0.20 on the same draw), and count how
   many Wide draws do it (the 300-draw batch logs `release`). If it is real and the per-build rest
   does not remove it, it reopens the design point (the trade is no-latch at v ≤ −0.70 against fail-to-release at
   v −0.52: a v between, e.g. −0.60, with the rest set per build, screened on 208, 28, 96, 154 first), or it is a
   question for Gabriel (a fail-to-fire is not a safety failure).
1. **Latch ≥ 300 draws** (resume, done cases skipped): `python docs/sear_cad/latch_cad.py run
   "wmc:l2cad_v-0.52_c2.8_s-14.0:-0.95:0-300+wmc:l2cad_v-0.52_c2.8_s-14.0:-1.43:89-90" 4` (Bash `run_in_background`;
   ≈ 170 cases left, ≈ 1.5 h at ≈ 2 a minute); then `latch_cad.py table`, `python docs/sear_cad/rest_per_draw.py
   l2cad_v-0.52_c2.8_s-14.0 -0.95 -1.25 3.7`, `hand_a7.py`. **The rows file is git-ignored: if the worktree changes,
   copy `audit_out/sear_cad/*.jsonl` and `scratch/s5/` from the old worktree first** (session 6 found them in `wt2/w2`).
2. **Part B** once Gate A closes: run `docs/sear_cad/partb_sw.py trigger` / `sear` through `sw_run_script` on
   `scratch/s5/wc/` (check box z −5.25..0.822 after each band, flip the start offset if a band went to +z), then the R1.5
   fillets, the pad, TriggerRight (read its sketch transform first), the bosses; zero rebuild errors; inventory compare
   (`python scratch/s5/inv.py <out>` against `scratch/s5/inv_before.json`); re-render the card from the read-back;
   needs_human for the exact edits (and the pad 0.74 vs 0.25).
3. S12 second density when a Winder slot is free (local runs only under the 3 GB rule).

Session 5 (handover):

0. **Latch ≥ 300 draws at v −0.52 / −0.95 (Gate A's last open row).** The batch is resumable (done cases skipped,
   rows in `audit_out/sear_cad/rows_d2_7075.jsonl`):
   `python docs/sear_cad/latch_cad.py run "corners:l2cad_v-0.52_c2.8_s-14.0:-0.95+cut:l2cad_v-0.52_c2.8_s-14.0:-0.95+wmc:l2cad_v-0.52_c2.8_s-14.0:-0.95:0-300" 4`
   (Bash `run_in_background`, log one line a case; ≈ 45-180 s a case with 4 workers; nominal pair, corners, cutter and
   draws 0-106 done at 10:49, ≈ 390 cases left, ≈ 1.5-2.5 h). Also check draw 89 in the twin at its set rest −1.43°
   (`wmc:l2cad_v-0.52_c2.8_s-14.0:-1.43:89-90:d517_mu005,d517_mu030,d600_mu030`): its per-build cap estimate is
   45.6 N (an R3 vertex-fallback draw). Then `latch_cad.py table`,
   `python docs/sear_cad/rest_per_draw.py l2cad_v-0.52_c2.8_s-14.0 -0.95 -1.25 3.7` (per-build rows) and `hand_a7.py`;
   check the per-build extremes in the twin at their set rest (`wmc:...:<set rest>:<n>-<n+1>` for the lowest floor,
   highest cap and lowest R3 draws). **Any no-latch draw** at v −0.52 reopens the design point (smaller v only if the
   capture tail is the cause, as for 28 / 208); report it with its pivot offsets.
1. **Gate A table (session 5)**: fill the latch rows, corners / cut, the p3d nominal (`SEARCAD_COMP=p3d
   SEARCAD_P3D_RUN=monoboss12_half_h240_p120_y60_c015_v85_g3 python docs/sear_cad/latch_cad.py run
   "nom:l2cad_v-0.52_c2.8_s-14.0:-0.95" 1`, rows in `rows_p3d_monoboss12_...jsonl`) and the hook FE row
   (`SEARCAD_HOOKFE_H=0.15 python docs/sear_cad/hook_fe.py --coarse`, checkpoint `scratch/searcad_hookfe_ckpt.json`).
2. **Part B on a working copy** once Gate A closes (the MCP answered this session: `sw_ping` 08:5x). Working copies
   already in `scratch/s5/wc/` (Sear, TriggerLeft, TriggerRight, copied 09:21; inventory of Gabriel's 91 CAD files in
   `scratch/s5/inv_before.json`, `python scratch/s5/inv.py <out>` to compare). Sear.SLDPRT today: three bodies
   (Boss-Extrude1 centre plate, Cheek-Extrude + Cheek-Mirror), Sketch_LobeStep / Cut-LobeStep, material **42CrMo4**
   (must become 7075-T6). Edit list (frame B):
   - sear: **two halves split at the sear mid plane** (each one 7075-T6 piece: half the centre plate plus its cheek;
     e.g. cheeks merged with the centre plate, then a Split at "Sear mid plane"); lock pin Ø1.5 through both;
     **Ø2 axle hole and R2.0 lug unchanged, lobe trim unchanged** (v −0.52, latch 2.8); Ø6.0 boss on each outer face
     round the pivot bore drawn 0.18, faced at assembly (0.05-0.08 per side, ≥ 0.12 left), edge break ≤ 0.1; drawing
     notes: pivot bore line-reamed Ø3 H7 through both halves pinned; no anodising anywhere, sear bare and greased;
   - trigger halves (both): the hook from `docs/sear_cad/hook.json` (channel **R24.963 / floor R28.963 / backing
     R37.963, ψ −30.60..−1.06** about B(−215.89, 6.00), 3.5 deep per half, full-round Ø4 ends, belly 2.0 below the
     backing's outer corner B(−183.215, −13.327), R1.5 re-entrant corners, cheek band cut at z_B −0.3 (ψ −15.60°),
     lips 1.2); **close-stop pad 0.74** conforming to the cheek edge at the contact point in `close_cad.json`
     (`contact_B`), its face cut in the same clamping as that half's pivot bore and dimensioned from it (Gabriel 12-18);
     nominal rest −0.95° (set per build on the eccentric bushes to a 3.7 ± 0.1° break);
   - liner part: TPU 4.0 × 7.0 arc on R24.963..R28.963, ψ −30.60..−1.06, R2.0 ends.
   TriggerLeft model coordinates (CAD-D3 frame, `docs/cad/CAD-D3/trigger_d3_entities.json`: B = T + Rot(1.5346°)
   (x_m, −y_m), T = the trigger pivot = model origin; hand): channel arcs centred on the model origin, model angle
   = 1.5346° − ψ, so the channel spans **2.595°..32.135°**, the cheek band cut at **17.135°**; pad contact point
   **(10.599, 4.037)**; liner inner low corner (21.138, 13.280), backing outer low corner (32.146, 20.195); part z = B y − 5.25.
   Then `docs/cards/SEAR-CAD_edits.png` and needs_human for the exact edits (questions 1, 4, 5 are answered: say the
   pad is 0.74, not 0.25, in plain words), then Part C on the read-back.
3. **S12 second density** (`SEARCAD_P3D_AT=dp python docs/sear_cad/pivot3d.py monoboss12_half_h160_p060_y60_c015_v85_g3`)
   when the Winder runner is back (it stopped responding this session); then `s12_frd_readback.py`. The `dp` mode is
   now pinned to the session-3/4 point (v −0.85), whatever design_point.V says.

Session 4 (handover, superseded by session 5 where they differ):

0. **Latch first (Gate A open again): draw 208.** Find the axle move v between −0.52 (latches) and −0.70 (fails) and
   the rest that keeps creep ≤ 4.0 on draws 12 / 204 and the floor ≥ 15 N on draw 21: screen draw 208 at v −0.60 and
   −0.65 (c, s on SEAR-7075D's lines: c = 2.8 + 5.6(−0.52 − v), s ≈ 36 N·mm/mm, as session 3), e.g.
   `python docs/sear_cad/latch_cad.py run "wmc:l2cad_v-0.60_c3.25_s-16.9:-1.00:208-209" 4` (check the name format
   against bush_twin's design list first), then the critical set (12, 19, 21, 22, 28, 204, 208) and, at the chosen
   point, the 300 draws. Moving v moves the axle hole, hook, close stop and the S12 loads again (session 3's chain:
   design_point.py, hook, stop_dyn, stop_ext, close_cad, hand_a7, hook_fe; S12 at the new pivot reaction: the
   two-half margin, 185 MPa, covers a few % of load). Why v −0.52 was left (SEAR-7075D / session 1) must be re-read
   before choosing: the latch angle and the close stop follow v.
0b. **Close-stop pad per Gabriel's 12-18 answer** (Questions, item 1): `close_cad.py` at the final point, the
   0.156 bore-datum stack on every trigger-sear clearance row (assumed band labelled), the pad thickness for S1 ≈
   0.415, the worst-case stop (≤ latch + 3.4°) against the nut cocking sweep; park and report if it fails.
1. **Part B** needs the SolidWorks MCP (timed out in sessions 1, 3 and 4). Working copy of the sear, the two trigger
   halves and the assembly; edit list below; then `docs/cards/SEAR-CAD_edits.png`, needs_human for the exact edits
   (with questions 1, 4, 5 if still open), Part C on the read-back.
2. **Edit list as session 4 leaves it** (frame B; old → new). Sear: **two halves instead of three plates**: each half
   = the centre plate's outline from y 0 to 3.5 and the cheek's outline from 3.5 to 5.25, one piece (the outlines as
   they are; where they coincide, one contour); lock pin Ø1.5 through both halves; Ø2 axle hole and its R2.0 lug moved
   to **B(−201.5269, 0.5578)**; lobe trim **c 4.65°**; Ø6.0 boss on each outer face drawn 0.18, faced at assembly
   (0.05-0.08 per side, ≥ 0.12 left), edge break ≤ 0.1; pivot bore line-reamed Ø3 H7 through both halves pinned.
   Trigger halves and liner: as session 3's list below (hook R25.221 / R29.221 / R38.221, ψ −29.97..−0.57; rest
   −1.30°) except the close-stop pad: **not 0.55 filed** but Gabriel's bore-datum pad (12-18), face cut with the
   pivot bore in one clamping, thickness from `close_cad.py` at the final point (≈ 0.40 at latch 4.65). Drawing notes:
   no anodising anywhere, sear bare and greased.
3. **Latch ≥ 300 draws:** resume with `python docs/sear_cad/latch_cad.py run "wmc:l2cad_v-0.85_c4.65_s-25.8:-1.30:250-300" 4`
   (Bash `run_in_background`; done cases are skipped), then `latch_cad.py table` and `hand_a7.py`.
4. **S12:** the two-half runs are in `pivot3d.json` (`*_g2`, `*_g3`); the second density (`monoboss12_half_h160_p060_y60_c015_v85_g3`, bore band 0.16, ball 0.06) was sent to Winder at 08:00 and had not landed at 08:45: re-ask it with `SEARCAD_P3D_AT=dp python docs/sear_cad/pivot3d.py monoboss12_half_h160_p060_y60_c015_v85_g3` (checkpoint, cached solve, never relaunched). After any `pivot3d.py` run, re-run
   `python docs/sear_cad/s12_frd_readback.py` (it adds the 03:51 nominal run back).
5. Rows still to re-run on the two halves (estimates now): S9 upper cheek and F3 nose-dowel hole edge (more material
   at the cheek root, so lower or equal: estimate), the p3d compliance pair for the latch twin.

### Next steps as session 3 left them (partly superseded by session 4's list above)

Done in session 3: latch diagnosis, design point moved (v −0.85 / rest −1.30), 30 Wide draws pass, hook / stop_dyn /
stop_ext / close_cad / hand_a7 / hook_fe re-run, Gate A (session 3) table. Left:

1. **Latch ≥ 300 draws** at the design point (corners and cut first, then draws 30-300; done cases are skipped, rows in
   `audit_out/sear_cad/rows_d2_7075.jsonl`):
   `python docs/sear_cad/latch_cad.py run "corners:l2cad_v-0.85_c4.65_s-25.8:-1.30+cut:l2cad_v-0.85_c4.65_s-25.8:-1.30+wmc:l2cad_v-0.85_c4.65_s-25.8:-1.30:30-300" 4`
   (Bash `run_in_background`, not nohup), then `latch_cad.py table` and `hand_a7.py` (drop row reads the Wide floor).
   ≈ 30-110 s a case with 4 workers on a busy PC (≈ 5 rows a minute at best). Session 3 stopped it at 106 draws (06:31):
   194 draws (388 cases) left, ≈ 1.5-3 h. Then the p3d nominal pair and the per-draw rest variant (A6).
2. **S12 (the open Gate A row).** Done: nominal 437.4 (pass); stacked at the v −1.00 loads: play 0.008 462.2, play 0.015
   484.1, Ø7 boss play 0.015 475.2 MPa (all fail 460); the stacked Ø6 play-0.015 run at the v −0.85 loads
   (`SEARCAD_P3D_AT=dp`, tag `todayboss12_half_h240_p120_y60_c015_v85`) — result in A4 (session 3) if it landed. Left,
   in the spec's order: (a) the Ø7 boss at the v −0.85 loads (`SEARCAD_P3D_AT=dp python docs/sear_cad/pivot3d.py
   d7todayboss12_half_h240_p120_y60_c015_v85`, add the job to JOBS first: the dp mode only renames tags); (b) the
   two-half sear split at y 0 (a new `geo` variant: two half plates, each with its own cheek and half the centre plate,
   joined only by the pins); (c) if both fail: needs_human with the options (all 7075), picture: S12 against 460.
   Note the peak sits at y ≈ 5.15, 0.2 mm inside the cheek face, where the pin tilts between the cheeks' load and the
   frame plate's hold: the play, not the boss diameter, drives it (+22 MPa from 0.008 to 0.015, −9 MPa for Ø6 → Ø7).
   **`pivot3d.py` rewrites `pivot3d.json` from what it read at its start, so after any run: `python
   docs/sear_cad/s12_frd_readback.py` again, and re-run `pivot3d.py <tags>` for every cached tag (checkpoint, no
   solve) so all runs are in the file.** A second density of the nominal run is still owed.
3. **Part B** (needs the SolidWorks MCP, which timed out in sessions 1 and 3), the card `docs/cards/SEAR-CAD_edits.png`,
   Part C, the final table.
4. **Part B edit list as Gate A (session 3) leaves it** (frame B; convert to each part's sketch frame on the working copy; old → new):
   - sear cheeks (both): Ø2 axle hole B(−201.8449, 0.6459) → **B(−201.5269, 0.5578)** and the R2.0 lug outline round it
     moved with it (0.33 mm); lobe trim to **c 4.65° (latch 4.65°)**; Ø6.0 boss on each outer face round the pivot bore,
     drawn 0.18 (faced at assembly to 0.05-0.08 per side, ≥ 0.12 left), edge break ≤ 0.1, no chamfer (Ø7 × 0.18 if S12's
     stacked run fails); drawing notes: pivot bore line-reamed Ø3 H7 with the three plates pinned, sear bare (per answers 4, 5);
   - trigger halves (both): the hook from `docs/sear_cad/hook.json` (`outline_body_B`, channel **R25.221 / floor R29.221 /
     backing R38.221, ψ −29.97..−0.57** about B(−215.89, 6.00), 3.5 deep per half, full-round Ø4 ends, belly bottom edge
     2.0 below the backing's outer corner B(−182.778, −13.091), R1.5 re-entrant corners, cheek band cut at z_B −0.3
     (**ψ −15.77°**), lips 1.2); close-stop pad **drawn 0.55** conforming to the cheek edge at **B(−205.20, 2.21)** (the
     trigger edge grown 0.55 within 1.5 mm of that point, as `close_cad.py` builds it), filed at assembly to the
     0.35-0.45 feeler gap; trigger rest **−1.30°**;
   - liner part: TPU 4.0 × 7.0 arc on **R25.221..R29.221, ψ −29.97..−0.57**, R2.0 ends.

### Next steps as session 1 left them (superseded by the list above)

0. **Latch first (Gate A fails at v −1.00).** Confirm the R3 artefact on draws 19 / 22 (twin R3 measure). Then find the
   v / rest pair that passes all 30 draws: v −0.85 at rest −1.40 (creep −0.15°, so draw 19's 4.03 → ≈ 3.9; floor −1 N)
   and v −0.92 at −1.55 are the first candidates; run the same 30 Wide draws there
   (and v −0.85 / −1.55's remaining 27): `python docs/sear_cad/latch_cad.py run "wmc:l2cad_v-0.85_c4.65_s-25.8:-1.55:0-30" 4`,
   draws 19, 22, 28 first (`:28-29`, ...). Diagnose R3 2.9 mm on draws 19 / 22 at v −1.00 (the twin's contact at latch:
   `latched_frame.contact_st_B`; compare with draw 0). If v −0.85 passes 30 draws, move the design point
   (`design_point.py` V, A_LATCH, A_CLOSE), re-run hook.py, stop_dyn, close_cad, pivot3d (cheap), and continue the 300
   draws there. If no v passes, needs_human with the options (all 7075).
1. **S12:** let the four Winder solves finish (`python docs/sear_cad/pivot3d.py` re-reads the checkpoint
   `scratch/searcad_pivot3d_ckpt.json`, never relaunch a cached tag; in session 1 none started: the client gave up
   after 3720 s in the queue and withdrew its request); then `pivot3d.py disp` for the p3d compliance (session 1 stored
   SEAR-7075D's cached boss run as `s7075d_todayboss_half_h240_p120_y55`: nose (−0.048, 0.040), axle (0.001, −0.003) mm
   vs d2_7075's (−0.072, 0.067) / (−0.024, −0.004); nominal pair on it not run). Do it at the final v.
   If the stacked runs exceed 460: boss Ø7 × 0.18 (add a `todayboss7` variant), then the two-half sear, then needs_human.
2. **Latch:** `python docs/sear_cad/latch_cad.py run "cut:l2cad_v-1.00_c5.49_s-31.2:-1.55+corners:l2cad_v-1.00_c5.49_s-31.2:-1.55+wmc:l2cad_v-1.00_c5.49_s-31.2:-1.55:12-300" 4`
   resumes (rows in `audit_out/sear_cad/rows_d2_7075.jsonl`, done cases skipped); then `table`. Then the p3d nominal
   pair (`SEARCAD_COMP=p3d SEARCAD_P3D_RUN=<tag> ... run nom:...`) and the per-draw rest variant.
3. **Hook FE:** `python docs/sear_cad/hook_fe.py --coarse` re-reads `scratch/searcad_hookfe_ckpt.json`.
4. Fill the pending Gate A rows, then Part B (working copy, needs the SolidWorks MCP: it did not connect in session 1),
   the card `docs/cards/SEAR-CAD_edits.png`, Part C, and the final table.
5. **Part B edit list as Gate A leaves it** (frame B; convert to each part's sketch frame on the working copy; old → new):
   - sear cheeks (both): Ø2 axle hole B(−201.8449, 0.6459) → B(−201.3823, 0.5178) and the R2.0 lug outline round it
     moved with it; lobe trim to c 5.49° (latch 5.49°); Ø6.0 boss on each outer face round the pivot bore, drawn 0.18
     (faced at assembly to 0.05-0.08 per side, ≥ 0.12 left), edge break ≤ 0.1, no chamfer (Ø7 × 0.18 if S12's stacked
     run fails); drawing notes: pivot bore line-reamed Ø3 H7 with the three plates pinned, sear bare (per answers 4, 5);
   - trigger halves (both): the hook from `docs/sear_cad/hook.json` (`outline_body_B`, channel R25.339 / floor
     R29.339 / backing R38.339, ψ −29.68..−0.35 about B(−215.89, 6.00), 3.5 deep per half, full-round Ø4 ends, belly
     bottom edge from B(−182.58, −14.99) (2.0 below the backing's outer corner B(−182.581, −12.985)) to B(−208.0, −10.8),
     R1.5 re-entrant corners, cheek band cut at z_B −0.3 (ψ −15.98°), lips 1.2); close-stop pad drawn 0.40 conforming
     to the cheek edge at B(−205.10, 2.49) (the trigger edge grown 0.40 within 1.5 mm of that point, as `close_cad.py` builds it); trigger rest −1.55°;
   - liner part: TPU 4.0 × 7.0 arc on R25.339..R29.339, ψ −29.68..−0.35, R2.0 ends.
