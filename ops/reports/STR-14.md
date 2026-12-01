# STR-14 Cam redesign proposal: a fatter draw curve under the same peak force (geometry in the twin first)
Branch `task/STR-14`, 6 commits plus this report, 2026-12-01, WINDER. First submission.

Every force, energy, strain and hand force is `simulated` (draw_force 1.3.0, the whole system at every position). E is `assumed` (35 GPa, 30–40); forces and energies scale exactly with E. Also `assumed`: the grip at R 216.77, the 120° rotation limit, the 65 % bolt efficiency, and the 10 N brace margin. The primary track is CAD-11's unaudited read. Nothing is measured.

## Result

- **`draw_force` 1.3.0** takes a `cam_polylines` argument: pitch curves that replace the snapshot's cam. The default (None) is bit-identical; a test compares the full output dump.
- **`string_opt/cam_variants.py`** builds the cams and solves them:
  - CAD-11's primary track (R33, flat, R6 to 132.079°, tangent straight, R8 hub), scalable by s_p about the axle;
  - a cable track built as a tangent-arc chain from a lever-arm law h(normal angle);
  - strain sizing to 0.77 % and the validity rules.
- **`cam_report.py`** gives the variants at 25 and 30 mm with hand force, plus machinable geometry.
- **Doc:** `docs/strings/cam_proposal.md`. Data: `cam_proposal_metrics.json`, plus `cam_proposal_search{,2,3}.json` for the 210 cams searched.

Headline (E 35, 0.77 % full-draw strain, bending + membrane):

| Cam | Limbs | Peak N | ΔU J | Fill | Hand N | Brace Tp / Ts N |
|---|---|---|---|---|---|---|
| Today's build (1.0 %, reference) | 20 | 511.8 | 19.83 | 0.266 | 113.4 | 20.7 / 27.7 |
| Today's cam at 0.77 % | 30 | 507.3 | 15.94 | 0.222 | 106.0 | **−9.8 / −13.5, slack** |
| **A**: today's primary, cable R17 circle on the axle | 30 | 428.1 | 15.97 | 0.265 | 97.1 | 11.7 / 20.8 |
| **B**: primary ×1.3, cable R13 circle | 30 | 325.4 | 15.45 | 0.311 | 82.0 | 25.0 / 76.6 |

The finding:
- **At 0.77 % the limbs cap the stored energy at about 16 J with four 30 × 5 limbs, whatever the cam.** η stays 0.45–0.46.
- **With today's cam, 0.77 % is not buildable.** All 3 string splits searched are slack at brace, and STR-02 found the same.
- **The cam buys two things.** It gives taut strings at 0.77 %, and a fill of 0.265–0.311 against 0.222. A fatter fill means a lower peak, which turns into energy only with more limb:
  - A needs 35.8 mm limbs for 517 N, giving 19.3 J (12.5 J at the bolt, `assumed` 65 %);
  - B needs 46.5 mm limbs, giving 24.5 J (15.9 J at the bolt).
- **41 J is out of reach:** it needs fill 0.545 and about 2.6 times the limb capacity.

**Why only the cable track matters** (new, from the solve): over the draw, the primary leaves the R6 corner between 152.8° and 178.4° and returns on itself (171 → 153 → 178°). So the primary lever cannot differ between early and late draw. The cable normal sweeps monotonically from −48.8° to +20.6°.

**Why let-off-type laws fail.** Falling cable-lever laws (h 25–37 → 9–21) are all slack at 0.77 %: they take up too much cable. Only low constant levers (h 13–17) are taut. Fill then rises as h/dp falls, from 0.280 to 0.331 at the edge of pass 3 (s_p 1.6, h 13). That trend ends at the cam envelope, which is not checked.

**Noticed:**
1. **The twin's primary track past 132.079° is not the part** (CAD-11). Variant A runs on CAD-11's straight and R8 hub, so it uses the real track.
2. **The rear-stop strain is 0.82–0.85 % when the full draw is sized to 0.77 %.** Which state the 0.77 % governs is for STR-03.

## Acceptance

`PY` = `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`.

