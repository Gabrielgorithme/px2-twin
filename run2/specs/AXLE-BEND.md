# AXLE-BEND: what the cam axle really carries in bending, at full draw, in a shot and in a dry fire, and the cheapest way to give it margin

## Why
CLAMP-BORE (12-23) found that the cam axle (needle roller 6 x 25, ISO 3096, at least 670 HV) bends as one beam between the two limbs' centres, not between the clamp bores. The table's row (span 17.2 mm, 695 MPa, u 0.53 at 4534.5 N) and `fe_bow.py` (`pin_end_hi` held to ground) both miss it. Hand check by the coordinator: each limb gives 2267 N, 21.6 mm from the cam's middle (limb strip centre), less a quarter of the 8.4 mm cam: 2267 x 19.5 = 44 200 Nmm on 21.2 mm3 = about 2080 MPa; CLAMP-BORE's solve reads 2160-2240 MPa, elastic, limb twist left out. The same ratio gives about 850-890 MPa at the 190 gr shot (1814 N). "One dry fire with no yield and no fracture" and fatigue at 25 000 cycles are real limits.

If the axle bends that much, other things follow that no table has: the clamps lean, the limbs twist, the needle bearing is loaded on its edges, and the cam's 0.4 mm room to the clamps shrinks.

## Inputs to use, not re-derive
- `docs/handoffs/CLAMP-BORE.md` on branch `run2/CLAMP-BORE` if it is not merged yet, `docs/dryfire/clamp_bore/bore.py`, `cycle.py` (loose axle, free end, symmetry).
- `docs/fe/crosscheck/bow_geom.py`, `fe_bow.py`; `docs/handoffs/ROLLER-TILT.md` line on axle bending; limb: 30 x 5 pultruded strip with R2.5 edges, E 37 (35 nominal) GPa, its torsion constants from the project's own limb work or a source (`assumed` with a band otherwise).
- Loads: cable 3481 N dry (axle 4534.5 N), 1814 N at the 190 gr shot, full draw and rest from the timeline (`pin_load_left`).
- `docs/procurement/shopping_list.csv` P17 (axle), P30 (Koyo HK0608).

## Lock lines
DESIGN_LOCK "Design target and limits", "CAD read-back first", "Precision", "Before reporting a breach".

## Files
- Change: `docs/axle_bend/`, the strength row(s) that read the 17.2 mm span (new rows beside the old ones, the old marked superseded), `docs/handoffs/AXLE-BEND.md`, `docs/cards/AXLE-BEND.png`
- Must not change: his CAD, limits, allowables; no purchase.

## Steps
1. Real lengths from today's exports of his CAD (the clamp STEP that `docs/dryfire/gains/cases.py` `step("clamp", "s31")` gives, CLAMP-BORE's read-back, `data/cad_exports/2026-12-22_*`; compare file dates and hashes in `OneDrive\PX2\Components`, SolidWorks is not needed; name any length you could not confirm): axle, bores, gap between the clamps, where each limb's middle is, how the two limbs of a side are tied (or not) to each other near the tip. Output: one sketch with numbers.
2. Free-body by hand, then one model of the half joint (axle, clamp and cap, a limb with its real twist stiffness over its free length and its root held as in the bow; symmetry at the cam's middle). Check it against the hand result with the twist stiffness set to zero. Output: axle bending at mid-length, limb twist angle, clamp lean, at rest, full draw, 190 gr shot, dry fire.
3. Strength: a sourced bending yield, bending fracture and fatigue strength for a through-hardened bearing-steel needle roller of 58-65 HRC, 6 mm (maker, handbook or paper, with the link); say how wide the band is. Give u for dry fire (yield, fracture) and for 25 000 cycles.
4. What follows from the bending: extra strain in the limbs from the twist against the 0.77 % limit at full draw, edge load and misalignment of the HK0608 against the maker's limit, the cam's room to the clamps on the side they lean to.
5. If a row is over 0.85: the options in order of least disturbance, each with u, grams, parts to buy or machine, and what else has to move. At least: the two clamps of a side tied together beyond the cam so the pair can't lean (a bridge or a cross screw), the limbs' load brought nearer to the cam, an 8 mm axle with its bearing. One coarse solve for the best one.
6. One simple picture for Gabriel: today, and the best option.

## Done when
The axle has honest numbers at the four loads with a sourced strength, the side effects are checked, and either it holds with its margin or Gabriel has one clear choice with one simple picture. Say plainly if no source allows a verdict.

## Size and budget
- Size: 3 agent-hours.
- Test budget: 10 min
- Memory class: light (this PC only, under 3 GB, one solve at a time through `tools/fe/memgate.py`; Winder is Gabriel's until he gives it back: do not use it)
- needs_sw: none (the lane is busy; step 1 works from today's exports)
- Audit tier hint: full

## Depends on
- Nothing.

## Out of scope; stop and park if
Changing his CAD. The dent in the clamp bore: it is judged again after this answer.
