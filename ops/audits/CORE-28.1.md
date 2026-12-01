# Audit CORE-28 #1 — PASS
Branch `task/CORE-28`, commit `2101a2ef11b2` (base `b67bfd3724f0`), audited 2026-12-01 by AUD-M on MSI.

## What it has to do (A.1, my words)
A software refactor with no physical value in it. The drift guard's two tables (`KNOWN_SNAPSHOTS`, `KNOWN_EXPORTS`) leave `px2_twin/core/drift.py` and move, word for word, into `data/cad_snapshots/classification.json` in the CAD lane's folder. Drift output must not change by a byte. Every unclassified snapshot or export must still stop the CLI with exit 3. A missing or unreadable classification file must be a hard failure, never an empty table and never a skip, `--allow-stale` included. The file must carry the CAD-13 snapshot and export folder by name, so that CAD-13 merges with the two named drift tests green. The docs must tell CAD that it adds its own entries.

## Assumptions: mine vs the builder's
| Item | Mine (from base code / task) | Builder | Match |
|---|---|---|---|
| Entry set | 13 snapshot + 6 export entries in `drift.py` at `b67bfd3` | same 19, plus `classification.json` (self), `2026-12-01_CAD-13_limb_root_screw.json`, `2026-12-01_CAD-13` | yes: 19/19 verbatim; the 3 additions are required (the file sits in the globbed folder; CAD-13 by task) |
| main moved since base? | `git diff b67bfd3 origin/main -- drift.py data/cad_* tests/test_drift.py` is empty | "carries every entry on main" | yes |
| Frames, units, loads | none involved | none | n/a |
| Other readers of `data/cad_snapshots/*.json` that a non-snapshot JSON could break | `test_twin_fixes._latch_spec_files` globs the folder but skips non-latch-spec files; nothing else globs it | not discussed | no harm found |
| Twin CLI path | `px2_twin/cli.py:186` delegates to `tools.drift.run` | same handler | yes: exit 2 on both entry points |

## Findings
None that change the verdict. See the observations below.

## Checked and fine
| Check | Result | Reproduce |
|---|---|---|
| Entries verbatim | 13/13 snapshots, 6/6 exports IDENTICAL to the base dicts; only additions: `classification.json`, CAD-13 snapshot, CAD-13 export | `git archive b67bfd3724f0 \| tar -x -C <base>`; `C:\PX2work\run\AUD-M.scratch\cmp.py` (imports base drift, compares with the JSON) |
| Byte-identical drift output, base vs branch | 4 invocations: `--all-presets --json` (2101 lines), `--quiet` (93 lines), `--preset asbuilt_2026_11_30 --strict --json` (296 lines), `--allow-stale --all-presets`. rc 1 = 1, stdout SAME, JSON SAME in all four | `cd <tree> && python -m tools.drift <args> > out; cmp out_base out_new` |
| Guard unchanged | Repo snapshots + `2026-12-09_CAD-99.json` in a copied folder: base rc 3, new rc 3; same file named; only the "where to classify" text changed | `python -m tools.drift --snapshot-dir <copy> --quiet` in both trees |
| Missing/malformed is failure, not skip | `load_classification` raises `ClassificationError` on OSError, bad JSON, duplicate key, wrong keys, bad tables or descriptions, or the 5 code-read inputs absent or not `read…`; CLI returns 2 before the `--allow-stale` branch; no cache, no fallback; `KNOWN_*` via module `__getattr__` raises too | read `drift.py:55-120`, `tools/drift.py:69-77` |
| Tests detect breakage (mutation on a scratch clone) | M1 drop CAD-13 entry → `test_cad02_snapshot_and_cad01_pack_are_classified_and_read` FAILS; M2 empty fallback on missing file → `test_missing_classification_fails` FAILS; M3 CLI swallows the error → 16 tests FAIL; M4 guard disabled → `test_cli_exit_codes` FAILS (1 ≠ 3); M5 READ_BY_CODE check removed → `[read_file_unlisted]` FAILS | sed edits in `C:\PX2work\run\AUD-M.scratch\m13`, then `python -m pytest -q tests/test_drift.py tests/test_drift_classification.py` |
| CAD-13 local merge | `git merge origin/task/CAD-13` (f30037d) onto 2101a2e: clean. CAD-13 does not touch drift code or the classification file. `test_cli_exit_codes`, `test_cad02_snapshot_and_cad01_pack_are_classified_and_read`, all of `test_drift.py` and `test_drift_classification.py`: pass, 150 tests, no failure. `python -m tools.drift --quiet`: rc 1 (not 3) | scratch clone `m13`, commands as above |
| No existing test edited | `git diff --name-status b67bfd3 HEAD -- tests/` = `A tests/test_drift_classification.py` only. `test_drift.py:212` still asserts `"KNOWN_EXPORTS" in out`, and the new message keeps the token: legitimate, not a test edit | `git diff --name-status b67bfd3724f0 HEAD -- tests/` |
| No threshold/tolerance/check changed | Diff touches only the classification, CLI wording and docs. The new READ_BY_CODE rule is a tightening, and every current entry already satisfies it | `git diff b67bfd3724f0 HEAD` |
| Docs | `docs/core/drift.md` "When the next CAD pass lands": bold rule that a CAD task adds its own entry, the three label forms, exit 2 causes; the `about` field and the code comment say the same | read |
| Frozen files | baseline snapshot, presets and handoff untouched | diff stat: 6 files, none frozen |
| Full suite | exit 0, no `F`/`E` in the progress output (summary line suppressed by `addopts -q` plus `-q`); only warnings (scipy quad, fastapi/httpx deprecation). Audit clone still clean afterwards | `python -m pytest -q -p no:cacheprovider` in the audit clone at 2101a2e |

