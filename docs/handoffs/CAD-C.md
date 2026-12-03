# CAD-C handoff: rear carriage pin Ø5, slotted plates, slider notch

Change log per part: `docs/cad/CAD-C.md`. Snapshot: `data/cad_snapshots/2026-12-03_CAD-C_carriage_pin.json`. Backup:
`OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-C_run2.zip`. Geometry `from CAD`; pin stresses `simulated`; E, mu,
fixity bounds, moduli and the 500 / 60 MPa limits `assumed`. Nothing measured.

## 1. Pin check on STR-03's build, before cutting (`docs/cad/CAD-C/pin_check.py`)

TRIG-22's A3 (Ø5) run on `str03_pick_camD_30x5` with cam D, string on the hooks to the rear stop (443.45 N at E 40,
STR-03's value). Loose bound / stiff bound, MPa, limit 500:

| case | cocking max (at the rear stop) | end caps, hand 150 N, mid sliders | end caps, hand 150 N, outer sliders | caps, hand 120 N, mid / outer |
|---|---|---|---|---|
| E 35, mu 0.1 | 167.0 / 75.3 | 328.9 | 562.7 | 281.1 / 445.9 |
| E 35, mu 0.3 | 212.7 / 95.4 | 353.6 | 556.8 | 305.9 / 440.4 |
| E 40, mu 0.1 | 190.9 / 86.1 | 341.7 | 559.6 | 294.0 / 443.1 |
| E 40, mu 0.3 | **243.1** / 109.0 | **370.0** | **562.7 max** | 322.6 / 437.0 |

- Ø5 passes on this build: margin 257 MPa (51 %) while cocking. In TRIG-22's convention (stress linear in the
  full-draw string force, 382.3 MPa at 600 N here) the pin reaches 500 MPa at 785 N, against 423.7 N at E 40.
- With the hand pushing on at the twin's 150 N, the caps react up to 963 N (cam D's lower string force leaves more
  hand force for the stop than TRIG-22's case). On the mid sliders the pin stays at 370 MPa (margin 130, 26 %); on the
  outer sliders it would reach 563 MPa. So TRIG-22's item 3 (stop on the 4.3x0 mid sliders) is required, and it is
  built.
- W300 at the stop: 963 N over two Ø5 × 4 mm mid sliders = 24.1 MPa against 60 (`assumed`).
- Ø3 today on this build: 480–1334 MPa (STR-03), so the resize stands.

## 2. What was built (TRIG-22 items 1–5, STR-16 items 1–5)

- Pin Ø5 × 33 (new file `Fasteners\5mm\5x33 Dowel`), same y span as today, head Ø8, clip Ø9 × 0.7, M5 spacer Ø5.1/Ø8.
  Material in the CAD: generic Alloy Steel. The bought pin must have a bending yield above 500 MPa (TRIG-22: hardened
  dowel grade or QT alloy steel).
- Rear slot 6.2 in all four plates and the liners from the one slot-master dimension; both rear-slot caps 1.0 forward,
  rear extremity kept at B −187.0697 (MidPlateV2 rear wall stays 2.43). OutPlates 0.3 deeper (B −187.3697).
- PlateSliderV3 / _M: Ø5 bore, R4.75 boss (wall 2.25), STR-16 R1.5 round on the notch's outer edge; SliderSpacer
  7075-T6, geometry untouched (volume identical).
- PlateMidarmV2 / _M: Ø5.1 bore, R4.75 eye (wall 2.20).
- W300 sliders: bore 5.0, across flats 6.1, flat 3.0, centres 0.5 behind / 2.5 ahead (pin stops at B −183.52, over-travel
  1.8 unchanged, 1.05 W300 behind the pin), flange Ø8.
- Least loaded metal wall: 2.20 mm (midarm eye). No wall under 2.0 anywhere in the changed parts.

## 3. For the next tasks

- **CAD-D:** the 4.3x0 flange is now Ø8 at |y| 3.2–3.5, in the nut's side-clearance layer (NutV2 |y| ≤ 3.52). NutV2
  keeps 0.83 mm over ±60° of rotation. The TRIG-FIX nut must keep a positive gap to a Ø8 disc about the rear pin in that
  layer. The R4.75 eye was checked against TRIG-FIX's sear and trigger outlines: no change in clearance (section 4 of
  the change log). `trigger_v3_midarm_keepout.json` still describes the R4.0 eye; regenerate it if the trigger
  generator is rerun.
