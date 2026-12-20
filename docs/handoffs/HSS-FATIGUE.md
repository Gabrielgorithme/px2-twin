At the normal 408 N shot the bought HSS backer flat is at u 0.738 against a sourced fatigue allowable of 951.6 MPa, so it passes 0.85 (simulated stress, sourced strength); the 7075 slot it pushes on is judged on average bearing with T-bone reliefs (Gabriel 12-20 ~17:50): u 0.25 at 600 N, about 0.23 at 408 N (simulated / estimate), the CAD edit and the 408 N T-bone solve go to SLOT-TBONE.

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

## 7075 MidPlateV2 slot edge (spec item 6)
**Over the line.** At the 600 N shot the plate is pushed far past the 460 MPa static line. The peak is about 4x the line
on the worse side, and still about 2x when spread over the real contact patch. It happens where the flat's 2 mm end
pushes on a slot end wall that is only 0.55 mm long between the two corner reliefs. Simulated (CalculiX), estimate.

- **Geometry:** SEAR-BACKER's saved slot (4.05 x 2.05 at 165.34 deg, four r 0.75 reliefs; equal to the FE slot to
  0.0007 mm, SEAR-BACKER Decision 5), built as `hss_geom.py` does from FE-PLATES-1219's chunks with the old slot filled.
- **Edge break modelled (assumed):** a deburred milled edge, a **round r 0.25 mm** (the middle of the project's 0.2-0.3 mm
  edge break, CAD-A3 F1). It is on the slot's inner-face edge (y +-5.5), where the bending flat bears, and on the eight
  convex relief/wall edges. The outer-face edge stays sharp, because the flat lifts off there. The flat is as bought.
  Contact is frictionless, as in SEAR-MARGIN / SEAR-BACKER. `docs/hss_fatigue/slot_geom.py`, `geom/geom_eb250.json`.
- **Model:** `docs/hss_fatigue/slot_fe.py`, SEAR-MARGIN's secant 200 case (stiff block, 1140.9 N at 600 N, 866.1 N at
  408 N) with the new chunks, explicit refinement balls along both plates' bearing edges, and one fix per plate, so each
  plate's reaction is the force the flat puts into it. Two densities at the edges: **h 0.16 and 0.08 mm** (Decision 8).
- **Post-processing:** `slot_collect.py` (the h 0.08 pass, whose client stopped before writing result.json) and
  `slot_table.py` -> `slot_table.json`.
  - CalculiX writes contact pressure only on the slave surface (the flat). The first post looked for it on the plate,
    so it was fixed to read the flat's faces on each plate's side.
  - The bearing force per wall is taken from the plate reaction, resolved on the wall normals: frictionless, so the end
    wall carries the component along the slot and the back wall the component across it. The corner-node pressure
    integral over-counts at the contact edge (1496 N against a 705 N reaction), so it is used only for the patch area.
  - Average bearing = that force / area: (a) the nominal flat wall in the plate (flat length x 1.75 mm, i.e. the 2 mm
    plate minus the 0.25 round); (b) the FE contact patch.

### Results, 600 N (simulated; the minus side, y < 0, carries 62 % of the load: SEAR-MARGIN's off-centre load patch)
| quantity | plus side h 0.16 -> 0.08 | minus side h 0.16 -> 0.08 | line | u (h 0.08) |
|---|---|---|---|---|
| peak von Mises, MPa | 1532 -> **1455** (-5.3 %) | 2200 -> **1986** (-10.8 %) | 460 static | 3.16 / **4.32** |
| at B (mm) | (-206.58, 5.76, 12.67) | (-206.60, -5.75, 12.68) | | |
| max principal (tension), MPa | 259 -> **314** | 365 -> **375** (+2.7 %) | 460 | 0.68 / 0.81 |
| min principal (bearing), MPa | -3095 -> -2673 | -4017 -> -3675 | | |
| wall force end / back, N | 256 / 354 | 404 / 577 | | |
| average bearing, nominal end flat 0.55 x 1.75 mm | **265** | **421** | 460 | 0.58 / **0.92** |
| average bearing, FE contact patch end / back | 575 / 374 | **895** / 419 | 460 | 1.25 / **1.95** |

