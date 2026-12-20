At the normal 408 N shot, the bought HSS backer flat is at u 0.738 against a sourced fatigue allowable of 951.6 MPa: it passes the 0.85 target (simulated stress, sourced strength). The 7075 plate slot edge where the flat bears is not converged yet: its solve was still running on Winder at the end of this session (Next steps).

# HSS-FATIGUE: a sourced fatigue strength for the HSS backer flat, and the 7075 slot edge it bears on (2026-12-20)

## What is bought
- **Listing:** HW-LIST6's P42, Amazon.fr B0H2GGGVBK (fallback B0H29HLHPZ). HW-LIST6 recorded that neither states a
  grade or a hardness. Today both pages answered HTTP 503 to the read-only fetch, so nothing new could be read there.
- **Grade taken:** M2 (1.3343, JIS SKH51), **assumed**. It is the lowest-alloy HSS grade that blanks are sold in;
  M35 and M42 are stronger. Similar strips on sale state HRC but no grade: "dureté HRC 66-69" (AliExpress
  1005009395738776, 6.89 EUR, read from the page title) and "HRC 60-62" (eBay.de 186786554971, search snippet only).
- **Hardness:** the source specimen is 789 HV, about 63 HRC. Strips are sold at HRC 58-69. A softer strip (58-60 HRC)
  would sit a few percent lower. No cited factor for that exists here, so it is left as an uncertainty, not applied
  (see the sensitivity table).
- **Buy option with a stated grade and HRC (coordinator note):** **none found that could be verified.** The candidates:
  - "M42 HSS" at "68-70 HRC" (AliExpress 1005013257588090, 29.19 EUR): from the search page only, and no 2 x 4 size seen.
  - Industrial M2 / 1.3343 flat-bar sellers (Alibaba / made-in-china) quote 61-64 HRC, but sell no 2 x 4 strip.
  - No `needs_human` card follows from the backer, so none carries a buy option.

## Sources
| # | source | what is used | where |
|---|---|---|---|
| K | Kashi, Horikawa, Miyajima, Ueno, Sakaida, Kawano, Yamamoto, "Fatigue Strength of High-Speed Tool Steel, JIS SKH51, with TiAlN/DLC Nano-Multilayered Hard Coating Film", J. Japan Society for Design Engineering 53(1), 2018, pp. 43-56, doi:10.14953/jjsde.2017.2745, https://www.jstage.jst.go.jp/article/jjsde/53/1/53_2017.2745/_pdf/-char/en | uncoated SKH51 (= M2), 789 HV (Table 1). Four-point bending, 10 Hz, stress ratio 0.1, load control (p. 46). Tension face polished with #2000/#3000 emery (p. 45). Static 4-point bend strength 3651 / 3470 / 3394 MPa, average **3505 MPa** (Table 2). S-N in sigma_max (Fig. 5, p. 47): the high-cycle line runs from **~1300 MPa at 5x10^4** to ~1150 MPa at 10^7 (runouts); the low-cycle point is ~1310 MPa at 2.5x10^4. The knee at 5x10^4 is stated in the text (p. 46). | the fatigue strength and the static strength (values read from the figure by me, checked on the page image) |
| S | Budynas & Nisbett, *Shigley's Mechanical Engineering Design*, 10th ed., McGraw-Hill 2015, section 6-9 | Table 6-2: surface factor ka = 1.58 Sut^-0.085 for ground (MPa). Eq. 6-24 / 6-20: kb = 1 for de = 0.808 sqrt(hb) = 2.29 mm (<= 2.79 mm). kc = 1 for bending. Table 6-5: reliability 0.897 (90 %) / 0.814 (99 %). | the knock-downs |
| D | Dowling, "Mean stress effects in stress-life fatigue and the Walker equation", Fatigue Fract. Eng. Mater. Struct. 32 (2009) 163-179 | Goodman on the ultimate strength is unreliable for many steels; SWT is a good general choice | the mean-stress step: the lower of Goodman and SWT is taken, because hardened HSS is brittle |
| L | `run2/lock/2_build.md` (Gabriel 12-14) | design life: 5 000 shots x scatter factor 5 on life = 25 000 cycles | the life, and the lock's reliability treatment |
| B | SEAR-BACKER `docs/sear_backer/fe_rows.json` (established) | bar 923.6 MPa at 600 N (key 82eac70acb655e4d, two-density converged); 702.3 MPa at 408 N (key 29c80034f662362b, collected by SEAR-BACKER) | the stresses, simulated |
| 7 | `docs/handoffs/SEAR-7075B.md` | 7075-T6: 460 MPa static (Rp0.2 min, EN 485-2), 369.8 MPa fatigue at R 0, 25 000 cycles | the plate lines |

## Derivation of the allowable (`docs/hss_fatigue/allowable.py` -> `allowable.json`)
The borrowed 743 MPa line was Goodman from Se 520 / Rm 1300 to sigma_max at R 0: 2 / (1/520 + 1/1300) = 743. Here only
the material data change, at the lock's 25 000 cycles:
1. **Strength at the life.** [K] Fig. 5: 1300 MPa sigma_max at R 0.1. That is the start of the high-cycle line at
   5x10^4 cycles, which is twice the design life and below the 2.5x10^4 point (1310 MPa), so it is conservative. The
   specimen was 4-point bent, the same loading as the bar's bending peak.
