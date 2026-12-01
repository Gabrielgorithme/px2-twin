# CORE-20 Gabriel's limits of 2026-12-01: strain 0.77 %, hand force 120 N at the ArmSpacer, crank 140 deg
Branch `task/CORE-20`, 3 commits on top of 8e79898 plus the rework commit for audit CORE-20.1, 2026-12-01.

## Result
New preset `asbuilt_2026_12_01_gabriel_limits` = `asbuilt_2026_12_01` (grip R 216.77, ArmSpacer-1 centroid) plus
Gabriel's three values in the named places, nothing else:

| Field | Before | After | Provenance, source |
|---|---|---|---|
| `limits.limb_strain_target.value` | 1.0 % | 0.77 % | assumed, gabriel-answers-2026-12-01.md "Strain limit (item 3)" |
| `limits.hand_force_target.value` | 100 N | 120 N (at `lever.grip_radius_mm` 216.77) | assumed, same file "Hand force cap", "Grip point (item 5)" |
| `lever.max_cad_angle_deg` | 135 deg | 140 deg | assumed, same file "Crank (item 5)"; source text carried by `limits.lever_rear_stop_cap.source` |
| `limits.lever_rear_stop_cap` | 140, source CAD_CHANGES sec. 1 | 140, source moved to his answer | assumed |

Status under his limits, as-built (simulated): hand force 114.04 N vs 120 → PASS (+5.96 N); strain 1.0004 % vs
0.77 → WARN (−0.23, 30 % over); rear-stop angle 139.69 deg vs 140 → PASS (+0.31 deg, the linkage was solved for
α 140, not tuned here). Fail limits 150 N and 1.2/1.5 % unchanged.

Also in this task: the `lever_rear_stop_angle` note gets a second wording, used only when the limit reaches the cap
(empty WARN band); it still names the open handle clash (from 134.5 deg, 39 mm³ each at 139.7, CAD-04). Without it
the note would have described a WARN band 135–140 that no longer exists. The drift note on `lever.max_cad_angle_deg`
now says 135 was replaced by 140 on 2026-12-01. `docs/core/limits.md` gets the CORE-20 section and marks the
CORE-02 question to Gabriel as answered.

**Why a preset, not the schema defaults.** `tests/test_targets.py` asserts the defaults (100 N, 1.0 %, 135 deg via
`LeverSpec().max_cad_angle_deg`) and that the frozen presets inherit them; the task forbids editing a test and the
frozen presets carry no target, so changing defaults would both edit frozen results and break those tests. The
DesignTarget docstring names the preset override as the other "one place". Decision logged (CORE, 2026-12-01).

## Rework for audit CORE-20.1
| Finding | Fix | Check |
|---|---|---|
| 1. `docs/core/limits.md` and the new preset committed CRLF | `limits.md`: CR stripped (content unchanged). Generator `make_gabriel_limits_preset.py` and `limits_before_after.py` now call `write_text(..., newline="
")`; preset regenerated with `PYTHONPATH=. python docs/core/make_gabriel_limits_preset.py` | CR count: `limits.md` 0, preset 0, every `data/presets/*.json` 0. `git diff --stat 8e79898 -- docs/core/limits.md data/presets/asbuilt_2026_12_01_gabriel_limits.json` = 209 changed lines, equal to the same with `--ignore-cr-at-eol`. `git diff --ignore-cr-at-eol` of the two files against the audited commit 3cad5c5 is empty: values unchanged |
| (guard) JSON-level test could not see it | New test file `tests/test_core_line_endings.py` (no existing test edited): no CR byte in any `data/presets/*.json`, `docs/core/*.md`, `docs/core/*.py`; generator output byte-identical to the committed preset | `python -m pytest -q tests/test_core_line_endings.py` |

| Line | Result | Evidence |
|---|---|---|
| 0.77 %, 120 N at R 216.77, 140 replaces 135, each in the named place, source = the file, provenance assumed | PASS | `python -m pytest -q tests/test_gabriel_limits.py` (5 passed): values, `SRC in source`, `provenance == "assumed"`, only those fields differ from the base, preset equals `docs/core/make_gabriel_limits_preset.py` output |
| fail limits (150 N, 1.5 %) and every check definition unchanged | PASS | `git diff 8e79898 -- px2_twin/sims` empty; `targets.py` status logic unchanged (only the note); `carriage_hand_force` 150, `draw_strain` 1.5 in the new preset, test above |
| report: per preset, which rows change status | PASS | table below; `PYTHONPATH=. python docs/core/limits_before_after.py out.json` |
| frozen presets untouched; no test edited; full suite green | PASS | `git diff 8e79898 --stat -- data/presets tests` shows only new files (preset, `test_gabriel_limits.py`, `test_core_line_endings.py`); all six shipped presets bit-identical (sha256 of the full result, `timings_ms` removed) base vs branch; full suite `python -m pytest -q`: before rework 370 tests all pass; after rework 387 tests (370 + 17 new in `test_core_line_endings.py`), all pass, 0 failed, exit 0, about 20 min on WINDER (slow, as logged before) |

