# Audit CAD-01 #2 — REWORK
Branch `task/CAD-01`, commit `69a9a29` (base `ba9553f`), audited 2026-12-01 by AUD-M on the MSI.

The four findings of audit #1 are fixed, and I re-derived the new numbers independently: they are right. One finding remains, on provenance (standard H). It is a wording fix in the builder's strings, the README and the report; no SolidWorks read, no change to any number. I passed this point in audit #1 ("Provenance (H)" under "Checked and fine"). That was wrong, and the supervisor's note of 23:57 (`ops/decisions/SUP.md`) left the ruling to this audit.

## What it has to do (A.1, my words)
Give the twin a complete, read-only copy of the SolidWorks assembly that other lanes use without opening the CAD:
- one entry per PX2 component, keyed by component name;
- its mesh, mass, centre of mass, inertia tensor, material and density;
- its pose in Load and in Preload, both in frame B (mm), with the world-to-B transform and a residual;
- the groups of parts that move together.

BAL-01 takes cam, limb-tip and limb masses and inertias from it; VIS-02 draws both configurations from it. A wrong frame, a missing part or a wrong label becomes a wrong launch model, a wrong picture or a wrong provenance badge. The CAD must be left exactly as found.

## Assumptions: mine vs the builder's
| Topic | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Frame B, Preload → B, inertia convention | As in audit #1 (HANDOFF §2, own SolidWorks read) | Unchanged in the rework: 0 of 211 poses and 0 Load part rows differ from the commit audited in #1 | None |
| Both configurations drawable | Every part component needs a mesh link, whatever its suppression state | Same now: 205 of 205 | None |
| Aggregates | A subassembly or assembly value must describe physical parts and sum to the declared assembly mass | Physical content in the main fields, SolidWorks row under `including_hidden` | None. Decision logged in `ops/decisions/CAD.md` |
| Joints | Mates read with Load active describe Load only; must say so | Says so; 11 suppressed mates listed; mirrored side explained | None |
| **Provenance** | North Star §2: `measured` is a physical measurement ("No physical measurement is planned yet"). `AGENT_GUIDE.md` §1.2 keeps CAD reads (`CadSnapshot`) apart from "physical measurements with provenance tags". A CAD mass is CAD volume × a database density. | "Every number is **measured from CAD**", in the README, `manifest.json`, `mass_properties.json` and the report | **Finding 1** |

## Findings
Run from the repository root of the branch.

