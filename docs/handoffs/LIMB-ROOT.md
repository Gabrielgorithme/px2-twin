# LIMB-ROOT: the limb at the root (retainer crown, rear holder) and at the tip (LimbClamp), 2D contact FE

Labels: geometry `CAD` (read 2026-12-11), loads `simulated` (the twin's p2_sized states), limb E `measured`
(35 nominal, 34–35.5), every other limb property `assumed` (section 3), stresses `simulated`. Nothing here is
validated. No CAD change (SolidWorks was read only; the three part documents opened were closed unsaved).

## Plain verdict for Gabriel

- **FLAG: the compression face under the crown is over 0.77 %. It is about 0.99 % at full draw and 1.02 % at the
  rear stop** (simulated, converged; −0.96 to −1.01 % and −0.99 to −1.04 % over the material range). This is a real
  strain in the limb's skin right under the crown contact, about 0.5 mm long, not a mesh artefact. It is the bending
  (−0.68 / −0.71 %) plus the crown pressing into the surface (−0.31 %). The fibres run along the surface, so the
  surface layer is squeezed lengthwise about twice the contact pressure (orthotropic contact, section 5d). Three meshes
  and an independent hand estimate agree: the finest mesh gives −0.992 / −1.022 %, the hand estimate −0.989 / −1.019 %.
  The earlier "0.72 % and under 0.77 %" was read beside the contact and is withdrawn. A plain R 40 would not clear it
  either: −0.85 / −0.87 % (hand estimate on the base-mesh pressure).
  **Question for you:** does the 0.77 % rule cover this local squeeze? The rule comes from your tension-face bending
  test, and nobody has measured this kind of loading. If the rule covers it, the crown fails it by a factor of about
  1.3 and needs a gentler contact. A rough estimate is a single radius of about 140 mm or more, with no tight blend,
  or a conforming pad (section 5d). If it does not cover it, the face sits well below the glass fibres' usual
  compressive failure strain (about 1.5–2 %, `assumed`), but this specimen has not been tested in compression. This
  task does not decide it (the hard limit is yours) and changes no CAD.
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
- **Closest material-strength limit (apart from the flag above): surface shear under the crown contact, 21–24 MPa** (up to 27 MPa as an upper bound once
  spread on the 25 mm flat). The interlaminar strength is unknown: 25 MPa if the resin is polyester, 35 vinylester,
  55 epoxy (`assumed`). With polyester it is at the limit; with the others there is margin 1.3–2.3. That points to
  surface wear or skin damage on the crown side over many shots, not a fracture. A one-afternoon short-beam test on
  your Instron would settle it (section 3).
- **Tip in the LimbClamp: comfortable.** The R 1.5 exit edge presses about 56 MPa on the limb at the rear stop, 69 MPa at E 40 (STR-08's
  hand estimate was 146 / 159 MPa), the end face 3.7 MPa, and the limb strain at the exit is 0.13–0.19 %.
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

## 2b. Results

Root, CAD crown, nominal material, mu 0.2, base mesh
| State | Tension face max, % (s) | Compression face min, % (s) | Contact s | Peak p on the 25 mm flat, MPa (s, local crown R) | Limb tangent / crown end slope, deg | Rear holder p, MPa | tau max, MPa | sig_n min / max, MPa | Cushion gap min..max, mm | Beam check s 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| brace | 0.1811 (16.4) | -0.2245 (15.8) | 15.40..15.90 | 22.1 (15.70, R 34.3) | 0.55 / 16.9 | 15.5 | 6.3 | -20.6 / 1.3 | -0.884..-0.849 | -0.5 % |
| full | 0.6880 (17.4) | -0.8427 (16.5) | 16.20..16.70 | 72.0 (16.40, R 12.8) | 3.04 / 16.9 | 30.7 | 21.4 | -65.0 / 2.1 | -1.111..-0.875 | -2.1 % |
| rear_stop | 0.7150 (17.4) | -0.8766 (16.6) | 16.20..16.70 | 71.4 (16.50, R 14.8) | 3.16 / 16.9 | 30.7 | 20.7 | -64.8 / 2.2 | -1.123..-0.877 | -2.2 % |
| shot | 0.1591 (16.3) | -0.1969 (15.7) | 15.40..15.80 | 19.0 (15.60, R 44.6) | 0.43 / 16.9 | 14.4 | 5.3 | -17.3 / 1.3 | -0.875..-0.849 | -0.5 % |
| full_E40 | 0.6890 (17.3) | -0.8462 (16.6) | 16.20..16.70 | 77.4 (16.40, R 12.8) | 3.08 / 16.9 | 32.9 | 23.1 | -69.6 / 2.2 | -1.111..-0.875 | -2.1 % |
| rear_stop_E40 | 0.7161 (17.4) | -0.8803 (16.6) | 16.30..16.70 | 77.4 (16.50, R 14.8) | 3.20 / 16.9 | 33.1 | 21.2 | -69.8 / 2.0 | -1.124..-0.877 | -2.2 % |

Root sensitivity (CAD crown): mu, material ends, mesh density
| Case | Tension max, % | Compression min, % | p max flat, MPa | tau max, MPa | sig_n min, MPa | contact s | change of p vs base |
|---|---|---|---|---|---|---|---|
| full, base | 0.6880 | -0.8427 | 72.0 | 21.4 | -65.0 | 16.20..16.70 | +0.0 % |
| full, mu 0.1 | 0.6887 | -0.8315 | 71.4 | 19.1 | -64.7 | 16.30..16.70 | -0.9 % |
| full, mu 0.3 | 0.6873 | -0.8633 | 72.5 | 23.2 | -65.1 | 16.20..16.70 | +0.7 % |
| full, soft (E2 6.5, G12 2.8) | 0.6903 | -0.8544 | 63.2 | 18.1 | -56.6 | 16.10..16.70 | -12.2 % |
| full, stiff (E2 12, G12 4.8) | 0.6868 | -0.8317 | 80.2 | 21.3 | -73.0 | 16.20..16.70 | +11.3 % |
| full, mesh x2 | 0.6882 | -0.9071 | 71.9 | 20.0 | -65.0 | 16.20..16.65 | -0.1 % |
| rear_stop, base | 0.7150 | -0.8766 | 71.4 | 20.7 | -64.8 | 16.20..16.70 | +0.0 % |
| rear_stop, mu 0.1 | 0.7158 | -0.8593 | 72.0 | 17.1 | -65.3 | 16.20..16.70 | +0.9 % |
| rear_stop, mu 0.3 | 0.7143 | -0.8980 | 71.9 | 24.0 | -64.5 | 16.20..16.70 | +0.8 % |
| rear_stop, soft (E2 6.5, G12 2.8) | 0.7174 | -0.8887 | 63.7 | 17.7 | -57.3 | 16.20..16.80 | -10.7 % |
| rear_stop, stiff (E2 12, G12 4.8) | 0.7138 | -0.8661 | 79.1 | 23.8 | -72.0 | 16.20..16.70 | +10.9 % |
| rear_stop, mesh x2 | 0.7153 | -0.9397 | 73.2 | 20.5 | -66.1 | 16.20..16.65 | +2.6 % |

Cross-check: pure R 40 (STR-08's geometry) in this model vs STR-08 tables P2/P5 (str03 build, E2 12 GPa half-space)
| State | Tension max, % | Compression min, % | Contact s | Tangent, deg | p max flat, MPa | tau max | mesh x2 p |
|---|---|---|---|---|---|---|---|
| brace | 0.1811 | -0.2238 | 15.39..15.79 | 0.51 | 21.4 | 5.7 | – |
| full | 0.6861 | -0.7989 | 17.09..17.69 | 3.03 | 39.7 | 11.0 | – |
| rear_stop | 0.7131 | -0.8286 | 17.09..17.89 | 3.18 | 40.2 | 11.2 | – |
| shot | 0.1591 | -0.1977 | 15.49..15.89 | 0.44 | 19.9 | 5.3 | – |

Tip in the LimbClamp (nominal, mu 0.2)
| Case | Exit zone tension max, % (a) | Exit zone compression min, % (a) | Twin strain at the exit (beam), % | Exit edge p on the flat, MPa (a) | Far-end p, MPa (a) | End face p, MPa | tau max, MPa (a, n) | sig_n min / max, MPa | Beam check a -15 |
|---|---|---|---|---|---|---|---|---|---|
| brace | 0.0317 (-2.66) | -0.0459 (1.48) | 0.0297 | 10.9 (1.48) | 0.7 (5.94) | 0.7 | 3.8 (1.48, -2.50) | -8.4 / 0.4 | -1.7 % |
| full | 0.1253 (-2.66) | -0.1767 (1.48) | 0.1173 | 53.6 (1.48) | 2.7 (5.94) | 3.5 | 11.9 (1.48, -2.50) | -32.3 / 0.5 | -2.3 % |
| rear_stop | 0.1314 (-2.66) | -0.1851 (1.48) | 0.1230 | 55.8 (1.48) | 2.9 (5.94) | 3.7 | 12.2 (1.44, -2.50) | -34.2 / 0.4 | -2.3 % |
| shot | 0.0278 (-2.66) | -0.0403 (1.48) | 0.0260 | 10.2 (1.48) | 0.6 (5.94) | 0.6 | 3.4 (1.48, -2.50) | -7.4 / 0.3 | -1.7 % |
| full_E40 | 0.1253 (-2.66) | -0.1756 (1.48) | 0.1173 | 56.2 (1.48) | 2.8 (5.94) | 4.5 | 12.4 (1.44, -2.50) | -34.4 / 0.3 | -2.3 % |
| rear_stop_E40 | 0.1454 (-2.66) | -0.2111 (1.48) | 0.1230 | 69.0 (1.48) | 3.3 (5.94) | 4.8 | 16.0 (1.44, -2.50) | -45.5 / 0.4 | 1.1 % |
| rear_stop mu 0.1 | 0.1315 (-2.66) | -0.1794 (1.56) | 0.1230 | 58.3 (1.48) | 2.9 (5.94) | 3.8 | 11.6 (1.44, -2.50) | -36.0 / 0.6 | -2.3 % |
| rear_stop mu 0.3 | 0.1313 (-2.66) | -0.1931 (1.48) | 0.1230 | 53.5 (1.48) | 2.8 (5.94) | 3.7 | 13.4 (1.48, -2.50) | -32.5 / 0.2 | -2.3 % |
| rear_stop soft | 0.1316 (-2.66) | -0.1844 (1.48) | 0.1230 | 45.6 (1.48) | 2.3 (5.94) | 5.0 | 10.5 (1.44, -2.50) | -29.0 / 0.5 | -2.3 % |
| rear_stop stiff | 0.1313 (-2.66) | -0.1835 (1.48) | 0.1230 | 65.5 (1.48) | 3.3 (5.94) | 2.9 | 14.2 (1.48, -2.50) | -39.0 / 1.0 | -2.3 % |
| rear_stop mesh x2 | 0.1328 (-3.00) | -0.2167 (1.48) | 0.1230 | 53.7 (1.48) | 2.8 (5.86) | 3.7 | 14.9 (1.46, -2.50) | -43.5 / 0.4 | -2.3 % |

Notes on the tables. Strains and pressures are `simulated` on `assumed` material. "Compression face min" is the
compression-face minimum on the base mesh, at the middle of the crown contact. It is a real local contact strain that
the base mesh under-reads by 0.15 points. The converged values are in section 5d: −0.992 % full, −1.022 % rear stop.
Beside the contact (0.3 mm outside) the face reads −0.716 / −0.747 %. That is the bending alone, not the peak. Contact-local p, τ and σn are per 27.95 mm
width; p is also given on the 25 mm flat (upper bound). The peak |τ| sits on the contact surface (friction traction
plus local contact shear); at mid-thickness the shear is about 5 MPa (holder side 10 MPa). Tip "exit edge p" is on
rigid-backed walls. The tip strain peak away from the clamp is the free limb's beam strain (FE-LIMB's field).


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

**(a) Against the twin's beam (FE-LIMB method, rigid clamp, same p2_sized loads), away from the contact.** The
tension face at s 30 differs by −2.1 % (full, rear stop: −2.2 %) and −0.5 % at brace and shot. At the crown section
(s 17.4) the FE tension face reads 0.688 / 0.715 % against the beam's 0.704 / 0.733 % (−2.3 / −2.5 %). The
compression face 0.3 mm outside the contact (s 17.0) reads −0.716 / −0.723 % (d2 / d1) against the beam's −0.718 % there (full). All
are within 5 %. Under the contact the beam has no counterpart: the contact adds −0.31 points (5d). Against FE-LIMB's
committed field (p2_pick, 300 kN string): the latched clamp strain 0.764 % becomes 0.752 % on p2_sized (−1.6 %, the
softer string), and the root peak moves from the clamp point (s 0) to the crown section (s 17). There the moment is
6 % lower, which is why the root reads 0.69 % and not 0.75 %.

**(b) Against STR-08's R 40 tables (P2, P5; str03 build, 300 kN string, half-space contact with E2 12 GPa), using
this model with a plain R 40.**

| State | Quantity | STR-08 | This model, plain R 40 | Difference | Why (over 5 %) |
|---|---|---|---|---|---|
| brace | contact s | 15.54..15.90 | 15.39..15.79 | −0.15 mm | – |
| brace | limb tangent | 0.54° | 0.51° | −6 % | 0.03°, within the 0.1 mm mesh |
| brace | p max | 24.7 MPa | 21.4 MPa | −13 % | E2 9 vs 12 GPa (Hertz p ∝ √E*: −10 %) and the smaller p2_sized brace load |
| brace | tension face max | 0.1970 % | 0.1811 % | −8 % | loads: the twin's p2_sized beam gives 0.180 % at that section; STR-08's build had a larger brace moment |
| full | contact s | 17.13..17.82 | 17.09..17.69 | −0.1 mm | – |
| full | limb tangent | 3.05° | 3.03° | −0.7 % | – |
| full | p max | 42.7 MPa | 39.7 MPa | −7 % | E2 (−10 %); the flat ×1.118 scaling adds +5 % back |
| full | tension face max | 0.7210 % | 0.6861 % | −4.8 % | – |
| rear stop | contact s | 17.29..17.99 | 17.09..17.89 | −0.2 mm | – |
| rear stop | limb tangent | 3.29° | 3.18° | −3.3 % | – |
| rear stop | p max | 43.5 MPa | 40.2 MPa | −7.6 % | as full |
| rear stop | tension face max | 0.7688 % | 0.7131 % | −7.2 % | loads: p2_sized's rigid-clamp rear-stop strain is 0.7815 % against STR-03's 0.819 % (−4.6 %); the rest (−2.5 %) is the local spreading at the crown seen in (a) |

STR-08's beam-plus-half-space method and this 2D elasticity model agree on where the limb sits and how far it turns,
within 0.2 mm and 0.1°. The pressures differ by the assumed E2, as expected.

**(c) Mesh convergence (two densities, base 0.10 mm × 16 through the thickness against 0.05 mm × 32).**
CAD crown, full / rear stop: pressure 72.0 → 71.9 / 71.4 → 73.2 MPa (−0.1 / +2.6 %); tension face 0.6880 → 0.6882 /
0.7150 → 0.7153 %; |τ| 21.4 → 20.0 / 20.7 → 20.5 MPa; σn −65.0 → −65.0 / −64.8 → −66.1 MPa; contact span unchanged
within one element. The compression face under the contact needed a third mesh (5d): −0.843 → −0.907 → −0.992 %
(full). Tip, rear stop: exit-edge pressure 55.8 → 53.7 MPa (−3.8 %), end face 3.7 → 3.7 MPa. The compression strain
under the R 1.5 exit edge, −0.185 → −0.217 %, is the same kind of local contact strain (not refined further). It is
far below any limit: even doubled it stays under 0.45 %. The plain-R 40 fine-mesh run was still solving
when the session ended and was stopped. Its base-mesh rows rest on the CAD-crown convergence (same mesh rule).
**Sensitivity:** μ moves the pressure by under 1 % and |τ| by ±13 % (17–24 MPa). The material range moves the pressure
by −12 / +11 % and |τ| by −16 / +11 %. E 40 adds 7.5 % to the pressure (√E). Each was run at both ends.

**(d) Compression face under the crown contact: a real local strain, converged with a third mesh and a hand
estimate.** `contact_strain.py` → `results.json["contact_strain"]`. Third mesh `d2r2` (`mesh3.py`): the d2 mesh plus
the contact zone at 0.025 mm along s, with the limb graded toward the crown face (first layer 0.039 mm). That gives
20 elements across the 0.45 mm contact, against 5 (d1) and 10 (d2). The bending part is a quadratic fit of the face
strain 1.5–4 mm either side of the contact. The contact part is the rest. Hand estimate: on an orthotropic
half-plane (Lekhnitskii; fibre along the surface, contact half-width 0.23 mm ≪ 5 mm thickness) a surface pressure p
gives a surface fibre stress σs = −√(E1/E2)·p = −1.97 p (isotropic Hertz: −p). So the extra fibre strain is
Δε = −(√(E1/E2) − ν12)·p/E1 = −0.0048 % per MPa (nominal material).

| State, mesh | h in the contact, mm | FE min, % (s) | p there / max, MPa (27.95 width) | bending part, % | contact part, % | hand estimate total, % |
|---|---|---|---|---|---|---|
| full, d1 | 0.100 | −0.8427 (16.50) | 58.7 / 64.4 | −0.680 | −0.163 | −0.987 |
| full, d2 | 0.050 | −0.9071 (16.50) | 59.6 / 64.3 | −0.679 | −0.228 | −0.986 |
| full, d2r2 | 0.025 | **−0.9919** (16.53) | 56.8 / 64.6 | −0.681 | −0.311 | **−0.989** |
| rear stop, d1 | 0.100 | −0.8766 (16.60) | 44.1 / 63.8 | −0.708 | −0.169 | −1.012 |
| rear stop, d2 | 0.050 | −0.9397 (16.55) | 57.2 / 65.5 | −0.707 | −0.233 | −1.019 |
| rear stop, d2r2 | 0.025 | **−1.0218** (16.56) | 58.7 / 65.4 | −0.707 | −0.315 | **−1.019** |
| plain R 40 full, d1 | 0.100 | −0.7989 (17.59) | 29.1 / 35.5 | −0.677 | −0.122 | −0.845 |
| plain R 40 rear stop, d1 | 0.100 | −0.8286 (17.69) | 29.4 / 36.0 | −0.703 | −0.125 | −0.874 |

The finest FE mesh and the hand estimate agree within 0.3 % (full) and 0.3 % (rear stop). The pressure, tension face
and contact span did not move on the third mesh (72.2 / 73.1 MPa on the flat, 0.688 / 0.715 %). The coarse meshes
under-read the contact part because 5–10 elements cannot resolve a 0.45 mm pressure bump on the surface. The minimum
is in the middle of the contact (the pressure peak), not at its edge, and the profile is smooth: no singularity.
Converged value: **−0.99 % full draw, −1.02 % rear stop** (`simulated`, nominal material, μ 0.2). Over the ranges,
using the hand estimate on each run's pressure: soft material −0.33 / stiff −0.28 points of contact part, so
−0.96…−1.01 % full and −0.99…−1.04 % rear stop. μ 0.1–0.3 moves the FE value ±0.02 points. E 40: −0.31 points, the
same. Brace and shot: about −0.27 % and −0.24 % (bending −0.18 / −0.16 plus −0.09 / −0.08, hand estimate), far from any limit.
Against 0.77 % the margin is 0.78 (full) and 0.75 (rear stop): **it fails if the rule applies**. That is Gabriel's
question (verdict). What would bring it under 0.77 % at full draw: the contact part must drop below 0.09 points, so
p ≲ 19 MPa on the FE width. For a line contact p ∝ 1/√R, which from the plain R 40 (36 MPa) means R ≳ 140 mm across
the whole contact, with no tight blend (a rough estimate, `assumed` scaling; not modelled). A conforming seat would
also do it. Both are CAD changes, outside this task.

## 6. Twin-ready fields

`data/fe_fields/limb_root/<root|tip>_<state>.json` (format `px2.fe_field2d` v1), one per state (brace, full,
rear_stop, shot, full_E40, rear_stop_E40), nominal material, μ 0.2: fibre strain (%), through-thickness stress and
interlaminar shear (MPa) on a regular (s, n) grid (0.25 mm × 11 levels), plus the face strains and contact pressures
along both faces and the summary numbers. FE-LIMB's beam field stays the field for the free limb; these files fill
its masked root and tip zones. Nothing is masked in them. The root files carry a `contact_strain` block: the base
grid under-reads the compression face under the crown by 0.15 points, so the block gives the converged value, the
meshes and the hand estimate, flagged against 0.77 %. They are not registered in a manifest: the GLB mapping is LIMB-ROOT-TWIN's (the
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
7. **The compression-face strain under the crown is reported as a real local contact strain, converged with a third
   mesh (−0.992 / −1.022 %) and matched by an orthotropic half-plane hand estimate (−0.989 / −1.019 %). It is flagged
   against 0.77 % in the verdict, and Gabriel decides whether the rule applies.** (Rework of audit round 1. The first
   version called the edge value a singularity and masked it. That was wrong: the profile is smooth, with its
   minimum mid-contact.) Alternatives: argue that 0.77 % does not govern contact compression. Rejected here, because
   that would relax a hard limit (DESIGN_LOCK §0, Gabriel's call). Judging the face beside the contact (−0.72 %) is
   also rejected: it is the bending alone and misses the peak.
8. **Fields saved as px2.fe_field2d files, not registered in a manifest.** Mapping onto the twin's GLB is
   LIMB-ROOT-TWIN's job. A manifest entry without a mapping would break export-all.
9. **SolidWorks read-only once CAD-GAB3 was done** (spec §1 allows it). The first read script waited about 4 min on
   the stock part's open. The three documents opened were closed unsaved (save flag false).

## Reproduce

```
PYTHONPATH=. python docs/fe/limb_root/loads.py            # twin states on p2_sized -> loads.json (~1 min)
PYTHONPATH=. python docs/fe/limb_root/study.py root tip   # 32 local CalculiX solves, 4 workers (~15 min) -> results.json
PYTHONPATH=. python docs/fe/limb_root/mesh3.py           # third root mesh, full + rear stop (2 solves, ~30 min)
PYTHONPATH=. python docs/fe/limb_root/contact_strain.py  # compression-face decomposition + hand estimate (section 5d)
python docs/fe/limb_root/tables.py                         # the tables above
PYTHONPATH=. python docs/fe/limb_root/export_fields.py    # data/fe_fields/limb_root/*.json
```
