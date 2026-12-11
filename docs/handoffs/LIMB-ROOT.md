# LIMB-ROOT: the limb at the root (retainer crown, rear holder) and at the tip (LimbClamp), 2D contact FE

Labels: geometry `CAD` (read 2026-12-11), loads `simulated` (the twin's p2_sized states), limb E `measured`
(35 nominal, 34–35.5), every other limb property `assumed` (section 3), stresses `simulated`. Nothing here is
validated. No CAD change (SolidWorks was read only; the three part documents opened were closed unsaved).

## Plain verdict for Gabriel

- **Your new retainer crown is not a plain R 40.** The sketch says R 40, but the Fillet2 blend (5.0 / 1.0) leaves the
  R 40 only 0.55 mm either side of the apex. Beyond that the face is a smooth blend whose curvature is tighter, a local
  radius of about 13–16 mm.
- **The limb still sits on that smooth crown at every state and never reaches an edge.** At full draw and at the rear
  stop the limb rolls 0.9–1.4 mm forward of the apex and lands on the blend. The crown's slope there is still 13.7°
  short of its end. Nothing rolls onto a corner, so no radius change is needed to keep contact.
- **For the limb surface on the crown side it is worse than STR-08's plain R 40.** The tighter blend nearly doubles
  the contact pressure: about 72 MPa (up to 80 at E 40 or a stiff resin) against 40 MPa on a plain R 40. It also
  doubles the surface shear under the contact (21–24 MPa against 11).
- **Tension face (the face that failed in your bench test): fine.** 0.69 % at full draw, 0.72 % at the rear stop
  (0.77 % rule, margin 1.12 at full draw). That is lower than the twin's rigid-clamp 0.75 / 0.78 %, because the peak
  sits over the crown, not at the clamp point.
- **Limit exceeded, locally: the compression face right under the crown contact.** The fibre strain there is
  −0.84 % at full draw and −0.88 % at the rear stop (−0.83 to −0.90 % over friction 0.1–0.3 and the material range).
  That is above the 0.77 % figure, on a compressed spot 0.5 mm long that a beam cannot see (the twin shows −0.73 %
  there). A plain R 40 gives −0.80 % on the same spot. Glass fibre does not break in compression at this strain
  (`assumed` 1.5–2 %). The 0.77 % rule came from tension-side life, so whether it applies to this spot is your call.
  It is reported, not escalated; nothing is resized (Run 3 rule).
- **Closest material limit: surface shear under the crown contact, 21–24 MPa** (up to 27 MPa as an upper bound once
  spread on the 25 mm flat). The interlaminar strength is unknown: 25 MPa if the resin is polyester, 35 vinylester,
  55 epoxy (`assumed`). With polyester it is at the limit; with the others there is margin 1.3–2.3. That points to
  surface wear or skin damage on the crown side over many shots, not a fracture. A one-afternoon short-beam test on
  your Instron would settle it (section 3).
- **Tip in the LimbClamp: comfortable.** The R 1.5 exit edge presses about 56 MPa on the limb at the rear stop (STR-08's
  hand estimate was 146 MPa), the end face 3.7 MPa, and the limb strain at the exit is 0.13–0.19 %.
- **Cushion: it is not an open contact as drawn.** At every state the limb's tension face sits 0.85–1.13 mm into the
  cushion's face (cushion flat at n +2.0, limb face at n +2.9 to +3.1 once it rests on the crown). As drawn, the
  cushion is squeezed all the time, including during the draw, so it is flagged. If it really carries load, STR-08
  table P3 bounds the effect: +0.017 points of strain at the stiffest TPU. The cushion's position should be checked
  in the CAD against what you intend.
- **3D not needed:** nothing on the 25 mm contact flat changes across the width.

## 1. Geometry read from the CAD

Read with SolidWorks (read-only) on 2026-12-11 from `C:\Users\gabri\OneDrive\PX2\Components`; the rest cited.
Root frame per limb: s along the straight root axis from the twin clamp point B(−286.43, 72.74) (15°), n toward
the tension face (CAD-09 frame, identical to `px2_twin/sims/draw_force/root.py`).

| Part | What | Value | Source |
|---|---|---|---|
| CylLimbRetainerStock (master of Top/BottomCylLimbRetainer, both read: same three derived sketches) | crown sketch radius | **R 40.0** (`D1@Sketch4`, was R 100 at CAD-09), side lines 20° (`D2`) | SW read 12-11 |
| same | crown face actually machined | the R 40 cylinder covers only **s 15.343 ± 0.554**; from there **Fillet2** (asymmetric, 5.0 / 1.0, not suppressed, no error) blends it into the 20° side faces. Profile sampled at mid-width (table in `root2d.py` `CAD_CROWN`): drop 0.020 at ±1.03, 0.112 at ±2.04, 0.298 at ±3.08, 0.455 at ±3.67 mm. **Local radius: 40 at the apex, ≈ 19 at ±1.0, ≈ 13 at ±1.2, ≈ 16 at ±3**; slope 3.3° at ±1.1, 6.7° at ±2.0, 16.6° at ±3.67 | SW face sampling 12-11 |
| same | crown apex | n −2.150 (post axis n −7.00 + 4.85, `D1@Sketch2`), unchanged | SW read |
| same | post length (crown width) | **30.1** (`D4@Sketch2`, was 22.5): covers the 30.0 limb | SW read |
| same | width-end break | **CrownEndBreak R 0.5** (new feature) on both width ends of the crown face | SW read |
| same | crown-to-flange fillet | R 2.6 (`Fillet1`) | SW read |
| Top / Bottom retainer | own cuts | Cut-Extrude1 5.1 / 4.2, Cut-Extrude2 5.0 (Top) — off the crown face | SW read |
| RearLimbHolder | flat on the tension face | n +2.500, s −56.30…−43.00, then the measured blend (fit in root.py) | CAD-09, root.py |
| LimbCushion (in FrontLimbHolder) | flat | **n +2.000**, s 8.435…15.435, 5.0 wide (Ø6 counterbore in it) | CAD-09 §1; unchanged in CAD-B and absent from CAD-GAB3's sync backlog |
| Limb | section, length | 30 × 5 stadium, R 2.5 edges, I 291.1 mm⁴; butt at s −58.0; straight tip 47.0 | DESIGN_LOCK 2, CAD-B |
| LimbClamp / LimbClamp Lower (mirrors follow) | slot | 5.10 wide (0.05 clearance per side), grip 17.0 to the floor (blind, 3.0 end wall), tension wall 3.0, compression wall 2.0, **exit edges R 1.5** | CAD-B change log (`ExitEdgeR1.5`, `EndWall`); not re-read |

What varies across the width, and why 2D is enough:

| Item | Effect | 2D enough? |
|---|---|---|
| Limb R 2.5 edges | bending stiffness: modelled with b_eff 27.95 mm (same I as the stadium); the crown bears on the 25 mm flat, so pressures are quoted on the flat (×27.95/25) | yes |
| Crown width 30.1 and R 0.5 end breaks vs the limb's 30 | both crown ends lie over the limb's edge radii (beyond the flat at ±12.5), so there is no crown-end line on the flat and no width-end pressure spike | yes |
| Holes and screws | retainer holes Ø3.1/Ø7.1 at r 8.5 in the flange, off the crown face; no hole in the limb at the root; the cushion's Ø6 counterbore only matters if the cushion is loaded (section 4) | yes |
| Taper | none (constant 30 × 5 strip) | yes |
| Anticlastic bending | Searle parameter b²/(R t) = 30² / (325 × 5) = 0.55 < 1 at 0.77 %: beam-like, plane stress | yes |
| Tip slot | walls and R 1.5 exit round run the full slot width (CAD-B) | yes |

**3D is not needed** (section 4 of the spec): nothing on the contact flat varies across the width.

## 2. Model

`docs/fe/limb_root/` (`loads.py`, `root2d.py`, `tip2d.py`, `study.py`, `tables.py`, `export_fields.py`):
- CalculiX 2.22 (tools/fe's local ccx and frd reader), plane stress CPS8R, surface-to-surface penalty contact
  (k = 20 × min E, tools/fe's rule), Coulomb friction μ 0.1 / 0.2 / 0.3. The deck is written directly because
  `tools/fe` meshes 3D tets only (decision 2).
- Limb orthotropic (fibre along s), retainer and rear holder 6061-T6, LimbClamp walls 7075-T6, all deformable and held
  on their far faces (the tip walls rigid-backed: an upper bound on the edge pressure, as STR-08 P8).
- Root: limb from its butt (s −58, centre node held along s: the axial stop) to s 45, where the twin's section
  resultants (M, N, V) are applied. Tip: limb from 25 mm outside the exit to its end face on the slot floor,
  line-to-line in the slot.
- Loads: `loads.py` re-shoots the twin's own states on **p2_sized** (run_build) with draw_force's elastica, as
  FE-LIMB does: brace; full draw = string on the nut at the latched x −183.135; rear stop = the over-travel point with
  the largest hook force (string x −186.16); shot = shot_dynamics 154 gr clamp-stop peak (β −3.49 mm), on DRY-PAST's
  solved past-brace poses. E 35 nominal; full draw solved at E 40; rear stop at E 40 scaled ×40/35 (rigid string).
  Rigid-clamp twin strain at the clamp: 0.1966 / 0.7522 / 0.7815 / 0.1727 % (brace / full / rear stop / shot).
- Cushion: not in the stiffness (Gabriel 12-11: a contact that stays open); its gap is read from the solved limb.

@@TABLES@@

## 3. Limb material, inferred from the 12-09 tests

Measured (`docs/tests/limb_bending_2026-12-09.md`, DESIGN_LOCK 2): E_flex 35.5 GPa (Instron, preferred; all methods
32.4–35.5, mean 34.0), linear to first damage, first damage a tension-face layer detached near mid-span at
0.78 % / 279 MPa (25 × 5 blank), the specimen then carried 403 N / about 1.6 % without fracture. One specimen.

- **Fibre volume fraction** (rule of mixtures, E-glass 72.5 GPa, resin 3.2–3.4 GPa, `assumed`): **Vf 0.44–0.47**
  for E 34–35.5 (0.42 at the hand-test 32.4).
  That is low for a pultruded rod (typically 0.55–0.65): a cheap low-glass profile, voids, or a resin-rich skin
  lowering the flexural modulus.
- **Resin:** most likely **polyester or vinylester** (the usual pultrusion resins, and the cheap ones); epoxy is
  possible but unlikely at this price. Nothing measured tells them apart; they differ mostly in the interlaminar
  strength below.
- **What the 0.78 % damage most likely was:** a resin-rich surface skin (or surface veil) cracking and peeling, not the
  structural unidirectional layer. Unidirectional E-glass at Vf 0.46 fails at about 2 % (≈ 700 MPa), and the specimen
  went on to 1.6 % without breaking. Implication: 0.78 % marks surface damage onset (a cosmetic/fretting and
  moisture-entry issue that may grow under cycles), not the strength; the 0.77 % rule stays the design limit
  (DESIGN_LOCK 2, Gabriel 12-09).
- **Ranges used (all `assumed`):** Halpin–Tsai at Vf 0.46 gives E2 9.3–10.3 GPa and G12 2.8–3.1 GPa; published
  pultruded-GFRP values run lower for E2 (voids, mats) and up to ≈ 4.5 GPa for G12. Run at both ends:

| Property | Low ("soft") | Nominal | High ("stiff") | Source (`assumed`) |
|---|---|---|---|---|
| E1 (fibre) | 35 GPa | 35 | 35 (E 40 run separately) | measured |
| E2 = E3 (transverse, through-thickness) | 6.5 GPa | 9.0 | 12.0 | Halpin–Tsai (Daniel & Ishai, *Engineering Mechanics of Composite Materials*); pultruded-profile manuals (Fiberline Design Manual, Strongwell Design Manual: transverse moduli 5.5–10 GPa) |
| G12 = G13 (s–n shear) | 2.8 GPa | 3.8 | 4.8 | same; Bank, *Composites for Construction* (2006) ch. 2 |
| ν12 / ν23 | 0.28 / 0.42 | 0.30 / 0.40 | 0.32 / 0.38 | rule of mixtures, same sources |
| Interlaminar (short-beam) shear strength | **25 MPa** (polyester) | 35 (vinylester) | 55 (epoxy) | EN 13706-2 minimum for pultruded profiles; manufacturer data sheets for pultruded rods (polyester 25–35, vinylester 35–45, epoxy 45–65) |
| Transverse / through-thickness tensile strength | 20 MPa | 30 | 45 | same manuals (transverse tensile of pultruded UD 20–50 MPa) |
| Transverse compressive strength | 70 MPa | 100 | 140 | same |

These values were not re-checked page by page in this session: they are the commonly quoted ranges in those
sources, labelled `assumed`.

**One cheap bench test that would narrow the most important unknown:** a short-beam shear test (ASTM D2344 /
ISO 14130) on Gabriel's existing 3-point rig: three 30 mm long pieces of the 30 × 5 blank (or 10 mm wide strips cut
from it), span 20 mm (4 × thickness), loaded to failure. ILSS = 0.75 P / (b t). It sorts polyester from vinylester
or epoxy, and interlaminar shear is the stress closest to its allowable at the crown contact (section 2).

## 4. Cushion

Gabriel 12-11: the TPU cushion is on a face that is loaded only after the shot, when the limbs spread. It damps the
wobble and does not carry the draw load, so it is modelled as a contact that stays open. The CAD says otherwise.
The cushion flat is at n +2.000 (CAD-09 §1, unchanged in CAD-B, and LimbCushion is not in CAD-GAB3's sync backlog).
The limb rests on the crown apex at n −2.150, so a 5.0 mm limb has its tension face at n +2.85 there before any load.
The solved gap (cushion face minus limb face, over s 8.4–15.4) is **negative at every state**:

| State | Gap min / max, mm | Reading |
|---|---|---|
| brace | −0.884 / −0.849 | closed (overlap) |
| full draw | −1.111 / −0.875 | closed, more |
| rear stop | −1.123 / −0.877 | closed, most |
| shot (154 gr peak) | −0.875 / −0.849 | closed |

The gap gets more negative during the draw (by 0.24 mm), so it is flagged. The draw rotates the root about the crown
and lifts the limb's tension face into the cushion. What the overlap means physically: as drawn, the TPU is
compressed 0.85–1.1 mm (11–15 % of its 7.5 mm) at all times, and it carries load during the draw. DESIGN_LOCK §2
still calls the 0.50 mm TPU squeeze "intended preload". Both readings are recorded. The model keeps Gabriel's
open-contact reading (decision 5). STR-08 table P3 gives the loaded-cushion bound on the R 40 beam: +0.017 points of
strain, +47 % crown pressure, contact still on the crown.

## 5. Cross-checks

@@XCHECK@@

## 6. Twin-ready fields

`data/fe_fields/limb_root/<root|tip>_<state>.json` (format `px2.fe_field2d` v1), one per state (brace, full,
rear_stop, shot, full_E40, rear_stop_E40), nominal material, μ 0.2: fibre strain (%), through-thickness stress and
interlaminar shear (MPa) on a regular (s, n) grid (0.25 mm × 11 levels), plus the face strains and contact pressures
along both faces and the summary numbers. FE-LIMB's beam field stays the field for the free limb; these files fill
its masked root and tip zones. They are not registered in a manifest: the GLB mapping is LIMB-ROOT-TWIN's (the
manifest.d entry would need a twin mesh mapping this task does not build). Regenerate without re-solving:
`PYTHONPATH=. python docs/fe/limb_root/export_fields.py` (reads the cached decks in `scratch/limb_root`).

## Decisions

1. **Crown geometry = the machined face, not the sketch radius.** The sketch is R 40, but Fillet2 (5.0 / 1.0) makes the
   face an R 40 apex ±0.55 with tighter blends. I sampled the face at mid-width and used that profile for every verdict
   run. A plain R 40 (STR-08's geometry) is kept as the cross-check row. Alternative: model R 40 as the sketch says.
   Rejected because the limb bears on the blend.
2. **CalculiX deck written directly in 2D (CPS8R), run with tools/fe's local ccx and frd reader**, not through
   `fe.solve`. tools/fe meshes 3D tets only, and the spec asks for a 2D local model. The contact stiffness follows
   tools/fe's rule (20 × min E). Alternative: an in-house 2D FE, rejected (CalculiX is the project solver).
3. **Plane stress, b_eff 27.95 mm** (same I as the stadium). Searle parameter 0.55 means beam-like bending. Contact
   quantities are quoted on the 25 mm flat by ×27.95/25. That is linear in the line load, so an upper bound: Hertz
   scales as the square root, ×1.057.
4. **Loads = the twin's own rigid-clamp states on p2_sized, applied as section resultants at s 45** (24 mm, about
   5 thicknesses, from the crown). The root's compliance changes the tip load by about 1 % (STR-08 P1: −3.8 N of
   330 N), which is neglected. Full draw = string on the nut at the latched x, as FE-LIMB. Rear stop at E 40 = ×40/35
   (rigid string, STR-08 P7 exact). Shot on DRY-PAST's p2_pick past-brace poses (no p2_sized pose set exists; the
   string EA does not enter a static pose). Alternative: re-solve draw_force with the root model inside. Rejected:
   it needs a new coupling, for about 1 % on the load.
