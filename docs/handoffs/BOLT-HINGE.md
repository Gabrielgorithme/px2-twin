# BOLT-HINGE: the M2 hinge screw can bend in a dry fire; an M3 x 10 from the kit in its place holds at u 0.41

## Result (session 1, 2026-12-28)
Status: ready.
- **The 280 N never reaches the hinge.** It is the string's push on the front tip of the bolt hold arm (208 N back, 188 N up) for about 5 microseconds. The arm weighs 1.8 g and takes the kick; the hinge gives, and carries **52 N at most** with today's screw, over 266 simulated dry fires (18 hit the arm; hardest push 839 N).
- **Today's M2 still fails, once in 266:** it stands out 5 mm from the bracket's ear to the arm's middle. u 1.20 in 8.8, 1.71 in stainless; next run 0.81 in 8.8.
- **The stop can't take it:** the worst push goes back along the arm, the stop only pushes up. Pressed down, the arm levers on it: up to 194 N on the stop.
- **Change: M3 x 10 socket screw instead of M2 x 10.** The stiffer hinge carries 71 N: **u 0.41 in 8.8, 0.59 in stainless.** Still 0.52 (8.8) if the string pushes 25 % harder. Bracket tapped M3, arm hole reamed 3.0: same set-ups, tools already on the list.
- **Spring hole's rim: at most 104 MPa, u 0.54** (was 466 MPa with all 280 N).
- **A smooth 3 mm pin is worse here:** it tilts in the soft 2.5 mm ear (u 1.02 beside its hole) and nothing keeps the arm on it.
- Two caveats: the ear hole's very edge is a sharp corner in the model (u 0.83, then 1.04 on a finer mesh; 0.52 and 0.48 at 0.3 mm from it), so a tiny mark there is possible. That needs threadlocker in the thread; a loose thread reads u 0.99.
- No CAD changed. Scripts ready, **never run in SolidWorks**. Follow-on of the bracket and arm edits he accepted, geometry only: no question.
- Auditor first: `replay.py` (`_run`, `check`) and the 5.0 mm lever.

## Numbers
Load: simulated on assumed inputs. Yield: 5052-H32 193 MPa; screws 640 (8.8), 450 (A2-70), 1100 (12.9). Files in `docs/fe/bolt_hinge/`.
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Dry fires read / that hit the arm / hardest push | 266 / 18 / 839 N | - | - | simulated | `hits.json` |
| Hinge load, M2: worst, next five runs | 52; 35, 34, 31, 29, 28 N | 43 N bends an 8.8 | - | simulated | `hinge.json` |
| M2 x 10 in 8.8 / A2-70 / 12.9 | 769 MPa | 0.85 | **1.20** / 1.71 / 0.70 | hand on simulated | same |
| Hinge load, M3: worst, next five | 71; 62, 50, 42, 39, 36 N | 171 N bends an 8.8 | - | simulated | same |
| **M3 x 10 in 8.8** / A2-70 / 12.9 | 264 MPa | 0.85 | **0.41** / 0.59 / 0.24 | hand on simulated | same |
| M3 load, other hinge or stop stiffness, damping / push +25 % | 63 to 76 / 88 N | 171 N | at most 0.45 / 0.52 in 8.8 | simulated | same, `spread` |
| Ear, M3 thread held both sides: 0.3 mm off the hole, two densities | 100, 92 MPa | 193 | 0.52, 0.48 | simulated, two densities (8 % apart) | `hold.json`, `:0.4t`, `:0.27t` |
| Same, worst of three load directions (also the spring hole's rim) | 104 MPa | 193 | 0.54 | simulated, one density | `2.675:-43:49:0.4t` |
| Ear, thread with play / smooth 3 mm pin, 0.3 mm off the hole | 191 / 197 MPa | 193 | 0.99 / 1.02 | simulated, one density | `2.675:-64:29:0.4`, `3:-67:29:0.4` |
| Bend and plate | 36 MPa | 193 | 0.19 | simulated, one density | same |
| Stop screw's push on the tongue / tongue 0.3 mm off its sharp corners / in them | 194 N / 103 / 148 MPa | 193 | 0.53 / 0.76, not a converged value | simulated, one density | `tongue.json` |
| Arm: wall round the 3.0 hole | 0.7 mm (was 1.2), 77 MPa | 460 | 0.17 | hand | `hinge.json` |
| Arm's side play at the foot, loosest fit | 1.98 mm (was 1.80) | - | hold-down left 0.93 (was 0.955) | hand | same |
| M3 head to spring / bracket / Tensioner | 3.5 / 6.7 / 9.8 mm | 0 | free | from the CAD mesh, at rest | - |

**Model.** The arm as an elastic beam of his CAD's section, held by the hinge (screw and ear, the ear's give from FE) and the stop (12 kN/mm, from FE); every push played at 1 microsecond steps. A still push gives the lever law within 0.3 %, a short kick the hand value within 2 %. The string runs used an arm with a rigid hinge, so the pushes are on the high side. Left out: play in the hole, the ear's own mass.

