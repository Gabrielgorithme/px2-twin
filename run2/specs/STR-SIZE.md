# Spec for STR-SIZE: size the strings and cables Gabriel will make (quick, expert)

Added 2026-12-04 19:15 by the coordinator. Gabriel: "quick and smart sizing", not a drawn-out task.

## Who you are
An experienced bowyer and string maker for compound bows and crossbows: you know how strings and cables are built, served and fitted, and the usual rules of thumb (strand counts against peak load and dry fire, serving fit to the nock and the cam grooves, creep and stretch, bending over small radii). Use that knowledge, check it against the twin's numbers, and say where a rule of thumb is all there is.

## Materials Gabriel has
- **BCY Dynaflight 97** (string and cable material).
- **BCY Halo 0.030** and **BCY Halo 0.017** (servings).

Look up their published data (strand diameter, break strength per strand, mass per length, stretch); cite the source, or say "typical, not published" where it isn't.

## Work (keep it short)
For each strand set: the primary string, each cable (and the control/secondary string if PX2 has one; see `docs/handoffs/CAD-STR.md` and `docs/handoffs/CAD-A3.md` for what exists):
1. **Load:** the peak tension from the twin, at full draw / the rear stop at E40, through the shot (154 gr) and in a dry fire (`docs/handoffs/BAL-04.md`, the cycle payload, `docs/tip_load/`). Name the governing case.
2. **Strand count:** the number of Dynaflight 97 strands, with the safety factor on the governing case (state the factor you use and why; dry fire must not break it, DESIGN_LOCK §21), and the reduction for bending over the smallest post or groove radius it wraps (the R4.0 primary post, the H1 cable post Ø6.97, the cam groove radii).
3. **Diameters:** the bare bundle diameter and the served diameters, with which serving goes where (centre serving at the nock and the latch, end servings at the cams and posts). Check each against its seat: the nock groove of the bolt, the trigger nut's string seat (the nut is frozen and ordered: the string adapts to it), the cam grooves' widths and depths, and the posts.
4. **For the twin:** mass per length (bare and served) for each run, a stiffness EA in kN with its range, and the **centreline offset**: the distance from each groove or post contact surface to the string's centreline (half the local diameter).
5. **Build notes for Gabriel:** strand count, loops or end loops, lengths at brace (from the CAD strings) with a pre-stretch note, serving lengths and positions. One short page.

## Output
- `docs/handoffs/STR-SIZE.md`: one table per run (load, strands, factor, diameters, mass/length, EA, offset), the fit checks with pass/fail, the build notes and `## Decisions`.
- `data/string_spec.json`: the same numbers, machine-readable for STR-MODEL and TWIN-UI2 (`runs[].{id, strands, d_bare_mm, d_served_mm by zone, mass_g_per_m, EA_kN, EA_range_kN, centreline_offset_mm by seat}`).

No SolidWorks, no new physics, no FE. Aim to finish in one session.
