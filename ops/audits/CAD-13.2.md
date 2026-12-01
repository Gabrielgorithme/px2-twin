# Audit CAD-13 #2 — PASS
Branch `task/CAD-13`, commit `44236d795f28` (base `f92eaec30905`, main), 2026-12-01, auditor AUD-M on MSI. Re-audit after the SUP merge bounce (acceptance line 4). SolidWorks not opened this round: the SolidWorks files have not changed since audit #1 (see below).

## What it has to do (A.1, my words)
Unchanged from audit #1 (`ops/audits/CAD-13.1.md`). The M3 screw at each of the four limb roots has to seat its head on the 6061 holder and hold the TPU cushion against it. No part of the screw may reach the limb's tension face with the limb seated on the crown (n 2.85). This round adds line 4. With CORE-28 on main, merge `origin/main`, then show that `tests/test_drift.py` and the full suite pass. That must happen without redoing CAD work and without CAD editing any test or drift entry.

## Assumptions: mine vs the builder's
No geometry, load or material input changed since audit #1. Every CAD-13 data file, both generators and the snapshot are byte-identical to the audited commit `f30037d` (command 1 below). The assumption table in CAD-13.1 still holds. No difference found.

## Earlier findings
Audit #1 had no findings. The bounce came from the 5 drift stale-gate tests, which audit #1 recorded as expected until CORE-28 merged. Fixed: see the tests below.

## Findings
| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| — | None | | |

## Checked and fine
1. **CAD work not redone, data unchanged.** `git diff f30037d HEAD -- data/cad_exports/2026-12-01_CAD-13 data/cad_exports/tools/build_cad13.py data/cad_exports/tools/sw_reads_cad13.py data/cad_snapshots/2026-12-01_CAD-13_limb_root_screw.json | wc -l` → 0. Change log: `git diff --ignore-cr-at-eol f30037d HEAD -- docs/cad/CAD_CHANGES_2026-12-01_CAD-13.md` → empty. The CRLF → LF conversion is the only change, and `git ls-files --eol` now shows `i/lf w/lf`. The report changes only add the rework section and update the drift and CORE lines.
2. **Merges are clean.** `git diff --name-only f92eaec HEAD` lists only the 18 CAD-13 files (data, tools, change log, report). So HEAD is main plus CAD-13, and nothing from main was altered in the merge.
3. **Gaming (F).** That diff touches no test, threshold, check, drift or classification file. The CAD-13 entries in `data/cad_snapshots/classification.json` (lines 10 and 27, "not read yet") and the assertions in `tests/test_drift_classification.py:74-76` came from main (CORE-28), not from this branch.
4. **Lane paths.** All the files are under `data/cad_exports/`, `data/cad_snapshots/`, `docs/cad/` (CAD lane, `BOARD.json`), plus `ops/reports/CAD-13.md`.
5. **Rebuild from the generator (C).** `git archive HEAD data | tar -x -C <scratch>; python data/cad_exports/tools/build_cad13.py` → `37/37 checks pass`. The snapshot, `transforms.json`, `mass_properties_delta.json` and `checks.json` are byte-identical to the committed files (`cmp`). Scratch: `C:\PX2work\run\AUD-M.scratch\r2\gen`.
6. **Drift CLI.** `python -m tools.drift` on HEAD: exit 1 (unexplained drift), not 3 (stale). On a `git archive f92eaec` copy of main: exit 1. Both outputs are 307 lines and identical (`diff` → identical). No line mentions CAD-13, M3x8, LimbCushion or FrontLimbHolder. So CAD-13 adds no drift row, and the remaining drift is old and owned by other lanes. This matches the builder's report. Logs: `r2\drift_head.txt`, `r2\drift_base.txt`.
7. **Full suite.** `python -m pytest -q -p no:cacheprovider` on `44236d7`, MSI: **exit 0, 548 passed, 0 failed, 0 errors, 0 skipped**, about 20 min (ended 23:16). The count is taken from the progress dots, because `addopts = "-q"` plus `-q` suppresses the summary line. That covers `tests/test_drift.py`, `tests/test_drift_classification.py` and `tests/test_line_endings.py`. The builder ran 544 on f07f5ba before the second merge, and the second merge brought CORE-29's test file, which accounts for the higher count. Log: `C:\PX2work\run\AUD-M.scratch\r2\pytest_full.txt`.
8. **SolidWorks files untouched since audit #1.** mtimes: `Components\FrontLimbHolder.SLDPRT` 18:05:58, `Components\LimbCushion.SLDPRT` 18:06:15, `Assemblies\A. Riser.SLDASM` 18:08:22, `Fasteners\M3\M3x8.SLDPRT` 2026-11-29. These are the same states audit #1 read. Backup `_backups\PX2_backup_2026-12-01_CAD-13_SW.zip` (18:04:45) is still present.

## Not checked, and why
- **SolidWorks re-read (What's Wrong, mates).** Not repeated. The files have not been written since audit #1's read-only check (mtimes above), and line 4 forbids CAD rework. Audit #1's read stands.
- **Mesh and tip-clearance derivations.** Not repeated: the inputs are byte-identical to the ones audit #1 checked (1.65 mm to the limb on the crown, 2.00 mm to the straight limb).
- **Drift coverage of the CAD-13 values.** The CAD-13 files are classified "not read yet", so drift does not check the screw, holder or cushion against the twin. That is CORE's design (CORE-28), outside this task.
- All the items listed under "Not checked" in CAD-13.1 remain open: TPU thread hold and clamp force (`assumed`), limb +n motion under shot/dry fire (STR), the full export pack (CAD-07), the separate SolidWorks interference poses, and the physical holders.

## Out of scope (no effect on verdict)
- `classification.json` describes itself as "owned by the CAD lane; each CAD task adds its own entries on its branch". The SUP acceptance line instead had CORE carry CAD-13's entries. The two descriptions of the process disagree. SUP may want to settle which lane writes the entries for future CAD tasks.
