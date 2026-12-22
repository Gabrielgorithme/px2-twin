# TOOL-RULE-SWEEP: r 0.75 was taken as a maximum at seven corners; three of them, all on the cam, could still gain

## Result (session 1, 2026-12-22)
Status: ready.
- **The list is `docs/mfg/FLOOR_FILLETS.md`**: every hit classified (maximum / not a maximum / wall-to-wall), each capped corner with its u,
  ranked, with the room and three proposed tasks. No solve, no CAD edit, no verdict changed.
- **Seven corners were capped by the wrong rule.** The right carriage plate (u 0.951) is already fixed in his CAD by PLATE-ROUNDS-CAD (0.846,
  branch not merged yet). Three need nothing: left plate 0.687, LimbClamp 0.501, sear steps 0.498.
- **Three are open, all on the cam, 190 gr shot, fatigue:** H1 boss root 0.940, floor to lobe wall 0.937, string-post root 0.928.
  A plain larger round barely fits at any of them. A wide, low blend, like the one already at the hub, is the promising shape
  for the two roots; not solved.
- **Fillets alone won't bring the cam under 0.85:** its highest spots (0.955, 0.953) are outer edges of the raised floor.
- Over u 1: only the cam in a dry fire (1.3-1.5, linear), known, waiting for DRYFIRE-REJUDGE. Nothing over 1 in normal use.
- Auditor first: the ranking table against `docs/cam_floor/factors.md`, `docs/cam_h1_oval/fe_results.json` and FE-1212 lines 409, 723, 800.

## Numbers
All stresses simulated, quoted; cam values x 0.9606 (Ts 1348.7 / 1404.0 N) on 338 MPa.

| Quantity | Value | Limit / target | u | Label | Source file |
|---|---|---|---|---|---|
| Cam H1 root, R0.5 | 330.6 -> 317.6 MPa | 338 / 0.85 | 0.940 | simulated, converged | docs/cam_h1_oval/fe_results.json |
| Cam floor to lobe, R0.5 | 329.7 -> 316.7 MPa | same | 0.937 | simulated, converged | docs/cam_floor/factors.md |
| Cam post root, R0.5 | 326.5 -> 313.6 MPa | same | 0.928 | simulated, converged | docs/handoffs/FE-1212.md:409 |
| Cam R4.5 top edge (not a fillet) | 336.0 -> 322.8 MPa | same | 0.955 | simulated, converged | docs/cam_floor/factors.md |
| H1 root with a plain R0.6 | about 301 MPa | same | about 0.89 | estimate, r^-0.3 assumed | FLOOR_FILLETS.md |
| Floor strip width at the hot spot / at its end | 0.89 / 0.27 mm | - | - | computed from the CAD steps | docs/fe/fe1212/GABRIEL_CAM_EDIT.md |

## Decisions
- 2026-12-22 Decided: u re-expressed on 338 / 460 MPa (ledger #24); alternative, each note's own allowable; why: one scale to rank on.
- 2026-12-22 Decided: the right plate is listed as done from the PLATE-ROUNDS-CAD branch and the file's save date; why: his CAD already has it.
- 2026-12-22 Decided: `MACHINING_NOTES.md` changed only in its opening paragraph and a new sear section; why: PLATE-ROUNDS-CAD rewrites the
  plate section, and two edits there would collide.
- 2026-12-22 Decided: old scripts and handoffs with the wrong wording are listed, not edited (spec).

## Next steps
None for this task. For the coordinator, lines to correct (read-only to me):
- `run2/lock/2_build.md:51`: "r 0.2, 0.5 and 0.75 only" (12-13 10:15) and "the shape one of his tools leaves (r 0.2 / 0.5 / 0.75 ...)"
  (13:45). Add: "flat end mills only; ball end mills have no upper limit (12-21, ledger #33b)".
- `docs/established/PLATE-R075-CHECK.md:3`: "requires the r 0.75 corner-radius end mill" -> "at least r 0.75"; on the right plate it is
  superseded by the 1.2 mm round once PLATE-ROUNDS-CAD merges.
- `docs/established/PLATE-FIX.md:3`: same supersession for the right plate.
