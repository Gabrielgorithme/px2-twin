# STR-14 Cam redesign proposal: a fatter draw curve under the same peak force (geometry in the twin first)

Branch `task/STR-14`, 2026-12-01, WINDER. History:
- submission 1: 0523798;
- rework 1: 2851367, which audit STR-14.2 judged;
- rework 2: one merge of origin/main (7386e40, no conflict) and 3 commits, this report's included.

Earlier docs are archived in `docs/strings/_archive/`: `cam_proposal_submission1_0523798.md` and `cam_proposal_rework1_2851367.md`.

Provenance:
- Every force, energy, strain and hand force is `simulated`: draw_force 1.3.0 (the whole system at every position, cams through `cam_polylines`) and carriage_statics.
- E is `assumed`: 35 GPa, range 30–40. Forces, energies and hand force scale exactly with E·I.
- The part's holes and bosses are read here on the export mesh `data/cad_exports/2026-11-30_v1` and from CAD-11's feature list (branch, unaudited).
- Nothing is measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Run every command from the repository root.

## Rework 2 (audit STR-14.2)

| Item | Answer |
|---|---|
| **F1 (a).** Today's Cut-Revolve2 was put at (12.835, −11.415); it is at (−8.115, 21.332) | **Fixed.** That point is the R8 track corner, not the anchor. The proposal now names the two bosses from CAD-11's `other_grooves` and the mesh: **H1** = Cut-Revolve2, an R8 boss on the cable layer at (−8.1149, 21.3320); **H2** = Cut-Revolve1, an R6.45 boss on the primary layer at (16.351, −7.859). Each has a Ø6.97 through hole. On the mesh, the H1 boss is a separate piece at the cable layer's z and joins the primary lobe at z_part 0. The H2 boss is a separate piece at the primary layer's z and stands on the cable lobe. Command: see the Reproduce block under this table. |
| **F1 (b).** The holes cut the new cable layer | **Fixed.** Each variant states what happens to each boss and hole (doc §3, "What each variant does to them"). **H1: kept unchanged and used as the anchor.** **H2: assumed removed.** Every concentric cable circle's free cable passes over H2's centre: within 0.002 mm (D) and 0.023 mm (E), and 0.002–0.061 mm over the whole family. So the cable lobe under the H2 boss cannot stay. A support from the primary side is blocked: the 3.9 mm gap to the primary axle hub carries the primary dead-end cord, whose surface is 2.7 mm from the boss. The purpose of both bosses is unknown, so a request has gone to CAD (`CAD-1796146663`). If H2 carries a cord, D and E are not ready on that point, and the post must move out of the free cable's sweep. |
| **F1 (c).** The construction cannot be built: a full-circle revolve groove sits inside a closed lobe, and the eye cannot be fitted | **Fixed, by not building a new anchor.** The anchor is **today's H1 boss, unchanged**: a free boss whose full-circle groove is open on the cable face. The eye is slipped on axially, as today. The new function `cable_anchor_on_boss`: <br>• sets the fixed point where the tangent to the circle passes through the boss centre (the eye is symmetric about the standing part); <br>• bounds the eye's throat so that the leg nearer the axle keeps 1.0 mm off the disc's plain rim. <br>Checked against the disc, the arc, the free cable over every solved state, the bore and the hole. **D**: air gap to the disc 3.82 mm (≥ 2.1, Ø2 end mill); 8.26 mm wrapped at brace (≥ 3); lead 19.998 mm; throat ≤ 12.05 mm from the boss centre (legs ≥ 83.2° apart); free cable 16.7 mm from the eye; bore wall 3.52 mm [4.53 on the mesh bore]; hole wall 3.01 mm (today's). **E**: 2.82 / 11.94 / 19.414 / ≤ 10.65 (97.4°) / 19.0 / 4.52 [5.53]. **A and C are rejected on the part**: A's disc overlaps the boss by 2.18 mm, and C leaves a 1.82 mm slot. Their rows stay, with `anchor_ok` false and the reason. |
| **F2.** The 30 mm rows are not labelled outside the allowance, and §1 calls them inside | **Fixed.** `stack_label` gives 30 mm the OUTSIDE label: "OUTSIDE his allowance: +5.0 mm per limb against ~4.5 (0.5 mm over); 30 mm asked for by name". §1 now says it once, in place, and so do the table headers. The 11 J sentence now reads "no row at 25 or 30 mm reaches it". Test: `test_thirty_mm_stack_is_labelled_outside_the_allowance`. |
| O1 (audit 1's coordinate) | Noted. I had copied it from that audit's F3. |
| O2 (anchor load) | Hand formula, labelled `assumed`. Load: 745 N (D widened, E 40), 2.1 mm from the boss's root. Root stresses: bending about 4.0 MPa, shear 4.6 MPa. Not run: an FE check of the boss, and the primary lobe round H1 (listed). |
| O3 (true bore R 5.0) | The walls are quoted on both bores. |
| O4 (A at its brace margin) | A is now rejected on the part anyway. |

**Reproduce the reading of H1 and H2.** The mesh section, even–odd rings, and the piece that carries each boss:

```
PY -c "import numpy as np; from shapely.geometry import LineString, MultiLineString, Polygon, Point; from shapely.ops import linemerge; from px2_twin.sims.string_opt import cam_report as cr
for z in (-2.1, -0.3, 0.3, 2.1):
    m = linemerge(MultiLineString([LineString(q) for q in np.round(cr._mesh_section(z + cr.MESH_Z_B), 5)])); s = None
    for l in m.geoms:
        if l.is_ring: s = Polygon(l.coords) if s is None else s.symmetric_difference(Polygon(l.coords))
    s = s.buffer(0)
    for h, c in (('H1', cr.H1_BOSS['centre']), ('H2', cr.H2_BOSS['centre'])): print(z, h, round([g for g in s.geoms if g.distance(Point(c)) < 4][0].area, 1))"
```

Output: H1 is a piece of 94.0 / 162.4 mm² at z_part −2.1 / −0.3 (on its own) and part of the 1069 mm² primary lobe at +0.3. H2 is part of the 491 / 613 mm² cable lobe at −2.1 / −0.3, and a piece of 91.9 / 38.4 mm² on its own at +0.3 / +2.1.

**Reproduce the anchor and H2 numbers:**

```
PY -c "import json; m=json.load(open('docs/strings/cam_proposal_metrics.json')); [print(k, m['geometry'][k]['cable']['checks']) for k in 'ACDE']"
```

## Rework 1 (audit STR-14.1), as answered then

F3's anchor (a new R8 hub) is superseded by rework 2. A and C are now rejected on the part. The rest stands.

| Item | Answer |
|---|---|
| **F1.** B braces 7.0 mm forward of the catch seat; the catch was not in `valid` | **Fixed.** `valid` rejects a brace that is not 1.0 mm (`assumed`) behind x −38.01. **B is dropped** (−7.01 mm; kept as a rejected row). The variants are now one-track cams: today's primary with a cable circle on the axle. They brace 2.90 (C), 4.63 (D) and 4.73 mm (A) behind the seat. The auditor's plate sweep is in the generator: plate clearance 6.18 / 7.78 / 7.87 mm, and B reproduces at 0 mm with 6 intersecting samples. Test: `test_valid_rejects_a_brace_the_frozen_carriage_cannot_catch`. |
| **F2.** Hand force missing on the widened rows, and over 120 N there | **Fixed.** Every row's hand force is now the **cocking value with the string on the hook plates**, outer face y 10.0 with the inner face 8.1 beside it, over the whole travel to the rear stop (SUP 14:55 (b)). STR-12 is not merged, so this is computed with main's carriage_statics on `solve_at_string_x(kink_y=…)` plus its point solver over the over-travel. On STR-12's own case it gives 127.075 / 121.455 N and 84.80 N at the rear stop, against STR-12's 127.07 / 121.5 / 84.8 (test `test_hand_on_hooks_reproduces_str12`). Widened rows are sized to the first of 517 N or 120 N at E 35. **The hand force binds first on every cam, at E 30, 35 and 40 alike**: both caps scale with E·I, so their ratio does not depend on E. Each widened row gives peak, ΔU, hand and rear-stop force at E 30/35/40. B, widened on the hooks: 20.34 J at 38.85 mm (the auditor had 22.60 J on the `points` hand). |
| **F3.** New tracks have no cord termination; A's R17 runs through today's anchor | **Fixed for every new track.** Each of A, C and D has a tangent lead (16.0 / 17.5 / 18.0 mm) from the circle's fixed point to an R8 anchor hub with a full-circle groove (today's Cut-Revolve2, moved). The cable layer is re-cut, and today's R8 hub and the R28 / R5 track go. Checks per variant (doc §3): wall from the bore to the hub eye 2.72–2.88 mm and to the track groove 3.52–9.52 mm, on the auditor's bore R 5.983. The free cable over every solved state stays ≥ 9.4 mm from the lobe. No variant scales the primary, so today's primary dead end stays as it is. **Bore difference:** my mesh section at the cable groove's z gives R 4.967, not 5.983 (`PY -c "from px2_twin.sims.string_opt import cam_report as cr; import numpy as np; s=cr._mesh_section(21.29); print(np.hypot(s[...,0],s[...,1]).min())"`). The walls use the larger figure. |
| **F4.** Tests pass with `cam_polylines` ignored | **Fixed.** `test_cam_polylines_is_used` solves A's cam (R17 cable circle, 30 mm, dLp 51) and asserts ds = 17.000 ± 0.001 over the draw, peak 428.11 N and ΔU 15.970 J. In a scratch copy with `if cam_polylines is None:` → `if True:` in draw_force `_solve`, it **fails** (`np.abs(ds - 17.0).max() < 1e-3`, line 110). Reproduce: `tar -cf - px2_twin data pyproject.toml \| tar -xf - -C <dir>`, make the edit, then `PYTHONPATH=<dir> PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k cam_polylines_is_used` → 1 failed. |
| O1 rear stop vs full draw | SUP ruled at 14:55: judged at full draw. The rear-stop strain sits beside every row (0.820–0.848 %). No row is re-sized to it. |
| O2 brace margin in mm of string | From solves at +2 and +5 mm of primary, E 30: slack after **A 7.6, C 21.0, D 32.1 mm** of primary creep; under the 10 N margin after 0.1 / 11.0 / 20.4 mm. A is shown as at its margin, and it is not the pick. Creep moves the brace rearward (D −0.35 mm per mm), away from the catch. Reproduce D at +5: `PY -c "import json; from px2_twin.core.cad_import import load_snapshot as L; from px2_twin.core.engine import load_preset as P; from px2_twin.sims.string_opt import cam_variants as cv; r0=[r for r in json.load(open('docs/strings/cam_proposal_metrics.json'))['rows'] if r.get('case')=='D' and r.get('width')==30.0][0]; r=cv.solve(r0['spec'],P(cv.PRESET),L(),30.0,'stadium',r0['dLp']+5,0.0); print(r['brace_Tp'],r['brace_x'])"` → 27.05, −44.466 (from 32.04, −42.644). |
| O3 unsearched one-track cam | Taken up: R13 is now variant C. It reproduces the auditor's 15.61 J, 379.1 N, Tp 24.5 N and brace −40.91. The auditor's 86.8 N is the `points` hand; on the hooks it is 97.2 N. The family was searched on to R9.5, and the pick is R11 (D). |
| O4 stack widening | Every row gives its widening per limb (CAD-10 §4: the strip grows outward). 30 mm is +5.0 mm, 0.5 mm over the ~4.5 mm Gabriel quoted; he asked for 30 mm by name. Every widened row is labelled outside his allowance: +7.5 / +11.6 / +13.4 mm. |
| O5 A's fill equals today's build | Yes: 0.265 against 0.266. C and D exceed it at 0.288 and 0.324. |
| O6 B's active primary is only the hub | B is dropped. |
| O7 A on unaudited geometry | D's primary leaves on CAD-11's R8 hub (88.0–95.4 mm of 108.264). On the export mesh, about (−8.1149, 21.3320), the groove bottom is 6.517 and the flange 8.000 from −20° to 130° (pitch 8.0 − 1.5 = 6.5): `PY -c "import numpy as np; from px2_twin.sims.string_opt import cam_report as cr; s=cr._mesh_section(25.51).reshape(-1,2)-[-8.1149,21.3320]; r=np.hypot(*s.T); a=np.degrees(np.arctan2(s[:,1],s[:,0])); print(r[(r<12)&(a>-20)&(a<130)].max())"` → 6.517 (27.30 instead of 25.51 → 8.000). |
| O8 wording | The ranges are restated from the data, once, in place: 14.9–16.0 J over the valid 30 mm rows, and 15.2–16.0 for A, C and D. The figures in the doc are copied from the metrics. |