Before/after, per shipped preset (before = preset as shipped, after = same preset with the overrides;
31 rows each, only these four differ anywhere, no value moves; values simulated):

| Preset | `hand_force_target` | `limb_strain_target` | `lever_rear_stop_angle` | `lever_full_draw_angle` |
|---|---|---|---|---|
| asbuilt_2026_12_01_gabriel_limits (vs base asbuilt_2026_12_01) | 114.04 N WARN → **PASS** | 1.0004 % WARN → WARN | 139.69° WARN → **PASS** | 133.7° WARN → WARN (limit 135 → 140) |
| asbuilt_2026_12_01 | 114.04 N WARN → **PASS** | WARN → WARN | 139.69° WARN → **PASS** | WARN → WARN |
| asbuilt_2026_11_30 (grip R 227.46) | 108.68 N WARN → **PASS** | WARN → WARN | 139.69° WARN → **PASS** | WARN → WARN |
| frozen_2026_11_29, frozen_cad_nut_z16, trigger_v3_candidate | 100.93 N WARN → **PASS** | WARN → WARN | 148.07° FAIL → FAIL | 140.5° WARN → WARN |
| cad_baseline | 653.22 N WARN → WARN | 1.1898 % WARN → WARN | 119.64° PASS → PASS | 115.1° WARN → WARN |

Only `asbuilt_2026_12_01_gabriel_limits` ships the "after" column; the other presets keep the defaults.

Bit-identical check: `docs/core/check_presets_bit_identical.py` (5 presets) on a clean worktree of 8e79898 and on
the branch, plus `asbuilt_2026_12_01` with the same hash method: 6/6 identical
(e.g. frozen_2026_11_29 20c5bcdd…, asbuilt_2026_12_01 2b00ddba…).

## Assumptions
- 0.77 %, 120 N, 140 deg: `assumed`, Gabriel's decisions (2026-12-01). 0.77 % itself comes from STR-05 literature (assumed).
- Grip at the ArmSpacer-1 centroid R 216.77: the choice is Gabriel's; the centroid as the point of action is assumed (no grip feature in the CAD). Inherited from `asbuilt_2026_12_01`.
- Handle clash 39 mm³ at 139.7 deg: CAD analysis of 2026-11-29, not re-measured.

## Alternatives considered
| Route | Tests | Frozen results | Pick |
|---|---|---|---|
| A. New dated preset, overrides in the named places | green, none edited | bit-identical | **yes** |
| B. Change schema defaults | `test_targets.py` fails (asserts 100 N / 1.0 % / 135 and frozen presets = defaults) | frozen presets' target rows change | no: forbidden by "no test edited" and the frozen rule |

## What I did not do or check
- Did not change `lever.usable_angle_deg` 112: Gabriel's answer names 135 only. It still sets the status of `lever_full_draw_angle` (carriage_statics, STR's), whose limit column shows `max_cad_angle_deg`; for the R 85 linkage it reads 140.5 vs limit 140 and stays WARN. Request STR-1796117553 (display only, no rule change).
- Did not check today's CAD for the handle clash at 139.69 deg; the PASS on `lever_rear_stop_angle` does not mean the handles clear. CAD-04 owns it (Gabriel allows the handle relief).
- Drift: `python -m tools.drift --preset asbuilt_2026_12_01_gabriel_limits` gives the same counts as its base (explained 4, match 110, pending 5, info 5, drift 9; the 9 are the base's).
- Did not rerun any sim at 0.77 %: the strain row is WARN for every preset (best 1.0004 %). Getting under it is STR-03/STR-13/STR-14's.

## For the next lane
- Use preset `asbuilt_2026_12_01_gabriel_limits` for current-build verdicts, or apply `GABRIEL_2026_12_01` from `docs/core/make_gabriel_limits_preset.py` as overrides to any other preset.
- A new as-built preset that wants his limits must carry the same four fields (regenerate with the script, changing `BASE`).
- Margins today: hand force +5.96 N, rear-stop angle +0.31 deg (0.13 mm of rear-pin travel), strain −0.23 %.
