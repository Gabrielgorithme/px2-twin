# Plan for tidying the PX2 folder and the program folder

30 December 2026. Nothing has been moved yet. Sizes were read at about 03:10 with the run still going, so the program folder will differ a little.
`PX2` is the OneDrive project folder. `PX2work` is the program folder on C:. The rows, references and ways back are in `actions.json`; rows about private things are in `private.json`.

**Result:** C: gains about 135 GB (87 GB free today). 13.4 GB of that is OneDrive, which goes from 15.1 to 1.7 GB. Nothing is deleted: old things go to `D:/PX2_archive/2026-12_cleanup/` (D: has 650 GB free). Every PX2 file is set to "always keep on this device", so OneDrive space and C: space are the same files.

## PX2

| Today (48 entries) | After (21 entries) | What belongs there |
|---|---|---|
| Assemblies, Components, Fasteners, Bearings, Materials, Fixture, SDSliderTest, STEP | the same 8, same place | CAD. SolidWorks finds parts by these folders. STEP keeps 18 of 25 files |
| SHOPPING_LIST_2026-12-14.xlsx | same | what to buy (current: 29 Dec) |
| Quotes, Tests, Handle mock-up | same | shop quotes, bench test sheets, the grip to print |
| LinkedIn | same, 4 folders and `Older rounds` inside | finished pictures |
| Pictures 2026-12-28, Pictures 2026-12-28 new | `Pictures`, one dated folder per set | pictures of the bow |
| 2 .blend files and a .blend1, a video, a picture, loose | `My sketches` | his own files, unchanged |
| RUN3_LOG.md, px2_asker_brief.md | `Run notes` | the two notes the agents still use |
| 16 other loose notes and lists; Retro, Claude outputs, toy_twin_specs, 2 rear_handle folders; `_archive_run1` | inside `_archive` | everything old |
| `_archive`, `_backups` | same | `_backups`: 12 CAD backups instead of 210 |
| Handoff_2026-11-29, CLAUDE.md | same, plus README.md | frozen handoff; rules for agents; what goes where |

There is no build sheet in this folder today. If he wants one there, it has to be put there.

## PX2work

| Today (29 entries) | After (17 entries) | What belongs there |
|---|---|---|
| main | same | the program (git) |
| wt2 (18 copies) | same, only the live copies | the workers' copies; made again by the run |
| run2_state | same, without pictures and old builds | the run's memory |
| dashboard, skills_src, .claude | same | the web page, the SolidWorks skill, settings |
| tools_ext | same, without the 2 installers | the solver |
| fe_cache | same (a link to D:) | solver results |
| scratch, sw_jobs, cad_scratch | same names, emptied | temporary work; safe to archive once a task is finished |
| COORDINATOR.md, local.json, start_twin.bat, stop_twin.bat | same, plus README.md | used daily; two desktop shortcuts point here |
| `_archive`; 8 old notes, coordinator_notes, sketch_method | one `_archive` with `notes` | old rules and notes |
| media_kept, visuals, run | on D: | run 1 leftovers |

The folders the programs use keep their names: a prettier name would mean editing the run's code in several places for no space gained.

## Actions by size

| Rows | What | GB off C: | When |
|---|---|---|---|
| A40 | Work files of finished tasks in the 9 run copies | 43.2 | run stopped, both open tasks merged |
| A44 | Sources and trial frames of the LinkedIn pictures | 18.8 | any time |
| A38 | Leftover test browser profiles (can be made again) | 13.9 | run stopped |
| A39 | Old twin builds in the run copies (can be made again) | 13.4 | run stopped |
| A12 | 103 older CAD backups, each different | 7.3 | any time, **question 1** |
| A41, A42 | 6 stale copies of the program | 11.7 | run stopped, `git worktree move` |
| A47 | scratch, 88 entries | 8.2 | run stopped |
| A45 | Twin build cache (can be made again) | 5.8 | run stopped |
| A11 | 95 CAD backups with the same content as another | 5.6 | any time, **question 1** |
| A48, A49 | Finished SolidWorks jobs and trial copies | 3.4 | SolidWorks closed |
| A34 | Old builds and profiles in main/scratch | 2.5 | run stopped |
| A22 | LinkedIn pictures he dropped, and older versions | 0.4 | **question 4** |
| A09, A46, A51, A58, A59, A61 | 7 old STEP exports, a raw study, 2 installers, run 1 pictures, 3 backups | 0.7 | any time |
| A14, A21, A23 to A30, A57 | Moves inside the two folders | 0 | A25 Blender closed; A30 asker idle |

About 36 GB of it can be made again by a program.

## Backups and archives

- **`_backups`**: 210 zips, 13.8 GB, 2 to 29 December. 95 repeat another zip (names, sizes and checksums inside the zip compared).
- **Must stay:** the 7 newest. The last one (29 Dec 18:35) is newer than every CAD file. I add 5 milestones: before run 2, 8, 14, 21 and 26 Dec (last before the new handle). List in A10.
- **`_archive`**: 32 files, 41 MB, 6 to 29 December: part copies from before edits, old shopping lists. Stays, because a CAD tool looks for zips at its top.
- **`_archive_run1`**: 33 files, 3 MB, run 1 papers with a list of how to put them back. Becomes `_archive/run 1`.

## Stale program copies (wt2)

| Copy | State |
|---|---|
| coord_play, coord_run3, coord_runner, coord_runsmooth, coord_stills2 | merged, nothing uncommitted: stale |
| scr_perffe3_lrt (12 Dec) | its last commit (d8c6c9f2e, a merge) is on no branch, and one file has 78 uncommitted added lines. Save both first |
| hand_CAM-FACTOR-TEST, hand_POST-SWING | live, not merged, one changed file each |
| w1, w5 | clean, at the same unmerged commits as those two |
| coord_motion, w2, w3, w4, w6, full, merge, prewarm | clean, at or behind main |

D: already holds 121 GB of older copies and pictures. 16 of the program copies there have commits that are not in main as such; they may have landed in another form, which I did not check. So that archive must not be emptied blindly.

## Questions that are really his

1. **Old CAD backups:** 198 of 210 leave OneDrive. Then the 103 different ones exist only on the laptop's second disk, not in the cloud. Recommended: yes, and copy them to the new PC as well.
2. **One "CAD" folder** around the 8 CAD folders? Recommended: no. It saves no space and puts SolidWorks links and scripts at risk.
3. **His loose Blender files, video and picture** into `My sketches`? Recommended: yes.
4. **LinkedIn pictures he dropped, and older versions** (369 MB): off the phone, onto D:? Recommended: yes.
5. **May old things ever be really deleted?** Recommended: only the test browser profiles and old twin builds now (about 36 GB); the rest after the new PC has run well for a month.

## For whoever carries it out

- Compare each source with the size and file count in `actions.json` first; live folders will have changed. A fresh, tested CAD backup comes before the first move.
- Kept backups keep their `.fp` file beside them: the backup tool looks for it.
- References that need an edit: `PX2/CLAUDE.md` (lines 5, 25, 61, 75, 86), `COORDINATOR.md` (19), `run2/coord/asker.py` and `run2/coord/README.md` (19, 181), `docs/hw_simplify/make_hw_simplify.py` (22), `px2_twin/sims/string_opt/clamp_edge.py` (48, 51), `LinkedIn/STYLE.md` (3), one auto-memory note, the new-PC plan (step 3.4). Records in `data/`, `docs/` and `ops/` stay as they are.
- No scheduled task points at either folder. Winder and the links inside published pages were not checked.
- New PC: `scratch`, `sw_jobs`, `cad_scratch`, `wt2` and the build cache need not be copied.
