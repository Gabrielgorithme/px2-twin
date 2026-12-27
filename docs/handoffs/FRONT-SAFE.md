# FRONT-SAFE: on hold after reading, nothing decided or computed yet

## Result (session 1, 2026-12-27)
Status: continue. The coordinator asked for room for a more urgent task. This session only read the inputs. No solve, script, sheet, picture or CAD change exists. No number below was checked by this task: each is quoted from the file named beside it.

## Numbers
Quoted, to be checked before use.
| Quantity | Value | Label there | Source |
|---|---|---|---|
| Cushion M3x8 tip to the bent limb, cocked only | 1.45 to 1.49 mm | simulated on solids | `C:/PX2work/scratch/ahead/BENCH-FRONT/AHEAD.md`, `cush.py` |
| Cushion: Ø2.5 hole at (-0.5, 0), 15 x 17 x 7.5 mm, TPU 95A | - | CAD record of 12-05 | `data/cad_sync/reference.json`, LimbCushion |
| Same gap in the older root study | 1.305 mm at least, as drawn | - | `docs/handoffs/STR-08.md` section 4 |
| Front cushion force per limb, 26 / 100 MPa rubber | 399 / 777 N | simulated / hardest case | `scratch/ahead/FEWER-SCREWS/AHEAD.md` |
| Clamp load of the FE-BOW model, and its axle load | 1985 N, 1844.5 N | simulated | `docs/handoffs/FE-BOW.md`, `FE-KNOB.md` |
| Axle load, 190 gr shot / dry fire, today's clamp | 1815 / 4750 N | simulated | branch `run2/LIMBCLAMP-ONE`, `docs/limbclamp_one/joint.py` |
| Axle load, dry fire, one-piece clamp | 4520 N; 4770 N highest of five 60 ms runs | simulated | `scratch/ahead/LIMBCLAMP-ONE/AHEAD.md` |
| Cap screw thread in the clamp | 2.9 mm | simulated on solids | `scratch/ahead/BENCH-FRONT/tiplocal.py` |

## What the reading showed
- **Cushion stiffness:** the root model (`docs/fe/limb_root/root2d.py`, `root_case`) draws the cushion as a solid block 7.0 long, 7.5 thick, 5.0 wide, with no hole. So closing the hole does not change that model's input; the real cushion's change is still to be worked out (FEWER-SCREWS says +2 % section, by hand).
- **Cushion gap:** `cush.py` covers the cocked pose only. Rest and dry fire are still to do.
- **FEWER-SCREWS** also proposes a printed button in place of the cushion's M3, which would leave no screw there at all. Its holder hole goes from 3.1 to 5.0, so it is a CAD change beyond this spec.
- **Cap screws:** FE-BOW ties the cap to the clamp at the two M3 places; the screw load was never read out. `docs/dryfire/clamp_bore/bore.py` and LIMBCLAMP-ONE's `joint.py` join the cap under its screws too. `bore.build` leaves a 0.6 mm gap between cap and clamp except at two Ø6.4 pads, which looks like the place to cut and read the force. Not tried.
- **Limb post nuts:** RETAINER-FLAT has no branch yet. Its work ahead says no to one pin and yes to two 3 mm pins, with no nut and no square corner.
- **LIMBCLAMP-ONE** is not merged (branch at 241bff8a when read); its cap and cap screws are unchanged below z 10.

## Decisions
None yet.

## Next steps
1. Read again only: `scratch/ahead/BENCH-FRONT/` (AHEAD.md, BUILD.md, `solids/`, scripts), LIMBCLAMP-ONE's and RETAINER-FLAT's newest results.
2. Confirm the geometry: hashes of LimbCushion, FrontLimbHolder, LeftCam, LimbClamp, ExtLimbClamp against the CAD records. Not done; a wide `find` over OneDrive ran past 2 min, so go straight to the PX2 folder.
3. Step 1, cushion: gaps at rest, full draw, dry fire, with M3x8 and M3x10; closed hole with 2 mm or more of rubber; stiffness; edit script.
4. Step 2, cams: turned-over fit on solids and the string's height; a shape guard, else Gabriel's milled dot with its stress (margin 1.3 kept) and visibility; edit script.
5. Step 3, cap screws: loads for shot and dry fire, both clamps, starting with `python -m tools.fe` cached solves (keys d4b41547a7c5951e and e3d47bc4971118e8 are today's clamp in a dry fire); then torque, threadlocker, check interval.
6. Step 4, post nuts: hand over to RETAINER-FLAT's result.
7. Step 5, relaxing the bow without a press: judge BUILD.md section 2 for safety (strap force, slip, a ratchet strap can over-bend the limbs). It is not in his string sheet yet.
8. Steps 6 and 7: lines in `docs/trigger_hw/bench_sheet.md` and `docs/strings/BUILD_STRINGS.md`, one picture per change in `docs/cad/FRONT-SAFE/`.