- **Where:** every peak is on the end wall (along-slot u = 203.0, mid of its 0.55 mm flat), 0.25 mm in from the plate's
  inner face: the line where the edge round meets the wall. The flat bends between the two plates, so its ends tilt
  and press hardest on the inner edge of each slot.
- **Convergence:** the plus side changes 5.3 % and the minus side 10.8 % from h 0.16 to 0.08, both falling. That is not
  inside 5 %. It does not matter for the verdict: a falling series extrapolated from these two points (order 1) gives
  about 1770 MPa, still 3.9x the line. The tensile max principal on the minus side is converged (+2.7 %).
- **The bar** (HSS flat) peaks at 1907 MPa at the same contact, in compression. That is a contact stress, not the
  mid-span bending peak the backer rows use (923.6 MPa, SEAR-BACKER). Hardened M2 at ~63 HRC is far stronger in
  compression than the 1300 MPa bending line. It is reported, not rated.

### 408 N (the fatigue shot): queued, estimated here by the force ratio
- The run at the converged density (`s408_h080`, key `ea85453157cfa90f`) is in Winder's queue, behind the T-bone fix
  and another task's solve. It could not land inside this session.
- **Estimate (not simulated):** the 600 N h 0.08 values x the block-force ratio 866.1 / 1140.9 = 0.759. SEAR-BACKER
  measured that ratio on the same mesh recipe for the flat: stress ratio 0.760 against force ratio 0.759.

| quantity, minus side (plus side) | 408 N estimate | line | u |
|---|---|---|---|
| peak von Mises | 1508 (1105) MPa | 369.8 fatigue (R 0, 25 000 cycles) | **4.08** (2.99) |
| max principal (tension) | 284 (238) MPa | 369.8 | 0.77 (0.64) |
| average bearing, nominal end flat | 320 (201) MPa | 369.8 | **0.86** (0.54) |
| average bearing, FE contact patch, end | 679 MPa | 369.8 | 1.84 |

- To collect it once it lands: `python docs/hss_fatigue/slot_collect.py s408_h080`, then `python docs/hss_fatigue/slot_table.py`
  (it gives the 408/600 ratio against 0.759). If the .frd is not there and the cache shows no running request, re-ask
  `python docs/hss_fatigue/slot_fe.py s408_h080` (never while it runs).

### Smallest fix in the room: T-bone reliefs (estimate)
**Built and solved once at 600 N, h 0.08** (`tb600_h080`, key `ad97c181cbbb4637`, 243 233 nodes; simulated, one
density, estimate). Geometry: `slot_geom.py 0.25 tb` (`geom/geom_eb250tb.json`), same r 0.25 edge break, Decision 9.

| quantity, minus side (plus side), 600 N | today (h 0.08) | T-bone (h 0.08) | line |
|---|---|---|---|
| end wall flat the flat pushes on | 0.55 mm | **2.05 mm** | |
| average bearing, nominal end flat | 421 (265) MPa, u 0.92 | **113 (71) MPa, u 0.25** | 460 |
| average bearing, FE patch, end / back | 895 / 419 MPa | 469 / 537 MPa | 460 |
| peak von Mises | 1986 (1455) MPa, end wall mid | **2014 (1514) MPa**, back wall at the relief edge, B(-205.14, -5.78, 11.25) | 460 |
| max principal (tension) | 375 (314) MPa | 288 (265) MPa, u 0.63 | 460 |
| flat (HSS) contact peak | 1907 MPa | 2576 MPa | (compression, not rated) |
| wall slot -> pin D hole / outline | 1.52 / 3.19 mm | 2.26 / 3.43 mm | >= 1.0 |

- **What it shows:** the T-bone does what it is for. The end-wall bearing drops to a quarter on the nominal flat and
  halves on the contact patch, and the tension falls 23 %.
- **The peak only moves.** It goes to the next wall edge the bending flat ends on: the back wall where it meets the
  bearing-end relief (along-slot u = 201.3). There it is the same size, about 4x the line.