## Result

**What now exists:**
- Two one-track cam variants, with geometry checked against the real LeftCam:
  - **D (R11 cable circle, the pick)** and **E (R12)**;
  - today's primary track and dead end, unchanged;
  - a cable circle on the axle;
  - the cord's end eye on today's Cut-Revolve2 boss, unchanged;
  - the H2 boss removed (assumed, request to CAD).
- A (R17) and C (R13) are solved but rejected on the part.

New in the code (`string_opt/cam_report.py`):
- `cable_anchor_on_boss`, with the H1/H2 constants read from the mesh;
- `anchor_ok` / `anchor_reject` on every row;
- the 30 mm stack label;
- E in the cases;
- 4 new tests.

The rework-1 `cable_anchor` and its test are kept unchanged. draw_force is not touched.

E 35, 0.77 % at full draw, 30 mm limbs (+5.0 mm of stack, outside the ~4.5 mm allowance). E 30 / 40 and the 25 mm rows are in the doc.

| Cam | Peak N | ΔU J | Fill | Hand on the hooks N | Latched on the nut N | Brace Tp / Ts N | Behind catch mm | Rear-stop strain % / force N | Anchor on the part |
|---|---|---|---|---|---|---|---|---|---|
| Today's build (1.0 %, 20 mm, reference) | 511.8 | 19.83 | 0.266 | 131.6 | 506.6 | 20.7 / 27.7 | −0.15 | 1.087 / 630 | today's |
| Today's cam at 0.77 % | 507.3 | 15.94 | 0.222 | 122.9 | 501.6 | **−9.8 / −13.5, slack** | 3.84 | 0.848 / 623 | today's |
| **D (R11)** | **334.0** | **15.24** | **0.324** | **92.4** | **331.2** | 32.0 / 81.1 | 4.63 | 0.820 / 388 | **yes** |
| E (R12) | 356.5 | 15.44 | 0.305 | 94.7 | 353.2 | 28.2 / 69.3 | 3.37 | 0.823 / 420 | yes |
| A (R17) | 428.1 | 15.97 | 0.265 | 110.3 | 424.3 | 11.7 / 20.8 | 4.73 | 0.834 / 506 | no: overlaps the H1 boss by 2.18 mm |
| C (R13) | 379.1 | 15.61 | 0.288 | 97.2 | 375.3 | 24.5 / 57.4 | 2.90 | 0.826 / 441 | no: 1.82 mm slot |

