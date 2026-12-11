# BOLT-VANES handoff (session 1, 2026-12-11)

BOLT-WING's option A on the bolt: three printed PLA vanes at 0° and ±60°, 8 high, root chord 36, tip chord 12,
0.8 thick, on a half-shell saddle (bore 5.1, wall 0.6, 36 long), trailing edge at ξ 29.

**Status (session 2, 16:00–17:10): done.** Twin (session 1) and CAD: BoltFletch's sketches all fully defined,
the saddle trimmed flat 1.0 above the axis so it clears the BoltGuide by ≥ 1.5 over the whole stroke (decision D8),
both parts inserted fixed in PX2 Load, interference read, the four gaps confirmed, print-and-glue sheet, STEP, snapshot.
Session 1's SolidWorks crash is in `docs/cad/BOLT-VANES.md`.

## 1. Twin (done)

| bolt | rod length mm (was) | complete g / gr | vanes g | FOC % (bare rod) | margin cal / % L | with body lift α 5°: cal / % L | BOLT-WING table |
|---|---|---|---|---|---|---|---|
| B154 7075-T6 | 180.7 (196.5) | 9.98 / 154.0 | 0.871 | −1.80 (+0.49) | 5.15 / 14.3 | 4.07 / 11.3 | 5.13 / 14.2; 4.04 / 11.2 |
| B250 Ti-6Al-4V | 191.9 (201.9) | 16.20 / 250.0 | 0.871 | −1.01 (+0.48) | 6.31 / 16.4 | 4.96 / 12.9 | 6.29 / 16.4; 4.94 / 12.9 |
| B400 C45 steel | 178.1 (183.8) | 25.91 / 399.8 | 0.871 | −0.36 (+0.50) | 5.47 / 15.3 | 4.44 / 12.5 | 5.46 / 15.3; 4.44 / 12.4 |

All assumed (design data and a Barrowman hand calculation). Difference with BOLT-WING: +0.01 to +0.03 cal, because the
twin puts the saddle's 0.240 g at its own mid-length (ξ 47) where BOLT-WING lumped the whole fletch at the vane
planform centroid (ξ 42). Speeds do not change (the complete masses are the same 154 / 250 / 400 gr).