- **Twin (CORE):** `plates_sliders` still says dowel 3, slider bore 3, across flats 4.1, slot 4.2 for both pins. The
  rear pin is now 5 / 5 / 6.1 / 6.2 with offset slider arcs, and slider_beam uses one `dowel_d_mm` for both pins. Not
  changed here (no CAD task edits presets).
- **CAD-Z:** the interference rows of the change log are rigid-carriage poses; the real linkage poses are CAD-Z's.

## Decisions

1. **The pin load case is TRIG-22's A3 on STR-03's pick, re-run, not scaled.** STR-03 §6 scaled TRIG-22 to about
   293 MPa. The run gives 243 MPa while cocking, and it adds the end-cap case. That case shows the outer sliders must
   not take the stop (563 MPa at 150 N). Alternative: scaling. It misses the cap case, which governs.
2. **OutPlate 0.3 deeper as a local cut in SliderBody_OutPlateV2, tied to the master slot.** It is concentric and of
   equal radius with the master rear cap, with collinear flanks and a single 0.3 dimension; the mirror plate inherits
   it. Alternatives:
   - an "out only" sketch in the slot master: the plates would have to re-insert the master;
   - 0.3 off the 2x2 sliders: either flat 2.7 (+11 % flank pressure in the twin's model) or the outer sliders become
     the front stop and the pin loses 0.3 mm of travel.

   The master is shared with the MidPlates, so the OutPlate-only shape belongs to the OutPlate.
3. **2x2 slider as a configuration (`RearPin_D5`) of its own file.** The front pin keeps Default. Alternative: a new
   file and Replace Components. The rear path mate and travel limit sit on 2x2 Oblong Slider-2, and path mates cannot
   be repaired by the API. The configuration keeps every mate reference; none moved and none errored. The 4.3x0 is used
   only on the rear pin, so it was edited in place.
4. **Pin and spacer as new files (copies), not configurations.** They are purchase items: a 5 mm pin and an M5 spacer
   should read as such in the BOM. The originals stay on the front pin and the lever pivot. Mates re-attached, nothing
   moved.
5. **Midarm eye = old outline ∪ R4.75 disc.** The R17 and R25 edges stay where they are, and the centre is held at
   21.0 from the pin as before. Alternative: keep the eye tangent to both edges. That forces a 9.5 band, which moves
   the R25 top edge 0.75 mm outward along its whole length, into the nut-closing zone TRIG-CHK2 verified with 0.3 mm of
   clearance. The union is the exact outline TRIG-CHK2 checked (`eye475`).
6. **Relief R5.25 in SliderBody_MidPlate2.** TRIG-22 took the boss slab as empty; MidPlate2 fills it behind the
   carriage. At the rear stop, MidPlate2's 60° front face is 4.636 mm from the pin, so the R4.75 boss overlaps it by
   0.11 mm. The relief gives 0.5 mm of clearance, removes 6.1 mm³ and leaves 3.55 mm to the nut pivot bore.
   Alternatives:
   - boss R4.5: wall 2.0, clearance 0.14;
   - a flat on the boss: wall 1.64, under the 2.0 line.

   The pin pulls the plate rearward while cocking, so the rear ligament is the loaded one and keeps its 2.25.
7. **Line18/Line20 in midarm Sketch1 and the stray R25 piece in Sketch2 made construction.** None of them produces a
   face. Left solid, they cut a sliver region outside R25 once the eye intersected it, and that broke Fillet2,
   VarFillet1 and the step cut. Volume and faces were identical before the eye edit.
8. **Acceptance line 4 (parts STR-03 loads above 600 N).** STR-03 §6 lists only the cable-path parts above 600 N:
   CableKnob, its screw, the Tensioner and the cam H1 boss (640–687 N). Every carriage part is at or below 475.7 N, so
   no carriage part needs a resize beyond the pin set. The H1 boss passes (STR-14, 745 N). AS-SIZE, added to the queue
   after this task was written (commit 79d88ca4), sizes the CableKnob and Tensioner for the after-shot and dry-fire
   loads, which govern, and CAD-A applies them. Resizing them here for 640 N would be undone by that. Gabriel or the
   auditor can send it back if line 4 was meant to be done here.
9. **Pin head height kept at 1.0** (Ø8 head). A bought ISO 2341-B pin has k = 1.6, 0.6 mm more outboard. The lever
   clears the head layer by 41.6 mm, so either fits.
10. **Machinable corners.** Boss blends R1.0 in the sketch. A R1.0 fillet on the midarm's R25 junction. The OutPlate
    relief has no corner (collinear flanks). The MidPlate2 notch has only convex corners.