Widened until the first cap binds (the hand force, every time), E 35:
- **D: 38.35 mm → 19.80 J at 434 N, 120 N of hand.**
- E: 37.47 mm → 19.57 J. At E 40 its rear-stop force is 608 N.

Both are outside the stack allowance: +13.4 and +12.5 mm per limb.

**Headline.** The cam does not raise the energy of a given limb. It lowers the peak and the hand force at a given energy. Only wider limbs turn that into energy.

**Noticed and handled in this task:**
1. The two cross-layer bosses H1 and H2 were not in the twin or in any doc. They now are, with what holds each one (doc §3).
2. Reading, not confirmed, sent to CAD with the request. Each groove's open end aims into a pocket, which suggests stopper knots:
   - primary: 1.15 mm from the pocket at (−19.52, 7.84);
   - cable: 1.62 mm from the pocket at (7.85, 13.69).

**Noticed, for other lanes:**
1. CAD request `CAD-1796146663`: what H1, H2 and their bosses are for, and what holds each cord past its open end.
2. Cable tension rises with these cams: D 502 N at 30 mm and 651 N widened (745 N at E 40), against 356 N today. The H1 boss's root, the primary lobe round H1, the CableKnob post and the Tensioner ear carry it.

## Acceptance

Generator: `PY -m px2_twin.sims.string_opt.cam_variants report --procs 4` (259 s on WINDER).