5. **Cushion kept out of the stiffness (Gabriel's open contact) and its gap reported, although the CAD gap is
   negative.** Alternative: model it as a loaded TPU. Rejected: that contradicts Gabriel's 12-11 statement. Its
   effect is bounded by STR-08 P3, and the conflict is flagged first (section 4).
6. **Tip modelled line-to-line in the slot** (0.05 mm clearance per side ignored: at most 0.34° of extra rotation).
   Walls rigid-backed (held on their outer faces), which gives an upper bound on the edge pressure.
7. **Compression-face local strain above 0.77 % reported as an exceedance, not reinterpreted.** The limit is
   Gabriel's (DESIGN_LOCK §0). Run 3 does not resize, so it is not escalated as `needs_human`. It is the first line of
   the verdict that needs his reading.
8. **Fields saved as px2.fe_field2d files, not registered in a manifest.** Mapping onto the twin's GLB is
   LIMB-ROOT-TWIN's job. A manifest entry without a mapping would break export-all.
9. **SolidWorks read-only once CAD-GAB3 was done** (spec §1 allows it). The first read script waited about 4 min on
   the stock part's open. The three documents opened were closed unsaved (save flag false).

## Reproduce

```
PYTHONPATH=. python docs/fe/limb_root/loads.py            # twin states on p2_sized -> loads.json (~1 min)
PYTHONPATH=. python docs/fe/limb_root/study.py root tip   # 32 local CalculiX solves, 4 workers (~15 min) -> results.json
python docs/fe/limb_root/tables.py                         # the tables above
PYTHONPATH=. python docs/fe/limb_root/export_fields.py    # data/fe_fields/limb_root/*.json
```
