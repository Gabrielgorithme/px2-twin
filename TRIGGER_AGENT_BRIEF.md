# PX2 Trigger & Latch Redesign — Agent Brief v2 (2026-11-30)

Read [`AGENT_GUIDE.md`](./AGENT_GUIDE.md) first. This brief replaces the 2026-11-29 brief.

## 0. Why there is a v2

The first trigger agent's V2 design was audited on 2026-11-30 and deleted. All tests and every check showed PASS, but the geometry was unusable:

- **Sear and trigger tips were knife edges** (38° and 48° included angles). The sear tail was 0.035 mm wide 0.05 mm above its tip. The "1.80 / 1.54 mm" section widths that passed were measured *outside* the engaged zone.
- **The nut bore on its corner, 0.03 mm from the sear's nose edge.** The faces were 2.5° out of parallel, so the "R30 crown" never carried load. The reported 422.7 MPa Hertz figure was fiction; the real figure is about 5 GPa with a 0.2 mm deburr.
- **Shifting the sear pivot by 0.05 mm (z down or x back), or the trigger pivot by 0.05 mm (z up or x forward), made the sear break after 0.25° of trigger travel.** The tolerance sweep never moved the sear or trigger pivots.
- **The release-dynamics check was scripted** (hard-coded roll-off angle, hook tip, string height), checks were tuned to land just under their limits, and a test threshold was quietly lowered.
- **Inside corners were sharp,** including one 0.06 mm under the sear tip. The as-machined part would not have matched the simulated one.

The baseline CAD geometry (`frozen_2026_11_29`) also has corner contacts: the sear nose corner sits 0.0 mm from the nut contact and 0.013 mm from the trigger contact. **Don't treat the baseline as a model either.**

**The goal is a mechanism Gabriel can machine and trust, not a green scorecard.** A justified FAIL with numbers is a good result. A PASS obtained by relaxing a threshold, redefining a check or tuning toward a limit is a failure of the task.

## 1. Hard boundaries

1. **No SolidWorks.** Don't call SolidWorks MCP tools or edit anything in `Assemblies/`, `Components/`, `Bearings/`, `Fasteners/`. Another agent owns the CAD.
2. **`Handoff_2026-11-29/` is read-only.** Reading it is fine, especially `CAD_CHANGES_2026-11-29.md` and `data/cad_temp/px2_outlines.json`.
3. **Work only inside `DigitalTwin/`.** Use the venv: `C:\Users\gabri\.venvs\px2-twin\Scripts\python.exe -m pytest -v`.
4. **Don't modify** `cad_baseline.json`, `frozen_2026_11_29.json`, `frozen_cad_nut_z16.json`, `2026-11-29_baseline.json`, or the other sims (`draw_force`, `carriage_statics`, `slider_beam`, `stow_kinematics`).
5. **Frame B everywhere** (mm, N, MPa, deg). Convert only through `px2_twin/core/frames.py`.
6. **Never lower a threshold, widen a limit or redefine a check** to make something pass. If you believe a rule in §3 is wrong, stop and ask Gabriel.
7. **Provenance is honest.** Hand formulas with assumed constants are `assumed`, not `simulated`. If you can't compute something properly, don't add a check for it.

## 2. Gate 0: constraints (Gabriel answered 2026-11-30; confirm the open items)

Write `docs/trigger_v2/00_constraints.md` from this table, close the open items, and **send it to Gabriel before designing**.