| Line | Status | Number | Command |
|---|---|---|---|
| 1. Proposal, geometry in the twin; the frozen cam stays the baseline; no preset or baseline edited | PASS | `git diff origin/main --stat -- data/` is empty. Cams enter only through `cam_polylines` (default None; bit-identical test) | `git diff origin/main --stat -- data/`; `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k bit_identical` |
| 2. ≥ 2 variants against today's cam on the CAD string: energy, peak at the nut, fill, strain (0.77), hand at the ArmSpacer (120), 25 and 30 mm, labelled | PASS | **2 variants that pass on the part, D and E**, plus A and C shown and rejected. All against today's cam and today's build, at 25 and 30 mm, E 30/35/40 (doc §1). CAD string: STR-11, kink y 3.5236. Strain 0.770 % at full draw on every sized row. Hand on the hooks: D and E 65.0–108.2 N over E 30–40; all ≤ 120 N | metrics `rows[]`: `E_scaled`, `hand_N`, `hooks_8.1`, `latched_N`, `strain_total_full`, `anchor_ok` |
| 3. Machinable 2D geometry (lines and arcs, groove ends, axle) in frame B, ready for CAD; CAD-11's groove ends cited | PASS, with one open assumption | Doc §3, for D and E: the arc, fixed point, groove end, lead and anchor (today's H1 boss), walls and clearances in the cam frame; the transform to B; axle_B and φ at brace and full draw; the fixed point and boss centre in B. Every existing feature in the zone is placed against the part (H1 kept; H2 removed). CAD-11 cited: section 3.0 × 1.5; primary groove end at 108.264 (D 12.9 mm inside, on the R8 hub); the cable R28 / R5 / dead end replaced; Cut-Revolve1/2. **Open:** H2's purpose (request `CAD-1796146663`). If H2 carries a cord, its post must move | metrics `geometry.{D,E}` (and A, C with the reasons) |
| 4. No threshold or test edited; full suite green | PASS | **Full suite on WINDER, bf646b9** (the last code and doc commit; only this report changed after it), `PY -m pytest -q -p no:warnings -p no:cacheprovider`: exit code 0, **523 passed**, no F, E, s or x. It ran 18:45–19:26 with other lanes on the PC. No limit, preset, check or existing test changed in rework 2. `git diff 2851367 -- px2_twin/sims/string_opt/test_cam_variants.py` adds lines only. The new rules (`anchor_ok`) only reject | `git diff 2851367 --stat -- px2_twin/sims docs/strings` (cam_report.py, test_cam_variants.py and the generated docs only; the other files there came with the merge of main); `git diff 2851367 -- px2_twin/sims/string_opt/test_cam_variants.py \| grep "^-[^-]"` (empty) |
| 5. SUP 14:55: (a) 0.77 % at full draw, rear-stop strain beside, nothing re-sized to it; (b) hand = cocking value on the hooks (STR-12 not merged: curve named); widened rows sized to the first of 517 N / 120 N at E 35, with the binding cap at E 30/35/40; (c) stack widening beyond ~4.5 mm stated and labelled | PASS | (a) Rear-stop strain 0.820 % (D) and 0.823 % (E) beside each row. (b) Hand on the hooks, y 10.0 [8.1], whole travel. The curve is named in the doc and the JSON note. Widened: hand binds at all three E. At E 35 the peak is 434 (D) and 452 (E) N. (c) Every row ≥ 30 mm carries "OUTSIDE his allowance": 30 mm +5.0 (0.5 over), D widened +13.4, E +12.5 | metrics `widened.*.{binds, at_E, stack}`, `rows[].stack` |