- **Conclusion:** a square-edged flat that bends between two plates digs into whichever wall edge it ends on. No slot
  shape in the room brings that elastic contact-edge peak under 460 MPa: the flat's own contact peak is 2576 MPa in
  hardened steel.
  - What is left is how to judge it. A local bed-in of the 7075 at the contact edge on the first shots is what
    FE-PLATES-1219 and SEAR-BACKER already expected.
  - Judged by average bearing, today's slot is at u 0.92 (600 N) and about 0.86 at 408 N (estimate). The T-bone
    slot is at u 0.25 and about 0.23.
  - Accepting a bed-in judged on average bearing changes how this row is checked, so it was put to Gabriel: he chose
    the T-bone, judged on average (see the verdict below).

### Verdict on the slot edge (Gabriel 12-20 ~17:50)
Gabriel chose **"T-bone slot, judge on average (Recommended)"** on the [card](../cards/HSS-FATIGUE_slot.png).
- The 7075 MidPlateV2 slot edge is judged on the **average bearing pressure** on the end wall the flat pushes on. A local
  bed-in of the 7075 at the contact edge on the first shots is accepted (the elastic edge peak, about 4x 460, is
  reported, not rated).
- **T-bone slot:** average bearing on the nominal end flat (2.05 x 1.75 mm), worse (minus) side: **113 MPa, u 0.25
  against 460 at 600 N** (simulated, h 0.08, key `ad97c181cbbb4637`); **about 86 MPa, u 0.23 against 369.8 at 408 N**
  (estimate: 600 N x the force ratio 0.759, not simulated). Plus side 71 MPa (u 0.15) / about 54 MPa (u 0.15).
- **Today's slot, for reference:** u 0.92 at 600 N (simulated) and about 0.86 at 408 N (estimate) on the same measure.
  It would not clear 0.85 at 408 N; that is why the T-bone is taken.