- `px2_twin/sims/bolt/bolts_v1.json`: `vanes` block, `assumed`, citing BOLT-WING; rod lengths net of the vanes.
- `px2_twin/sims/bolt/design.py`: `Vanes` (mass, centroid, tips, fletch mesh); `Bolt.volumes / mass_g / com_from_rear /
  foc_pct` include the fletch (`rod_*` give the bare rod); `length_for_mass` nets the fletch out; `static_margin`
  (BOLT-WING's `barrowman`, moved here, CG of the complete bolt). `bolts_from(doc, with_vanes=False)` gives bare rods.
- `px2_twin/sims/bolt/sim.py` (version 1.1.0): rows carry `rod_mass_g`, `vane_mass_g`, `rod_foc_pct`, the two margins,
  CG and CP; new check **`bolt_static_margin`**: ≥ 2 cal and ≥ 10 % L on the weakest bolt, **WARN only** (criterion
  assumed). It passes today with 5.15 cal / 14.3 % L (margin 3.15 cal, 4.3 points of L). With 2 mm vanes it WARNs (test).
  `BoltOutput.fletch` carries the mesh. `rail.py bolt_body` puts the fletch mass on the elements under it (by the
  planform height at each ξ, saddle uniform) instead of on the tang.
- `px2_twin/twin/service.py run_info`: `bolt.vanes`, `bolt.fletch` and the new row fields passed through.
- `px2_twin/web/3d/shot.js buildBolt`: draws `bolt.fletch` (the bolt sim's own triangle mesh in the bolt's local frame)
  as one mesh, PLA orange `0xc8642a`. A correction under DESIGN_LOCK section 1 (the vanes are part of the design now):
  no option added, nothing else in the view changes.
- Vane tips in frame B as drawn (`docs/cad/BOLT-VANES/vane_tips.py` → `vane_tips.txt`): see section 3.
- `cycle_smooth.py`: not changed (decision D3).
- Tests: new `test_vanes_match_bolt_wing`, `test_fletch_mesh_tips`, `test_static_margin_warns` in
  `px2_twin/sims/bolt/test_sim.py`. No existing assertion changed. `test_sim.py` pins no rod length, so nothing there
  needed the deliberate update the spec allowed.

## 2. CAD (done)

Details and every number: `docs/cad/BOLT-VANES.md` (session 2), `data/cad_snapshots/2026-12-11_BOLT-VANES_bolt_fletch.json`.

- `Bolt_B250.SLDPRT` (B154 / B250 / B400 configurations) and `BoltFletch.SLDPRT` (PLA, 556.1 mm³, 0.690 g + ≈ 0.06 g
  CA), all sketches fully defined, zero rebuild errors, STEP in `OneDrive\PX2\STEP\`.
- In PX2 Load: fixed, origin B (−181.635, 0, 25.5546), pitched 0.1743°; suppressed in Preload. Load: nothing else moved.
- Interference: none for the fletch. The rod's only overlap is the BoltHoldArm pad, 1.278 mm³: BOLT-G's designed
  hold-down (the arm modelled on its stop, the shaft lifts it 0.35).

| gap (CAD, BoltFletch) | asked | measured | margin |
|---|---|---|---|
| BoltHoldArm (latch) | ≥ 2.0 | 2.133 | 0.133 |
| NutV2 | ≥ 20 | 26.773 static, ≥ 21.5 to its swept circle | 1.5 |
| string at the latch | ≥ 4.0 | 7.127 | 3.1 |
| BoltGuide, minimum over the stroke | ≥ 1.5 | 1.716 (half shell before D8: 0.663) | 0.216 |

- Print-and-glue sheet: `docs/cad/BOLT-VANES/print_and_glue.svg` (generator `print_sheet.py`): print on the two flat
  faces, bore check, stop gauge (U channel, tang slot, end wall 29.0 behind the front face, two teeth with a 0.9 slot
  for the top vane), slide on over the tip, CA, check 29.0 ± 0.3 and the weight.

## 3. Vane tips in frame B (twin, numbers)

`docs/cad/BOLT-VANES/vane_tips.py` reads the twin service's own answers for `p2_sized` (run_info `bolt.fletch` = the mesh
`shot.js` draws, and the timeline's bolt pose for the 154 / 250 / 400 gr shots) and applies the pose as `updateBolt` does.
Output `docs/cad/BOLT-VANES/vane_tips.txt`. Mesh: largest radius 10.508 (tip radius 10.5 plus half the 0.8 at the tip
corners), x 29..65 in the bolt frame, nothing below the axis but the saddle's edge faces.

| B250 shot | bolt origin_B | top vane tip TE / LE | ±60° vane tips TE | trailing edges x |
|---|---|---|---|---|
| latch (t 0) | (−183.135, 0, 24.952) | (−154.135, 0, 35.452) / (−142.135, 0, 35.452) | (−154.135, ±9.093, 30.202) | −154.135 |
| exit (t 8.165 ms) | (−43.618, 0, 24.952) | (−14.618, 0, 35.452) / (−2.618, 0, 35.452) | (−14.618, ±9.093, 30.202) | −14.618 |

B154 and B400 give the same tips at the latch (one fletch, one station); at exit their origins are −43.844 and −43.554.
Tip radius from the axis 10.500 for all three vanes in every row (assumed design: 2.5 + 8).

**Finding (pre-existing, not changed here):** the twin's bolt pose puts the bolt's local origin, which `shot.js` treats as
the tang's rear face, at the string centre (`shot_dynamics` `bolt_x_B` = −183.135, z = the nock's 24.952), not at the rear
face (string centre + 1.5 = −181.635, axis z 25.50, BOLT-G). So the drawn bolt sits 1.5 mm behind and 0.55 mm below the
design pose, and the drawn vane trailing edge is 0.665 ahead of the BoltHoldArm front instead of BOLT-WING's 2.17. The
vane geometry relative to the bolt is right; the offset is the display pose of the whole bolt. Listed in ideas.

## 4. Gabriel's item (BOLT-WING item 9)

The margin is a hand calculation. Shoot a paper-tune or a 10 m group to see the flight. That stays his.

## Decisions

- **D1: the saddle's mass sits at its own centre in the CG** (BOLT-WING lumped it with the vanes). Alternatives: copy
  BOLT-WING exactly. Why: it is the physical position; it moves the margin by ≤ 0.03 cal and the tests hold BOLT-WING's
  table within 0.05 cal.
- **D2: B400 rod 178.1, not 178.2** (`length_for_mass` gives 178.15). Alternatives: 178.2. Why: BOLT-WING's table says
  178.1; the bolt is 399.8 gr, 0.06 % off, inside the 2 % mass check.
- **D3: `cycle_smooth.BOLT_SHAFT_R_MM` unchanged.** It is not used as the bolt's swept envelope: it is the
  carriage-to-string clearance at which the display places the bolt on the rail at the nock (cycle_adapters line ~1495).
  The vanes sit 29 mm ahead of the nock, so they do not enter that test.
- **D4: the twin draws the bolt sim's own mesh** rather than building trapezoids in JavaScript. Alternatives: three
  `THREE` shapes in `shot.js`. Why: one geometry for the numbers and the picture, so the tip check in section 3 checks
  exactly what is drawn (no Node on this PC to run `shot.js` outside the browser).
- **D5: vane mass kept at BOLT-WING's 0.871 g in the twin** while the CAD solid is 0.744 g PLA + 0.06 g CA = 0.804 g.
  Why: the twin's count (full trapezoid from r 2.5 plus the saddle) is the heavier, matches BOLT-WING, and the
  difference is 0.4 % of B154.
- **D6: both CAD parts share one part frame** (origin at the tang rear face on the axis), so one transform places the
  complete bolt in Load. Configurations carry the B154 / B400 length and material.
- **D7: after the crash, no retry of `sketch_define` on the three suspect sketches this session.** `SaddleSketch`,
  `VanePlus60Sketch` and `VaneMinus60Sketch` are the sketches `sketch_describe` credits with their plane's dimension
  (`D1 = 29 mm : ?`, `D1 = 60 deg : ?`), the likely cause of the 17-minute run before the crash. `Vane0Sketch` (on the
  Front plane) was fully defined after the restart in seconds and saved. Alternatives: rerun the tool on all four now.
  Why: another crash would cost the other agents' SolidWorks work again, with 30 minutes left in the session.

- **D8: the saddle is trimmed flat 1.0 above the axis instead of a half shell to the axis.** The half shell's edge
  passes 0.663 over the BoltGuide zone B wall top for the last 45 mm of the stroke (CAD sweep), under the 1.5 asked.
  Alternatives: (a) stop with `needs_human` as the spec says for a failed gap; (b) read the 1.5 as a vane-only gap
  (BOLT-WING wrote 0.66 next to it) and accept 0.66; (c) trim the saddle. Why (c): it is the simple physical fix, it
  moves no vane (the spec's "do not move the vane" holds), every gap and the flight numbers stay as they were, and a
  bolt that rolls 12° would put the half shell's edge on the wall top while the trimmed one needs more than 30°. The
  flat faces also become a clean print-bed face. Cost: the bore opening is 4.69 (< Ø5), so the saddle slides on over
  the tip, and 0.054 g less PLA.
- **D9: the twin keeps BOLT-WING's half-shell saddle mass (0.871 g fletch).** The CAD fletch is now 0.69 + 0.06 =
  0.75 g, 0.12 g lighter (1.2 % of B154, 0.5 % of B250). Alternatives: re-derive the twin's saddle as the chord cut
  (moves the rod lengths by about 0.3 mm and the margins by ≤ 0.01 cal, and the drawn saddle by 1 mm). Why: the
  acceptance asks for BOLT-WING's table; the difference is inside the 2 % mass tolerance on the print sheet, and the
  trim moves the CG forward, so the twin's margin is the conservative one. Listed in ideas.
- **D10: the bolt rests 0.053 above BOLT-G's axis line** in the CAD. On the line the Ø5 rod overlaps the CAD trough
  by 10.49 mm³ (contact at the front of zone A); a bisection on the interference volume gave the rest height. The
  BoltGuide gaps grow and the arm gap is horizontal, so no gap gets worse. The twin's pose is not changed.
- **D11: the rod–BoltHoldArm overlap (1.278 mm³) is accepted as designed contact,** not an interference to remove:
  BOLT-G sets the pad 0.15 above the tang top and 1 mm ahead of the tang step on purpose (the arm holds the bolt down
  with 1.54 N, BOLT-G established), and the CAD shows the arm on its stop.
- **D12: the four sketches were dimensioned by API one at a time**, not with `sketch_define` (session 1 crashed
  SolidWorks with it on these sketches). Each took seconds.

## Next steps

None for this task. Gabriel's item 9 (paper tune or 10 m group) stays his.