**Convergence** (`PY -m px2_twin.sims.string_opt.cam_variants convergence --procs 4`, which writes `docs/strings/cam_proposal_convergence.json`). Every step is divided by k = 1, 2 and 4: draw step, RK4 steps, cam polyline step and carriage samples.

| Variant | Quantity | k = 1 | k = 2 | k = 4 |
|---|---|---|---|---|
| D | Peak N | 333.96562 | 333.96573 | 333.96576 |
| D | ΔU J | 15.24204 | 15.24179 | 15.24173 |
| D | Hand on the hooks N | 92.38647 | 92.38775 | 92.38790 |
| D | Hand, inner face N | 89.56961 | 89.57113 | 89.57105 |
| D | Brace Tp N | 32.03599 | 32.03598 | 32.03598 |
| D | Brace x | −42.64436 | −42.64435 | −42.64434 |
| D | Rear-stop force N | 388.13592 | 388.13607 | 388.13611 |
| E | Peak N | 356.45657 | 356.45665 | 356.45668 |
| E | ΔU J | 15.44337 | 15.44310 | 15.44303 |
| E | Hand on the hooks N | 94.68153 | 94.68078 | 94.68118 |
| E | Hand, inner face N | 91.65673 | 91.65601 | 91.65639 |
| E | Brace Tp N | 28.16072 | 28.16071 | 28.16071 |
| E | Brace x | −41.38074 | −41.38073 | −41.38073 |
| E | Rear-stop force N | 419.94526 | 419.94532 | 419.94533 |