| # | Finding | Numbers | Reproduce |
|---|---|---|---|
| 1 | **The pack labels its numbers "measured". Nothing in it was measured, and the masses rest on assumed densities and unconfirmed material assignments.** The label appears in `README.md` line 3 ("Every number is **measured from CAD**"), `manifest.json → source.provenance`, `mass_properties.json → source.provenance`, and three times in the report (lines 24, 26, 37). The same sentence does add "not a physical measurement", but the reserved word is what travels: request `TRIG-1796079951` already quotes "nut 1.98 g, sear 3.46 g, measured from CAD". Those two masses are CAD volume × 2.70 g/cm³ because the CAD assigns 6061-T6 to the latch parts, while the twin's preset has the sear as "7075-T6 + SK5 blade" and CORE's request `CAD-1796080245` says the twin uses 7075 for the nut and 4140 steel for the sear. The viewer will badge every number with one of the three labels, and "one measurement updates everything" depends on `measured` meaning a physical measurement. A cam, limb or sear mass carried as `measured` would never be flagged as waiting for a scale. **Fix (strings only):** drop the word "measured" for CAD reads. State per quantity: geometry (poses, volumes, meshes, landmark positions) is read from the CAD (the `CadSnapshot` layer); masses, centres of mass and inertias are `assumed` (CAD volume × database density, with the CAD's material assignment, not confirmed); nothing in the pack may be carried as `measured`. Change the `provenance` string in `build_cad01.py`, rebuild, and correct README line 3 and report lines 24, 26 and 37. A machine-readable field next to the free text (for example `"provenance": {"geometry": "CAD", "mass_com_inertia": "assumed"}`) would stop the next reader from guessing. | Sear: 3.464 g as labelled (1282.93 mm³ × 2.70). The same volume is 3.61 g in 7075 and 10.07 g in 4140: up to 2.9 × the "measured" value. Nut: 1.979 g; 2.06 g in 7075; 5.75 g in 4140. 6 uses of "measured from CAD" in the pack and report, 0 physical measurements. | `grep -n -i "measured" data/cad_exports/2026-11-30_v1/README.md data/cad_exports/2026-11-30_v1/manifest.json data/cad_exports/2026-11-30_v1/mass_properties.json ops/reports/CAD-01.md` and `python -c "import json;c=json.load(open('data/cad_exports/2026-11-30_v1/mass_properties.json',encoding='utf-8'))['components'];[print(n,c[n]['mass_g'],c[n]['material'],round(c[n]['volume_mm3']*7.85/1000,2)) for n in ('A. Slider-1/Sear-1','A. Slider-1/NutV2-1')]"` |

That is the only finding. Nothing else needs to change; please do not touch the numbers.

## Earlier findings (audit #1): all fixed
| # | Was | Now, checked by my own script (`C:\PX2work\run\AUD-M.scratch\r2\b1.py`, `b2.py`) |
|---|---|---|
| 1 | 6 Preload-only parts with `mesh: null`, `kind: null`; temp path in `file` | 0 parts without a mesh (205 of 205), 0 `kind: null` in the three files, 90 of 90 STL files referenced, none missing, no temp or absolute path in any `file` field. The 9 new links are the right files: 4 limbs → `25mm_Limb_Preload`, 2 strings, 3 `IgliCoating`. The check now covers every part component and fails the build. |
| 2 | Subassembly rows and assembly CoM counted hidden parts | Top-level rows sum to 1889.3224 g (Load) and 1892.1881 g (Preload), equal to `__assembly__.mass_g`. My own parallel-axis composition from the part rows reproduces all 12 subassembly rows (6 per configuration): mass to 1e-4 g, CoM to 1e-5 mm, inertia to 2e-4 %. `A. Handles-1` 701.156 g, `A. Slider-1` 233.051 g. `including_hidden` is exactly the old SolidWorks row (877.197 and 236.722 g, inertia difference 0). Assembly CoM Load (−229.2497, 0.4083, 1.1286): equal to my SolidWorks read of audit #1 to 4 decimals. Assembly inertia: my composition agrees to 2e-4 % in both configurations. |
| 3 | Mesh check Load only; Preload strings outside 1 % | Check runs on 196 + 196 instances and all 90 files. My own integration gives the same worst cases: Load 1.00 % volume, 0.11 mm, 1.03 % inertia; Preload primary string −1.26 % / 1.32 %, secondary −1.17 % / 0.09 mm. The README states the two exceptions and that no mass comes from a mesh. Not re-tessellated; accepted, the meshes are for drawing. |
| 4 | Joints Load-only without saying so | `joints_configuration`, `mates_suppressed_in_Load` (11 = 9 at PX2 level + 2 in A. Slider, matching `raw/cad01_mategraph.json`), `mirrored_side` are present and correct. 57 active joints unchanged; no suppressed mate is left among them. |

## Checked and fine
- **Reproduction (C).** `build_cad01.py` rerun in a scratch copy: exit 0, every output byte-identical to the commit (`diff -rq`).
- **The rework broke nothing.** Against the commit of audit #1 (`b7b1390`): 0 pose or group changes in `transforms.json`; 0 changed fields in the Load part rows; in Preload, 128 part rows differ in inertia off-diagonals by at most 3e-15 of the largest diagonal term (rounding order of terms near 1e-11 g·mm² on axisymmetric screws), nothing else. `in_physical_total` unchanged.
- **Inertia sign, both configurations.** Own mesh integration on all 392 instances: no off-diagonal has the opposite sign. Body parts have the same inertia in Load and Preload to 1.7e-6.
- **Gaming (F).** `git diff --name-status ba9553f HEAD`: 105 files, all added, all under `data/cad_exports/` (CAD lane) plus the report. No test, threshold, preset, snapshot or frozen file touched. Inside the builder the checks were widened, none loosened; the builder now exits non-zero when the entry, aggregate or mass-sum check fails.
- **Read-only.** No `*.SLD*` file under OneDrive\PX2 is newer than 2026-11-30 07:06; `PX2.SLDASM` is still 07:04:33. The rework did not open SolidWorks; neither did I this round.
- **BAL request.** Layout as asked; 24 children under `A. Cam-1` and 24 under `MirrorA. Cam-3`, none with a null mass; limbs carry "GFRP UD glass-epoxy (bow limb)", 1.90 g/cm³, in the file of the configuration that resolves them.
- **Acceptance lines 1 to 4.** 211 entries in each of the three files with identical keys; frame and residuals as in audit #1 (unchanged); mass sum 0.000 %.
- **Claims in the report.** Decisions-log entry exists (`ops/decisions/CAD.md`, 00:05). The three requests exist (`ops/requests/CORE-1796079944.md`, `STR-1796079948.md`, `TRIG-1796079951.md`). Midarm ↔ carriage mates `Concentric4`/`Concentric5` are suppressed in Load, as reported.
- **Tests.** `python -m pytest -q`: exit 0 (log `C:\PX2work\run\AUD-M.scratch\pytest_r2.log`; the doubled `-q` hides the count).
- **README sign count.** It says "128 of 128 asymmetric parts"; `checks.json` says 256 votes, which is 128 per configuration. Consistent, not a finding.

## Not checked, and why
- **SolidWorks was not opened this round.** The rework is a rebuild from the committed raw reads, which I checked against SolidWorks in audit #1. The visible-only assembly inertia (new in this round) has therefore no SolidWorks reference: it rests on the composition, which reproduces SolidWorks to 1e-13 % wherever SolidWorks gave an aggregate (6 subassembly rows, Load assembly with hidden counted) and on my independent composition.
- **Preload aggregates against SolidWorks.** No subassembly row was read in Preload; only the assembly mass and CoM were. Same composition code as Load.
- **Mesh of `IgliCoating-2/-3/-4`.** These are suppressed in both configurations, so no SolidWorks value exists to compare. They link to the same file as the four resolved instances of the same part.
- **Preload suppression state of the mates.** Not in the raw read; stated by the builder; CAD-02.
- **BAL's reader.** `px2_twin/sims/shot_energy/` is still not on main or on this branch. BAL should note that subassembly rows changed meaning since the first commit (physical content now).
- **Whether the CAD's materials and densities are right.** That is the substance behind finding 1 and cannot be settled from the CAD.
- **Mesh watertightness, group membership by motion, interference.** As in audit #1; unchanged.
- **Tests for the pack.** None under `tests/`; requested from CORE by the builder.

## Out of scope (does not change the verdict)
1. `raw/cad01_load_raw.json` and `raw/mesh_index_raw.json` hold absolute local paths (`C:\Users\<user>\OneDrive\PX2\...`, 211 and 90 times, plus 4 SolidWorks temp paths each). The same path is already in 19 files on main (`AGENT_GUIDE.md`, the CAD-00 snapshot), so it is not new exposure and not this task's to fix. If the supervisor wants the Windows user name out of a public repository, that is one repository-wide clean-up task.
2. `ops/reports/CAD-00.md` line 10 uses the same "measured from CAD" label. Same correction, another task.
3. The latch-part material mismatch (CAD 6061-T6; twin 7075 / SK5 / 4140) is already with TRIG and CORE. Until it is settled, no latch-part mass from this pack should enter a model.
