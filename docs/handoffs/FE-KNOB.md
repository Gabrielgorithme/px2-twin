# FE-KNOB handoff: CalculiX FE of the cable anchors (CableKnob + M6), EccentricBush, ExtLimbClamp; twin fields

Frame B, mm, N, MPa. CalculiX 2.22 C3D10 via `tools/fe`, linear elastic, every current solve on msi (`where="local"`,
decision 7). Every FE stress, displacement and load transfer below is `simulated`; supports, the bush bolt load split,
the cone friction (none) and the allowables are `assumed`. No CAD change, no resize (Gabriel 12-08). Scripts:
`docs/fe/knob/` (`fe_knob.py` cases, `run_knob.py` batch, `export_knob.py` post-processing / table / manifest /
export, `knob_geom.py` geometry). Results: `docs/fe/knob/fe_knob_results.json` (`solves` = the 12 solves the results
stand on, `discarded` = every earlier run with its reason).

## Plain summary (for Gabriel)

- **CableKnob (6061-T6, yield 276 MPa): fine for shooting and latched; the dry fire at the stiff end of the string
  band yields the cable groove.** The groove sees 46.7 MPa per 1000 N of cable tension (converged), 5 % above the
  hand row. Latched E40 (753 N) 35 MPa; the 154 gr shot E40 (1708 N) 80 MPa (margin 3.5); DRY-PAST's dry fire at
  EA 300 (3443 N) 161 MPa (margin 1.7); BAL-04's EA 1200 (3690 N) 172 MPa (1.6). DRY-PAST's EA 1200 past-brace peak
  (7284 N) gives 340 MPa: **over yield (margin 0.81)**, as the hand row already said (324 MPa). The groove first
  yields at 5900 N. The first session's 37.0 MPa per kN (margin 1.02 at 7284 N) was wrong: its cable load leaked 26 %
  onto the knob's outer rim (decision 10).
- **Countersink under the screw head:** 27.7 MPa per kN while the M6 is tight, about half the hand row (51.1). The
  hand row is the "screw gone loose" bound and stays the check.
- **M6 screw:** the tightened-joint check (shear, 10.9) is exactly the hand row: margin 4.3 at the shot, 2.0 at
  BAL-04's dry fire, 1.00 at the 7284 N past-brace peak. **The "no preload" row is not an upper bound.** A loose
  countersunk head is wedged up and sideways by its cone, which bends the screw 2.75 times harder than the hand row
  assumes. A loose screw would yield at a 154 gr shot (1256 MPa against 940). So the screw must stay tight
  (AS-SIZE already requires it); it is worth a thread-locker and a torque value on the drawing.
- **EccentricBush (7075-T6):** not on the cable path (trigger safety-stop bush, TRIG-HW). Its only sharp spots
  are the corners of its two rim notches, which grow with the mesh (59.8 MPa at the 150 N yank on the finest mesh,
  not a real number); elsewhere it is far below: no concern.
- **ExtLimbClamp (all four, 7075-T6):** at the 154 gr E40 shot the axle pin pushes 1844 N into its half bore. The
  half-bore edge sees 83.0 MPa (converged); the highest converged value, 118.3 MPa (margin 4.25), is just past the
  rim of an M3 screw seat that the model holds rigid: conservative. **Its twin field is not shown** (its twin mesh is
  too coarse for the field check, decision 11); it is ready to go in if you accept it as "approximate".
- **In the twin:** CableKnob#1 and #2 (latched, shot peak, dry fire; scaling live with Ts), EccentricBush#1 and #2
  (45 N trigger pull). The rigid-seat edges and notch corners are masked.

## 1. Geometry, volume and alignment