Largest change over the three runs: ΔU 0.34 mJ, hand 1.5 mN, peak 0.13 mN. Directions are mixed. |W − ΔU| ≤ 1.8 mJ on every run. The anchor geometry is set by the leaving range, whose solved positions move by ≤ 2e-5 mm.

## Assumptions

- **E**: 35 GPa (30–40), `assumed`. μ 0.2 and the grip at R 216.77 on the ArmSpacer (preset `asbuilt_2026_12_01`): `assumed`.
- **Hook kink**: y 10.0 outer / 8.1 inner, from CAD-11's read (branch).
- **Limits and margins**, all `assumed`:
  - rotation 120°; bolt efficiency 65 %;
  - brace margin 10 N at E 30; catch margin 1.0 mm;
  - wall ≥ 2.0 mm;
  - eye legs ≥ 1.0 mm off the disc; free cable ≥ 1.0 mm from the eye;
  - a 2.1 mm minimum air gap (Ø2 end mill, AUDIT_STANDARD E).
- **Part features**, `CAD`, read on the export mesh 2026-11-30_v1 and in CAD-11's `other_grooves` (unaudited):
  - H1 (−8.1149, 21.3320): R8 boss, groove bottom R6.5;
  - H2 (16.351, −7.859): R6.45 boss;
  - each hole Ø6.97 (r 3.487).
