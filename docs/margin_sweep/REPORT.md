# MARGIN-SWEEP: every check at u >= 0.90, with a geometry fix where one exists

Design case: the 190 gr bolt (Gabriel 12-17), p2_sized, E 37, EA 222.5 kN, CableKnob at (b), latch 517 N nominal / 600 N
hard limit. `u = demand / limit`, or `1 / margin`, or `required / actual` for a required factor or a minimum gap.
No limit was lowered and no check was redefined. Labels: **simulated**, **measured** (from CAD), **estimate**, **assumption**.

## Plain summary

- **9 checks sit at u >= 0.90** at the 190 gr design case. **0 are CHEAP** (no single local fillet, chamfer or
  <= 1 mm thickening on one part fixes any of them without touching an interface), **2 fixes are INVOLVED** (card
  `docs/cards/MARGIN-SWEEP_involved.png`), **3 are SEAR-MARGIN's** (the sear stop, being re-studied now), **2 are
  design points of the limbs** that no local geometry can move (only less limb strain, i.e. less energy, would).
- The one real "barely shaving it" spot is **the cam's floor end** (the most loaded corner of the cam, next to the
  string track): fatigue u 0.94 at the 190 gr shot, and its string clearance is also near its line (u 0.97). A bigger
  corner radius would fix the stress but costs string clearance, so the floor end has to be re-shaped as a whole:
  that is a cam study, not a fillet.
- **The cam bearing** bought (SKF HK0608) sits at u 1.00 of its static rating at the shot; the Koyo HK0608 already on
  the shopping list gives u 0.89. Same size, no design change.
- `docs/margin_sweep/proposed_tasks.json` is an empty list. Chart: `docs/margin_sweep/summary.png`.

## Search method

| source | how | rows read | rows at u >= 0.90 (before skips) |
|---|---|---|---|
| `px2_twin/effort/rows.json` (52) + `rows_hand.json` (23) | every active row evaluated by the twin itself: `TwinService.timeline("p2_sized", bolt_gr=190, effort=True)` and the dry fire at EA 222.5 kN, max over the 241 samples and the shot's run maxima (`scratch/ms/run_twin.py`, run 12-20, simulated) | 75 | 1 (limbs, u 0.947) |
| `docs/bolt/bolt_190/rows.md` | read whole | 19 | F1, H7, SL-P30 (3 brands) |
| `docs/e37_switch/verdicts.md` | read whole (S1-S25, H1-H7, D1-D5, F1-F10) | 47 | S5, S12, S17, S21, H7, D1, F1, F3, F4 |
| `docs/procurement/SHOPPING_LIST.md` | grep `HK0608`, `margin`, `F07`, `K17` | 4 rows | P30 bearing, K17 screw (u 0.89) |
| `docs/handoffs/SEAR-CAD.md` Part C (session 21) | read whole (coordinator note: sear-stop rows included) | 12 | stop ratio, spring balance, lug gap |
| `docs/established/*.md` (145 files) | grep `margin|u =|utilis|TIGHT|FAIL|SF|safety` | 112 lines | cam, limbs, latch, OutPlate (superseded), sear rows |
| `docs/handoffs/*.md` (232 files) | grep `u ?[=:]? ?(0.9x|1.xx)` and `margin (0.x|1.0x|1.10|1.11)`; 50 files hit; hits read in context | ~230 lines | LIMB-TWIN / FE-LIMB, LIMB-CROWN2, FE-1212 cam table, SEAR-BUSH, TRIG-CHK2, FE-MOVE3, FE-RISER, FE-KNOB |
| `docs/fe/**/*.json`, `docs/*/*.json` | grep `"u": 0.9x / 1.x` (873 hits in 38 files); per file the governing entries read | 38 files | PlateSlider CAR-W rear stop (superseded by PLATE-FIX), riser support singularity (not converged), knob loose-head M6 (screw) |
| CAD read-back | `python -m px2_twin.cad_stale` (12-20 04:16: "No live derived file is behind its CAD") and SHA-256 of every part behind a kept row against the hash recorded when its number was made | 204 CAD files hashed | see the CAD column |

