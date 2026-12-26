# HOLDER-THREAD: the riser's first thread at the rear limb holder holds as drawn; M4 x 8 at 2.4 N·m, tightened twice

## Result (session 1, 2026-12-26)
Status: ready. No CAD change, no part change. Nothing here is measured.
- **Dry fire: first thread u @DRYU@** (thread-root mean stress on 460 MPa, @DRYN@). The old 484 MPa (u 1.05) came from the glued edge of the earlier
  model. With real M4 threads in contact, the riser's face at that spot reads 239 MPa, u 0.52.
- **25 000 shots: first thread u @FATU@** (@FATN@), under the 0.85 target. How sure: it depends on assumed inputs (below), and without
  the cap at the metal's flow stress it reads @FATUN@.
- **A longer screw or a countersink does not help fatigue:** M4 x 10 gives 0.79, a Ø4.4 x 90° countersink 0.84-0.88. Both rejected.
- **Torque in the order list: 2.4 N·m**, about 3.3 kN per screw (2.7-4.1 kN), tightened twice. Holder, pin, screw and thread were read at both ends;
  the tightest are the riser's pin hole (0.84) and the holder (about 0.88 expected) with little preload.
- **Weak points of this proof:** flank friction is assumed. With frictionless threads the screw rocks and fatigue reads 1.95, so the threadlocker is part of
  the design. The front screw was not solved with real threads.

Auditor first: `docs/dryfire/holder_thread/thread.py` (docstring: method), `read.py` (how u is made), `thread.json`; then the torque bullet in
`SHOPPING_LIST.md`.

## Numbers
Limits: 460 MPa yield, 338 MPa at 0 -> max for 25 000 cycles (7075-T6, rule 24), 276 MPa holder (6061-T6). Assumed in every row: friction 0.15 unless said,
thread-root radius 0.05 mm, yield curve, preload. FE = CalculiX, riser within 3 mm of the screw, real M4 x 0.7 rings, driven by HOLDER-CAD's model.
"Light" = 18 k nodes.

| Quantity | Value | Limit / target | u | Label | Source |
|---|---|---|---|---|---|
| Hand: pull / side load at the thread, dry fire | 3375 / 326 N | - | - | simulated (HOLDER-CAD's model) | `hand.json` |
| Hand: shear, first thread with a third of the pull | 146 MPa | 266 MPa (yield in shear) | 0.55 | computed | same |
| First / second thread's real share of the pull | 14 / 21 % | - | - | simulated, two densities | `thread.json` |
@ROWS@
| Holder, dry fire, preload 2.69 kN (low end) | 234 MPa | 276; target 0.85 | 0.85, about 0.88 on a fine mesh | simulated, one density (+4 % expected from HOLDER-CAD) | `holder_ends.json` |
| Holder, dry fire, 4.09 kN (high end), screw seats | 231 MPa | 276 | 0.84 | simulated, one density | same |
| Holder, shot, worst at 1.77 / 3.44 / 4.10 kN | 215 / 208 / 221 MPa | 276 | 0.78 / 0.75 / 0.80 | simulated, one density | same |
| Riser's pin hole, dry fire, 2.69 kN | 386 MPa | 460 | 0.84 | simulated, one density | same |
| Preload mostly lost (1.77 kN), dry fire: holder / riser's pin hole | 250 / 436 MPa | 276 / 460 | 0.91 / 0.95 | simulated, one density | same |
| M4 12.9 screw, dry fire, 2.69 / 4.09 kN | - | - | 0.37 / 0.56 | simulated | same |
| Preload at 2.4 N·m, K 0.18 (0.16-0.20, wrench 10 %) | 3.33 kN (2.70-4.13) | - | - | computed, K assumed | `hand.json` |
| Preload lost if the faces settle 8 µm | 1.95 kN | - | - | computed, 8 µm assumed | same |

- The low end is over the 0.85 target on the holder by about 0.03 and under yield. The second tightening is there because one tightening could lose up to
  1.95 kN, which would put the joint below the lowest solved case.
- Local strain at the thread root (0.05 mm notch): 0.13-0.25 % in a dry fire, 0.44-0.52 % in the first shot at 3.44 kN, then it stops growing.
- Fatigue: Smith-Watson-Topper on the worst plane, sqrt(max x amplitude) against 239 MPa (338 / √2), the worse of load-on and load-off.

## Decisions
- 2026-12-26 Decided: keep M4 x 8 and the plain mouth; alternatives M4 x 10, countersink Ø4.4 x 90°; why: u 0.79 and 0.84-0.88 against 0.80, and the
  countersink's thin edge is crushed.
- 2026-12-26 Decided: 2.4 N·m, both screws of each holder; alternatives 2.2-2.8; why: centred on 3.3 kN; higher torque loads the thread, lower the pin hole.
- 2026-12-26 Decided: tighten twice; why: settling is the largest loss, and it costs nothing.
- 2026-12-26 Decided: judge the thread by the section mean and fatigue, not the point stress in a 0.05 mm notch; why: that point yields once, then stops.
- 2026-12-26 Decided: front screw taken as covered by the rear one, not solved; why: about 10 % less pull, a bit more bending, 423 against 444-467 MPa in the
  glued model. An argument, not a result.
- 2026-12-26 Decided: my first M4 x 10 reading (0.68) is withdrawn; it left out the load-on swing. `thread.json` holds the corrected 0.79.

## Follow-up for the next CAD session (text only)
Add to the holder's `AssemblyNote`:
> Both screws 2.4 N·m, tightened twice: first dry, before the pin hole is milled and reamed; at final assembly with wet medium threadlocker, then loosened
> and tightened again to 2.4 one at a time before it sets. Never without threadlocker. Deburr the riser's thread mouths only, no countersink.