| Line | Status | Number | Command |
|---|---|---|---|
| 1. Proposal, geometry in the twin; frozen cam stays baseline; no preset or baseline edited | PASS | `git diff origin/main --stat -- data/` is empty. The cams enter only through `cam_polylines` (default None, bit-identical) | `PY -m pytest -q px2_twin/sims/string_opt/test_cam_variants.py -k bit_identical` |
| 2. At least 2 variants against today's cam on the CAD string: energy, peak, fill, strain (0.77), hand at ArmSpacer (120), 25 and 30 mm, labelled | PASS | Doc §1: 7 rows at E 30 / 35 / 40. Today's cam on the CAD string (length_kink_y 3.5236) is shown at 1.0 % (build) and at 0.77 % (slack). Strain 0.770 on every sized row. Hand 57.7–121.2 N; the only row over 120 is today's cam at 30 mm, E 40 (121.2) | `PY -m px2_twin.sims.string_opt.cam_variants report` (about 1 min, 7 processes) |
| 3. Each variant as machinable 2D geometry (lines and arcs, groove ends, axle) in frame B; what CAD-11's groove ends constrain | PASS | Doc §3: segment tables in the cam frame, fixed points, groove ends, guided lengths, axle bore unchanged, transform to B with the solved axle_B and φ at brace and full draw. CAD-11 cited: section 3.0 × 1.5 so pitch = outline; primary groove to 108.264 mm (A runs on its straight and hub, 18.6 mm margin); cable R28/R5 replaced; the cable-layer R8 hub groove must be cleared (CAD check) | `docs/strings/cam_proposal_metrics.json` → `geometry` |
| 4. No threshold or test edited; full suite green | PASS (see last line) | `git diff origin/main --stat` touches only draw_force/sim.py (argument + docstring + version), new string_opt files, docs, report | `PY -m pytest -q` |

## Assumptions
- E 35 GPa (30–40): `assumed`.
- Limb sections: stadium 25 × 5 and 30 × 5, unripped stock: `assumed` (the stock geometry).
- Grip R 216.77 on the ArmSpacer and friction from preset `asbuilt_2026_12_01`: `assumed`. Hand force from carriage_statics: `simulated`.
- Rotation limit 120° (`assumed`, lane brief). Bolt efficiency 65 % (`assumed`, North Star).
- Brace margin Tp, Ts ≥ 10 N at E 30: chosen here (`assumed`). The twin's check is > 0.
- Cable anchor at the CAD knob B(−188.187, 27.677), unchanged.
- Snapshot 2026-11-29_baseline: limb clamp, free length, poses.
- Primary track: CAD-11, unaudited.
- Cable track: designed here.

## Alternatives considered

| Family (pass) | Best fill | Taut at 0.77 %? | Pick |
|---|---|---|---|
| Falling cable lever, let-off type, h 25–37 → 9–21, s_p 0.85–1.15 (1, 144 cams) | 0.288 | no, none | no |
| h 17–25 → 9–17, s_p 1.0–1.3 (2, 54 cams) | 0.280 among the taut ones | only constant h 17 | — |
| Constant h 13–17, s_p 1.3–1.6 (3, 9 cams) | 0.331 (s_p 1.6, h 13) | all | **B** = s_p 1.3, h 13: fill 0.311, primary R42.9, inside the searched range |
| Primary unchanged, cable R17 | 0.265 | yes (30 mm) | **A**: the smallest CAD change (one track) |

## What I did not do or check
- **Cam envelope.** Not checked against the limbs, clamps, Tensioner, bearings or the cable-layer R8 hub groove. Fill keeps rising past s_p 1.6; the real limit is that envelope.
- **Catch test.** Not run. The brace moves: stroke 140.9 (A) and 152.6 (B) against 145.8.
- **Cable at the post.** The wrap angle at the post and the cable clearance were not checked. B's cable termination has only 6.6 mm of wrap at brace (extendable on the same circle).
- **Limb variants not solved:** 6 mm thickness, ripped and rectangular sections, the two-support limb root (STR-10), the −y side, the hook inner face, the nut kink on CAD-11's read.
- **No step-halving convergence on the variants.** Conservation |W − ΔU| ≤ 1 mJ holds on every row.
- **Search coverage.** Rising cable-lever laws and non-linear laws were not searched. No figure was drawn.
- **No mutation run** of the new tests.

## For the next lane
- **CAD (step 2):** geometry in `docs/strings/cam_proposal.md` §3 and in `cam_proposal_metrics.json` under `geometry`.
  - A changes only the cable track: an R17 circle about the axle bore.
  - B scales the primary ×1.3 and uses an R13 cable circle.
  - Check the envelope, the R8 hub groove on the cable layer, the cable at the post, and the catch.
- **STR-03 / SUP:**
  - With today's cam, 0.77 % cannot be met with taut strings.
  - No stock-width build (≤ 30 mm) reaches 11 J at the bolt at 0.77 % (best: A at 30 mm, 15.97 J ≈ 10.4 J at the bolt). It needs wider limbs: A at 35.8 mm (12.5 J) or B at 46.5 mm (15.9 J).
  - Gabriel's 2026-12-01 reading says to park this for him rather than relax the strain. I have not parked it: STR-14 is the proposal, and the pick is STR-03's.
- **API:** `SIM.solve_at_string_x(design, cad, xs, length_kink_y=3.5236, cam_polylines=cam_variants.polylines(...))` and `cam_variants.solve(spec, ...)`.

No package installed. PC: Winder shared with other lanes; the runs used up to 8 processes; no hang.

Full suite on the submitted code (commit before the report-only commit; no code changed after), run on WINDER: `PY -m pytest -q -p no:warnings` exit code 0, 391 tests passed, no failure or error.
