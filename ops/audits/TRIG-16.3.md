# Audit TRIG-16 #3 — PASS
Branch `task/TRIG-16`, commit 7587889 (base 4f07fab), 2026-12-01, auditor AUD-W on WINDER.

The three findings of audit #2 are fixed: each band where `section(y)` is not the part now says so in the reader
(`exact` False plus a note) and in the doc, with sizes. The new claim that matters, that the true trigger section
for 3.75 < |y| < 5.25 lies between the lobe outline and `bracket_outer`, holds against the CAD-01 meshes to STL
chord level at every y I probed. All five audit #1 fixes still reproduce. The geometry the reader returns has not
changed: tables and figures regenerate byte for byte. All six shipped presets are bit-identical between base and
head. That includes `asbuilt_2026_12_01`, which the builder's bit-identity table leaves out. No findings.

Commands are run from the repository root with the task's interpreter (`python`). My scripts are in
`C:\PX2work\run\AUD-W.scratch\TRIG-16\`. Provenance of my numbers: derived from CAD geometry (the snapshot loops,
and the CAD-01 STL meshes placed with `data/cad_exports/2026-11-30_v1/transforms.json`, chords about 0.03 mm).
Nothing is simulated and nothing is measured.

## What it has to do (A.1, my words)
No physics. Give TRIG-14 the as-built nut, sear and two trigger halves as geometry it can run. For any y it
returns the x-z section of each part in frame B, with the CAD pivot, and the same section about the pivot. The
parts are 2.5D stacks, so the section changes with y. Wherever the returned section is not the real one, the
reader has to say so and give the size of the difference, because the as-built run will use whatever it is
given. It must also say how wide each contact pair really overlaps in y, list what the snapshot does not hold,
compare the simulator's present polygons with the CAD ones as drawings only, and change nothing that ships.

## Assumptions: mine vs the builder's
| Item | Mine (snapshot; CAD-01 mesh) | Builder | Same? |
|---|---|---|---|
| Frame, pivots | B, mm; nut (-185.9867, 16.0), sear (-195.0898, 14.3135), trigger (-215.8867, 6.0) | same | yes |
| Sear, all y | mesh vs reader `polygon()`: symmetric difference 0.241 mm2, Hausdorff 0.015 mm at y 0, 0.4, 3, 5.2 (hole cut agrees) | `exact` True | yes |
| Trigger 3.75 < \|y\| < 5.25 | mesh section lies inside `bracket_outer`: at most 0.494 mm2 outside, no point more than 0.026 mm out (0.001 at 5.24). Lobe `polygon()` inside the mesh to 0.453 mm2 at every y. Mesh minus lobe: +100.7 mm2 at 3.76, +32.8 at 4.5, +0.4 at 5.24 (left) | lobe outline, `exact` False, bracketed by the y 0 outline with the notch closed; doc numbers +101 / +32.8 | yes |
| Trigger blade \|y\| < 3.75 | mesh outside the reader's `polygon()`: 1.0 to 1.6 mm2 in total, made of slivers 0.01 to 0.03 mm wide (left tap-drill ring r ≈ 1.25 against 1.275; chords on concave arcs). Reader larger than mesh by 1.2 at y 0.5, rising to 74 mm2 at 3.7 | mid-plane section is the largest, `exact` False, "narrows" | yes |
| Nut slot band | reader-only material 4.46 mm2 at y 0, 4.12 at 0.5, 3.12 at 1.0, 1.09 at 1.45 | note plus doc limit 4, with the same numbers | yes |
| Nut head 1.5 < \|y\| < 3.4 | mesh-only 3.39 mm2 at y 2.5 | stated limit 3 (3.16 mm2, 0.51 mm) | yes |
| TriggerSpringSupport-1 | mesh: box x -217.702..-211.345, y ±5.5, z 10.180..16.585. 0.412 mm to the trigger mesh and 3.517 mm to the sear mesh at every y probed | 0.383 / 3.501 mm, from the envelope's exact y face against the snapshot outlines (the mesh boss top is 0.025 lower) | yes, within the mesh chord |
| Nut-sear, sear-trigger in the saved pose | interference 0.0140 mm / 0.00098 mm2; gap 0.04226 at chords 1e-5 and 1e-6 | same | yes |

## Findings
None.

## Earlier findings, each rerun
| Audit | # | Now |
|---|---|---|
| 2 | 1 (trigger 3.75..5.25 is not the lobe outline) | Both halves have the band `exact` False with `bracket_outer`, and the note says "only at the face". Doc §1 limit 2, band table and §6 corrected. The test comment now says it checks the reader's rule, not the part. Request CAD-1796107146 item 1 is on the board, carried by CAD-12. The bracket is checked against the mesh above. Mutation "no bracket" fails `test_sections_the_snapshot_does_not_hold` |
| 2 | 2 (nut slot floor) | Slot band `exact` False. The note names Fillet5 = half the slot width and labels the full round `assumed`. Doc limit 4 carries the mesh numbers, and they match my rerun. Mutation "slot band left exact" fails the same test |
| 2 | 3 (missing items) | Trigger band, slot floor and TriggerSpringSupport-1 are added to doc §4, §6 and the report. The support is read from `2026-11-30_trigger_zone_envelope.json neighbours[10]`, its pose is said to be inferred, and it is requested in CAD-1796107146 item 2 |
| 1 | 1-5 | Audit #1's commands print `0.0 0.00098 0.014`; True ×6; `True []`; `118.66 122.66 False`; `[0.04226, 0.04226]` |

## Checked and fine
- **Scope and gaming (F).** `git diff --name-status 4f07fab10abb HEAD` lists 9 files, all `A`. 16 commits, every
  author and committer px2-winder@users.noreply.github.com. Since audit #2 the test file has only gained a test
  and two comments: no assertion removed, no tolerance widened. The sim.py / schema.py / trigger_v3.py changes
  between 43e7d0d and HEAD came in with the merge of origin/main (TRIG-01) and are not in the task diff against
  its base.
- **Bit-identity (acceptance 6).** `git archive` copies of 4f07fab and HEAD, each preset run with
  `python -m px2_twin.cli run --preset <p> --out <f>`, SHA-256 without `timings_ms` (`run6.sh`, output `run6.out`):
  asbuilt_2026_11_30 3ac87b157a655091, **asbuilt_2026_12_01 3226bdd1b03271dd**, cad_baseline 9652955e448ccf07,
  frozen_2026_11_29 00592e67ff419ee3, frozen_cad_nut_z16 fc88e77aabe77d95, trigger_v3_candidate e342efdef9988a1e.
  Base equals head on all six. The five the builder lists equal his values. His table leaves out
  `asbuilt_2026_12_01`, which ships at base; it is identical too, so the acceptance line holds.
- **Reproduction (C).** `make_asbuilt_geometry.py` rerun on a head copy (outputs first back-dated, then
  rewritten): `asbuilt_geometry_tables.json` and the three PNGs are byte-identical to the committed ones,
  including the new `neighbour_trigger_spring_support` block (0.3831 / 0.3831 / 3.5011).
- **Tests.** Own file: 23 passed. Mutations (`mut/`, reader copy): drop `bracket_outer` → 1 failure; slot band
  left exact → 1 failure. Full suite on a `git archive` copy of the head,
  `python -m pytest -q -p no:cacheprovider`: 302 passed, no F or E, exit 0 (about 35 min on WINDER), one
  starlette deprecation warning. Same count as the builder's.
- **Provenance (H).** The doc and the notes use CAD / derived / assumed. The mesh sizes are labelled "CAD-01 mesh,
  STL chords 0.03 mm". Nothing is called simulated, measured or validated.
- **Doc §6 guidance.** "Only the sear is exact" matches the band flags (`python -c ... b.exact` above). "Run
  both outlines in 3.75..5.25 and the worse governs" is sound now that the bracket is shown to hold.

## Out of scope (does not change the verdict)
- Report `ops/reports/TRIG-16.md`, lines just after the hash block: a stray carriage return has garbled one
  line ("unTRIG.scratch / w2`, not committed.)"). Cosmetic.