| Part | FE geometry | Volume FE / twin | Alignment |
|---|---|---|---|
| CableKnob#1 | gmsh OCC revolve of the profile read off the twin vertices (`knob_geom.py`): disc R 7.5 z 18-22, groove torus R 7.5 / r 1.5 at z 20, bore R 3.2, 90 deg countersink r = z - 15.7 | 297.96 / 296.69 mm3 (+0.43 %, twin facets) | on the twin knob axis (-188.18677, 27.67687); profile radii match the twin rings to 0.01 mm; the twin's groove vertices lie on the FE torus to 0.0004 mm |
| CableKnob#2 | same profile on its own twin axis (-188.18677, -27.77687) (twin #2 is 0.1 mm off the mirror of #1) | same | own solve (decision 9) |
| M6x16 Countersunk#1 | OCC primitives (shank R 3.0 z 6.5-18.7, head cone r = z - 15.7 to R 5.95, rim R 6.1, socket R 2.88) | 544.98 / 556.92 mm3 (-2.15 %: round socket vs the twin's hex) | coaxial; the head cone coincides with the knob countersink |
| EccentricBush#1 / #2 | twin GLB (closed) | 137.26 mm3 | twin; bore R 2.000 at (-223.096, z 6.514), 0.2 mm off centre as TRIG-HW |
| ExtLimbClamp#1 (+3 mirrors) | twin GLB (closed) | 704.11 mm3 | twin; M3 countersinks R 3.2 -> 1.55, half bore on the 6X25 axis of FE-BOW's `bow_geom` |

The twin mesh set (px2_2026-12-04) has the knob at the pre-CAD-A3 anchor; the knob is axisymmetric, so only the
cable direction matters: the solves use knob (b)'s real cable directions (decision 3).

**M6 screw: bearing patch, not contact** (decision 2): the knob model holds the head as a rigid bonded seat (a
tightened 10.9 screw does not slip, so the joint stays linear and the fields scale live with Ts). The screw model is
the screw alone, loaded through its head cone only, which is the loose-screw case of the row `m6_screw_no_preload`.

## 2. Loads (from the existing sims)