Where two sources give the same check, the newest at the design case is used and the older is named. The main case:
the 190 gr loads. BOLT-190 (12-17) ran the twin before LIMB-TWIN's crown/TPU root model; today's twin gives **Ts
1348.7 N, Tp 615.5 N, axle 1728.6 N** (simulated) against BOLT-190's 1404.3 / 639.0 / 1799.6 N. Today's numbers are used;
the cam FE stresses are scaled by the cable ratio 1348.7 / 1404.0 = 0.9606 (the larger of the two string ratios, so the
conservative one).

## The table (u >= 0.90 at the 190 gr design case)

| # | part | check | u now | proposed fix | u after | class | source of the number | CAD read-back |
|---|---|---|---|---|---|---|---|---|
| 1 | limbs (25mm Limb x4) | bending strain, latched / full draw, limit 0.77 % | **0.992** (0.764 %, 3D FE at the clamp edge, simulated); twin cycle 0.947 (0.729 %, simulated) | none local: the limb is sized to the line on purpose (STR-03 pick, DESIGN_LOCK 2). Only a thinner limb or shorter draw lowers it, which lowers stored energy (his goal) | - | design point, no fix | docs/handoffs/LIMB-TWIN.md (latched_E35/E40 table), FE-LIMB.md; twin run 12-20 row `limb_strain`; older: e37_switch S21 0.75 % (0.974) | current: Limb sha 785749c4 = LIMB-PATH's recorded read |
| 2 | limbs at the root | compression face under the retainer crown, limit 0.77 % | **0.903** (-0.695 %, worst full-draw case, simulated) | none local: LIMB-CROWN2's best crown inside the boss reached -0.694 / -0.703 %; the limb's own bending there is ~0.68 %, so no crown shape reaches u 0.85 (-0.655 %) | - | design point, no fix | docs/established/LIMB-CROWN2.md; LIMB-ROOT-TWIN.md | current: crown drawn by LIMB-CROWN2, in the CAD-RESYNC-1219 hash set, cad_stale clean |
| 3 | cam (LeftCam / MirrorLeftCam) | floor-end R0.2 step foot, fatigue 25 000 cycles 0 -> max, allowable 358.9 MPa | **0.945** (352.9 MPa at Ts 1404 N x 0.9606 = 339.0 MPa; simulated FE, converged +0.4 %) | step foot R0.2 -> R0.5 (his r0.5 cutter) **with the floor end re-shaped** (FE-1212 option A, ramped floor end) so the string keeps 1.0 mm | ~0.64 (estimate: R0.2 -> R0.5 ratio 0.675 measured on the H1 root in FE-1212) | **INVOLVED** (string-track interface; R0.5 alone costs ~0.24 mm of clearance, estimate at FE-1212's 0.08 mm per 0.1 mm) | docs/handoffs/FE-1212.md trial 13 final table; older: bolt_190 F1 0.983 (same spot, labelled "H1 boss root", part max at 1404.3 N) | current: LeftCam sha d5ce3f0b = TWIN-MESH's recorded read (17.535 g = trial 13) |
| 4 | cam | R4.5 corner top edge, same fatigue rule | **0.903** (337.2 x 0.9606 = 323.9 MPa, simulated) | same re-shape of the floor end (2 mm away) | not estimated | INVOLVED, same study as #3 | FE-1212 trial 13 table | as #3 |
| 5 | cam | string clearance at the floor end, minimum 1.0 mm | **0.969** (1.032 mm, measured from CAD on trial 13 = his cam) | part of #3: the re-shape must keep >= 1.0 | - | INVOLVED, same study as #3 | FE-1212 decision 64 | as #3 |
| 6 | cam bearing HK0608 (bought) | static rating C0 vs the shot's axle peak | **0.999** SKF bought (C0 1730 N / 1728.6 N, simulated load, supplier C0); against Schaeffler's C0 >= 3 x load: 3.00 | Koyo (JTEKT) HK0608, same size, already "wanted" on the shopping list | 0.886 (C0 1950 N); 2.66 against >= 3 | **INVOLVED** (another stock part; HK0608 stays, DESIGN_LOCK 2 12-14) | SHOPPING_LIST P30; bolt_190 SL-P30 (older load 1799.6 N: SKF 1.04) | bought part, no CAD |
| 7 | sear stop (StopBlock98A on BackerBar7075) | energy ratio at the soft end of 98A, required >= 1.25 | **0.954** (1.31, simulated law) | - | - | **SEAR-MARGIN** (owns it) | SEAR-CAD Part C, session 21 | current: StopBlock98A / Sear shas = CAD-RESYNC-1219 / SEAR-CAD read-back |
| 8 | SearSpring (stock) | cocking balance, required >= 1.5 | **0.920** nominal (1.63); 1.014 at the worst corner (1.48) | - | - | **SEAR-MARGIN** (owns it) | SEAR-CAD Part C | current: SearSpring sha dae0a2e0 = CAD-RESYNC-1219 |
| 9 | Sear, stop lug | gap to the nut sweep, minimum 0.3 mm | **0.917** (0.327 mm, simulated 2D on the read-back) | an edge break on the lug's swept corner would do it, but the lug is being re-shaped by SEAR-MARGIN (acceptance "every clearance and wall kept"): no second task on Sear.SLDPRT | - | **SEAR-MARGIN** (same part, being re-studied) | SEAR-CAD Part C / session 20 table | current: Sear sha 65772b22 = SEAR-CAD read-back |

## Listed, no fix (by rule)

- **Screws** (Gabriel 12-14: listed only): carriage M2.5x16 12.9 no-gap margin **dry** 1.038 (u 0.963; the build sheet
  is oiled: 1.168, u 0.856), e37_switch S11/S12; CableKnob M6x20 10.9 at the 190 gr shot >= 1.12 (u 0.89), 12.9 >= 1.31
  (u 0.76), SHOPPING_LIST K17 / bolt_190 SL-F07a,b; old AS-SIZE-FE 8 kN row H7 (0.92) is superseded by BOW-PAPER's
  4.17-5.83 kN tightening band; a loose CableKnob head in a dry fire 0.40 (BOW-PAPER: the head must stay seated).
- **Sear rows, owned by SEAR-CAD** (sear, cheeks, trigger halves): R9a nut-sear at 1.3 mrad (u 0.961 at 600 N),
  trigger cheek shear-out (0.884 at 600 N), worst-build creep 3.795 deg vs 4.0 (0.949), R8 / D12 trigger-pull rows, S12.
- **Not the build setting:** CableKnob position (c), hand force S5 0.925; EA 270 / 300 dry-fire cases (the build's strings are EA 222.5: today's
  dry fire peaks at u 0.69 on the cam, simulated).
- **Superseded:** OutPlateV2 in 6061 (S17, u 1.007; the plate is 7075, PLATE-FIX u 0.775); the 154 gr rows of
  e37_switch (kept as a regression record); PlateSlider CAR-W rear-stop FE (u 1.028 at E40, replaced by PLATE-FIX's r0.75).
- **Not a result:** riser rear corner latched 984 MPa (not converged support-model spot, FE-RISER2); knob FE loose-head
  M6 slots (screw).

## Near the line but under 0.90 (no action; listed so nobody re-finds them)

| part | check | u | source |
|---|---|---|---|
| cam | H1 boss root R0.5, fatigue | 0.895 (334.3 x 0.9606) | FE-1212 trial 13; CAM-H1-OVAL (queued) studies this boss |
| cam | floor/lobe R0.5 round, fatigue | 0.892 | FE-1212 trial 13 |
| PlateSliderV3_M | window corner r0.75, fatigue | 0.896 at E37 x0.925 (e37 S16); 0.81 at today's twin hook load 371.7 N | PLATE-FIX, twin 12-20 |
| Tensioner (nose R10, 02bd291f, knob (b)) | knob slot's edge, dry fire at EA 313, 3481 N, yield 460 MPa | 0.90 (about 413 MPa, scaled from the 3245 N solve, not solved); 0.79 at the build's EA 222.5 (362 MPa, simulated, one density) | `docs/tens_resolve/slot_nose/results.json` |
| NutV2 (frozen, bought) | riser fillet fatigue at 517 N | 0.876-0.892 | TWIN-4, TRIG-NUT |
| lever / hand | hand force at (b), 120 N | 0.887 | e37_switch S4 |
| Sear lug / BackerBar7075 / StopBlock98A | lug FE 0.82, backer 0.84 (hand), block strain 0.87 | < 0.90 | SEAR-CAD Part C (SEAR-MARGIN) |

## Stale rows (never shown as current)

- **OutPlateV2 / MidPlate2** after SEAR-CAD's pin D move: FE-PLATES-1219 re-solves them (queued); their old rows are
  under 0.80.

## Tensioner rows re-solved (TENSIONER-FIELD, 12-23)

The rows of superseded shapes (TENS-ROOT2 / FE-BOW, knob (c), 154 gr; the R7.45 nose) are replaced, not to be quoted. New rows:
his part of 12-22 (nose round the knob slot R10, rear corner R3 / R1.5, SHA-256 02bd291f), knob (b), limb E 37, screw clamp
4.17 kN. Simulated; clamp, friction and supports assumed. Yield 460 MPa, fatigue 338 MPa (ledger #24). Slot edge:
`docs/tens_resolve/slot_nose/results.json` (contact model, one density, checked at 3245 N: -3 % on a finer mesh). Rear corner:
converged 114.3 MPa per kN (`corner/results.json`) x 1.002 for the new nose (`slot_nose/root.json`).

| check | first sweep, old shapes (u) | R7.45 nose (u), 12-22 | **now: slot edge** | now: rear corner |
|---|---|---|---|---|
| fatigue, 190 gr shot, 1349 N, on 338 MPa | knob (b): 0.79 / 0.78; knob (c): wing F3 1.09, root F4 1.01 | 0.52 | **0.50** (169 MPa) | 0.46 |
| dry fire, EA 222.5 (the build's strings), 3005 N, on 460 MPa | none at this load | 1.07 | **0.79** (362 MPa) | 0.75 |
| dry fire, EA 272, 3245 N, on 460 MPa | D1, knob (c), EA 270: 1.05 | 1.17 | **0.84** (385 MPa) | 0.81 |
| dry fire, EA 313, 3481 N, on 460 MPa | none at this load | yields | **0.90** (about 413 MPa, scaled, not solved) | 0.87 |

The twin's fields (`docs/tens_resolve/slot_nose/field.json`, same model, finer mesh away from the joint) read 166 MPa at the
shot and 377 MPa at 3245 N; the table keeps SLOT-NOSE's slightly higher values. Bow latched, 578 N: rear corner 107.5 MPa, u 0.32
on 338 (simulated, one density).

The slot's edge governs at every load. The first version of this section (12-22) gave the rear corner and a wing value that
left out the 4.5 mm round the knob; the contact model replaces both. The 0.90 row is over the 0.85 target, under yield; whether
that load case counts is Gabriel's (G3). e37_switch H1-H3 (154 gr shot against yield, knob (c)) have no new row: the 190 gr
fatigue row governs the shot. The first sweep used other loads and allowables, so its gap to the new rows is not all shape.

## CAD folder

Read only. SHA-256 inventory of every .SLDPRT / .SLDASM / .SLDDRW under `OneDrive\PX2` (204 files, `_archive` and
`_backups` left out) before and after this task: identical (handoff). No SolidWorks session was needed: every kept row's
part hash matches the hash recorded when its number was made.
