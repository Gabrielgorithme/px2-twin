# Audit CAD-01 #3 — PASS
Branch `task/CAD-01`, commit `fb5c7be` (base `6bbf405`), audited 2026-12-01 by AUD-M on the MSI.

The one finding of audit #2 (the word "measured" on CAD reads) is fixed, in the pack, the builder and the report. No number moved: apart from the new `provenance` keys, every json file is identical to the commit audited in #2, and the meshes, raw reads and SolidWorks extraction script have an empty diff. I re-ran the acceptance checks with my own script and rebuilt the pack from the generator; both agree with the commit. I would build on this pack.

## What it has to do (A.1, my words)
Give the twin a complete, read-only copy of the SolidWorks assembly that other lanes use without opening the CAD:
- one entry per PX2 component, keyed by component name;
- its mesh, mass, centre of mass, inertia tensor, material and density;
- its pose in Load and in Preload, both in frame B (mm), with the world-to-B transform and a residual;
- the groups of parts that move together.

BAL-01 takes cam, limb-tip and limb masses and inertias from it; VIS-02 draws both configurations from it. A wrong frame, a missing part or a wrong provenance label becomes a wrong launch model, a wrong picture or a wrong badge. The CAD must be left exactly as found.

## Assumptions: mine vs the builder's
| Topic | Mine, from primary sources | Builder | Difference |
|---|---|---|---|
| Frame B, Preload → B, inertia convention, aggregates, joints | As in audits #1 and #2 (HANDOFF §2, my SolidWorks read of audit #1) | Unchanged: 0 numeric differences against `69a9a29` | None |
| Provenance | `measured` is a physical measurement only (North Star §2). CAD geometry is the `CadSnapshot` layer (`AGENT_GUIDE.md` §1.2). A CAD mass is CAD volume × a database density with an unconfirmed material: `assumed` | Geometry "read from the CAD (CadSnapshot layer)"; mass, CoM, inertia, density and group membership `assumed`; material assignment "CAD, not confirmed"; `measured_values_in_pack: 0` | None. This is the split asked for in audit #2 |

## Findings
None.

## Earlier findings
| Audit | # | Was | Now |
|---|---|---|---|
| #2 | 1 | "measured from CAD" in README line 3, `manifest.json`, `mass_properties.json`, three times in the report; quoted onward in request TRIG-1796079951 | 0 occurrences of "measured from CAD" in the pack; the only two in the report quote the finding. No value anywhere in the six json files carries the label `measured` or `validated` (walked every string). `source.provenance` is a dictionary in `manifest.json` and both mass files; `transforms.json` and `groups.json` have their own `provenance`. README lines 5 to 15 give the label per quantity with the sear example (3.46 g as exported, 3.61 g in 7075, 10.07 g in 4140). Report lines 35, 37, 48, 75, 103 and 108 now say `assumed`. The corrections to the two requests that had carried the word exist on `origin/main`: `ops/requests/done/TRIG-1796080834.md`, `STR-1796080838.md`; the CAD-00 leftovers are in `CAD-1796080841.md`, which the supervisor attached to CAD-02 (`ops/decisions/SUP.md`, 00:26). Reproduce: `grep -rn -i "measured" data/cad_exports/2026-11-30_v1/README.md data/cad_exports/2026-11-30_v1/*.json ops/reports/CAD-01.md` |
| #1 | 1 to 4 | Preload mesh links, hidden parts in aggregates, mesh check Load only, joints Load only | Still fixed. Re-checked from the top, numbers below |

## Checked and fine
Commands run from the repository root of the branch; `PY = C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe`. My script is `C:\PX2work\run\AUD-M.scratch\r3\c1.py`.