Ts per case, N (`fe_knob.py` `TS`, values from `docs/fe/crosscheck/fe_bow.py` `TENS_LOADS`): latched E35 p2_pick
493.5; latched E40 leg (b) 753.32 (TENS-ROOT2); 154 gr shot E35 p2_pick 1321.8; 154 gr shot E40 leg (b) 1708.44
(TENS-ROOT2); dry fire DRY-PAST EA 300 knob (b) 3443 (established); dry fire BAL-04 EA 1200 3689.5 (the AS-SIZE
rows' load); dry fire DRY-PAST past-brace EA 1200 knob (b) 7284 (DRY-PAST handoff table).
Cable direction (unit, knob toward cam, frame B xy): brace (0.7533, 0.6577) for shot and dry fire; rear stop
(0.9213, 0.3889) for latched; y mirrored for knob #2. Every knob / screw solve is linear at 1000 N and scaled.
- Knob: cosine cord bearing (`fe.bearing`) on the groove only (24 slices by section angle, |t| <= 69 deg, z 18.6 -
  21.4; 0.0 % of the load off the groove, checked on the *CLOAD nodes); countersink cone held (rigid seat), underside
  held in z (ear).
- M6: cosine bearing on the head cone only (z 18.7 - 21.65, every loaded node on r = z - 15.7 to 1e-6 mm): lateral
  1000 N plus the cone's wedge lift 4/pi x 1000 = 1273 N axial (frictionless); shank held in the ear thread z 12.9 -
  17.9.
- EccentricBush: TRIG-HW s2: 150 N yank -> 667 N on the safety-stop bolt, 45 N pull cap -> 200 N; half per bush
  (assumed): 333.5 N / 100 N along z; outer surface held (decision 5).
- ExtLimbClamp: FE-BOW's 3-body assembly (`7d844d7b306c3121`, 154 gr E40 (c), clamp_N 1985 N): 1844.5 N into its
  half bore (cosine bearing); held at the two M3 seats (decision 6). Bore force / clamp_N = 0.929 (assumed constant).

Equilibrium: every solve below 0.0001 % (`eq_err_pct`); every fix carries 100.0 % of its load.

## 3. Results and two-density checks

| Study (key) | Mesh at the spot | Value per 1000 N (or as loaded) | Two-density |
|---|---|---|---|
| knob brace coarse `ec29414825250692` / fine `cbb2544f49cf8bb2` | h 0.20 / 0.14 at groove and seat | groove vM **46.1 / 46.73** (global peak, z 20.63 on the groove); seat normal pressure **27.31 / 27.68**; countersink surface vM 41.5 / 41.0 | +1.4 % / +1.4 % / -1.1 %: converged |
| knob rear `6ead699501bf46ae` | h 0.20 | groove 46.25, seat 27.28 | cable direction negligible, checked: +0.3 % / -0.1 % against brace coarse (same mesh) |
| knob fields: brace #1 `d7a9a4bce2706b61`, rear #1 `d7695d63feaf01a9`, brace #2 `bbf9eb973a720f21`, rear #2 `24fd3697b08f0590` | h 0.14, 80 twin groove vertices embedded | groove 46.57 / 46.60 / 46.47 / 46.58 | within 0.8 % of the fine spot model |
| m6_brace v3 `b54ff00f0d1da473` | h 0.5, 0.3 at the shank | section resultants at the ear face (statics, exact): V 1000 N, N 1273 N, M 6969 N mm; FE section integration at z 18.1/18.3/18.5 agrees within 0.5-7 % | resultants are integrals (no point stress quoted) |
| bush_yank `a1111a077de44ee6` | auto 3 passes | 59.8 at a notch corner | +27.7 %: NOT converged, not quoted |
| bush_pull45 `3ff12e6ebd6de54e` | auto 3 passes | 16.9 at a notch corner; field peak outside the masks 6.1 | +26.4 %: NOT converged, masked |
| extclamp_shot `efa49ee3e458bac5` | auto 3 passes | 118.3 at 0.24 mm past an M3 seat rim | -4.2 %: converged |
| extclamp_bore_edge `869f26d09b773f51` (with extclamp_shot) | h 0.5 / 0.2 at the half-bore edge | 86.53 / **83.01** | -4.2 %: converged |

**Not converged, never quoted:** the knob's rigid seat edges (top rim r 6.3 z 22, bottom edge r 3.2 z 18.9); the
M6 underhead corner (z 18.7, 2060 MPa growing +27 %), the rigid ear-hold edge (z 17.9) and the thread (not modelled:
the smooth d 6.0 shank stands for it); the bush notch floor/wall edges; the ExtLimbClamp seat cones and rims. In the
fields they are masked (`not_converged`); the M6 and bush_yank have no field (`not_converged_no_field`).

## 4. Spot table against the hand rows

FE per 1000 N scaled to Ts; hand = row k x Ts (`px2_twin/effort/rows.json`). Ratio is load-independent. Full table
(all 7 cases x 4 rows): `fe_knob_results.json` `table`.

| Row | FE spot | Case | Ts N | FE MPa | Hand MPa | FE/hand | Allowable | Margin (FE) |
|---|---|---|---|---|---|---|---|---|
| cableknob_groove | groove vM max (contact zone) | latched E40 (b) | 753 | 35.2 | 33.5 | 1.051 | 276 | 7.84 |
| cableknob_groove | same | 154 gr shot E40 (b) | 1708 | 79.8 | 75.9 | 1.051 | 276 | 3.46 |
| cableknob_groove | same | dry fire DRY-PAST EA 300 | 3443 | 160.9 | 153.0 | 1.051 | 276 | 1.72 |
| cableknob_groove | same | dry fire BAL-04 EA 1200 | 3690 | 172.4 | 164.0 | 1.051 | 276 | 1.60 |
| cableknob_groove | same | dry fire DRY-PAST EA 1200 past brace | 7284 | 340.4 | 323.7 | 1.051 | 276 | **0.81** |
| cableknob_countersink | seat normal pressure, bearing centre (0.7 mm patch) | 154 gr shot E40 (b) | 1708 | 47.3 | 87.4 | 0.541 | 276 | 5.84 |
| cableknob_countersink | same | dry fire BAL-04 EA 1200 | 3690 | 102.1 | 188.7 | 0.541 | 276 | 2.70 |
| cableknob_countersink | same | dry fire DRY-PAST EA 1200 past brace | 7284 | 201.6 | 372.5 | 0.541 | 276 | 1.37 |
| m6_screw_shear | 4/3 V/A on the minor dia 4.773, V = FE ear-face shear | 154 gr shot E40 (b) | 1708 | 127.3 | 127.3 | 1.000 | 542.4 | 4.26 |
| m6_screw_shear | same | dry fire BAL-04 EA 1200 | 3690 | 274.9 | 275.0 | 1.000 | 542.4 | 1.97 |
| m6_screw_shear | same | dry fire DRY-PAST EA 1200 past brace | 7284 | 542.8 | 542.8 | 1.000 | 542.4 | 1.00 |
| m6_screw_no_preload | vM on the minor dia from the FE ear-face resultants (loose head, frictionless wedge) | latched E40 (b) | 753 | 554.0 | 201.4 | 2.75 | 940 | 1.70 |
| m6_screw_no_preload | same | 154 gr shot E40 (b) | 1708 | 1256.3 | 456.8 | 2.75 | 940 | **0.75** |
| m6_screw_no_preload | same | dry fire BAL-04 EA 1200 | 3690 | 2713.1 | 986.6 | 2.75 | 940 | 0.35 |

Gaps over 15 %:
- **cableknob_countersink, -46 %:** the hand row puts all of Ts through a compression-only cosine bearing on half the
  projected cone (35.2 mm2). The FE head seat is bonded all round (a tightened screw), so the far side and the
  knob underside on the ear carry load too. If the screw loses its preload the hand row is the right bound: it stays
  the check (decision 2).
- **m6_screw_no_preload, +175 %:** the hand row takes the lateral Ts on a 2.5 mm arm and nothing else. A loose
  countersunk head is pushed by the knob's cone, and a cone pushes back along its normal: for a 90 deg head the
  frictionless cosine bearing carries 4/pi Ts axially, on the loaded side about 3.6 mm off the screw axis. That
  axial force and its moment take the ear-face moment from 2.34 Ts (lateral alone, FE load centroid z 20.34) to
  6.97 Ts and add 1.27 Ts of tension. With the lateral load alone the same FE gives 254 MPa per kN, 0.95 x the hand
  row (the hand's 2.5 mm arm is slightly long). Friction on the cone (mu 0.1-0.15) would cut the wedge part by
  roughly a quarter, not remove it. The row is therefore not an upper bound for a loose screw; the tightened joint
  (preload >= Ts x 2.0 / 7.5, AS-SIZE) does not wedge, and there `m6_screw_shear` governs and matches the FE.
- cableknob_groove (+5 %) and m6_screw_shear (0.0 %) are within 15 %.

## 5. EccentricBush and ExtLimbClamp

- EccentricBush: the two rim notches (1.0 x 0.8, y 11.7 - 12.5) have sharp floor/wall edges where the stress grows
  with the mesh (+26 to +28 %). Outside them, at the 45 N pull cap, the bush field's highest value is 6.1 MPa on the
  notch floor near the bore (x 3.34 at the 150 N yank: 20 MPa): margin > 20.
- ExtLimbClamp at the 154 gr E40 shot: half-bore edge at the end face 83.0 MPa (converged, margin 6.1); 118.3 MPa
  (converged, margin 4.25) 0.24 mm past the rim of the rigid M3 seat at clamp x 16.507, which overstates the real
  compliant screw head: kept as the conservative figure. Linear on clamp_N: 118.3 x clamp_N / 1985.

## 6. Twin fields

Registered in `data/fe_fields/manifest.d/FE-KNOB.json`, exported with `python -m tools.fe export-all` (px2.fe_field
v1.1, mesh set px2_2026-12-04, no display mesh as FE-COCK decision 12); `tools/fe/test_fe.py` field check passes:
- CableKnob#1, CableKnob#2: `latched_rear_knob`, `shot_peak_brace_knob`, `dry_fire_brace_knob`; linear on Ts_N,
  ref 1000 N. Check: 78-87 coinciding points, peak within one element and within 0.5-1.1 %.
- EccentricBush#1 (+ #2 mirror_y): `trigger_overtravel_45N_bush`, no scaling channel. Check: 35 points, peak carried
  onto the nearest twin vertex (`peak_to_nearest_vertex`, FE-CAM's opt-in, never lowers a value).
- **Held back:** ExtLimbClamp#1 + 3 mirrors, `shot_peak_154gr_E40_extclamp`, in `docs/fe/knob/manifest_pending.json`
  with its reason (decision 11).

## Decisions

1. **EccentricBush checked at its real load, not at Ts.** It is the trigger safety-stop bush (TRIG-HW, CAD-D5): no
   cable load reaches it. Alternatives: Ts on it (no physical meaning) or skip it (acceptance names it).
2. **M6 head as a rigid bonded seat in the knob model (bearing patch), the screw in its own model.** A tightened 10.9
   M6 clamps the head in its seat; the bonded seat keeps the model linear so the fields scale live with Ts.
   Alternative: knob + screw in contact (nonlinear: one solve per load, no live scaling). The loose-screw picture is
   the separate screw model and the hand rows `cableknob_countersink` / `m6_screw_no_preload`.
3. **Knob (b)'s cable directions on the twin's knob position** (the twin mesh still has the pre-CAD-A3 knob; the knob
   is axisymmetric).
4. **Cable as a cosine cord bearing on the groove** (`fe.bearing`), not a uniform pressure.
5. **EccentricBush outer surface held in all directions** (a radial-only seat with single-node stabilizers leaked
   6.2 % of the load, run `4d93918220069adf`, discarded).
6. **ExtLimbClamp load from FE-BOW's audited 3-body contact assembly** (1844.5 N into the half bore at clamp_N 1985),
   held at its two M3 seats. Alternative: rebuild the 3-body contact model with the real ExtLimbClamp (nonlinear).
7. **All current solves on msi** (`where="local"`, 4 threads, <= 2.8 GB): Winder's queue was shared with other
   tasks' large solves; same solver and version.
8. **Fields that fail the shared check are not registered** (the check is never lowered).
9. **Knob fields from the smooth revolved model with the twin's groove vertices embedded, one solve per knob on its
   own axis.** A solve on the twin STL (`geometry {"part"}`) is re-parametrised by gmsh: only 87 of 1326 twin
   vertices stay FE nodes, none stressed, and its facet creases read the groove 15-20 % high (runs
   `10657615de69137b` etc., discarded). Embedding 80 loaded-groove twin vertices as mesh points gives 78-87
   coinciding points and the same groove stress as the spot model (within 0.8 %). Knob #2 needs its own solve (it
   sits 0.1 mm off the mirror of #1).
10. **Groove load selector rebuilt: slices in section angle, not z.** The first session's uniform z slices widened
    their boxes by the radius-band tolerance, so the edge slices picked up the outer cylinder r 7.5 (z 18 - 18.5,
    21.5 - 22): 26 % of the cable load sat on the rim lips, the groove read 37.0 instead of 46.7 MPa per kN and the
    margin at 7284 N 1.02 instead of 0.81. All knob solves were redone (old keys under `discarded`). The same flaw
    hit the first M6 run (its box reached the head top and rim: spurious couple), redone as v3. The seat-rim
    auto-refinement was dropped (the rim is a masked modelling edge); the groove and seat spots carry the
    two-density check.
11. **ExtLimbClamp field held back for Gabriel (DESIGN_LOCK 3).** Masking the rigid M3 seats (cone + 1 mm, R 4.2)
    leaves only 9 stressed twin vertices that are FE nodes (the check needs 20): the twin mesh is coarse (edges up to
    8 mm) and its edge vertices are not FE nodes after re-parametrisation; gmsh embeds points only inside faces (13
    of 118 reached). Seat-rim-only masks give 19 points and a -33 % peak mismatch; the twin triangles used directly as
    the FE surface give unusable stress (bore edge 255 vs 83 MPa). Options: Gabriel tags it "approximate" (the entry
    is ready in `manifest_pending.json`; copy it into the manifest with the `accuracy` note), or a finer twin mesh of
    the part. The tests accept "registered or held with this reason" (`tests/test_fe_knob.py`, this task's own test).
12. **M6 rows from section resultants, not point stresses.** The model's corners are sharp and the thread is not
    modelled, so any point peak there is singular. The ear-face shear, tension and moment are exact by statics from
    the applied nodal loads (FE section integration agrees within 7 %), and they are put on the hand rows' threaded
    section (minor dia 4.773) with the hand rows' formulas: the comparison isolates the load path.

## Commands

- Solve (cached, resumes): `FE_KNOB_WHERE=local python docs/fe/knob/run_knob.py knob|twin|m6|rest|extspot`.
- Post-process + manifest + export: `python docs/fe/knob/export_knob.py --export` (cache only).
- `python -m tools.fe export-all` is idempotent from the cache.
