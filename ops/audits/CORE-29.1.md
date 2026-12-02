# Audit CORE-29 #1 — PASS
Branch `task/CORE-29`, commit cb3ae8a4 (base e751a6f2), audited 2026-12-01 on WINDER by AUD-W.

## What it has to do (A.1, my words)
Stop lanes from committing CR bytes in text files they write. `.gitattributes` is `* -text`, so git stores whatever bytes a Windows `write_text` produced. The test must:
- scan git-tracked `*.py` under `px2_twin/` and `tests/`, and `*.md` / `*.json` under `docs/` and `data/presets/`, at any depth;
- fail on any such file with CR, except files on a named legacy list. Under the SUP 15:55 ruling, that list holds only files outside CORE's paths that are CRLF on main, each tagged with its owning lane;
- pass once a listed file is converted to LF, with no CORE edit;
- convert any CRLF file inside CORE's own paths;
- edit no existing test, threshold or check, and leave `.gitattributes` alone;
- leave the full suite green.

No loads, frames or materials are involved (software/tooling task). The primary sources are the git tree at base and on main, plus `ops/BOARD.json` `lanes` for ownership.

## Assumptions: mine vs the builder's
| Item | Mine (derived independently) | Builder | Match |
|---|---|---|---|
| In-scope files at base e751a6f | 153 (my own `git ls-tree` + `cat-file` scan) | 153 | yes |
| In-scope files with CR at base | 28, listed below | 28 | yes, same set exactly |
| Same scan on current origin/main 06b4df67 | 161 in scope, 28 with CR, same set | — | the test will pass once merged |
| CR files in CORE paths (`px2_twin/core/`, `api/`, `cli.py`, `data/presets/`, `tests/`, `docs/core/`) | 0 | 0 | yes, so nothing to convert |
| Owners | STR 21, TRIG 3, BAL 2, CAD 1, VIS 1, per BOARD `lanes` | same | yes |
| SolidWorks exports in scope | none (all 28 were written by lanes) | none, so external-tool exclusion not used | yes |

The SUP note said 27 files (STR 20). There are 28 at base: one more STR file. The builder reported this discrepancy. It is not a finding.

## Findings
None.

## Checked and fine
- **F, gaming.** `git diff --name-status e751a6f2fd54 HEAD` gives `A ops/reports/CORE-29.md` and `A tests/test_line_endings.py`. Nothing else changed: no existing test (incl. `tests/test_core_line_endings.py`), threshold, check or `.gitattributes`. Adding a check is a tightening.
- **The new files are themselves LF.** `grep -c $'\r'` returns 0 for both.
- **B, the rule as written.** Scope patterns use `fnmatchcase`, whose `*` crosses `/`, so they match at any depth. No upper-case `.PY/.MD/.JSON` files exist, so case-sensitivity hides nothing (`git ls-tree -r --name-only HEAD | grep -iE '\.(py|md|json)$' | grep -vE '\.(py|md|json)$'` is empty). The gate flags any CR byte, which is stricter than "CRLF" (it also catches lone CR and mixed endings). It also scans untracked, non-ignored files, which is a further tightening.
- **C, reproduce.** `python -m pytest tests/test_line_endings.py -rA` gives 4 passed in 0.3 s. The CR scan script is `C:\PX2work\run\AUD-W.scratch\crscan.py <rev> <repo>`.
- **Mutation tests**, in a scratch clone at cb3ae8a4 (`C:\PX2work\run\AUD-W.scratch\clone`):
  - M1: untracked `docs/core/_probe.md` = `x\r\n` → `test_no_cr_outside_legacy_list` FAILS, naming the file.
  - M2: `px2_twin/core/frames.py` converted to CRLF → FAILS.
  - M3: a lone `\r` appended to `data/presets/frozen_2026_11_29.json` → FAILS.
  - M4: legacy `docs/strings/map.md` converted to LF → all 4 PASS. `git diff --ignore-cr-at-eol --stat` is empty.
  - M5: new CRLF file in another lane's path (`px2_twin/sims/latch_contact/_probe.py`), not on the list → FAILS. The test stays strict outside the list.
  - All mutations were reverted with `git checkout` or moved to scratch.
- **Ownership guard.** `test_legacy_entries_are_in_scope_and_owned_by_their_lane` rejects any legacy entry in CORE paths or under the wrong lane. The owner prefixes match `ops/BOARD.json` `lanes` at base.
- **Vacuity guard.** `test_scope_is_not_empty` requires more than 100 files plus 4 named sentinels.
- **H, provenance.** No numbers are reported other than counts. The counts are reproducible.

## Full suite
`python -m pytest -p no:cacheprovider -o addopts="" -q -x` on cb3ae8a4 (C:\PX2work\wt\AUD-W): **487 passed, 0 failed, 4 warnings, exit 0, 2031 s (33 min 51 s)**. It matches the builder's 487. The warnings (Starlette deprecation, scipy IntegrationWarning in `test_sections_ripped.py`) are pre-existing. The first attempt was killed at my 40 min limit. WINDER was CPU-loaded: two python processes started 19:35 had used about 800 CPU-s each. Logged with `event info`. The slowest tests are all latch_contact (60–121 s each). Log: `C:\PX2work
un\AUD-W.scratch\suite.log`.

## Not checked, and why
- **Open task branches** were not checked for new CRLF files that this test would fail once they rebase. I stopped my scan because it was slow under the current CPU load, and it is out of scope: catching those files is the purpose of the test.
- **Scope is limited to what the task defines.** The builder's report lists CR outside that scope (`data/cad_exports`, `.csv/.txt/.html` under `docs/`, `px2_twin/**/*.json`, `ops/`). Not gated, per the task; widening would be a separate task.
- **macOS/Linux behaviour** of `git ls-files` decoding was not tested. Only Windows PCs run the suite.

## Out of scope observations (do not affect verdict)
- "The list may only shrink" is a docstring statement and is not enforced by a test. A CORE follow-up could assert `len(LEGACY) <= 28`, or shrink the list as owners convert.
- `OWNERS` is a static copy of BOARD `lanes`. If lanes are re-pathed, the guard test may need updating; the builder states this.
- `tests/test_core_line_endings.py` (CORE-20) now overlaps fully with the new test on presets and `docs/core/*.md`. Redundant but harmless.
