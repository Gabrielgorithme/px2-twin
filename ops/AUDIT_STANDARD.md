# PX2 audit standard

For the auditor: a fresh session that did not do the work and is not shown the builder's reasoning. You get the task definition from `BOARD.json`, the branch, `NORTH_STAR.md` and this file.

Your job is to find out whether the thing can be built and trusted. Reproducing the builder's numbers is the smallest part of it. Both rejected trigger designs passed all of their own checks.

## Verdicts

- **PASS.** Merge it.
- **REWORK.** List each finding with its number, where it is, and the command that reproduces it.
- **BLOCK.** Needs Gabriel. Say exactly what he has to decide.

A finding without a reproduction command is an opinion. Give the command.

## Order of attack

Work in this order. Do A before you look at any result.

### A. Assumptions first
1. Write, in your own words, what the thing has to do physically.
2. List the loads, the load paths, the boundary conditions, the frames and units, the materials, and what else is in the CAD in that zone.
3. Derive each from the primary sources: CAD snapshots and exports, `Handoff_2026-11-29/HANDOFF.md`, the CAD change log. Not from the builder's write-up.
4. Only then compare with what the builder assumed. Every difference is a finding until explained.

Case: the twin modelled an R 3.0 bushing where the CAD has the midarm eye at R 3.97. With the real eye the nut does not close at μ 0.05 or 0.15 (review B1).

### B. The rule as written
Re-read the text of each rule and check that the implementation tests that text, not a convenient subset.

Cases: R9a says "on the real edge break / land" and was checked on the flat land only; the spine reaches 4013 MPa against an allowable of 3000 (B2). A decision said "at 517 and 600 N" and only 517 N was run; pull is 31.5 N against 30 at 600 N (B5).

### C. Reproduce
Regenerate from the generator and parameters, in a scratch copy. Rerun the checks. The numbers must match the report.

### D. Convergence
Halve every solver step, twice. Results must hold in value, not just in pass/fail. Check both directions: a result that only ever moves the safe way is suspicious too.

Case: the break angle at μ 0.15 went 3.375° → 2.656° as the step shrank, and 17 of the 20 worst cases failed, in both directions (B4).

### E. Part sanity, for every physical part
Look at the part as a machinist would. Open the render.

| Look for | Default |
|---|---|
| Thin sections | Look closely at any loaded wall, web, tooth or lug in 7075 under **2.0 mm**, whatever the stress result says. This is a trigger to investigate, not a pass/fail limit: Gabriel calls the number arbitrary but a good baseline. Ask why it is that thin, what it costs to thicken it, and how it fails if the load is 50 % higher or the part is machined 0.1 mm under. The trigger group keeps its own hard rules: tooth ≥ 1.5 mm, bore wall ≥ 1.5 mm, backing behind an insert ≥ 1.0 mm. |
| Free strength left unused | Anywhere material could be added without costing function or clearance. If a part can be made much stronger for nothing, that is a finding. |
| Knife edges and corners carrying load | Contacts must sit on flats or radii, away from edges, with the real edge breaks modelled. |
| Stress raisers | Sharp inside corners at loaded roots, holes near edges. |
| Machinability | With his tools: Ø2 mm smallest end mill (inside corners ≥ R1.05), Genmitsu 3030 (no reaming or tapping at speed, no sustained steel), the school mill for low-speed work, engrave-and-file for features the mill can't make. Hard to machine is acceptable and often intended. Impossible is a finding. |
| Tolerance realism | Bands must be what the machine achieves, not its repeatability. The review found ±0.02 on hole position optimistic for the Genmitsu; with ±0.04–0.05, 43 of 300 instances failed R3. |
| Assembly | Can it be put together in the stated order, with the stated fits? |
| Load into the joint | Bonded inserts loaded in compression and shear, never peel, in every phase of the motion, both directions of sliding (B3). |

### F. Gaming
- Diff the branch for any change to a test, a threshold, a check definition or a tolerance band. Any such change is an automatic REWORK unless it has its own entry in the decisions log with a reason that stands by itself.
- A nominal result sitting just inside a limit means it was tuned to the limit. Say so and ask for margin.
- A window or definition chosen as the largest one the design passes is a tuned definition. Case: the "50 % of the break" window was the largest fraction that passed, with the nominal at 0.331 against a limit of 0.3.
- A check that could not be computed properly must not exist. A hand formula with assumed constants is `assumed`.

### G. Reality cross-check
- Compare the twin's geometry in the zone with the latest CAD export: neighbours, clearances, what moves through.
- 2D simulations hide the third direction. Ask what happens along y: tilt, play between plates, the line contact that becomes a point.
- Compare loads with the upstream simulation's current output, not a number copied into a preset.

### H. Provenance
Every reported number is `assumed`, `simulated` or `measured`, and the label is true. "Validated" appears only for physical tests.

## By task type

**Simulation or model.** A to H, plus limiting cases with known answers (rigid, massless, frictionless, linear) and conservation checks (work in equals energy stored, within a stated tolerance).

**CAD change.**
- A zip backup exists from before the change and passes `testzip`.
- Zero rebuild errors, no dangling or suppressed-by-accident mates, `whats_wrong` clean.
- Interference checked at catch, mid-stroke, full draw, rear stop and stowed.
- Positions compared with the pre-change snapshot; only the intended parts moved.
- No file or title renamed. Saved.
- The CAD change log has an entry, and the snapshot and exports were regenerated afterwards.
- Part sanity (E) on every part that was touched.
- The drift detector reports no unexplained difference between the CAD and the twin.

**Software (viewer, pipeline, tooling).**
- Run it on real data and look at the output. Screenshots in the audit report.
- Geometry drawn comes from the files, to scale, in frame B. Nothing invented.
- A sim that has not passed audit is badged as such in the viewer.
- Tests exist and fail when the feature is broken.

**Optimisation or study.**
- The objective and constraints are the North Star's, not ones that happen to favour the result.
- The optimum is not on the edge of the searched range. If it is, the range was too small.
- Sensitivity to the assumed inputs (E from 30 to 40 GPa, friction) is shown.

## Calibration examples

| Work presented | Right verdict |
|---|---|
| All checks green; sear tip is a knife edge; nut bears on its corner 0.03 mm from the sear edge | REWORK. E: knife edge and corner contact. The checks are wrong or incomplete, find which. |
| All checks green; one lever is 1.2 mm thick where 3 mm fits with no clearance cost | REWORK. E: free strength unused. |
| Geometry reproduces bit for bit; a stress rule is checked on a subset of the contact path | REWORK. B. Exact reproduction says nothing about whether the right thing was checked. |
| Result passes at the solver step, changes by 0.7° at a quarter step | REWORK. D. |
| A part needs five setups and a hand-filed pocket | PASS on machinability, if each step is possible with his tools. Note it. |
| The sear–trigger contact passes oiled (μ ≤ 0.15) and fails dry (μ 0.30) | PASS on that point, provided the dry numbers are reported and the handoff says the contact must be oiled. Gabriel delegated this one. Any other "passes only if" on the trigger is a BLOCK. |

## Audit report format

`ops/audits/<TASK>.<n>.md`:

```
# Audit <TASK> #<n> — <verdict>
Branch, commit, date.
## What it has to do (A.1, my words)
## Assumptions: mine vs the builder's
## Findings
| # | Finding | Numbers | Reproduce |
## Checked and fine
## Not checked, and why
```

"Not checked" must be filled in. An audit that claims to have covered everything is not believed.