| Item | Decided / known | Open |
|---|---|---|
| Nut pivot | B (−185.99, 16.0), matches CAD NutV2 | — |
| Nut thickness | **6.8 mm** in CAD (midplane ±3.4); twin assumes 6.5 → use 6.8 | — |
| Bolt groove | 3.0 mm wide, floor z_B 22.5, already in CAD (CAD_CHANGES §10); flat-tang 2.5 × 12 mm nock | Not in scope |
| Gap between MidPlates | MidPlates are 4 mm (gap **7 mm**, y ±3.5) only for x ≥ −189.5 (Cut-MidRearRelief). **Behind x −189.5 they stay 2 mm → gap 11 mm (y ±5.5)** (HANDOFF §7 step 1; TRANSLATION_SHEET MidPlateV2) | Confirm with the CAD agent (via Gabriel). The nut straddles x −189.5 |
| Sear and trigger widths / count | Up to ~10 mm available behind x −189.5 (11 mm gap, minus clearance). CAD has "TriggerLeft/Right" | One part or two plates? Use the width to cut stresses |
| Pins and bores | Twin assumes Ø3.0 pin in a Ø3.05 bore | Real fit and bore length per part |
| Envelope around the trigger | Old body outline: plate opening front edge at x −201.13, z 0; Ø3 hole at (−201.14, 8.25) | Current handle / guard geometry; what's in that hole |
| **Tooling** | **Smallest end mill Ø2 mm** → milled inside corners ≥ R1.05. Gabriel can also **engrave a line and hand-file to it** for features the end mill can't make | — |
| **Materials** | **Nut, sear and trigger bodies in 7075-T6, no heat treatment. Contact faces are hardened knife-blade inserts** (see §2.1) | — |
| String load | 517 N nominal, 600 N overload | — |

### 2.1 Contact-insert concept (Gabriel's decision)

Gabriel has already explored this route and it is the baseline:

- **Bodies:** 7075-T6 (E 71 GPa, Sy ≈ 503 MPa), milled with Ø2 mm.
- **Contact faces:** hardened utility / snap-off knife blades (SK5/1095, ~Rc 58–62; ground flat, ~0.65 mm or ~0.5 mm thick; can be stacked in pairs and bonded). Cut by snapping on the score lines or with a diamond disc.
- **Fitting:** bonded with toughened epoxy (Loctite EA 9492 or 3M DP460) into a groove or pocket in the 7075. The **ground flat face of the blade is the contact surface. The blade's sharp edge never bears load, and is stoned/broken (≈0.1 mm) and kept out of the contact.**
- **Load direction:** the contact load must press the insert *into* its pocket (compression and shear on the bond, **never peel**). The pocket's backing wall carries the bearing load, not the adhesive.
- **Pocket depth sets the face position** (Z-zero accuracy), not the insert's edges. Edge fit can be hand-filed.
- The agent must design the pocket shapes to the tooling: Ø2 mm milled, plus engraved-and-filed features where needed. Anything that relies on hand filing is flagged as such and gets a wider tolerance (±0.05 mm) in §4 Gate 3.

## 3. Design rules (acceptance criteria)

These are proposed defaults. Gabriel confirms or edits them at Gate 0, and they are then frozen. Every rule must hold **at nominal and at every tolerance case in §5**.

| # | Rule | Target |
|---|---|---|
| R1 | Nut–sear contact distance to any edge or corner of either part | ≥ 1.0 mm (after edge breaks) |
| R2 | Nut–sear face parallelism at latch | ≤ 0.5° |
| R3 | Sear–trigger flat-to-flat engagement after 0.1 mm edge breaks | 0.8–1.0 mm |
| R4 | Sear–trigger contact distance to any edge or corner | ≥ 0.3 mm |
| R5 | Tooth thickness *inside* the engaged zone (inscribed Ø within 0.5 mm of contact, `tools/latch_audit.py`), counting insert + 7075 backing | ≥ 1.5 mm for sear and trigger; 7075 backing behind each insert ≥ 1.0 mm |
| R6 | Hold angle over the whole sear–trigger face (load at either end) | −2° to −5° (self-closing); never > 0° at any tolerance case |
| R7 | Trigger travel to break (creep) | 2–4°, ≥ 1.5° at every tolerance case |
| R8 | Pull force at r_finger 38 mm | 15–30 N for μ 0.05–0.30; never > 45 N |
| R9 | Stresses | (a) Insert-on-insert contact on the **real** edge break / land, with width misalignment from pin clearance included, below the allowable for ~Rc 58 blade steel (state the source). (b) 7075 bearing under each insert ≤ 250 MPa (≈ Sy/2). (c) Bond: load presses the insert in; any residual bond shear ≤ 10 MPa (≈ 30 MPa lap shear / 3). (d) 7075 tooth/lever root bending SF ≥ 2 on 503 MPa at 600 N |
| R10 | Inside corners | Milled: ≥ R1.05 (Ø2 tool) + check; no inside-corner fill within 0.3 mm of a contact or overlapping a neighbour (`latch_audit.py --tool-r 1.0`). Sharper corners only as flagged **engrave + file** features, never at a load-bearing 7075 root |
| R11 | Bore wall | ≥ 1.5 mm on every part (no per-part exceptions) |
| R12 | Closer bushing / dwell | Existing: `max_interf_mm == 0`, `min_push_deg ≥ 12°` at ±0.4 mm / ±2° |
| R13 | Envelope | ≥ 0.5 mm from frame and handle geometry confirmed at Gate 0, in all states |
| R14 | Solver convergence | Every reported result identical at the solver step and at half step |