- **The H2 boss and hole are removed** (`assumed`, pending CAD).
- **The eye is fitted over the H1 boss** like today's construction allows (`assumed`). A served or spliced eye with legs 83° apart at the throat, and its bury in the ≥ 7.95 mm of lead, is assumed possible.
- **Boss-root stress**: a hand formula, `assumed`.
- **Catch seat** x −38.01 and the stow path: HANDOFF §3.3 and the handoff CSV, read-only.
- **Bore**: R 5.983 (the auditor's) used for the walls; 4.967 on the mesh. Both are quoted.
- **Stack**: today's limbs are 25 mm in the stack, and wider strips grow outward (CAD-10 §4). Gabriel's allowance is ~4.5 mm.

## Alternatives considered

| Cam (30 mm, E 35) | ΔU J | Peak N | Hand N | ΔU at 120 N, J | Behind catch mm | Brace Tp at E 30 N | Bore wall mm | Gap to the H1 boss mm | Wrap at brace mm | Rotation | Pick |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B: primary ×1.3, R13 (submission 1) | 15.45 | 325.4 | 91.1 | 20.34 | **−7.01** | 21.4 | 5.5 | 1.82 | — | 93.6° | no: catch |
| A: R17 | **15.97** | 428.1 | 110.3 | 17.37 | 4.73 | 10.1 | 9.5 | **−2.18** | 33.1 | 87.8° | no: runs into the boss |
| R15 | 15.85 | 405.5 | 103.4 | 18.40 | 3.33 | 15.3 | 7.5 | **−0.18** | 24.0 | 92.5° | no: runs into the boss |
| C: R13 | 15.61 | 379.1 | 97.2 | 19.27 | 2.90 | 21.0 | 5.5 | **1.82** | 15.8 | 97.6° | no: slot under 2.1 |
| E: R12 | 15.44 | 356.5 | 94.7 | 19.57 | 3.37 | 24.1 | 4.5 | 2.82 | 11.9 | 100.6° | alternative |
| **D: R11** | 15.24 | 334.0 | 92.4 | **19.80** | 4.63 | 27.5 | 3.5 | 3.82 | 8.3 | 104.1° | **pick** |
| R10.5 | 15.13 | 323.0 | 91.4 | 19.87 | 5.69 | 29.3 | 3.0 | 4.32 | 6.5 | 106.3° | no: +0.07 J for 0.5 mm of wall and 1.8 mm of wrap |
| R9.5 | 14.91 | 302.2 | 90.0 | 19.88 | 9.15 | 33.7 | **2.0** | 5.32 | **2.9** | 111.7° | no: the wrap rule and the wall |

**Why D.**
- It gives the most energy per newton of hand among the cams that fit the part with margin.
- It has the largest brace margin of the buildable set: 32 mm of primary creep before slack.
- It puts the lowest load on the nut.
- Its eye is less splayed than E's (83° against 97°).

**E** keeps 1 mm more wall and 3.7 mm more wrap at brace, for 0.23 J less widened. At E 40, widened, it reaches 608 N at the rear stop.

## What I did not do or check

- **The purpose of H1 and H2.** Asked of CAD. The H2 removal is an assumption. If H2 carries a cord, D and E need the post moved, and that is not drawn.
- **Cam stress, beyond the boss-root hand formula.** Not checked: the primary lobe round H1 under 500–745 N of cable, the disc flange under the groove, and the M3 clamp screws. Cam mass and inertia were not computed.
- **The eye.** Its make (served or spliced, bury length) and its fit over the boss flange were not checked. Only the geometric envelope is given.
- **The cable from the cam to the post.** Not checked: its wrap on the post, its clearance to the Tensioner and riser, and the CableKnob and Tensioner ear at the higher tension.
- **The return path** for a brace 3.4–4.6 mm behind the seat (STR-03 (b)). The stow plate was not checked against today's PlateSliderV3 in SolidWorks.
- **Not run:** the −y side (CAD-11: mirror, identical), the two-support limb root (STR-10), the nut kink on CAD-11's read, 6 mm limbs, rising or eccentric cable laws, and the Preload strings.
- **The hand force over the over-travel** uses carriage_statics' point solver, not STR-12's engine code. It matches STR-12's case to 0.005 N.
- **The string-length table around the pick** belongs to STR-03.

## For the next lane

- **CAD (step 2).** The geometry is in `docs/strings/cam_proposal.md` §3 and in metrics `geometry.D` (and E).
  1. Re-cut the cable layer to the R11 disc, grooved from (−10.8933, 1.5283) to (10.6184, −2.8723) CCW. Keep the H1 boss as it is.
  2. Remove the H2 boss and its cable-lobe support, unless the answer to `CAD-1796146663` says otherwise.
  3. Leave the primary track as it is.
  
  Then check the boss root and the primary lobe round H1 at 500–745 N, the cable to the post, and the catch in the assembly.
- **STR-03.**
  - At 0.77 %, no build at 25 or 30 mm reaches 16.9 J stored (11 J at the bolt at 65 %).
  - Widened, D gives 19.80 J at 38.35 mm (+13.4 mm of stack, outside the allowance). Gabriel decides that with the pick.
  - Use the hook-held hand force.
- **API:**
  - `cam_report.cable_anchor_on_boss(R, a_lead, s_lo, s_hi, s_end_max, states)`;
  - `cam_report.H1_BOSS`, `cam_report.H2_BOSS`;
  - `cam_variants.solve(spec, ...)` with `spec = dict(kind="variant", s_p=1.0, h_s=11, h_e=11, lead_from=-240)`;
  - `cam_variants.hand_on_hooks(...)`.

No package installed. PC: WINDER, shared with other lanes. 4 worker processes for the generator and the convergence runs. No hang or slow tool.