- The report's bit-identity block names 5 presets; there are 6 (above). Worth one line when the report is next
  touched.
- `bracket_outer` is an outer loop with no holes. A TRIG-14 run that builds a solid from it has to take the holes
  from `s.holes`.
- Carried from audit #2, still open for TRIG-14 / TRIG-09: the sear tail wall 0.201 mm at the blind-hole mouth
  and 1.167 mm behind the floor; both pairs meet on corners in the saved, free pose; TRIG-14's acceptance text
  still quotes the superseded 0.095 mm.
- WINDER slow again (34 python processes; one preset run about 4 min). Recorded with the helper (`event info`).

## Not checked, and why
- The CAD itself: no SolidWorks on WINDER. The second source is the CAD-01 mesh pack of 2026-11-30. That the four
  parts and TriggerSpringSupport-1 had not moved by the CAD-02 read is inferred from agreement (0.015 to
  0.03 mm), not read.
- Anything under the STL chord (about 0.03 mm). The 0.0140 interference and the 0.0423 gap rest on the snapshot
  loops alone.
- The true trigger section inside 3.75..5.25 beyond ten slices per half, and the slot floor beyond five: enough
  to test the bracket and the stated sizes, not a section to model from (none is offered).
- Whether the trigger or sear reaches TriggerSpringSupport-1 over its travel: distances in the saved pose only, no
  sweep. That belongs to TRIG-14's run.
- The overlay figures were not reopened: they are byte-identical to those audit #2 opened and checked.
- The chord-error bound's assumption on spline polylines, and the trim rule: not re-derived; audit #2 checked the
  three trims against the raw polylines.
- Sections D and E as rules on the parts: no solver and no rule in this task.
