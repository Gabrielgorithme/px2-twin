# KNOB-B-MESH: knob B's margins hold on finer meshes, with the arm's ringing counted

## Result (session 1, 2027-01-01)
Status: ready. No CAD change. Method written and committed before the first finer solve (`d5c112d1e`, `docs/dryfire/knob_mesh/METHOD.md`); what changed in it after first results is listed at its end.
- **Knob's thread: an endless peak of the model** (glued thread). It climbs 25 to 50 % at each halving: 573, 734, 1080 MPa in a dry fire. Read at a distance (critical distances, sourced; lengths assumed) it settles: **u 0.57 dry fire, 0.71 in 25 000 shots with ringing**. The twin's 0.80 and 0.71 stand.
- **Hole's upper edge: settled, 263 MPa, u 0.57** (261 to 263 on four meshes). The 357 was one node of a coarse contact mesh. In a shot the hole's worst place is the screw's seat, 7 mm lower: fatigue u 0.52 -> **0.58** with ringing.
- **Screw at its first thread**, on nominal stress as its limit is meant (VDI 2230): fatigue u 0.36 -> **0.12**, dry fire 0.42 with the twist of tightening.
- All under 0.85 with the screw as sold. **Above it: a screw with no bevel at its end, up to u 0.92** in fatigue at the last thread. Cure, solved and free: keep the screw's own end, never saw it flat (line added in `knob_b/README.md`).
- **Weakest input:** the fatigue length, 0.13 mm. At half of it the first thread reads 0.94: over the target, under 1.

Auditor first: the change list in `METHOD.md` (the bevelled screw end came after a first result of 0.85 to 0.92), then the two pins.

## Numbers
Simulated on assumed loads: play 0.02, clamp about 4.2 kN, friction 0.2; 5050 N dry fire, 1520 N shot. 7075: 460 MPa yield, 338 fatigue. Files in `docs/dryfire/knob_mesh/`.
| Quantity | Value | u | Label | File |
|---|---|---|---|---|
| Thread, raw peak, dry fire, 0.15 / 0.075 / 0.0375 mm: first | small 573 / 734 / 1079, large 595 / 758 / 1107 MPa | none: endless | simulated | `thread.json` |
| Same, last thread | small 644 / 871 / 1095, large 638 / 870 / 1093 MPa | none: endless | simulated | `thread.json` |
| Depth of metal over 460 MPa there | 0.07 first, 0.11 mm last | | simulated, elastic | `thread.json` |
| Thread at 0.41 mm, dry fire, two finest meshes | first 251 / 239, large 260 / 245; last 260 / 249, large 252 / 246 MPa | 0.57 | simulated, 2 to 6 % apart (over 5 % only on the largest knob, u under 0.6), higher kept | `judge.json` |
| Thread at 0.13 mm, shots with ringing, small knob | u 0.658 / 0.660 on the two finest meshes, x 1.02 real thread | 0.67 | simulated, two densities | `judge.json` |
| Same, largest knob (x 1.055, from the coarse whole solves) | swing 50, mean 249 MPa on the small one | **0.71** | simulated | `judge.json` |
| Last thread, same | swing 28, mean 245 MPa | 0.58 | simulated | `judge.json` |
| Last thread, screw with no bevel | swing 45, mean 391 MPa | **0.92** | simulated, upper bound | `judge.json`, `verdict` |
| First thread if the fatigue length were half | | 0.94 | sensitivity | `judge.json` |
| Square corner of the D6.4 bore, dry fire | 263 MPa; 321 with no bevel | 0.57; 0.70 | simulated | `judge.json` |
| Hole's upper edge, dry fire | small 263 on 0.3 and 0.15 mm, 261 at 0.0375 where the old peak was; large 263, one density | 0.57 | simulated | `edge.json` |
| Same, shots with ringing | swing 39, mean 54 MPa | 0.26 | simulated, one density | `judge.json` |
| Hole at the screw's seat, shots with ringing | coarse / fine 0.58 / 0.54; without 0.52 / 0.52 | 0.58 | simulated, whole solves | `judge.json` |
| Screw, nominal half swing with ringing | 31 of 256 MPa | 0.12 | simulated | `judge.json` |
| Screw, dry fire, nominal 295 MPa with 105 of twist | 940 MPa | 0.42 | simulated, twist by hand | `judge.json` |
| Ringing, times the swing at once | first thread 1.16, last 1.35, upper edge 1.24, seat 1.36 | | simulated, 30 shots, worst of 3 meshes, 2 dampings, 2 directions, 3 % off in frequency | `ringfactor.json` |

The cut-outs agree with the whole solve 1 mm inside the bar within about 12 MPa. The real M6 thread reads 410 to 600 MPa at the very surface of its roots under the squeeze alone: over 460 on a skin, as any tightened thread does. The `no yield` rule is judged here at 0.41 mm, not at that skin.

## Pins, old -> new
| Test | Old | New |
|---|---|---|
| `test_effort.py`, hole's fatigue at the design case | 0.52 | 0.58, ringing counted |
| `test_effort.py`, screw's swing | 0.36 | 0.12, nominal stress |

Not moved: knob 0.80 / 0.71, hole edge 0.78 on yield, screw core 0.57. The edge's own value is now 0.57, but `test_the_design_table_is_the_two_studies_own` holds the row above every node of KNOB-B-CHECK's solves. That is a check, not a pin, so I left it: the row reads high and its note says so.

## Tests
Run by name: `test_effort.py` 21 + 227 passed, `test_effort_timeline.py` 4, `test_twin_honest.py` 2. Not run: `test_line_endings.py`, the rest of `test_effort.py` (targeted list). Text files checked for CR: none.

## Decisions
- 2027-01-01 Decided: cut-outs driven by the finished solves; alternative a finer whole solve; why: 10 GB already at the present mesh, the limit is 6. One cut-out (edge, 0.15 mm) took 6.2 GB.
- 2027-01-01 Decided: the screw as sold, with its bevelled end, is the result; the dead stop is shown as an upper bound; why: the dead stop was an omission of the slice, no bought screw is made so.
- 2027-01-01 Decided: fatigue on the finer whole solves, swing times the place's ringing; alternative the whole solves at 2070 N; why: the first gives more swing.
- 2027-01-01 Decided: yield rows unchanged, only notes; why: they read on the safe side, see Pins.
- 2027-01-01 Decided: both fatigue rows come through `docs/cad/CAD-RESYNC-KNOB/effort_rows.py`, which now reads `judge.json`.

Not solved: play of 0.03 on the finer mesh (KNOB-B-CHECK's u 0.91 was the raw node), the screw's head corner and socket, loosening.

## Next steps
None.