- **Owned by SLOT-TBONE (coordinator):** the Sketch19 relief edit in his CAD (not edited here), and the confirming
  408 N T-bone solve on the saved geometry. The queued `s408_h080` (today's slot, key `ea85453157cfa90f`) had not
  landed at 17:35; it is for reference only and SLOT-TBONE owns collecting it
  (`python docs/hss_fatigue/slot_collect.py s408_h080`, then `slot_table.py`).

### Not done here
- His CAD is not edited. The T-bone is a sketch change in SliderBody_MidPlateV2 Sketch19 (the mirror follows).
- No threshold, limit or check changed.

## Next steps (handed to SLOT-TBONE)
- T-bone Sketch19 edit in SliderBody_MidPlateV2 (relief centres moved, same r 0.75 cutter; the mirror follows), CAM corner path.
- The 408 N T-bone run on the saved geometry at h 0.08 (`slot_fe.py` with the `tb` geometry, as `tb600_h080`).
- Today's-slot `s408_h080` (key `ea85453157cfa90f`, queued on Winder, client PID stopped 17:10): check the cache for the
  .frd and collect it before any re-ask; reference only.
- Browser tests `test_perf.py` / `test_va_look.py::test_dark_cue_materials_and_remembered` timed out at setup
  ("p2_sized did not warm", 18:10 orchestrator run). Cause: the build cache key hashes every .py under
  core/twin/sims/effort, so this branch's one-line `test_effort.py` edit makes p2_sized cold. On the busy PC the cold
  build (draw_force sims, a share of one core) takes longer than the fixture's 600 s, and each test session killed its
  server before the build was written, so it never warmed. The fix is to warm this worktree's `scratch/twin_cache`
  once with long limits (`docs/hss_fatigue/warm_twin.py`), then run the browser tests. No test, wait or budget
  changed.
  - Continuation 4 (18:10-21:00), what happened: the first direct build died silently at 18:44 (cause unknown, no
    traceback). The rerun through an app server (`docs/hss_fatigue/warm_twin.py`, the tests' own path with 7000 s limits)
    warmed **p2_sized in 2202 s** (key `c12dfd3c9e3e079b14579da8`, written 20:14), 3.7x the fixture's 600 s.
    **p2_pick in 3009 s** (cumulative), toy packs **cocking** and **trigger** baked (20:31 / 20:32). **lever** was
    still baking after 29 min when the session stopped at 20:58 (its child was killed with the server); **latch** and
    **trigger_loads** not started. The browser tests were therefore not run in this session.
  - `test_line_endings.py` and `effort/test_effort.py` pass (215 tests).
  - **Next session:** first run `python docs/hss_fatigue/warm_twin.py > scratch/warm_twin.log` in the background
    (it skips what is already cached; ~35 min per cold build and minutes per toy pack on a busy PC). Then run
    `test_va_look.py` and `test_perf.py` once each, one at a time. The engineering is finished and audited: nothing else
    is left.
  - Continuation 5 (20:58-21:30): p2_sized / p2_pick were cached under C:/PX2work/wt2/w1/scratch/twin_cache with the
    same keys this worktree computes (c12dfd3c9e3e079b14579da8 / 5fbaabc56fdb2e5811cde3a7). They were copied (not moved)
    into this worktree's scratch/twin_cache. `warm_twin.py` then loaded both in 103 s and baked lever, latch and
    trigger_loads (1049 s in all). Browser tests run once each, alone: `test_va_look.py` 4 passed, `test_perf.py`
    6 passed. `test_line_endings.py` + `effort/test_effort.py` 215 passed. Nothing is left.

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
- `px2_twin/web/3d/looks.js`: `Sear` -> the existing `al7075` look (the lock has it all-7075-T6), `SearRoller` stays
  `steel4140`. `test_va_look.py`: "Sear" **steel4140 -> al7075** (Decision 11).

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
8. **The slot-edge densities are h 0.16 and 0.08 mm, not 0.08 and 0.04** (continuation 1).
   - h 0.04 in the same balls has about 8x the elements of h 0.08: roughly 1 M nodes with contact. That is over a
     session, and over the Winder memory the h 0.08 pass already used (217 k nodes, 55 min).
   - 0.16 / 0.08 is the same halving with the 0.08 pass already solved. It shows the peaks falling (-5.3 / -10.8 %),
     which is enough for the verdict: 1770 MPa extrapolated, against 460.
9. **The fix put forward is T-bone reliefs: the same r 0.75 end mill, the reliefs moved** (estimate, his CAD not edited).
   - What changes: at the end the flat pushes on, the two reliefs move onto the long walls, tangent to the end wall.
     The end wall stays flat over its full 2.05 mm (today 0.55 mm). At the free end, the reliefs move into that end
     wall. The back wall keeps its 2.55 mm flat.
   - Alternatives:
     - an r 0.5 end mill for the reliefs: the end flat becomes 1.05 mm, half of what the T-bone gives;
     - a bigger edge break: it does not add bearing length;
     - a steel insert or a thicker plate: a new part or a material change, which is not in the room (Gabriel 12-19).
   - The walls get thicker: slot to pin D hole 1.52 -> 2.26 mm, slot to plate outline 3.19 -> 3.43 mm (rule >= 1.0;
     simulated 2D on the same section as SEAR-BACKER's geom_check). The flat fits with zero overlap.
   - It is the same cutter and the same pocket depth: one sketch change (Sketch19) and a CAM corner change.
10. **The bearing force per wall comes from the plate reactions**, not from the contact-pressure integral.
    - CalculiX's corner-node contact pressure over-counts at a contact edge: 1496 N summed against a 705 N plate
      reaction. With frictionless contact, the reaction resolved on the two wall normals is exact.
11. **The Sear takes the existing al7075 look** (second audit 12-20 ~11:45). The lock has the Sear all-7075-T6 (Gabriel
    12-17). SearRoller keeps steel4140.
    - `test_va_look.py`'s one expected value: "Sear" **steel4140 -> al7075**. This is a housekeeping edit under Gabriel
      12-12: "You can change stuff like that if it doesn't change the safety/intent of the project". The quote is
      beside the value.
    - No colour, panel or mesh change. `test_perf.py` counters are untouched.
12. **Slot edge judged on average bearing, T-bone reliefs** (Gabriel 12-20 ~17:50, from the card). Not a threshold change
    by this task: Gabriel's own choice of measure for this row. CAD edit and confirming solve left to SLOT-TBONE.
