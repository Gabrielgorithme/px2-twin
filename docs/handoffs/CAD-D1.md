# CAD-D1 handoff: the trigger nut as one hardened-steel part, and its quote pack (2026-12-03)

Status: ready. Change log `docs/cad/CAD-D1.md`, snapshot `data/cad_snapshots/2026-12-03_CAD-D1_nut.json`, scripts in
`docs/cad/CAD-D1/`. The backup was made before the first edit: `OneDrive\PX2\_backups\PX2_backup_2026-12-03_CAD-D1_run2.zip`.

**NutV2 is now TRIG-NUT's one-piece steel nut** (C-open, no insert, no insert rebate, no hold-down):
- the closing reliefs, land relief, hook riser and riser R1.0 blend are drawn as tabled;
- the bore is Ø3 H7 at z 16.0, coaxial with the plates;
- width 6.625 (band 6.60–6.65), AISI A2 card, with D2 preferred in the part properties;
- 745.04 mm³, 5.86 g (from CAD).

The wire path is within 0.0089 mm of the table outside the head. The side faces are within 0.009 mm, and steel stands
beyond the table by at most 0.0085 mm over the whole z = +3.3125 face (0.0059 mm in the head zone). Zero rebuild errors; both sketches are fully defined; nothing in
the assembly moved.

**Quote pack** in `C:\Users\gabri\OneDrive\PX2\Quotes\TriggerNut\`. Nothing was uploaded.

| file | what it is |
|---|---|
| `PX2_TriggerNut_D2-steel.step` | AP214, the geometry master |
| `PX2_TriggerNut_D2-steel.pdf` | A3 drawing: profile at 5:1 with the bore Ø3 +0.010/0, catch face 2.04 ±0.02 and nose end 7.62 ±0.02 from the bore centre; edge view with thickness 6.60–6.65 and the slot; 10:1 detail of R0.1 ±0.02, riser R1.0 ±0.05, blend R1.0 ±0.1, R0.15 ±0.05 and the 135° chamfer; notes with material, hardness, process order and the tolerances of TRIG-NUT §7 |
| `PX2_TriggerNut_D2-steel.SLDDRW` | the drawing source |
| `PX2_TriggerNut_D2-steel_profile.dxf` | the wire path (Sketch1 read back: lines, arcs, bore) |

**Old catch insert part:** none was ever made in the CAD. No insert or catch file exists under `OneDrive\PX2`, so
nothing references one and nothing was suppressed. The insert exists only as superseded rows in TRIG-MFG's
`drawing_table.json` and CAD-D §3.3.

## Decisions

1. **Part frame set by TRIG-NUT's head datum.** The rotation that puts the table's string-groove axis on the CAD groove
   centre is 0.749°. That keeps the groove, slot and Fillet4 untouched. The latch angle stays the table's (rest pose);
   CAD-D4 fixes it with a mate, and it equals today's component rotation. Alternative: an axis-aligned part frame as for
   the sear (CAD-D2), which would have meant redrawing the head features and Sketch2.
2. **Head 3D features kept from the CAD** (TRIG-NUT §6): groove r2.25 in the wire path, Fillet4 R0.5 roll-out, and the
   3.0 slot. The face section then reproduces the table's r2.75 and its run-out rows 14–18 within 0.006 mm. The table
   is the face section of this head. Alternative: an r2.75 through-groove, which would make the wire path equal the
   table everywhere but change the string seat TRIG-NUT kept.
3. **Horn-tip trim: no steel beyond the table on any section.** The wire path follows TRIG-FIX's trim line exactly,
   with the groove-side corner R1.0 instead of R0.5. Fillet4's R0.5 roll-out now also runs along that corner and the
   trim edge, so each face shows an R0.5 corner, with the trim 0.5 mm deeper into the steel.
   - (a) The plain R0.5 corner left a 0.22 mm sharp ear of steel beyond the table at both faces, where Fillet4 runs
     out. That is the kind of horn-tip nib the trim exists to remove (TRIG-FIX: string wedged at 0.038 mm).
   - (b) An R1.0 corner alone still left 0.14 mm.
   - (c) Shifting the mid-width trim line outward so the faces match exactly would put 0.5 mm of steel back at mid-width.

   Chosen because it only removes steel: the string's release opening at the faces gets wider, and at mid-width it is
   TRIG-FIX's. Cost: the faces sit up to 0.50 mm inside the table along the trim edge (rows 19–22), outside the 0.01 band
   in the safe direction. Gabriel can reverse this (D4 back to 0.5, Fillet4 back to its 2 edges).
4. **Facet runs merged into true arcs within 0.0095 mm** (CAD-D §3.1). Rows that reproduce NutV2 CAD edges were snapped
   to them within 0.0052 mm. The table's other kinks (4.5–13.5° internal) are kept as drawn: the wire radius rounds
   them, and TRIG-NUT's FE found no stress point there.
5. **Width 6.625, mid-plane.** It is the middle of the 6.60–6.65 band (DESIGN_LOCK §3 12-03 and TRIG-NUT), which
   supersedes the older "6.8 mm wide" of §2. The mid-plane mate keeps the nut centred, so nothing moves.
6. **Material card: AISI Type A2 Tool Steel**, the only library card for the handoff's steels (there is no D2 card).
   The supplier preference D2 / 1.2379 → A2 → DC53 at 58–61 HRC is written in the part's `Material spec` property and
   on the drawing. Alternative: a custom D2 card, which CAD-D and CAD-D2 also declined.
7. **Fillet1 and Fillet5 deleted; the corners moved into the sketch.** Their edges were removed by the trim or became
   profile corners. On a wire-EDM profile a corner is part of the cut, not a separate operation. Fillet4 stays: the
   roll-out is milled before hardening (supplier note step 2).
8. **Sketch2 re-placed from the bore axis.** Its two references went to edges that Fillet1 had made. The slot is
   unchanged (arc centres 8.0004 / 17.7684 from the bore axis, on the mid plane).
9. **The quote drawing gives critical dimensions and tolerances; the STEP is the geometry master** (usual wire-EDM quote
   practice). The 36-segment profile is not dimensioned segment by segment. The DXF is written from the read-back
   sketch, not from the face: the face shows the milled roll-out, not the wire path.
10. **Two reference (driven) dimensions added in Sketch1** (bore centre to catch face 2.0403, to nose end 7.6217). They
    carry the supplier note's ±0.02 positions on the drawing without constraining the sketch.
