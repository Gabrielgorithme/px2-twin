# STR-16 wip (session 1, 2026-12-02, WINDER)

## Done (committed on task/STR-16)
- `px2_twin/sims/carriage_statics/plate_notch_geom.py`: PlateSliderV3 section from the CAD-09 face export
  `data/cad_exports/2026-12-01_CAD-09_raw/part2_PlateSliderV3.json` (planar faces, area 352.347 mm²; includes
  Boss-FrontPinArm, the front pin hole C(20, 11), the M3 tap Ø2.5 at C(5.636, 23.592), Cut-Extrude1 scallop under the jaw,
  all fillets: CAD-11's `hook_profile_C` is Sketch1 only and misses these). Part→C fitted on rear pin, dowel stubs and
  channel lower-arc centre from the merged CAD-11 snapshot: residual 2.3e-5 mm. Arcs re-sampled from the cylinder faces.
  SliderSpacer footprint from CAD-11 outline (4 sides + 2 R3 corners): 23.55 mm² on the plate.
- `fe_tet10.py`: TET10 3D linear FE, 2D Triangle mesh extruded in layers; SuperLU below 60k dof, pyamg SA + CG above,
  `solve_identity` keeps the matrix size so the AMG preconditioner is reused in contact iterations.
  Strip check (L 20, b 5, t 1.9, end load): mid-span face stress 0.9982 → 0.9998 of 6Px/(bt²) at h 1.0/2 layers →
  0.5/4 layers; tip 0.984 → 0.986 of PL³/3EI.
- `plate_notch_fe.py`: the study. Packages installed: `triangle`, `pyamg` (added to ops/run/requirements.extra.txt).
- `test_plate_notch_fe.py`: strip closed form, strip convergence, TET10 patch test, geometry = CAD, load bookkeeping
  (resultant, E-independence, linearity). Was running when the session ended; not yet seen green.

## Model decisions (put in the doc; decisions to log with the helper)
- Load: STR-12 hook_outer, handoff seat: per plate side / x = 232.3/262.0 (E30), 271.0/305.6 (E35), 309.7/349.3 (E40)
  at the rear stop; full draw E35 250.9/289.4. 600 N: (a) 600 N on the hooks = 266.0/300.0; (b) E35 rear stop ×600/517
  = 314.5/354.7 (worse than E40). Both kept.
- First load model (side load as shear traction on the notch wall up to the free outer edge) is WRONG: incompatible
  with the free corner, singular (VM 567 → 911 MPa, L0 → L1). Replaced by compatible normal pressures: x load on the
  notch surface within d of the outer face, side load on the outer face within w (= d) of the notch contour, both
  ∝ cos θ over θ ∈ [−60°, +10.18°] on the lower arc (channel-bottom seat) or uniform over 1.0 mm of the forward wall
  (no-sliding seat, CAD-09). d = 0.5 nominal, assumed.
- Supports: spacer footprint compression-only on the inner face (iterated, ~4–5 iterations, 10–13 of ~35–190 faces stay
  in contact: the plate pivots on the spacer's rear-lower edge), screw hole held in s, rear pin hole in x,z, front pin
  hole in z. MidPlate not a support (u_s min 0.10 mm < 0.6 gap: check on L2).
- Mesh: zone (r 1.6 round the channel middle) h 0.4/0.2/0.1 with 2/4/8 layers; far field h 1.0 fixed (not halved:
  a full halving gives 0.85–1.4 M dof at level 2). Say so in the report.

## Results so far (E 35 rear stop, 7075/6061 identical stress)
| seat | level | dof | VM notch peak | where | VM outside load patch | max principal |
|---|---|---|---|---|---|---|
| channel bottom | 0 | 42 945 | 277.9 | (−1.44, 17.79, s 1.9) | 190.5 | 136.2 |
| channel bottom | 1 | 83 754 | 394.5 | (−1.76, 17.49, 1.9) | 267.0 | 258.4 (jaw, −1.94, 17.35) |
| no sliding | 0 | 42 945 | 377.4 | (−1.05, 19.11, 1.9) | 283.2 | 138.8 |
| no sliding | 1 | 83 754 | 473.6 | (−1.10, 19.18, 1.9) | 397.5 | 152.5 |
Global peak at L0 channel-bottom was at the spacer's rear-lower edge (3.20, 22.03, s 0): 390.6 (punch edge, not the
notch). Spacer-edge VM 283–350.

Reading: the peak sits at the corner of the assumed bearing footprint and the outer edge; it is the cord's bearing on
a sharp 90° edge (CAD-11: edge "sharp (90 deg)"), set by the footprint (x 305 N on a 1.0 × 0.5 mm wall band = 611 MPa
mean bearing). Not converged at L1 (+42 % / +25 %). Expect: no clean material verdict for the sharp edge; the
geometry alternatives are an edge break on the notch's outer edge (R0.5, R1.0), which are inside the y stack and move
the kink inward (lower hook force, STR-09 +14 N per mm kink y), approximated by the d = w sensitivity
(0.25/0.5/1.0/1.9) and by p ≈ Tp/(r·b) for a cord wrapped on radius r.

## State at the end of session 1 (about 2 h 40 min)
- The full study was started at about 2 h 05 min with 4 workers; after about 35 min no level-2 job had finished
  (`audit_out/STR-16_plate_notch_partial.jsonl` empty). WINDER is CPU-bound (event logged). A level-2 job (≈ 250k dof,
  4–5 contact iterations, single-threaded worker) probably takes 30–60 min. It will likely be killed when the session
  ends: rerun it first thing (step 1). If too slow, run the 6 level-2 jobs alone first (conv E35/E40 × 2 seats, full
  draw × 2) and the level-1 sensitivities after; or 2 workers × 2 threads.
- Tests: the first run hit my 15 min timeout under that load (1 passed). The bookkeeping test now uses level −1
  (h 0.8, 1 layer). Rerun: 5 passed, but test_strip_convergence took 958 s because it forced SuperLU on
  82k dof; it now uses the default (AMG-CG above 60k dof, about 12 s unloaded). Rerun the test file once to confirm.
- `summarise()` is written (convergence table, every case scaled from the finest E 40 solve by |F| with the scaling
  checked against the direct E 35 and full-draw solves, SF per material on the peak and outside the footprint,
  fatigue 7075). Rebuild with `--summarise-only` (reads the JSON, or the partial jsonl if no JSON).
- Doc draft: `docs/strings/plate_slider_notch.md` (method final; §6 results to fill; §7 alternatives).

## Next
1. The full study was started: `python -m px2_twin.sims.carriage_statics.plate_notch_fe --workers 4` (L2 jobs first).
   Each finished job is appended to `audit_out/STR-16_plate_notch_partial.jsonl` (git-ignored, survives); final JSON
   `docs/strings/plate_slider_notch_metrics.json`. If it did not finish, rerun it (expect ~1 h on a loaded WINDER), or
   read the partial file.
2. `summarise()` and `fatigue_7075()` exist but summarise is a stub: rewrite to give, per material, SF on the notch
   peak (L2), on the outside-patch value, and fatigue on the max principal (Basquin 7075 σ'f 1466, b −0.143, Dowling;
   R 0, SWT and Goodman, with/without ka 0.83).
3. Write `docs/strings/plate_slider_notch.md` and `ops/reports/STR-16.md`; run only
   `pytest px2_twin/sims/carriage_statics tests/test_drift.py tests/test_line_endings.py`; submit.
4. Decisions to log: load model (compatible pressures), far field not halved, 600 N read two ways, d nominal 0.5.

## Level-2 study FINISHED (session 1, 06:16) — `docs/strings/plate_slider_notch_metrics.json` committed
Rebuild summary: `python -m px2_twin.sims.carriage_statics.plate_notch_fe --summarise-only`. Wall 6592 s, 4 workers.

Convergence, E 35 rear stop, VM notch peak L0/L1/L2 (MPa): channel bottom 277.9 / 394.5 / 384.9 (last halving −2.4 %);
no sliding 377.4 / 473.6 / 446.6 (−5.7 %). Outside-footprint VM still +11–12 % on the last halving; max principal
−21 % / +18 %: state as not fully converged. dof 42 945 / 83 754 / 246 279. u_s min −0.163 mm (< 0.6 MidPlate gap).

L2, scaled from E 40 by |F| (scaling checked: E 35 direct 0.01 %, full draw ≤ 1.5 %), VM notch peak MPa:
| case | channel bottom | no sliding |
|---|---|---|
| E30 rear stop | 329.9 | 382.8 |
| E35 rear stop | 384.9 | 446.6 |
| E40 rear stop | 439.9 | 510.4 |
| E35 full draw | 360.9 | 418.7 |
| 600 N on hooks | 377.8 | 438.4 |
| E35 × 600/517 | 446.7 | 518.3 |
- 6061-T6 (240): fails every case, both seats.
- 7075-T6 (503, task value): passes the channel-bottom seat everywhere (worst SF 1.13); fails the no-sliding seat at
  E 40 (SF 0.985) and at 600/517 (0.97). Against B209 plate min 455: fails no-sliding from E 35 (0.98) up.
- Fatigue 7075, 1e5, R 0, on max principal 236.9 MPa: SF 1.49–1.53 smooth, 1.28–1.32 with ka 0.838.
- Footprint sensitivity, E 40, L1 (d = w): no sliding 1016.6 (0.25) / 541.3 (0.5) / 283.8 (1.0) / 269.6 (1.9);
  channel bottom 723.0 / 450.8 / 237.3 / 258.3. The peak is the cord's bearing at the sharp edge.
- Split at L1 no sliding E40: x only 810.2, side only 621.0, both 541.3 (the components partly cancel; peak is the
  in-plane bearing on the 1.0 × 0.5 mm wall footprint). Bonded spacer: 540.2 (vs 541.3 contact): support model
  does not matter at the notch.
- So: neither material passes everywhere with the sharp edge → the two alternatives are the edge rounds
  (R0.5 ≈ d 0.5 now; R1.0 ≈ d 1.0: 284 MPa worst at E40 → 7075 SF 1.77, 6061 still fails). Write them up with the
  kink-y effect (round r moves the kink inward by r; STR-09 ~14 N/mm lower hook force). File a CAD request for the
  round on PlateSliderV3 / _M outer notch edge (CAD-14 already sets 7075).
Remaining: doc §6/§7 with these numbers, report STR-16.md, rerun the test file once, submit.
