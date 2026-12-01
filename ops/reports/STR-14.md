# STR-14 Cam redesign proposal: a fatter draw curve under the same peak force (geometry in the twin first)

Branch `task/STR-14`, 2026-12-01, WINDER. History:
- submission 1: 0523798;
- rework 1: 2851367, which audit STR-14.2 judged;
- rework 2: bc2acb5, which audit STR-14.3 judged;
- rework 3 (after SUP's unpark, 20:20): one merge of origin/main (f77a0d4, no conflict) and 3 commits, this report's included.

Earlier docs are archived in `docs/strings/_archive/`: `cam_proposal_submission1_0523798.md`, `cam_proposal_rework1_2851367.md` and `cam_proposal_rework2_bc2acb5.md`. The rework-2 report is in `ops/reports/_archive/STR-14.rework2.md`.

Provenance:
- Every force, energy, strain and hand force is `simulated`: draw_force 1.3.0 (the whole system at every position, cams through `cam_polylines`) and carriage_statics.
- E is `assumed`: 35 GPa, range 30–40. Forces, energies and hand force scale exactly with E·I.
- The part's holes and bosses are read on the export mesh `data/cad_exports/2026-11-30_v1` and from CAD-11's feature list. What they carry is read from CAD-02's string sketches (`data/cad_snapshots/2026-12-01_asbuilt.json`).
- Nothing is measured.

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Run every command from the repository root.

## Rework 3 (audit STR-14.3, SUP 20:20)

| Item | Answer |
|---|---|
| **F1.** D and E remove the primary string's anchor: H2 (Cut-Revolve1) is the post of the primary's end eye (CAD-02), and the proposal "assumed removed" it | **Fixed by moving the post** (SUP option 2). H2 cannot stay: the free cable of D and E passes 0.002 / 0.023 mm from its centre, and its only possible support is at the cable layer. So the same boss, groove, Ø6.97 hole and eye go to a point the free cable never reaches, carried by a cable-layer pillar and a lug of the disc. **D: post (13.4618, 10.5778).** The cord leaves the dead end's R10 groove at −5.15° (today −19.8°) and runs a 22.12 mm tail (today 7.176) to today's eye. **E: post (12.9393, 11.1682)**, −4.20°, tail 22.50. The new `cam_report.primary_post` places it, searching the R10 leaving angle and the post distance, and checks it over brace, draw and over-travel. All clearances are in mm against 1.0 (2.1 for gaps):<br>• eye / legs / tail to today's primary lobe: D 1.68 / 1.38 / 3.46; E 1.66 / 1.25 / 3.09;<br>• eye to the primary's free string: D 1.37; E 4.71;<br>• pillar and lug to the free cable: D 1.39; E 1.15;<br>• lug to H1's cable eye and lead: D 1.52; E 1.14;<br>• lug to the H1 boss: D 3.81; E 2.82.<br>Smallest margin: **D 0.37**, E 0.14 mm. The lug's lower edge starts 12.3° (D) past the cable groove's end. Load (hand formula, `assumed`): the largest primary tension is 301.9 N (D widened, E 40, rear stop). That gives the boss's groove-bottom annulus 7.6 MPa of bending and 15.6 MPa of shear, and the lug neck (12.8 mm wide, 4.3 thick) 17.4 MPa, against 276 MPa (6061-T6, `assumed`). A and C fail the post too (A legs 0.34, C pillar 0.75 mm); they were already rejected. Doc §3, "The primary's end-eye post"; metrics `geometry.{D,E}.primary.end_eye_post`. |
| What the rework needs 2: say it in doc §3, in `geometry.{D,E}.primary` and in the CAD list; correct "dead end" / "dead-end cord" | **Done.** In doc §3 the H2 row now reads "Moved, unchanged, with today's eye", and the CAD list gains steps 3 and 4. In the metrics, `geometry.*.cable.keeps.H2` says it moves, and `geometry.*.primary.note` says the cord leaves R10 for its eye and does not run to the axle hub. The "primary dead-end cord runs in the 3.9 mm gap" sentence is gone. The R10 → line → R4 → R7.5 hub groove is described as unused, as on today's part (CAD-02). |
| What the rework needs 3: the primary's built length to the eye for STR-03 | **Given.** Fixed point → throat: D 36.93 mm (today's eye 19.43, so +17.50); E 37.48 (+18.05). Nut → throat on the 30 mm row: D 267.48, E 264.55 (`geometry.*.primary.pitch_length_nut_to_throat_mm`). The twin's Lp (to the fixed point) and every solved number are unchanged: a diff of the regenerated metrics against rework 2 differs only in runtimes, the corrected wording and the new fields. |
| What the rework needs 4: request CAD-1796146663 | Closed by SUP (20:20). The answer is in CAD-02's snapshot: H1 is the cable eye's post, H2 the primary eye's post. The doc says so. |
| O1 a new cable is implied | Stated plainly in doc §5. Today's cable eye throat is 14.0 from H1; D needs ≤ 12.05, so Gabriel makes a new cable. |
| O2 E widened at E 40: 608 N at the rear stop | Kept in every E row (doc §1 widened table, §5, and `widened.E.at_E["40.0"].over_600_at_rear_stop`). |
| O3 grep the snapshots before a request | Taken. H1 and H2 are now read from `data/cad_snapshots/2026-12-01_asbuilt.json` and checked by a test. |
| O4 the primary lobe round H1 | Still not checked (listed). |

