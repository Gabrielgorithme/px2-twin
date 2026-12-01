# Audit TRIG-03 #2 — REWORK

Branch `task/TRIG-03`, commit `a96a03c` (base `d5853f2`), 2026-12-01, auditor AUD-W on Winder. Re-audit after
audit #1 (AUD-W2, rework) and Gabriel's option A (request SUP-1796120682, 11:24).

All loads are `simulated` (2D latch twin, TRIG-01 solver). Every stress below, mine and the builder's, is an `assumed` hand calc. Nothing is validated.

Scratch scripts are in `C:\PX2work\run\AUD-W.scratch\`. Run them from the clone root:
- `cd C:\PX2work\wt\AUD-W`
- `set PY=C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`
- `set S=C:\PX2work\run\AUD-W.scratch`

## What it has to do (A.1, my words)

The 7075 nut's catch face is a hardened ground steel insert, now ≥ 1.0 thick (Gabriel, option A). Its face sits 0.15 proud of the nut body face, so the pocket is 0.85 deep below the land.

The sear's Ø3 nose dowel bears on the insert at N_ns 753.9–956.0 N (517 / 600 N, μ 0.05–0.30). It slides along the face under full load:
- creep: inward about 0.015 mm, then outward up to 0.018 mm;
- release: outward about 1.48 mm, to the catch edge, where it rolls off onto the R8 periphery.

Friction (≤ 286.8 N) drags the insert along its length. The insert therefore needs:
- R9c: average bond shear ≤ 10 MPa, both directions, at 517 and 600 N;
- a 7075 wall in each drag direction: inboard, the pocket end; outboard, the 0.35 step under the 0.65 tip;
- R9b ≤ 250 MPa on the real wall flats and under the tip at the end of the slide;
- R11 and R5 kept with the deeper, longer pocket;
- machinable with his tools, within D12 bands;
- nothing new in the dowel's path, and no new stress raiser at a loaded root of the hardened insert.

## Assumptions: mine vs the builder's

| Item | Mine (primary sources) | Builder | Diff |
|---|---|---|---|
| Loads, slides | N_ns 753.9 / 780.4 / 823.8 / 874.9 / 905.7 / 956.0 N; creep in 0.0146–0.0148, out 0.0020–0.0181; release 1.475–1.491 (my reruns) | same | none |
| R9c measure | average shear against lap shear / 3 (brief R9c, review B3) | average; shear-lag peak 11.2–17.7 reported, not a pass condition | none: I accept the lap-shear argument |
| Bond area | flat floors of the generated insert: 4.385 long. The brief's ~0.1 stoned blade edges also reduce the width (y edges, not in 2D) | nominal footprint 4.645 × 6.6 | F4 |
| Nut outline | at the floor depth (1.0 below the face), R8 lies at s 1.224, and the footprint and step run to s 1.445 | "nut's outline does not change", step "never in the dowel's path" | **F1** |
| Support under the tip | build spec: rebate deeper than the step, so no metal under the tip. It rests on 0.02–0.14 of epoxy. Beyond s 1.224 that is a 0.35 ledge with nothing behind it | R9b 181.3 MPa, a solid 45° spread, "as released" | F1, F2 |
| Tolerances | D12 (Gabriel, Gate 0): filed pocket ±0.05; edge breaks 0.05–0.20; blade edges ~0.1 (brief §2.1) | step ±0.02; rebate ±0.01; shoulder breaks ≤ 0.07 | F3 |
| Insert / s_in | ≥ 1.0 hardened ground, tip 0.65, s_in 2.88 (Gabriel) | 1.0 / 0.65 / s_in 3.2 (logged in decisions TRIG 13:24:52, reversible, A kept) | accepted |

## Findings

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| F1 | **The 0.35 step stands outside the R8 periphery, in the nose dowel's path (E: assembly and clearance; G: geometry against what moves through).** The step is cut from the full 1.0-deep insert footprint, which runs to s 1.445 at every depth, but R8 crosses the floor depth at s 1.224. The step's outboard-bottom corner is therefore a 7075 tab beyond the periphery, just CCW of the catch edge, where the dowel rides on cocking and after release. The generator comment says the step is "never in the dowel's path" and that "the nut's outline does not change". The report says the outline is unchanged outside the pocket "(tested)", but the test checks only the face. The report also says the 0.33–0.35 of 7075 under the tip is "as on the released nut". It is not: the released nut has 0.28 / 0.02 at s 1.25 / 1.35, and A2 has 0.349 / 0.349, which is the tab itself, with nothing behind it. That tab is also the only 7075 under the end of the release slide (s 1.345). Also true of variant A. | Tab: 0.0486 mm² beyond R8, out to r **8.175** (0.175 past R8). On the released path the dowel would overlap it by **0.167** (cocking, nut 24.6°). In the sim's own A2 run (μ 0.15) the dowel rides over it, during cocking at nut 18.8–28.5° and after release at nut 20.6–24.2°. The sear is pushed out **1.43° / 1.54°** further (−32.48° against −31.05°), which matches 0.162 mm on the 6.5 sear radius. Capture and release still pass; max_interf 0; min push 26.15° in both. | `%PY% %S%\dowel_path.py %S%\dp.json 0.15` (2 latch runs, 30 s), then `%PY% %S%\protrusion2.py %S%\dp.json` and `%PY% %S%\render_protrusion.py %S%\dp.json %S%\protrusion.png` (render: `%S%\protrusion.png`); 7075 under the tip: `%PY% %S%\probe_geom.py` |
| F2 | **The hardened tip now bends at a sharp ground inside corner, and nothing checks it (E: stress raiser at a loaded root; case law v2/v3).** The build spec grinds the rebate 0.03 deeper than the step, so the 0.65 tip has no metal under it. At the end of the release slide the full N_ns sits 0.9 from the rebate root, carried by the epoxy line (0.02–0.14). The builder's "472–611 MPa if the epoxy alone carried it" is therefore the design state, not a hypothesis. The root is specified as **≤ 0.04** radius, a maximum where fracture needs a minimum. No allowable for insert bending is stated anywhere; R9a's 3000 MPa is a contact allowable. The released 0.65 blade had a smooth section here. | Beam on adhesive foundation, FD (checked against the closed form to 0.01 %), 600 N, end of slide, nominal bending at the rebate root: **156 / 420 / 661 MPa** (lines 0.02/0.02, 0.05/0.08, 0.08/0.14). Kt about 2 (Peterson chart, r/d 0.06), so roughly 840–1320 MPa peak at the mid and worst cases. If the tab beyond R8 does not support: 359 / 730 / 985 MPa nominal. Tip bond lost: cantilever **1851 MPa** nominal. Released blade, same model: 220–406 MPa nominal, no notch. | `%PY% %S%\insert_beam.py`; `%PY% %S%\insert_beam_check.py` (FD check, released comparison); builder's figure: `python docs/trigger_v3/trig03_optA.py` (`tip_bending_if_bond_only`) |
| F3 | **The pass needs tolerance bands narrower than D12, with no decisions-log entry, and they are set at the limit (F: tolerance band changed; tuned).** D12 (Gabriel, Gate 0) gives engraved/filed pockets ±0.05 and edge breaks 0.05–0.20. Brief §2.1 says blade edges are stoned to about 0.1. The build spec sets the step at 0.35 ± 0.02 and the shoulder breaks at ≤ 0.07; the shoulder needs ≤ 0.078. Yet the generator's own feature text offers "ENGRAVE + FILE" for the step. The rebate is 0.38 ± 0.01 in hardened steel. Grinding that needs a surface grinder, which is not in his stated tools; "milled before hardening and stoned after" changes the stock Gabriel chose. The seating margin is **exactly 0.00** at the band corners (0.37 against 0.37). Only the narrowed bands make the shoulder pass and keep the insert off the step. Neither TRIG decision entry (08:46, 13:24) covers them. | All 286.8 N on the shoulder flat (h − 2 breaks): build spec 174–229 MPa. Brief's 0.1 breaks: **290** (h 0.35), **334** (h 0.33). D12: **435** (h 0.30, 0.10 breaks); no flat at 0.15–0.20 breaks. Seating, rebate − step: build spec +0.00…+0.06. Filed step ±0.05: **−0.03**…+0.09, so the insert can land on the step (audit #1 F4 again). | `%PY% %S%\d12_bands.py`; builder's table: `python docs/trigger_v3/trig03_optA.py` (shoulder rows, breaks 0.1 / 0.2) |
| F4 | **A2's reason for being chosen ("bond alone passes, no dependence on the wall model", audit #1 F3) holds only on the nominal footprint.** 9.35 MPa counts the full 4.645 × 6.6 as bond. The generated insert's flat floors are 4.385 long, after its own 0.1 breaks and the shoulder. The brief's ~0.1 stoned long edges take the width to 6.4. With either, R9c at 600 N μ 0.30 rests on the wall share again, as for variant A, which the builder rejected for exactly that. | Bond alone, 600 N μ 0.30: nominal 9.35; generated flat floors **9.91**; with 6.4 width **10.22** (limit 10). Variant A: 10.05 / 10.69 / 11.03. | `%PY% %S%\bond_area.py` |
| F5 | **The handoff geometry and the build spec disagree on seating.** The generated contours (spec JSONs for CAD-05 / TRIG-10) draw rebate = step = 0.35, with the tip seated on the step. The build spec floats it 0.03. The feature text reads "rebate 0.35 deep … ground 0.03 deeper than the milled step", which reads both ways. | Generator: rebate polygon at depth `tb − h` = 0.65, the same as the step top. Note: 0.38 ± 0.01. | `git show HEAD:px2_twin/sims/latch_contact/trigger_v3.py` (lines 313–339); `docs/trigger_v3/trigger_v31_nut_optA2_spec.json` (features) |
| F6 | **Five new committed files are CRLF** (`.gitattributes` is `* -text`; the repo convention is LF; SUP's CORE-29 adds a CRLF test for lane files): the three `trigger_v31_nut_*_spec.json`, `trig03_optA_tables.json` and `ops/reports/TRIG-03.md`. The spec writers use `write_text` without `newline="\n"`, so the output bytes depend on the OS. Minor. | `i/crlf` on 5 of 24 files | `git ls-files --eol docs/trigger_v3/ ops/reports/TRIG-03.md` |

### Earlier findings (audit #1)

| #1 | Status |
|---|---|
| F1 shoulder flat | The count is now right (h − 2 breaks). It passes only with the narrowed bands: **F3**. |
| F2 tip R9b at the end of the slide | Closed under the same model: tip back to 0.65, 181.3 MPa. But under the tip is now epoxy over a tab outside R8: **F1, F2**. |
| F3 wall-stiffness dependence | Claimed closed by bond alone 9.35. Only on the nominal footprint: **F4**. |
| F4 double seat | Addressed by rebate > step, with zero margin at the band corners (**F3**) and not in the contours (**F5**). |
| F5 generator CRLF | Fixed: `trigger_v3.py` is `i/lf` again, a 76-line diff. New CRLF files: **F6**. |

### What would close it (my view; the lane decides)

- **F1.** Clip the step to the periphery (step ∩ disc R_p, then break it), and add a test that the nut outline does not grow beyond the released one outside the pocket. Rerun the latch on the spec and show the dowel's path is unchanged. Clipping also removes the tab under s > 1.22, so do F2 with the clipped support.
- **F2.** Compute the tip-root stress with the real support:
  - the epoxy line;
  - the tab, or no tab;
  - the 7075 under it.

  Then state an allowable for the hardened stock, with a source, static and at about 10⁵ cycles. Specify a minimum root radius. That interacts with the shoulder (F3): a bigger root needs a bigger step-top break. If no root radius and break pass both at h 0.35, the remaining routes depart from Gabriel's h 0.35:
  - seat the tip on metal, solving rocking another way;
  - a thicker insert with h = tb − 0.65.

  Either one is his call, so park it.
- **F3.** Either pass at D12's bands, or log the narrowed bands as a decision. Say which of his machines and what method hold step ±0.02 and rebate ±0.01 in hardened stock, and leave margin at the band corners.
- **F4.** State the bonded area as built. If R9c then depends on the wall share, give a wall model the audit can check, or more length or width.
- **F5, F6.** One seating geometry in the contours and the text; LF.

## Checked and fine

- **Reproduction (C).**
  - `r9c_runs.py` on the A2 and A specs (4 processes, 35 s each) and `r9c_bond.py` reproduce every load, slide and R9c number in the report:
    - breaks 3.358–4.307°;
    - latched N_ns 727.6–922.6;
    - bond alone 8.06 / 9.35 (A2) and 8.66 / 10.05 (A);
    - with walls ≤ 8.65 outward, ≤ 7.95 inward.
  - `trig03_optA.py` (with my runs) and `trig03_optA_spec_and_render.py` regenerate `trig03_optA_tables.json`, both spec JSONs and `trig03_optA_nut.png` **bit-identical**: `git status` clean afterwards.
- **Latch unchanged.** My own A2 and released runs at μ 0.15:
  - captured and released;
  - break 3.757°;
  - min push 26.15°, max_interf 0 in both;
  - nut and sear angles in the pull-away and trigger-pull frames identical within 0.002°.
- **Geometry (own probes).**
  - R11 1.703, the same as released; the pocket is 2.12 from the bore.
  - R5 behind the deep section: ≥ 1.58 to s 0.35 in my probe; builder ≥ 1.53 (limit 1.0).
  - No 7075 lip on the face (0 mm²).
  - Inboard wall 0.85.
  - Generated shoulder flat 0.26 (one 0.1 break; the step corner is sharp in the generator).
  - The land relief is a filed square shoulder, 0.05 past the insert end. It is lightly loaded, and machinable by engrave + file.
- **Gaming (F), apart from F3.**
  - No existing test, threshold or check changed; the diff adds only new files plus the opt-in generator change.
  - The candidate regenerates unchanged (tested).
  - `LIMIT_BOND` 10, `LIMIT_BEAR` 250.
  - s_in 3.2 is set by the bore wall, not by R9c (3.4 → 1.559).
- **s_in 3.2 against Gabriel's 2.88.** Logged with a reason (the Ø2-relief premise behind 2.88 was wrong), reversible, and variant A is kept with full numbers. I accept it.
- **Average against peak bond shear.** The builder's argument holds: the allowable is lap-shear average / 3, and the coupon's own peak/average (3–4) exceeds this joint's (1.2–1.9).
- **Provenance (H).** Loads `simulated`, stresses `assumed`, "validated" used only negatively.
- **Commit identity.** All 10 commits on the branch have author and committer px2-winder@users.noreply.github.com.
- **Tests.** `python -m pytest -q px2_twin/sims/latch_contact`: see the appendix.

## Not checked, and why

- **Full `pytest -q`: not rerun.** Winder load note: one pytest at a time. The builder reports exit 0 on 1feeb37 after about 50 min. I ran the changed package only (appendix).
- **Dynamics of the dowel striking the tab at release (F1).** The sim's "fire" frames are quasi-static, so the impact force on a 0.35 ledge with nothing behind it is not computed. The geometry alone is the finding.
- **No FE.** F2 is a Winkler beam with `assumed` constants, ignoring the 7075 substrate compliance (that ignores the unsafe side) and epoxy yield. Its Kt is a chart reading. The finding stands on the missing check and the specified sharp root, not on a precise number.
- **Third direction.** Dowel tilt of 2–5.6 mrad loading one y end of the tip and the shoulder: not computed. It makes F2 and F3 worse.
- **Tolerance MC on the A2 spec, tilt term, convergence (D).** Not redone; the face and contacts are unchanged and N_ns matches TRIG-01. The F1 sear-angle shift is geometric (0.162 / 6.5 rad), not a step artefact.
- **CAD.** Winder; no SolidWorks; not a CAD task.

## Out of scope (does not change the verdict)

- **Bond normal stress ("never peel"), pre-existing.** The same Winkler model puts the bond in tension over part of the insert's length.
  - Released 0.65 blade: 17–32 MPa, at 517–600 N.
  - A2: 7–24 MPa, over 0.9–2.6 mm.
  - Option A improves it.
  - Nobody has checked the normal direction for any bonded insert: TRIG-09 / TRIG-11 or a new task. `%PY% %S%\insert_beam_check.py`
- **Epoxy compression under the contact, pre-existing.** The 181 MPa R9b spread passes through the bond line. Winkler peaks are 244–451 MPa (released 317–456), against a bulk compressive strength of roughly 70–100 MPa for toughened epoxy (`assumed`).
- **R5 under the tip.** Below 1.0 beyond s ≈ 0.94 on both geometries (TRIG-09).

## Appendix: tests

`python -m pytest -q -p no:cacheprovider px2_twin/sims/latch_contact` on `a96a03c`, Winder:
- 83 tests, 83 passed (no F or E), exit code 0, 9 min 21 s;
- no summary line printed (quiet mode doubled with the project's addopts);
- log: `C:\PX2work\run\AUD-W.scratch\pytest_latch.log`.

This includes `test_trig03.py` and `test_trig03_optA.py`. They pass, and none of them looks at the nut outline beyond R8 (F1), at tip bending (F2), or at D12 bands (F3).