## 4. Method and gates

**Gate 1 — concept on paper.** Write `docs/trigger_v2/01_concept.md`:
- Free-body statics of nut → sear → trigger at 517 N and 600 N.
- Lever ratios, contact-line position relative to each pivot (this sets the hold angle), and tooth motion per degree of trigger.
- Target dimensions: land lengths, engagement, tooth thickness, face angles.
- Expected pull force, creep and stresses, *derived by hand before any sim*.
- A simple sketch (matplotlib is fine).

**Stop and send it to Gabriel.**

**Gate 2 — parametric as-machined profiles.**
- Build each part from **features**: pivot boss, engagement faces (length and angle), tooth body, edge breaks, root reliefs, fillets. Never from hand-placed vertex lists. Edge breaks and the tool radius go *into* the generated outline.
- Each part is a function of named parameters. The export contains both the parameters and the contours.
- Run `python -m tools.latch_audit --preset <candidate> --out audit_out`, then **open and look at the contact renders**.
- **Stop:** send Gabriel the renders plus a table of R1–R11 at nominal.

**Gate 3 — tolerance and robustness.**
- Run `python -m tools.latch_audit --preset <candidate> --tol` (sear and trigger pivots ±0.05/0.10/0.15 mm, opposed pairs, trigger stop ±1°, two solver steps).
- Add: profile offset ±0.02 mm per milled engagement face and ±0.05 mm per hand-filed one, insert seating error ±0.03 mm (pocket depth and bond line), edge break 0.05–0.2 mm, nut-pivot / closer corners (existing sweep), and a Monte Carlo of at least 300 runs with all contributors.
- Report the worst case for each rule.
- **Stop:** send Gabriel the table. Iterate the design, never the rules.

**Gate 4 — CAD handoff.**
- `data/cad_snapshots/trigger_v3_spec_B.json`: feature parameters, closed CCW contours in Frame B, pivots, fits, materials, spring torques, edge breaks and the tolerances actually verified.
- A one-page `docs/trigger_v2/04_handoff.md` for the CAD agent: sketch dimensions, not polylines.

**Final review.** After Gate 3, a separate reviewer (a fresh agent or Gabriel) runs the audit tool independently. You don't grade your own design.

## 5. Twin fixes required (do these first, before Gate 1)

1. **Cache key.** `latch_contact.design_cache_slice` must include a sha256 of the resolved `profile_spec_file` *contents*. Proven bug: editing the spec returned the old result from cache. Add a test.
2. **Corner-contact check.** Add a `latch_contact` CheckResult that FAILs when a contact point is within 0.3 mm of a convex corner. This is R1/R4 at nominal; tolerance cases go through the audit tool. The baseline will show WARN or FAIL here; that is correct.
3. **Convergence.** Key latch results must be checked at two solver steps (R14). Known artifact: in the deleted V2, sear z +0.05 mm captured at step 0.025 but not at 0.05.
4. **Tests regenerate geometry** from the parameters and compare it to the committed spec JSON.
5. **No dynamics claim** unless it integrates real contact geometry. Otherwise leave release dynamics out, or tag it `assumed` with a WARN.

`profile_spec_file` loading and the extra `LatchSpec` fields in `core/schema.py` stayed in place after the cleanup. Reuse them.

## 6. Reporting rules

- Every checkpoint message contains: what changed, the R1–R14 table (nominal plus worst tolerance case), the contact renders, and open questions.
- State numbers with their source (hand calc, sim, audit tool). Never round a FAIL into a PASS.
- If a rule can't be met inside the envelope, say so and propose options (e.g. wider parts, a different pivot, a different material) for Gabriel to choose from.
- Keep `DigitalTwin/` clean. Scratch work goes in `scratch/` (gitignored); delete it when done.