2. **Knock-downs**, every one sourced:
   - surface ka 0.79: the ground strip against the source's mirror-polished face ([S] Table 6-2, with Sut = the 3505
     MPa bend strength; a lower Sut gives a higher ka, so this is the low end);
   - size kb 1.0: de 2.29 mm ([S] eq. 6-20/6-24);
   - load kc 1.0: bending, as tested;
   - reliability ke 1.0: the lock's scatter factor 5 on life is the project's reliability margin, as for every other
     metal line ([L], SEAR-7075B's 369.8). Shigley's 90 / 99 % factors are in the sensitivity table;
   - notch kf 1.0: the FE peak is the strip's own long edge at mid-span (B(-206.778, -0.52, 11.677)), a resolved
     stress. The abrasive-cut ends are at the supports, where stress is low. The stoned long edges are covered by
     ka (ground).
   - Result: 1300 x 0.79 = 1026 MPa sigma_max at R 0.1.
3. **R 0.1 -> R 0.** Goodman with Rm = 3505 gives **951.6**; SWT gives 973.7. The lower one is used, so **951.6 MPa
   sigma_max at R 0**. Goodman needs a tensile Rm, which hardened HSS datasheets do not give, so the bend strength is
   used. The step from R 0.1 to R 0 is small: the SWT cross-check agrees within 2.3 %.

**Backer u at the 408 N shot: 702.3 / 951.6 = 0.738.** That is below 0.85 (the allowable is >= 825 MPa).
**Simulated stress, sourced allowable.** The margin to 0.85 is 13 %.

**600 N one-off shot:** 923.6 MPa. Against the sourced static 4-point bend strength of M2 at ~63 HRC (3505 MPa, [K]
Table 2) u = 0.264. Against the project's 1300 MPa one-off line (kept, not raised) u = 0.71. The effort row keeps 1300.

### Sensitivity (the result sits 13 % inside the target, so each input was varied once)
| variant | allowable R 0 (MPa) | u at 408 N |
|---|---|---|
| **chosen: 5x10^4 line start, ke 1 (scatter 5 on life)** | **951.6** | **0.738** |
| the 2.5x10^4 point (1310) | 959.1 | 0.732 (negligible, checked) |
| infinite life (10^7 runout, 1150) | 838.9 | 0.837 |
| reliability 90 % (ke 0.897) | 850.9 | 0.825 |
| reliability 99 % (ke 0.814) | 770.3 | 0.912 |
| infinite life and 99 % (stacked, for scale) | 679.5 | 1.034 |
| the old borrowed line | 743 | 0.945 |

- The sourced case passes with a 25 000-cycle life and with infinite life.
- It also passes with Shigley's 90 % reliability on top of the lock's scatter factor.
- Only by stacking 99 % reliability on top of the scatter factor does it go over 0.85. The project applies no such
  factor to any other line.

## 7075 MidPlateV2 slot edge (spec item 6): set up, not yet solved
- **Geometry:** SEAR-BACKER's saved slot (4.05 x 2.05 at 165.34 deg, four r 0.75 reliefs; equal to the FE slot to 0.0007 mm,
  SEAR-BACKER Decision 5), built as `hss_geom.py` does from FE-PLATES-1219's chunks with the old slot filled.
- **Edge break modelled (assumed):** a deburred milled edge, a **round r 0.25 mm** (the middle of the project's
  0.2-0.3 mm edge break, CAD-A3 F1). It is put on the slot's edge on the plate's inner face (y +-5.5), where the bending
  bar bears, and on the eight convex relief/wall edges. A round was chosen over a 45 deg chamfer: a deburred edge is
  rounded, and a 135 deg chamfer edge would keep a weak contact singularity. His r 0.75 tool radius only makes the
  reliefs; a through cut leaves no radius on the face edge. The outer-face edge (y +-7.5) is left sharp, because the bar
  lifts off there. The flat is as bought: its stoned long edges sit in the reliefs, off the contact. Contact is
  frictionless, as in SEAR-MARGIN / SEAR-BACKER. The round removes 0.414 mm3 per plate.
  `docs/hss_fatigue/slot_geom.py`, `geom/geom_eb250.json`.
- **Model:** `docs/hss_fatigue/slot_fe.py`. It is SEAR-MARGIN's secant 200 case with:
  - the new chunks;
  - explicit refinement balls along the bearing edges of both plates;
  - two densities, h 0.08 and 0.04 mm at the edge, the same balls, so each side gets its own check;
  - one fix per plate, so the plate reactions give the per-side force;
  - post-processing per side: peak vM, max principal, location, and per-wall contact force / area / average bearing.
- **Status:** case `s600_h080` (key `803e8b6e167d61a5`, 217 110 nodes) was submitted to Winder at 14:24. It was still
  solving at 15:15, so this session's client was stopped there. Its runner request (`req_1797773060403_25136_*`) may
  still finish on Winder and leave the .frd in `C:/PX2work/fe_cache/803e8b6e167d61a5`.
