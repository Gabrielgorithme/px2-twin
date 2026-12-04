# TIP-PIN: limb tip cross pin — load direction at the tip clamp, pin sizing, holes, pin part

Re-scoped by the coordinator on 12-04 at 18:35 (spec section "Re-scope"). The load direction comes from the
coordinator's run and is cited here, not redone. The design reversed load is 150 N per cam. The limb-hole check is a
hand calculation, and no FE was required. Build: STR-03's pick (cam D, 30 × 5 limbs, LimbClamp 7075-T6 with walls
3.0 and 2.0, blind slot, CAD-B). Units mm, N, MPa.

Labels:
- loads are `simulated` (BAL-03 shot model and draw_force statics, on `assumed` inputs: E 35 GPa, masses, EA 75 to 1200 kN);
- material values, the Kt formula and the 150 N design load are `assumed`;
- geometry is `from CAD`.

Nothing is measured.

Files:
- `docs/tip_load/tip_axial_table.md`, `docs/tip_load/tip_axial.py`: the coordinator's load-direction run (copied).
- `docs/tip_pin/pin_sizing.py` → `pin_sizing.json`: the hand sizing (Ø2 and Ø3 side by side) and the limb hole check.
- `docs/tip_pin/clamp_hole_fe.py` → `clamp_hole_fe.jsonl`: one FE run, started before the re-scope and left in as
  information. AS-SIZE-FE's clamp model, level 1, on the drilled STEP. The no-hole baseline and the level-2 run were
  stopped at the re-scope.
- CAD: `docs/cad/TIP-PIN.md`, snapshot `data/cad_snapshots/2026-12-04_TIP-PIN_tip_pin.json`.

## 1. Answer

1. **With a bolt the tip load never reverses.** The clamp always pushes the limb into the end cap: at least 51 N per
   cam at 154 and 250 gr, 10 N at 400 gr, and 2.4 N with a soft string (EA 75 kN). Simulated (`docs/tip_load/tip_axial_table.md`).
2. **In a dry fire it reverses a little.** It pulls outward by +7.4 N per cam for 0.40 ms (EA 300 kN), +7.6 N
   (EA 1200 kN), and **+30.5 N for 1.37 ms** (EA 75 kN). This happens at mid-stroke, while the string is slack and the
   tip assembly's own inertia pulls it forward.
3. **The pin is one ISO 8734 3 m6 × 10 hardened dowel per tip.** It goes through both clamp walls and the limb at a −10
   (clamp mid-length), on the width centre, 7.0 from the limb's end face.
   - At the 150 N design load (5 × the worst reversal, all of it on one pin), the least margin is **10.0** (clamp
     bearing on the 2.0 wall).
   - Pin bending: margin 16.9. Shear-out of the limb end: margin 14.4.
4. **The hole costs the limb almost nothing.** At the hole the limb carries only 7/17 of the small exit moment. Peak
   strain there is **0.214 %** at the E 40 rear stop, Kt 4.46 included, against 0.77 % (margin 3.6). Without the
   hole factor it is 0.048 %. The limb root peaks at 0.734 %.

## 2. Load direction at the tip clamp (cited: `docs/tip_load/tip_axial_table.md`, per cam)

N is the load of the clamp + axle + cam assembly on the limb tip, resolved on the limb tangent at the tip.
**N < 0 pushes the limb end into the end cap; N > 0 pulls the clamp off.** Per limb, halve the values.

| state / case (EA 300 kN unless noted) | least push (max N), N | when | largest push, N | reverses? |
|---|---|---|---|---|
| brace (statics) | −73.2 | – | – | no |
| full draw (statics, E 35) | −575.5 | – | – | no |
| rear stop (statics, E 35; draw_force here) | −591.9 | – | – | no |
| 154 gr | −52.6 | 1.63 ms, stroke (string slack for a moment) | −1319 (stop) | no |
| 250 gr | −51.5 | 1.82 ms | −865 | no |
| 400 gr | −10.1 | 9.50 ms, bounce back through brace | −526 | no |
| 154 gr, EA 75 / 1200 | −2.4 / −8.7 | stroke / bounce | −1010 / −1277 | no (on the line) |
| dry fire | **+7.4** | 5.18 ms, positive for 0.40 ms | −3321 (stop) | yes, slightly |
| dry fire, EA 1200 | **+7.6** | 5.16 ms, 0.41 ms | −6925 | yes, slightly |
| dry fire, EA 75 | **+30.5** | 5.96 ms, 1.37 ms | −3335 | **yes** |