**Runs.** DRYFIRE-HITS, GUIDE-HOLD and GUIDE-GLUE: the same 30 sets of inputs, with several shapes of the bolt guide. The later swings are chaotic, so each run is another throw. The worst one is on the chosen guide (closed pockets). The runs live in worktree scratch; `hits.json` keeps every push on the arm.

**Shapes.** His live arm and bracket files have the SHA-256 recorded by SMALL-EDITS-CAD. The bracket studied is EAR-AND-NECK's new ear, not yet drawn.

## Picture
`docs/cad/BOLT-HINGE/hinge.png`: today against new.

## Decisions
- 2026-12-28 Decided: M3 x 10 screw; alternatives: the stop first (it can't push that way), a 2 or 3 mm pin (nothing keeps the arm on, needs a clip; the ear is squashed), M2 in 12.9 (u 0.70, but no 12.9 M2 x 10 socket head found in one search, and M2 heads carry no grade mark); why: geometry first, any kit screw passes.
- 2026-12-28 Decided: all 266 kept runs instead of DRYFIRE-HITS' 60; why: its worst push of 280 N was chance, 839 N turned up later.
- 2026-12-28 Decided: tongue and stop screw stay as drawn.
- 2026-12-28 Corrected: EAR-AND-NECK's "an 8.8 M2 bends at about 118 N" is 43 N on the thread's core with the 5.0 mm lever; its "buy 8.8, not 12.9" no longer matters.

## Next steps (for POSTS-SCREWS-CAD)
1. On a copy first: `docs/cad/FEWER-SCREWS/bracket_edit.py` (now also hinge tap drill 1.6 → 2.5, bracket 1453.09 mm³), then `docs/cad/BOLT-HINGE/hinge_edit.py` (arm hole 2.0 → 3.0, 612.90 mm³; M2x10 out, M3x10 in). Both pass `tools/cad_rehearse.py check`. Sketch-quality, edit-test and patch-audit tables come from that session.
2. The drawn spring's ear leg starts 1.46 mm from the hinge axis: it will overlap the M3 by 0.04 mm. Move that leg's start 0.3 out in `Sketch3D_EarLeg`; on the real spring bend it clear.
3. **Buy list:** K20 becomes "M3 x 10 socket head ISO 4762, any grade, 1, from the kit: hinge of the bolt hold arm"; the M2 x 10 goes out. T04's M2 tap has no other use listed. T01's 3 mm reamer does the arm.
4. **Bench sheet / list notes:** tap the ear M3 (2.5 drill). Ream the arm 3.0, never larger. Spring's inside at least 3.4 mm: wind it on a 3.2 drill if the 3.0 rod leaves it tight. Head 0.2 off the arm, arm must swing by its own weight, then threadlocker in the ear's thread (it matters: see caveat).
5. After the resync: `px2_twin/web/3d/checks/small_movers.py` looks for the hinge by the name "M2x10".