- **The rework changed strings only.** `git diff --stat 69a9a29 HEAD -- data/cad_exports`: 8 files, 75 insertions, 5 deletions, every hunk a `provenance` block, the README provenance table, or the new comparison tool. `git diff 69a9a29 HEAD -- data/cad_exports/2026-11-30_v1/raw data/cad_exports/2026-11-30_v1/meshes data/cad_exports/2026-11-30_v1/checks.json data/cad_exports/tools/sw_extract_cad01.py` is empty. `PY data/cad_exports/tools/cmp_provenance_only.py 69a9a29` prints `True` for all six json files; I read the tool (11 lines, it strips only keys named `provenance`) and read the json diff hunks myself.
- **Reproduction (C).** `build_cad01.py` rerun in a scratch copy (`AUD-M.scratch\r3\repo`): exit 0, `diff -rq` against the commit reports no difference.
- **Acceptance 1, entries.** 211 components in the raw Load read, 211 entries in `mass_properties.json`, `mass_properties_preload.json` and `transforms.json`, identical key sets, none missing, none extra. 205 parts, 6 subassemblies, 0 with `kind: null`. 0 parts without an existing mesh file or without a group; 90 of 90 STL files referenced.
- **Acceptance 2, frame.** `manifest.json → frames`: Load identity; Preload pure translation x +231.72386 mm; landmark residuals 0.0033 to 0.0035 mm, unchanged since audit #1, where I checked them against SolidWorks and HANDOFF §2. 422 rotations, all proper (det +1, orthonormal to 1e-6).
- **Acceptance 3, no save.** Newest `*.SLD*` under OneDrive\PX2 is `PX2.SLDASM`, 2026-11-30 07:04. Nothing was written after the export. The rework did not open SolidWorks.
- **Acceptance 4, mass sum.** Σ physical parts 1889.3224 g Load and 1892.1881 g Preload; top-level rows give the same; `__assembly__.mass_g` the same (0.000 %).
- **Acceptance 5, BAL layout.** 24 children under `A. Cam-1` and 24 under `MirrorA. Cam-3`, all five requested fields present, none with a null mass. Limbs 65.882 g, "GFRP UD glass-epoxy (bow limb)", 1.90 g/cm³.
- **Inertia sanity.** 404 tensors (both configurations): all symmetric, positive definite, and within the triangle inequality.
- **Mesh spot check, own STL integration.** LeftCam 7108.9 mm³ against 7099.2 (+0.14 %), Sear 1282.5 against 1282.9, NutV2 731.9 against 732.9. Density × mesh volume gives 19.19, 3.463 and 1.976 g against 19.168, 3.464 and 1.979 g in the pack.
- **Gaming (F).** `git diff --name-status 6bbf4053f9f9 HEAD`: 106 files, all added, all under `data/cad_exports/` or `ops/reports/CAD-01.md`. No test, threshold, preset, snapshot or frozen file touched. No check inside the builder was changed in this round.
- **Provenance (H).** Covered above. "Validated" appears nowhere in the pack or the report.
- **Report claims.** Six non-merge commits, as stated. Requests CORE-1796079944, STR-1796079948, TRIG-1796079951 exist on the branch; the three corrections exist on `origin/main`. The decisions-log entry of 00:05 exists.
- **Public-repository hygiene.** No credential, token or e-mail address in the added files. 13 MB in total, no file over 5 MB.
- **Tests.** `PY -m pytest -q`: exit 0 (log `C:\PX2work\run\AUD-M.scratch\r3\pytest_r3.log`; the doubled `-q` hides the count). The clone is clean afterwards.

## Not checked, and why
- **SolidWorks was not opened this round.** The rework is a rebuild from the committed raw reads, which I compared with SolidWorks in audit #1 (211 poses, 17 parts by a second path, assembly mass and CoM). The lock was not taken.
- **Whether the CAD's materials and densities are right.** Cannot be settled from the CAD. The pack now says so on every mass. Until TRIG and CORE settle the latch materials, no latch-part mass from this pack should enter a model.
- **The visible-only assembly inertia and the Preload subassembly rows against SolidWorks.** No SolidWorks reference exists for them; they rest on the parallel-axis composition, which I reproduced independently in audit #2 (2e-4 %). Not repeated here because the numbers are identical.
- **Full mesh integration on all 392 instances.** Done in audits #1 and #2; the meshes have an empty diff since. Three parts spot-checked this round.
- **The two Preload string meshes** remain 1.2 to 1.3 % low in volume and inertia. Stated in the README; accepted in audit #2 because the meshes are for drawing and no mass comes from a mesh.
- **Mesh watertightness, group membership by motion for carriage, lever, midarm and sliders, mate states in Preload, interference.** As in audit #1: not possible or not in scope for a two-pose read-only export. CAD-02.
- **BAL's and VIS's readers.** Neither is on this branch, so the pack was not fed to a consumer.
- **Tests for the pack.** None under `tests/` (not a CAD lane path); requested from CORE (CORE-1796079944).

## Out of scope (does not change the verdict)
1. **A fourth label.** The pack marks geometry as `"CAD"`, which is none of `assumed` / `simulated` / `measured`. It is the truthful description and matches the `CadSnapshot` layer, and I asked for it in audit #2. VIS and CORE need to decide how the viewer badges it; it must not be mapped to `measured`.
2. **Local paths in the raw reads.** `raw/cad01_load_raw.json` (211) and `raw/mesh_index_raw.json` (90) hold absolute `C:\Users\<user>\OneDrive\PX2\...` paths. Same exposure as 19 files already on main; one repository-wide clean-up task if the supervisor wants the Windows user name out of a public repository.
3. **CAD-00 outputs still say "measured from CAD"** (`docs/cad/CAD-00_baseline_2026-11-30.md`, the CAD-00 snapshot's `provenance`, `ops/reports/CAD-00.md`). Now an acceptance line on CAD-02.
4. **CAD content noted in audit #1** (latch parts 6061-T6, Load cams 0.12 mm lower in z than in Preload, limbs 0.10 mm off centre in y, `Coincident3` active while the body floats): passed on by the builder to TRIG, STR, CORE and CAD-02.