What the run does not model:
- limb vibration modes;
- string waves (BAL-11's distributed clamp loads do not converge);
- the ring-down after the first stop.

The transverse component is carried by the two slot walls in either sign, so it is not the pin's job.

## 3. Pin, limb hole and clamp holes at 150 N reversed (`pin_sizing.json`)

The 150 N per cam (assumed) is checked on **one** pin, as if the other limb of the cam carried nothing.

Geometry from CAD:
- stack: 3.0 wall, then the 5.0 limb in its 5.10 slot (0.05 gap each side), then the 2.0 wall;
- limb hole is the pin + 0.2; end distance 7.0.

Allowables (assumed):
- dowel: Sy 1100 MPa, shear 0.577 Sy = 635 MPa;
- UD glass/epoxy: bearing 200 MPa, in-plane shear 40 MPa (low ends of the literature bands);
- 7075: bearing 250 MPa (TRIG-FIX).

| check at 150 N | Ø2 (hole 2.2): stress / margin | **Ø3 (hole 3.2), drawn**: stress / margin |
|---|---|---|
| pin, double shear | 23.9 / 26.6 | 10.6 / 59.8 |
| pin, bending (clevis, 2.0-wall side) | 219.6 / **5.0** | 65.1 / 16.9 |
| limb, bearing | 15.0 / 13.3 | 10.0 / 20.0 |
| limb, shear-out to the end face (2 planes) | 2.5 / 15.7 | 2.8 / 14.4 |
| clamp, bearing, all on the 2.0 wall | 37.5 / 6.7 | 25.0 / **10.0** |
| clamp, bearing, all on the 3.0 wall | 25.0 / 10.0 | 16.7 / 15.0 |

### Limb hole, hand check

**Moment at the hole.** The tip load of the solved limb (the elastica's end load, draw_force, per cam halved per limb)
acts at the axle, 10 inboard of the exit section and 7.75 across it.
- Bound on the moment at the exit section: |M_exit| ≤ 10 |F_normal| + 7.75 |F_axial|.
- Inside the slot, the limb is a beam between the exit contact and the far contact by the end cap, and its end face
  bears flat on the cap. So the moment falls linearly to near zero at the end face, and M_hole = M_exit × 7/17.

**Strain at the hole.**
- Net section Z: 103.1 mm³ with the 3.2 hole, 116.4 gross (−11.5 %; −7.9 % with a 2.2 hole).
- Kt: Lekhnitskii open hole for UD in tension. This is an upper bound in bending: 4.26 at E 35, 4.46 at E 40
  (E2 12, G12 4.5, ν12 0.28 assumed).

| state (Ø3) | M_exit bound, N·mm | M at the hole, N·mm | strain, no hole, % | strain at the hole, net + Kt, % | margin to 0.77 | if the whole M_exit reached the hole |
|---|---|---|---|---|---|---|
| full draw, E 35 | 4058 | 1671 | 0.041 | 0.197 | 3.9 | 0.479 |
| full draw, E 40 | 4637 | 1909 | 0.041 | 0.207 | 3.7 | 0.502 |
| rear stop, E 35 | 4197 | 1728 | 0.042 | 0.204 | 3.8 | 0.496 |
| **rear stop, E 40** | 4797 | 1975 | 0.042 | **0.214** | **3.6** | 0.519 (1.48) |

Sensitivity at the E 40 rear stop: E2 8 / 16 GPa gives 0.219 / 0.210 %; G12 3.5 / 6 GPa gives 0.230 / 0.198 % (≤ 8 %,
negligible, checked). The moment model is the only input that moves the result by more than 5 %. Even at its extreme
(the whole exit moment at the hole) the strain passes, at 1.48. Ø2 would give 0.205 % instead of 0.214 % (−4 %).

**Edge distances (Ø3 / 3.2 hole):**
- to the end face: 7.0 (e/d 2.19), shear length 5.4;
- to the edge of the 25 mm flat: 10.9;
- to the stadium side: 13.4.

**Bearing:** 10.0 MPa at 150 N (margin 20).

**Why not nearer the end face**, where the moment is even lower: the clamp's Default and Lower configurations are
mirror images along a. Only the clamp's mid-length (a −10) gives one hole that serves both, and at 0.214 % nothing is
gained by moving it.

**Drilling the laminate:**
1. Assemble the limb in its clamp with the end face on the slot floor, the spacer in, and both M4 tight.
2. Drill Ø3.0 through the clamp's reamed holes, using the clamp as a jig. Use a carbide or brad-point drill, low feed,
   with a backing block under the far wall.
3. Take the limb out and open its hole to Ø3.2.
4. Seal the cut edge with a thin coat of epoxy.

The 0.1 radial clearance keeps the dry-fire push (up to 3.3 to 6.9 kN per cam) on the end cap. The pin only bears if
the clamp moves 0.1 mm off the limb end.

**Clamp holes:**
1. Drill Ø2.9 through both walls in one pass, along the wall normal, in the operation that drills the two M4 holes.
2. Ream Ø3.0 (the reamer gives the fit; no measuring needed).
3. Press the m6 dowel (3.002–3.008) in lightly, tapping it in from the tension (axle-tab) side until flush. It ends
   0.1 below the 2.0 wall's face.

Check the fit with the dowel itself. If it slides in freely, add a drop of retaining compound: it only keeps the pin
in place, and the pin carries no axial load.

**Clamp wall at the hole (information, FE level 1, one run, `clamp_hole_fe.jsonl`).** In AS-SIZE-FE's clamp model the
open hole in the tension wall peaks at **79 MPa per kN** of clamp load. With the exit force on the upper half of the
width it peaks at 126 MPa per kN. In the same run:
- the tension wall's peak near the half-bore blind end is 194 / 247 MPa per kN;
- the plate away from the half-bore is 90 / 145 MPa per kN.

So the hole does not become the governing spot of the wall. At the 154 gr E 40 clamp load (1985 N, AS-SIZE-FE) it is
158 / 250 MPa against 503 MPa.

## 4. Functions of the clamp and the limb tip, before → after

| function | before (backup) | after | changed? |
|---|---|---|---|
| seat: slot width / seat-to-seat / slot-end radius (LimbClamp Sketch1) | 5.10 / 30.0 / R2.55 | same | no (Sketch1 not edited) |
| end cap: EndWall 3.0, floor at x 3 (Lower x 17), 147.4 mm²; limb end face 144.6 mm² | same | same | no (the hole is 7.0 from the face, 5.4 of material to it) |
| axle half-bore R3.025 at x 10, y −7.75, z −17…−9 | same | same | no; pin hole (z 0, r 1.5) to the bore's blind end: 7.5 mm of wall |
| M4 holes Ø4.1 at x 4 / 16, z 18.58; M3 tab holes Ø2.5 at z −13 | same | same | no; ligament to the pin hole ≥ 10 mm |
| LimbClamp set-ups (DESIGN_LOCK §6 exception: x, then z) | flat_mill_check FAILs: U-bottom, Fillet1, half-bore, EndWall | identical list | no; the new hole is drilled along y with the existing M4 / M3 holes |
| LimbClamp volume / mass (Default, 7075) | 4509.193 mm³ / 12.67 g | 4473.850 mm³ / 12.57 g | −35.343 mm³ |
| limb tip: straight 47.0, exit face, axle position, free length | same | same | no |
| limb volume / mass (25mm Limb) | 41487.222 mm³ / 78.83 g | 41447.010 mm³ / 78.75 g | −40.212 mm³ |
| PX2 positions (242 components, Load and Preload) | – | 0 moved (tol 1e-7 m) | no |

## 5. CAD change list (design-intent dimensions; details in `docs/cad/TIP-PIN.md`)

| Part / assembly | Change |
|---|---|
| LimbClamp (Default and Lower) | **Sketch3** (the existing through-hole sketch, Cut-Extrude2): circle **Ø3.0** (`D4@Sketch3`), centre vertical with the x 10 symmetry line between the M4 holes (clamp mid-length = a −10 in both configurations), horizontal with the origin (width centre). Fully defined |
| MirrorLimbClamp, MirrorLimbClamp1 | follow (derived) |
| 25mm Limb, 25mm Limb Preload | new **TipPinHoleSketch / TipPinHole** (through cut): **7.0** from the end-face edge (`D1`), **12.5** from the flat's long edge = width centre (`D2`), **Ø3.2** (`D3`) |
| 3x10 Dowel (new, `Fasteners\3mm`) | DowelSketch Ø3.0 on the origin, Dowel mid-plane 10.0; ISO 8734 hardened callout |
| PX2 | four pins: Concentric25–28 (pin ↔ clamp hole) and Coincident19–22 (pin end ↔ tension-wall outer face), active in Load and Preload |

## Decisions

1. **Ø3 dowel, not Ø2** (accepted by the coordinator, 12-04). Alternatives: Ø2 (re-scope range 2–3), or a ground pin
   of another size.
   - At 150 N on one pin, Ø3's least margin is **10.0** (clamp bearing, 2.0 wall); pin bending is 16.9. Ø2's least
     margin is **5.0** (pin bending).
   - Ø2 would cost the limb only 4 % less: strain at the hole 0.205 % instead of 0.214 %, net section −7.9 % instead
     of −11.5 %. Both are negligible against 0.77 %.
   - Ø3 is the project's dowel and reamer size (DESIGN_LOCK §4) and was already drawn. Changing it would leave an
     orphan part file.
2. **Design load 150 N reversed per cam, checked on one pin** (re-scope, assumed). The alternative was 75 N per pin
   (half per limb). Putting all of it on one pin is the conservative way to apply it.
3. **Hole at a −10, the clamp's mid-length, on the width centre.** Alternatives: nearer the end face (lower moment) or
   nearer the exit.
   - Only mid-length gives one hole for the clamp's two mirror configurations.
   - The strain there is 0.214 %, a margin of 3.6 to 0.77 %.
   - The shear-out margin is 14.4 with 7.0 of end distance.
4. **Limb hole Ø3.2 clearance, drilled through the clamp; clamp holes reamed Ø3.0 for a light press.** The
   alternative was a reamed fit in the limb too. A tight pin would share the end cap's push (up to several kN in a dry
   fire) as glass/epoxy bearing. With 0.1 radial clearance the cap keeps all of it.
5. **Clamp hole drawn in Sketch3, not as a new feature.** It has the same drill axis, set-up and through cut as the
   M4 holes (DESIGN_LOCK §6: edit the original). In the limb, a new feature was needed: the swept strip has no sketch
   on its flat, and drilling it is a separate operation.
6. **Pins mated in PX2, not inside A. Cam.**
   - An A. Cam edit regenerates MirrorA. Cam through MirrorComponent1 (CAD-B).
   - The new mates came in suppressed in Preload; they were unsuppressed there.
7. **CAD material Alloy Steel**, like every other dowel part, with the ISO 8734 hardened callout in the Description.
   The library has no hardened grade, and the mass is identical.
8. **Limb hole on the limb's width centre**, though the CAD limb sits 0.083 mm off the clamp centre. That offset is
   CAD-09's slot-seat offset, opposite in sign on the left and right limbs. It is inside the 0.1 clearance, and the
   real hole is drilled through the clamp.
9. **Load direction cited from the coordinator's run, not mine.** My earlier projection of BAL-04's runs (older cam
   masses) gave the same picture: no reversal with a bolt, up to +22 N per cam in a dry fire. It is not committed.

## Not settled here

- Direction during the ring-down after the first stop, and with limb modes (3-DOF tip model, BAL-11 §8).
- The glass/epoxy bearing, shear and open-hole Kt values are literature-class assumptions. STR-08 §6's coupon rig can
  take a drilled strip.
