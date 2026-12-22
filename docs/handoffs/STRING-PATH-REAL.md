# STRING-PATH-REAL: all three places are only the drawn line; no real rub, no computed length or force to correct

## Result (session 1, 2026-12-22)
Status: ready.
Decided: no change to the CAD, the sims or the drawing. All numbers: simulated poses of p2_sized on CAD mesh px2_2026-12-21.
- **Which line is right:** the viewer asks for `smooth: true` plus the ring-down (`cycle.js` 601-610). For the slider plates that answer
  matches the CAD's bearing edge; the raw one does not. At the knob and the cam both answers carry the same wrong line.
- **1. Cable in the knob screw / knob (2.33 / 1.50 mm): drawn line only.** The served line starts at the knob's centre, because the cable's eye
  turns about it. The viewer replaces that end by the eye in the knob's groove (`animate.js` `knobThroat`). The real eye bears on the groove floor
  (R6, meant) and stays 0.77 mm from the screw head, with knob metal between.
- **2. String in the slider plates (1.94 mm): raw answer's line only.** It runs straight past the nut and ignores the tooth. In the viewer the
  string goes round the nut, then the tooth's R1.5 round, as in the CAD: meant contact.
- **3. Cable in the cam after the shot (1.20 mm): drawn line only, and the viewer does show it.** The cam turns 3.3° past rest while the cable's end
  point is kept from rest, up to 1.34 mm off. The real cable lies on its groove floor (1.121 mm from it, its own radius).
- **Computed values:** cable length, hand-over forces and past clearances do not use the wrong part of these lines. One small effect: a bolt
  shot keeps the cable's direction from rest after the shot, at most 0.48° off with the default 250 gr bolt, so at most 0.8 % of the cable's pull points sideways.
- Auditor first: `docs/string_path_real/places.png`, then `results.json` (from `measure.py`).

## Numbers
Distance from the cord's centreline to the CAD surface, mm; minus = inside. A touching cord reads its own radius.

| Place | Raw answer | Viewer's answer, as served | What the viewer draws | Real line | Cord radius | Label |
|---|---|---|---|---|---|---|
| Cable to knob screw | -1.21 | -1.21 | 2.25 (eye) | 2.25 | 1.479 (served eye) | simulated geometry |
| Cable to knob | -0.40 | -0.40 | 1.44 (eye) | 1.44, on its groove | 1.479 | simulated geometry |
| String to slider tooth, nut taking over | -0.99 | 1.26 | 1.26 | 1.34 on the round, 1.26 at the inner edge | 1.336 (served) | simulated geometry |
| Cable to cam, after the shot | -0.08 | -0.08 | -0.08 | 1.12 | 1.121 (bare) | simulated geometry |

Checker depth = drawn radius minus this distance (string 0.948, cable 1.121), which gives back 2.33, 1.50, 1.94 and 1.20 within 0.03 mm.
In the viewer's answer the checker finds no slider plate contact; the drawn string clears it by 0.31 mm because it is drawn at its bare diameter.

| Does the wrong line change a computed value? | Number | Answer |
|---|---|---|
| Cable length: starts at the knob centre, the eye's throat is a fixed 14.0 mm out | 1.29 mm height step adds 0.006-0.007 mm | no |
| String length while the nut takes over: raw line 1.3-2.0 mm short per half | forces come from `string_handover`, which has the detour | no |
| Cocking force: raw line still drawn on the old plate edge, 10 mm from the centre | the build solves on the CAD tooth (5.9 mm, R1.5) | no |
| Cam clearances (CAM-FLOOR 1.03 mm, set by the wrapped string) | after-shot cable is 14.2 mm from that floor end | no |
| Cable direction after the shot | 0.48° at most (default 250 gr bolt); the bolt's ring-down keeps it too, less far off | under 1 % of cable pull |

Bearing edges (step 4), CAD mesh:
- Knob groove floor R6 and cam disc R9.5: far above the cable's radius.
- Tooth outer round R1.5, against a string radius of 1.336: larger, but only just. Safety factor 11.55 (CAR-W, simulated).
- Tooth **inner** edge, about R0.3, is under the string's radius. The string touches it only while the nut takes over, climbing 0.56 mm at up to
  15.6°, with 205 N in the string (about 56 N per tooth). CAR-W planned this contact and asked for that R0.2-0.3 edge break. Even judged
  as a sharp edge, the safety factor is about 9 (hand estimate, CAR-W's rule, assumed strand strength) against 2.5 needed.
- Optional proposal, not needed: R0.5 there, the most the tooth's 0.5 mm of flat allows.

Geometry against today's CAD: the later edits (KNOB-M6X20-CAD, PLATE-ROUNDS-CAD) changed the screw's length and two corners of the right plate, away
from these contacts. No new CAD read-back was made. Only the default 250 gr bolt was checked, not 190 gr or a dry fire.

## Decisions
- 2026-12-22 Decided: leave the after-shot cable line as is; alternative: recompute its tangent point at each cam pose. Why: it is a held point,
  marked `held` in the answer, not a wrong sign or radius (the spec's condition), and a visible change must ship as an option.
- 2026-12-22 Decided: leave the raw answer's string line; the viewer does not use it.
- 2026-12-22 Decided: no change to the tooth's inner edge; the contact is planned and the margin is large.
- 2026-12-22 Seen, not changed: `string_handover.py` puts the tooth's outer face at 6.0 mm; the CAD and the build say 5.9. It lengthens the
  drawn half string by at most 0.06 mm. STR-HAND's sensitivity gives +3.7 % on the nut's force midway, nothing at either end.

## Next steps
None for this task. For the coordinator: `test_limb_root_twin_browser` failed in this task's merge, and **main fails it without this branch**.
Run alone on main 18cd6945 (12-22 14:49) it gave the same distances to 4 digits as the merge run: p50 0.131-0.141 mm (limit 0.05), max
16.9-17.5 mm (limit 1.0), all four limbs, the far points at the tip patch. This branch adds only docs. On 12-21 the test failed twice in
main's suite and passed alone; it no longer passes alone. Cause not found, first bad commit not known (a run on this branch's older
base timed out with no result, another copy of the test running beside it).

To repeat the study: `python -m docs.string_path_real.measure` (about 8 min), then `python -m docs.string_path_real.picture`.
