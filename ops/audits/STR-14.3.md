# Audit STR-14 #3 — REWORK

Branch `task/STR-14`, commit `bc2acb55837d6cedaa6280e9e8810b47d4818e51` (base `80514adbc180`). Rework-2 changes reviewed with `git diff 7386e40 HEAD`; 7386e40 is the builder's merge of main. Auditor AUD-W2 on WINDER, 2026-12-01. Re-audit after STR-14.1 (AUD-M2) and STR-14.2 (AUD-W2).

Provenance of every number below:
- Forces, energies, tensions and hand forces are `simulated`: draw_force 1.3.0 and carriage_statics on this branch, E 35 GPa `assumed`.
- Geometry comes from the CAD:
  - the CAD-02 string-sketch read `data/cad_snapshots/2026-12-01_asbuilt.json` (key `strings`, on this branch and on main);
  - the export pack `data/cad_exports/2026-11-30_v1` (`transforms.json`, LeftCam mesh);
  - CAD-11's cam read (`docs/cad/cam_grooves_hooks.md`, `data/cad_snapshots/2026-12-01_cam_grooves_hooks.json`).
- Nothing is measured.

Conventions:
- `PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. Commands run from the repository root.
- Coordinates are in the cam frame: LeftCam part x-y, origin on the axle. B = p_part @ R + T with LeftCam-1's Load transform.
- My scripts are in `C:\PX2work\run\AUD-W2.scratch\r3\s\`.

## What it has to do (A.1, my words)

Each cam is a rigid two-layer pulley on the limb-tip axle:
- the primary layer pays string off to the nut;
- the cable layer takes cable up from the CableKnob post.

A fatter draw curve comes from reshaping the cable-to-primary lever history. The proposal must show at least two variants against today's cam on the CAD string. Each variant must:
- be judged at 0.77 % at full draw, with the rear-stop strain beside it;
- hold 517 N at the nut, and 120 N at the ArmSpacer with the string on the hooks;
- be taut at brace, and brace behind the frozen catch seat (x −38.01);
- be given as lines and arcs in frame B, ready for a CAD attempt.

"Ready for a CAD attempt" means **both cords still have an anchor on the part**. Each end eye needs a post it can be slipped onto, and the part must hold that post with the cord's tension on it, through the whole rotation. Nothing else may run through the cord or the post.

## Assumptions: mine vs the builder's

| Item | Primary source | Builder | Match |
|---|---|---|---|
| Cable anchor | CAD-02 string read, `strings.Load.secondary.sketch["Sketch2 (cam plane, z 21.1689)"]`: construction lines of 8.000 + 6.000 from B(−91.682, 43.061) = **H1** to the eye's throat. The two 11.489 legs wrap an R8 pitch about H1. Cam frame: throat (−7.714, 7.338), 14.0 from H1 | the cable eye goes over the H1 boss (Cut-Revolve2) | **yes** |
| **Primary anchor** | CAD-02 string read, `strings.Load.primary.sketch.Sketch2`. The cord leaves the R10 arc at (9.847, −25.899), at −19.8° about (0.4394, −22.5068). A 7.176 tail runs to the eye's throat (fork) at (12.281, −19.148). Construction lines of 5.550 + **6.450** end at (16.3512, −7.8594), **0.0004 mm from H2**. The two 10.119 legs are the tangents to an R6.45 circle about H2 (√(12.0² − 6.45²) = 10.119). R6.45 is Cut-Revolve1's pitch (bottom R4.95 + 1.5). **The primary string's end eye is on the H2 boss** | "purpose unknown"; H2 is "assumed removed"; the primary "dead end" (R10 → line 9.386 → R4 → R7.5 axle hub) is "unchanged" and is taken as where the cord ends | **no** (F1) |
| Primary dead-end groove | CAD-11: the groove continues past the fixed point to the axle hub. CAD-02: today's Load cord does not follow it past −19.8° on R10. It leaves the R10 groove 47° before the groove's line starts at 27.5° | "the primary dead-end cord runs in [the 3.9 mm gap beside H2]" | **no** (F1) |
| H1/H2 bosses, holes, supports | Mesh: H1 boss on the cable layer, hanging from the primary lobe. H2 boss on the primary layer, standing on the cable lobe. Both holes Ø6.97 | same | yes |
| Catch, stow path, hook-held hand, 0.77 % at full draw, E, stack allowance | as in audit STR-14.2 | same | yes |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **D and E remove the primary string's anchor.** In the CAD, the H2 boss (Cut-Revolve1) is the post that carries the **primary** string's end eye. The proposal "assumes removed" H2 in both variants, so the primary string has no termination. The doc says the primary track "and its dead end" are unchanged and that "the primary dead-end cord" runs beside H2. Today's Load primary does not use that dead end: it leaves R10 for the H2 eye. Both variants are therefore not ready for a CAD attempt (acceptance line 3, "groove ends"). This is the same defect class as STR-14.1 F3 (cords that are anchored) and STR-14.2 F1 (anchors placed against the real part). The builder states the condition themselves (doc §3: "If CAD says H2 carries a cord, it must move … Until then, D and E are not ready on that point"). The answer is already in the repository, on this branch, in CAD-02's string read. It did not need a request. The doc's own reasoning shows the post cannot simply stay. Today its only support is the cable lobe, and the free cable of every concentric circle sweeps that spot (D 0.002 mm, E 0.023 mm from H2's centre). The eye is slipped on from the primary face, so the post cannot be joined to the primary lobe at the primary layer's z. Above it there is only the 0.6 mm cam face flange and a 0.4 mm gap to the ExtLimbClamp. | Primary eye: throat (12.281, −19.148), **12.0002** from H2; construction end **(16.3512, −7.8594)**, 0.0004 from H2 (16.351, −7.859); radius **6.450** = Cut-Revolve1 pitch. Cable eye, for comparison: 8.000 about H1, throat 14.0 from H1. Load on the post: primary tension at full draw **179.8 N (D)** and **192.2 N (E)**, at 30 mm and E 35 (metrics `rows[].Tp_full_N`). Rows widened to the hand cap carry more. Free cable to H2's centre: D 0.002, E 0.023 mm (metrics `geometry.{D,E}.cable.checks`) | `PY C:\PX2work\run\AUD-W2.scratch\r3\s\eyes.py` (Appendix). One line: `PY -c "import json,numpy as np; s=json.load(open('data/cad_snapshots/2026-12-01_asbuilt.json'))['strings']['Load']['primary']['sketch']['Sketch2']['lines']; v=json.load(open('data/cad_exports/2026-11-30_v1/transforms.json'))['components']['A. Cam-1/LeftCam-1']['Load']; R=np.array(v['R_rowvec']).reshape(3,3); T=np.array(v['T_mm']); b=s[5]['p1_B']; print(s[5]['length'], np.linalg.solve(R.T,[b[0],b[1],T[2]]-T)[:2])"` → `6.45 [16.3512 -7.8594]` |

What the rework needs:
1. Give D and E a primary termination that exists on the re-cut part:
   - **either** a post for the primary eye, placed where the free cable never sweeps and held by material that stays (state what holds it, its wall, and the 180–190 N at 30 mm, more widened);
   - **or** a different termination (for example a knot in a pocket at the end of the existing dead-end groove), drawn and checked like the cable anchor.
2. Say which one it is in doc §3, in `geometry.{D,E}.primary`, and in the "For the CAD attempt" list. Correct the wording on the "dead end" and the "dead-end cord".
3. If the primary tail or eye path changes, give the primary's built length to the eye for STR-03, as is done for the cable.
4. Withdraw or answer request `CAD-1796146663` with the CAD-02 reading: H1 = cable eye post, H2 = primary eye post.

## Earlier findings

STR-14.2:

| # | Status | Evidence |
|---|---|---|
| F1 (a) wrong anchor reference | **Fixed.** | H1 = (−8.1149, 21.3320), H2 = (16.351, −7.859) in `cam_report.H1_BOSS/H2_BOSS`, matching CAD-11 and the mesh |
| F1 (b) holes through the new cable layer | **Fixed for H1; H2 gives F1 above.** | H1 is kept as the cable post. H1 hole to groove bottom is 3.013 mm, as today. H2's removal is what breaks the primary anchor |
| F1 (c) anchor construction not buildable | **Fixed.** | The eye goes over today's free boss, open on the cable face. The boss-to-disc air gap is D 3.823 and E 2.823 mm (= 22.823 − 8 − R). The eye throat is bounded at ≤ 12.05 / 10.65 mm from H1, with the legs 1.0 mm off the rim. Free cable to the eye: 16.66 / 18.98 mm. A and C are correctly rejected (−2.18 and 1.82 mm). Test `test_anchor_on_boss_rejects_circles_that_reach_todays_h1_boss` |
| F2 30 mm labels | **Fixed.** | Every 30 mm row reads "OUTSIDE his allowance: +5.0 mm per limb against ~4.5 (0.5 mm over)". §1 says it in place. Test `test_thirty_mm_stack_is_labelled_outside_the_allowance` |

STR-14.1:
- F1 to F4 stay fixed, as recorded in STR-14.2.
- The catch sweep regenerates: D 7.779 mm, E 6.608 mm, 0 hits; B 0 mm with 6 hits.
- The `cam_polylines` mutation test was unchanged in rework 2. Its source lines are unchanged (only added lines in the test diff).

## Out-of-scope observations (do not change the verdict)

- **O1. A new cable is implied.** Today's cable eye has its throat 14.0 mm from H1 (CAD-02 Sketch2). D needs ≤ 12.05 and E ≤ 10.65, so today's cable cannot be reused as made. The doc gives the bound as the string maker's. It should be stated plainly in the handoff.
- **O2. E widened, at E 40, is 608 N at the rear stop,** over the 600 N overload the trigger group is sized for (`widened.E.at_E["40.0"].over_600_at_rear_stop` = true). D is 576 N. The doc reports it, E is not the pick, and every widened row is outside the stack allowance. It must be carried along if E is ever chosen.
- **O3. Process.** The answer to the builder's request was in a merged CAD-02 snapshot. A grep of the repository for the H2 coordinates in frame B (−58.66, 62.04) finds it. Before filing a request about a part feature, the lanes should look in `data/cad_snapshots/*` string reads.
- **O4.** The boss-root stress of H1 (4.0 MPa bending, 4.6 MPa shear at 745 N) is a hand formula. I recomputed it: annulus R8 / r 3.485 gives A = 162.9 mm², I = 3 102 mm⁴, M = 745 × 2.1 N·mm. It is labelled `assumed`. The primary lobe round H1 was not checked by anyone.

## Checked and fine

- **Reproduction (C).** `PY -m px2_twin.sims.string_opt.cam_variants report --procs 4`, run on a `git archive HEAD` copy in `C:\PX2work\run\AUD-W2.scratch\r3\src`. Compared with the committed `docs/strings/cam_proposal_metrics.json`: **29,698 values, 15 differences, all of them `rows[].runtime_s`.** Script `r3\s\cmp.py`.
- **Convergence (D).** I reran E myself, k = 1 and 4 (`cam_report._conv_job(('E', k))`):

  | Quantity | k = 1 | k = 4 |
  |---|---|---|
  | peak | 356.45657 N | 356.45668 N |
  | ΔU | 15.44337 J | 15.44303 J |
  | brace Tp | 28.16072 N | 28.16071 N |
  | hand | 94.68153 N | 94.68118 N |
  | rear stop | 419.94526 N | 419.94533 N |

  This is identical to the builder's table. The directions are mixed. D was checked in STR-14.2 and is unchanged.
- **Gaming (F).**
  - `git diff 7386e40 HEAD --stat` touches only `cam_report.py`, `test_cam_variants.py`, the generated docs and the report.
  - The test diff adds lines only.
  - The core, test and data changes in `git diff 2851367 HEAD` all come from the merge of main (7386e40^2).
  - No threshold, preset or snapshot was changed. The new `anchor_ok` only rejects.
- **Cable anchor arithmetic.**
  - The lead is tangent at the fixed point and aims at H1, with a miss of 0.0 (test).
  - The lead is 19.998 mm (D) and 19.414 mm (E).
  - The air gaps match 22.823 − 8 − R.
- **Margins** are unchanged from STR-14.2: D's brace Tp is 27.5 N at E 30 against 10, its catch margin is 4.63 mm against 1.0, and its rotation is 104.1° against 120°.
- **Task tests.** `PY -m pytest -q -p no:cacheprovider px2_twin/sims/string_opt/test_cam_variants.py`: 13 passed.
- **Full suite**: see below.
- **Provenance (H).** Everything is `simulated` or `assumed`. Nothing is called validated. The boss stress is labelled `assumed`.

- **Full suite** on WINDER at bc2acb5, `PY -m pytest -q -p no:warnings -p no:cacheprovider`: exit code 0, **523 tests, all passed** (523 dots, no F, E, s or x), matching the builder's 523. Log: `C:\PX2work
un\AUD-W2.scratch
3ullsuite.log`. It ran alongside the generator and convergence reruns; nothing abnormally slow. Acceptance line 4 holds.

## Not checked, and why

- **SolidWorks.** Not a CAD task, and there is no lock on WINDER. H2's role is read from CAD-02's string sketch read (sketch geometry, not the live model). The Preload strings' eyes were not read.
- **Where a new primary post could go.** This is the builder's job. I did not search for a place on the part.
- **Cam stress** (H1 boss in FE, the primary lobe round H1, the bore wall), cam mass and the M3 screws. Not in the acceptance. Not run by the builder or by me.
- **Cable from cam to post, the Tensioner and CableKnob at 500–745 N.** Not run.
- **The return path** (STR-03 (b)), and the plate sweep against today's PlateSliderV3. Only the 2026-11-29 outline was used.
- **Convergence of the widened rows, and of D in this round.** D was checked in STR-14.2, and its numbers here are bit-identical to the regenerated metrics.
- **The −y cam.** CAD-11 says it is a mirror. Not inspected.

## Appendix — `r3\s\eyes.py`

```python
# Where do the CAD Load strings' end eyes sit on LeftCam? (cam frame = LeftCam part x-y)
import json, math, numpy as np
snap = json.load(open('data/cad_snapshots/2026-12-01_asbuilt.json'))['strings']['Load']
tr = json.load(open('data/cad_exports/2026-11-30_v1/transforms.json'))['components']
v = tr['A. Cam-1/LeftCam-1']['Load']; R = np.array(v['R_rowvec']).reshape(3, 3); T = np.array(v['T_mm'])
toC = lambda b: np.linalg.solve(R.T, np.array([b[0], b[1], T[2]]) - T)[:2]
H = {'H1': (-8.1149, 21.3320), 'H2': (16.351, -7.859)}
for name, sk in (('primary', snap['primary']['sketch']['Sketch2']), ('cable', snap['secondary']['sketch']['Sketch2 (cam plane, z 21.1689)'])):
    for l in sk['lines']:
        if l['construction'] and l['length'] < 9:
            for key in ('p0_B', 'p1_B'):
                c = toC(l[key]); d = {h: round(math.dist(c, p), 4) for h, p in H.items()}
                print(f"{name:8s} construction line {l['length']:6.3f} {key} cam {np.round(c,4)} dist {d}")
    for l in [l for l in sk['lines'] if not l['construction']]:
        print(f"{name:8s} solid line {l['length']:8.4f} cam {np.round(toC(l['p0_B']),3)} -> {np.round(toC(l['p1_B']),3)}")
```

Output (relevant lines):
```
primary  construction line  5.550 p0_B cam [ 12.2808 -19.1479] dist {'H1': 45.3278, 'H2': 12.0002}
primary  construction line  6.450 p1_B cam [16.3512 -7.8594] dist {'H1': 38.0884, 'H2': 0.0004}
primary  solid line   7.1764 cam [  9.847 -25.899] -> [ 12.281 -19.148]
primary  solid line  10.1192 cam [ 12.281 -19.148] -> [10.059 -9.276]
primary  solid line  10.1192 cam [ 12.281 -19.148] -> [ 20.292 -12.966]
cable    construction line  8.000 p0_B cam [-8.1149 21.332 ] dist {'H1': 0.0, 'H2': 38.088}
cable    construction line  6.000 p1_B cam [-7.7136  7.3377] dist {'H1': 14.0, 'H2': 28.4613}
```