- A first build of the chunks (cut from SEAR-MARGIN's already-slotted chunks) had 449 zero-area facets from coplanar
  walls and hung gmsh for 66 min. It was rebuilt as above, and now meshes in 15 s.
- **No slot-edge number is claimed yet.** SEAR-BACKER's sharp-edge peaks (1186 / 1378 MPa at 600 N, not converged)
  stand as the only numbers, and they are labelled not converged.

## Next steps
1. Check `C:/PX2work/fe_cache/803e8b6e167d61a5`. If a .frd is there without result.json, collect it like
   `docs/sear_backer/fe_collect_408.py` does. Otherwise re-ask: `python docs/hss_fatigue/slot_fe.py s600_h080`.
   That is cached by key: never relaunch a key that is running.
2. Then `python docs/hss_fatigue/slot_fe.py s600_h040`, then `s408_h040`, one at a time (Winder runs one solve at a
   time; expect over 50 min per pass at about 220-300 k nodes with this contact). If time is short, the coordinator's cut
   allows 408 N once at the converged density. Give the 408/600 ratio against the force ratio 0.759.
3. Fill the slot-edge table from `docs/hss_fatigue/slot_fe.json`: per side, peak vM / max principal and location,
   average bearing (force / area, area stated), u vs 460 (600 N) and 369.8 (408 N), labelled simulated.
4. If a converged value is still over its line: the smallest geometry fix in the room and his machining, as an
   estimate. Then `needs_human` with one picture in `docs/cards/HSS-FATIGUE_slot.png`, no CAD edit. There is no
   verified 2 x 4 strip with a stated grade and HRC to carry as the buy option (see "What is bought").

## Twin and effort rows
- `px2_twin/effort/rows.json`: new rows `sear_stop_backer_hss_600` (923.6 MPa against 1300, u 0.71) and
  `sear_stop_backer_hss_408` (702.3 MPa against 951.6, u 0.738). Both are simulated, both are re-read by `test_effort.py`
  from `docs/sear_backer/fe_rows.json` (`cases_json`), and `cad_products` is `^BackerFlatHSS2x4$`.
- `sear_stop_backer_408` / `_600` (BackerBar7075) are now `active: false`. Their note starts "Superseded ... part replaced
  by BackerFlatHSS2x4, SEAR-BACKER 12-20; FE u 1.50, FE-PLATES-1219". Nothing was deleted.
- `px2_twin/effort/test_effort.py`: 951.6 was added to `test_table_has_no_threshold_of_its_own`'s list of handoff
  allowables (Decision 3). Nothing else changed in the test.
- `px2_twin/web/3d/looks.js`: `[/^BackerFlatHSS2x4$/, "steel"]` uses the twin's existing steel look. No new colour,
  panel or element. The part is not in mesh set px2_2026-12-20 yet (it arrives with CAD-RESYNC-1220), so it is mapped
  by name and applies when the part arrives. `test_perf.py` counters are untouched: no mesh or draw call changes.

## Decisions
1. **Grade M2 (1.3343 / SKH51), assumed.** The listing states no grade.
   - Alternatives: M35 or M42 (stronger, which would be unconservative), or a non-HSS carbon tool steel (not what an
     "HSS" blank is).
   - M2 is the weakest grade such blanks are made of, as the spec asks.
2. **The fatigue source is a 4-point-bending S-N curve on M2 at R 0.1 [K].** It is used at the 5x10^4 start of its
   high-cycle line.
   - Alternatives: rotating-bending or axial gigacycle data (R -1, which needs a bigger mean-stress step; the
     Sohar 2009 numbers could not be verified), or a datasheet (Böhler S600 / Uddeholm give no fatigue data).
   - [K] matches the loading (bending), the hardness (~63 HRC) and nearly the R ratio (0.1 against 0).
3. **951.6 was added to the effort test's list of allowables.** The coordinator's acceptance asks for the 408 N row
   against the sourced allowable, and that row cannot pass the test otherwise.
   - The edit adds one value and changes no threshold or check: the list's rule ("every allowable is one of the
     handoffs'") holds, and the value is this handoff's. It follows the pattern TWIN-SEAR-1219 used for 369.8 / 460.
4. **The 600 N row keeps the 1300 MPa line.** The sourced bend strength (3505 MPa, u 0.26) is reported, not put into
   the row.
   - Why: the spec says the 1300 one-off line is not to be lowered, and raising it gains nothing.
5. **The reliability factor is 1.0 in the main line.** The lock's scatter factor 5 on life is the project's
   reliability margin for every metal line. The 90 % / 99 % values are reported in the sensitivity table.
6. **The slot edge break is a 0.25 mm round** (assumed, mid of 0.2-0.3), on the inner-face edge and the relief/wall edges.
   - Alternatives: a 0.2-0.3 x 45 deg chamfer (still a weak singularity at its 135 deg edge), or a sharp edge
     (singular: SEAR-BACKER's numbers).
7. **Two explicit densities on both plates, converge=False.** tools/fe's automatic passes refine round only one peak,
   and the coordinator asked for each side.