**Code.**
- `cam_variants.solve` records `primary_states` (the primary's free span in the cam frame) and `Tp_ov_max_N`.
- `cam_report` adds:
  - `primary_post`, `_post_layout`, `_post_checks` and `post_load`;
  - the constants `PRIMARY_R10` (CAD-11), `PRIMARY_EYE` and `TODAY_PRIMARY_TAIL` (CAD-02);
  - `eye_segs` from `cable_anchor_on_boss`;
  - `Tp_full_N` and `Tp_rear_stop_N` in the widened rows;
  - `anchor_ok`, which now also needs the post to pass.

**Tests**, 4 new:
- `test_cad02_primary_end_eye_is_on_h2_and_leaves_r10`;
- `test_post_layout_is_todays_eye_on_a_tangent_tail_and_a_filleted_lug`;
- `test_primary_post_leaves_h2_and_places_a_post_that_passes_every_check`;
- `test_post_load_hand_formula`.

Mutation: with `cam_report._rays_pts_dist` patched to return 99 (free spans ignored), the placement test fails.

**Part sanity of the moved post (my own audit, E–G).**
- **Thin wall.** From the Ø6.97 hole to the groove bottom R4.95 is 1.46 mm, under the 2.0 mm trigger. It is today's Cut-Revolve1 wall, copied unchanged: the stress there is 7.6 / 15.6 MPa at 302 N, and 1.5 × the load stays under 25 MPa.
- **Free strength left unused.** CAD-02 shows nothing passing through the hole; the eye goes round the boss. So at the new post the hole can probably be left out or made smaller, which gives a solid R4.95 core. I kept it so that the feature is a straight copy. This is a choice for the CAD attempt.
- **Along z.** The tail and legs run at z_part 0.6–3.6, over the lug, whose top is +0.3. That 0.3 mm gap is today's gap between the H2 eye and today's cable lobe.
- **Margins.** The search places the post at the largest smallest margin available, not at the limit. That margin is 0.37 mm for D, which is thin but real. E's 0.14 mm is thinner: one more reason D is the pick.

**Convergence of the post.** Not rerun at k = 2 and 4. The placement depends only on the solved leaving points and directions, which move ≤ 2e-5 mm between k = 1 and 4 (the brace x column above). The smallest margins, 0.37 / 0.14 mm, are 4 orders larger than that.

## Rework 2 (audit STR-14.2), as answered then

The H2 entry below ("assumed removed", request to CAD) is superseded by rework 3.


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
  - the cable's end eye on today's Cut-Revolve2 boss (H1), unchanged;
  - the primary's end eye unchanged, on today's Cut-Revolve1 boss moved from H2 to (13.4618, 10.5778) (D), on a pillar and lug of the disc. The cord leaves R10 at −5.15° and runs a 22.12 mm tail (rework 3).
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
1. The two cross-layer bosses H1 and H2 were not in the twin or in any doc. They now are, with what each carries (CAD-02) and what holds each one (doc §3).
2. Neither cord uses its dead-end groove past the first arc. Today's primary leaves R10 for H2, and the cable goes to H1. The groove beyond (line, R4, R7.5 axle hub) carries no cord on today's part. The doc says so instead of calling it the termination.
3. Rework 2's knot-in-pocket reading is withdrawn: CAD-02 shows eyes on posts.

**Noticed, for other lanes:**
1. Cable tension rises with these cams: D 502 N at 30 mm and 651 N widened (745 N at E 40), against 356 N today. The H1 boss's root, the primary lobe round H1, the CableKnob post and the Tensioner ear carry it.
2. Gabriel needs a new cable (eye throat ≤ 12.05 mm from H1 for D, against 14.0 today) and a primary 17.50 mm longer to the eye.

## Acceptance

Generator: `PY -m px2_twin.sims.string_opt.cam_variants report --procs 4` (259 s on WINDER).

| Line | Status | Number | Command |
|---|---|---|---|
| 1. Proposal, geometry in the twin; the frozen cam stays the baseline; no preset or baseline edited | PASS | `git diff origin/main --stat -- data/` is empty. Cams enter only through `cam_polylines` (default None; bit-identical test) | `git diff origin/main --stat -- data/`; `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k bit_identical` |
| 2. ≥ 2 variants against today's cam on the CAD string: energy, peak at the nut, fill, strain (0.77), hand at the ArmSpacer (120), 25 and 30 mm, labelled | PASS | **2 variants that pass on the part, D and E**, plus A and C shown and rejected. All against today's cam and today's build, at 25 and 30 mm, E 30/35/40 (doc §1). CAD string: STR-11, kink y 3.5236. Strain 0.770 % at full draw on every sized row. Hand on the hooks: D and E 65.0–108.2 N over E 30–40; all ≤ 120 N | metrics `rows[]`: `E_scaled`, `hand_N`, `hooks_8.1`, `latched_N`, `strain_total_full`, `anchor_ok` |
| 3. Machinable 2D geometry (lines and arcs, groove ends, axle) in frame B, ready for CAD; CAD-11's groove ends cited | PASS | Doc §3, for D and E, in the cam frame: the arc, fixed point, groove end, the cable's lead and its anchor (today's H1 boss); **the primary's end eye on the moved Cut-Revolve1 post, with the tail, the eye legs and the lug (two lines, a fillet R1.5 and the pillar arc)**; walls and clearances. Also the transform to B, axle_B and φ at brace and full draw, and the fixed point, boss centre and post centre in B. Both cords end on a post the part holds through the whole rotation (D smallest margin 0.37 mm, E 0.14). CAD-11 cited: section 3.0 × 1.5; primary groove end at 108.264 (D 12.9 mm inside, on the R8 hub); the dead end's R10 to 27.492° (the cord leaves it at −5.15°); the cable R28 / R5 / dead end replaced; Cut-Revolve1/2 | metrics `geometry.{D,E}.cable`, `geometry.{D,E}.primary.end_eye_post`; `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k "post or cad02"` |
| 4. No threshold or test edited; full suite green | PASS | **Full suite on WINDER at 7f6444c** (the last code and doc commit; only this report changed after it), `PY -m pytest -q -p no:warnings -p no:cacheprovider`: exit code 0, **538 passed** (523 + 4 rework-3 tests + tests merged from main), no F, E, s or x. It ran 21:55–22:29 with other lanes on the PC. No limit, preset, check or existing test changed. `git diff bc2acb5 -- px2_twin/sims/string_opt/test_cam_variants.py` adds lines only. The new rules (post placement in `anchor_ok`) only reject. Log: `C:\PX2work\run\STR.scratch\r3\fullsuite.log` | `git diff f77a0d4 --stat` (8 files, all in this lane; the other changes since bc2acb5 came with the merge of main); `git diff bc2acb5 -- px2_twin/sims/string_opt/test_cam_variants.py \| grep "^-[^-]"` (empty) |
| 5. SUP 14:55: (a) 0.77 % at full draw, rear-stop strain beside, nothing re-sized to it; (b) hand = cocking value on the hooks (STR-12 not merged: curve named); widened rows sized to the first of 517 N / 120 N at E 35, with the binding cap at E 30/35/40; (c) stack widening beyond ~4.5 mm stated and labelled | PASS | (a) Rear-stop strain 0.820 % (D) and 0.823 % (E) beside each row. (b) Hand on the hooks, y 10.0 [8.1], whole travel. The curve is named in the doc and the JSON note. Widened: hand binds at all three E. At E 35 the peak is 434 (D) and 452 (E) N. (c) Every row ≥ 30 mm carries "OUTSIDE his allowance": 30 mm +5.0 (0.5 over), D widened +13.4, E +12.5 | metrics `widened.*.{binds, at_E, stack}`, `rows[].stack` |
| 6. SUP 20:20: H2 is the primary eye's post; keep it and route the cable clear, or move the post to a stated, supported point and re-solve the primary path; E's 600 N overrun at E 40 kept on every E row; grep the snapshots before a request; no threshold or test edited | PASS | Moved: D (13.4618, 10.5778), E (12.9393, 11.1682), each on a cable-layer pillar and lug that clear the free cable by 1.39 / 1.15 mm (≥ 1.0, the doc's margin). Load 301.9 / 319.0 N at worst (hand formula, `assumed`). The primary path is re-solved to it: R10 leave −5.15° / −4.20°, tail 22.12 / 22.50, length to the throat +17.50 / +18.05 mm. The dead end to the axle hub is not used. E's 608 N at the rear stop (E 40, widened) is in the doc §1 table and in §5. The new rules only reject. Existing test lines are unchanged | `git diff bc2acb5 -- px2_twin/sims/string_opt/test_cam_variants.py \| grep "^-[^-]"` (empty); metrics `geometry.*.primary.end_eye_post.checks` |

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
- **H1 and H2 carry the cable's and the primary's end eyes**: CAD-02's Load string sketches, read in the cam frame. The Preload strings were not read.
- **The moved primary post** is today's Cut-Revolve1 feature and today's eye (throat 12.0, legs 10.119). Its pillar is R6.45 through the cable layer (z_part −4.0 to +0.3, from the mesh). Its lug edge is laid out for 1.5 mm from the last free cable and checked against 1.0. The fillet is R1.5. All `assumed` design values.
- **Clearance minimum 1.0 mm** (cord surface to part, or cord to cord) and 2.1 mm air gaps, the doc's existing values (`assumed`).
- **6061-T6**, yield 276 MPa: the CAD's material assignment, not confirmed (`assumed`). Post and lug stresses are hand formulas.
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

- **The moved post in FE**, and whether the primary lobe round H1 takes the higher cable load. Only hand formulas were run.
- **The eye's fit at the new post.** It is today's eye on today's boss. Nobody has checked by hand that it can be slipped on with the lug beside the pillar, though the lug sits only at the cable layer's z.
- **A plan drawing of D's new cam** (a figure). The geometry is given as tables and JSON only.
- **Convergence of the post placement at k = 2 and 4**: reasoned from the leaving points (≤ 2e-5 mm), not rerun.
- **Cam stress, beyond the boss-root hand formula.** Not checked: the primary lobe round H1 under 500–745 N of cable, the disc flange under the groove, and the M3 clamp screws. Cam mass and inertia were not computed.
- **The eye.** Its make (served or spliced, bury length) and its fit over the boss flange were not checked. Only the geometric envelope is given.
- **The cable from the cam to the post.** Not checked: its wrap on the post, its clearance to the Tensioner and riser, and the CableKnob and Tensioner ear at the higher tension.
- **The return path** for a brace 3.4–4.6 mm behind the seat (STR-03 (b)). The stow plate was not checked against today's PlateSliderV3 in SolidWorks.
- **Not run:** the −y side (CAD-11: mirror, identical), the two-support limb root (STR-10), the nut kink on CAD-11's read, 6 mm limbs, rising or eccentric cable laws, and the Preload strings.
- **The hand force over the over-travel** uses carriage_statics' point solver, not STR-12's engine code. It matches STR-12's case to 0.005 N.
- **The string-length table around the pick** belongs to STR-03.

## For the next lane

- **CAD (step 2).** The geometry is in `docs/strings/cam_proposal.md` §3 and in metrics `geometry.D` (and E).
  1. Re-cut the cable layer to the R11 disc, grooved from (−10.8933, 1.5283) to (10.6184, −2.8723) CCW, with the primary post's pillar and lug (doc §3). Keep the H1 boss as it is.
  2. Move Cut-Revolve1 (boss, groove, Ø6.97 hole) from H2 to (13.4618, 10.5778). Remove the old boss with the cable lobe under it.
  3. Re-draw the Load primary's end: leave R10 at −5.15°, tail 22.12 to the throat, today's eye.
  4. Leave the primary track as it is.

  Then check the boss root and the primary lobe round H1 at 500–745 N, the moved post at up to 302 N, the cable to the post, and the catch in the assembly.
- **STR-03.**
  - At 0.77 %, no build at 25 or 30 mm reaches 16.9 J stored (11 J at the bolt at 65 %).
  - Widened, D gives 19.80 J at 38.35 mm (+13.4 mm of stack, outside the allowance). Gabriel decides that with the pick.
  - Use the hook-held hand force.
- **API:**
  - `cam_report.cable_anchor_on_boss(R, a_lead, s_lo, s_hi, s_end_max, states)`;
  - `cam_report.H1_BOSS`, `cam_report.H2_BOSS`;
  - `cam_report.primary_post(R, cable_states, primary_states, eye_segs, a_end)`, `cam_report.post_load(F, post)`;
  - `cam_variants.solve(spec, ...)` with `spec = dict(kind="variant", s_p=1.0, h_s=11, h_e=11, lead_from=-240)`;
  - `cam_variants.hand_on_hooks(...)`.

No package installed. PC: WINDER, shared with other lanes. 4 worker processes for the generator and the convergence runs. No hang or slow tool.