## Observations (do not change the verdict)
1. **The `duplicate_key` test case does not test duplicate detection.** Its fixture `{"about","version","snapshots":{"a.json"×2},"exports":{"b"}}` also lacks the five required `read` entries. With `object_pairs_hook=_no_duplicates` removed, `test_malformed_classification_fails[duplicate_key]` still PASSES. The behaviour itself is correct: a duplicate `"tools"` key injected into the real file raises `duplicate key 'tools'`. Fix in a later CORE touch: build the case from the good file, e.g. a textual duplicate of one existing key. This is outside the acceptance list (the builder added duplicate rejection on top of it). Reproduce: in a scratch clone, `sed -i 's/json.loads(text, object_pairs_hook=_no_duplicates)/json.loads(text)/' px2_twin/core/drift.py && python -m pytest tests/test_drift_classification.py -k duplicate_key -rA` → PASSED.
2. The same shadowing applies to `empty_snapshots`: the non-empty-table check is redundant because READ_BY_CODE already needs entries, so the case passes with that check removed (M7). Harmless: an empty table still fails.
3. `"version": true` is accepted (`True == 1`). Cosmetic.
4. Merge friction moves from code to JSON. Two CAD branches that both append at the end of `snapshots` will conflict on the trailing comma. That is resolvable by hand, and a CAD lane note to keep keys sorted (they are now) would reduce it.
5. The builder left two registered scratch worktrees (`C:\PX2work\run\CORE.scratch\c28\m13`, `m13ctl`); `git worktree prune` once the folders are archived. My own scratch is `C:\PX2work\run\AUD-M.scratch` (base export, clone `m13`), not committed.

## Not checked, and why
- Full suite on the CAD-13 merge: only the drift test files were run there (150 pass). The full suite ran on the branch alone. The other test files do not import drift's guard, apart from `test_twin_fixes`, which skips non-spec JSON.
- Merges with other open CAD branches (CAD-03, CAD-12 rework): their entries are carried verbatim from the base, but I did not test-merge those branches.
- Convergence (D) and part sanity (E): not applicable. There is no solver and no physical part.
- Viewer/screenshot: the drift guard has no viewer output touched by this task.
- Whether request SUP-1796150718 (CAD brief update) was acted on: that belongs to SUP, outside this task.
