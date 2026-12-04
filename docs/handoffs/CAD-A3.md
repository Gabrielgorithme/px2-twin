# CAD-A3 handoff: strings on the pick's poses, -y cable to CableKnob-2, Tensioner per TENS-ROOT2

Change log: `docs/cad/CAD-A3.md`. Snapshot: `data/cad_snapshots/2026-12-04_CAD-A3_strings_tensioner.json`. Backup:
`OneDrive\PX2\_backups\PX2_backup_2026-12-04_CAD-A3_run2.zip` (round 1), `..._run2_round2.zip` (round 2). String paths as numbers: `docs/cad/CAD-A3/string_paths.py`.

## 1. State

- **Tensioner done** (saved 12:11:56): TENS-ROOT2's part (7075-T6, wing T2'' with R9.45 about L, solid root R1 + R2,
  r_in / r_out R1.5, dog-leg slot F–C–L, S-joggle removed), chamfers and plate-front round restored, every sketch
  fully defined, zero rebuild errors, 44.25 g.
- **CableKnobs at TENS-OPT (b)** (A. Handles saved 12:12:58): B(−190.496, ±38.5), located by a sketch point 0.53 mm
  behind F on the slot's dial.
- **Strings redrawn** on CAD-A2's poses in all four PX2 virtual parts (PX2 saved 11:56:44, zero errors apart from
  the pre-existing MirrorA. Cam-3 warning): every sketch references the cam, the nut side face or the knob it bears
  on, the −y cable goes to CableKnob-2 itself, lengths match STR-03 §8 within 0.08 mm (primary) and 0.011 mm (cable at
  (a)); see the change log's table.
- **Round 2 finished the job** (change log section 4). PX2 was re-saved at 12:26:10 with the knobs at (b), and Load and
  Preload rebuild with only the `MirrorA. Cam-3` warning. Only the knobs and their M6 hardware moved (10.82 mm). The
  string solids follow the knobs: Load − Preload is 2.55–2.63 mm per side, against 2.61 / 2.64 from `string_paths.py`.
  Tensioner STEP exported. The external-references option is back on.

## 2. Interference (coordinator's point 4)

The redesigned root and wing touch nothing: in Load with the knobs at (b), no interference between the new root block,
wing, knobs, M6 hardware or strings and any of the 47 neighbouring parts. The Tensioner overlaps that the check lists are
all in features this task did not edit, and they are by design: the M4x12 countersunk riser screws (32.3 mm³ each) and
the M3x8 countersunk BoltSpring screws (11–12 mm³) sit in tap-drill holes (Ø3.3 for M4 in Cut-Extrude2, Ø2.5 for M3 in
Cut-Extrude6; the volumes equal the thread annulus × engagement, 4.01 mm² × 8.05 mm and 2.16 mm² × 5.5 mm). No hole was
filled: both hole features are untouched and still cut through. SliderBody_MidPlateV2-1 and its mirror (4.06 mm³ each)
touch the rear block (x −226.3…−220.2, z 13.5–17.1), HandleMiddle (3.24) the rear face x −250.69, and the risers (0.31)
the plate. All three are behind R2 (x ≤ −217.36) and below R1 (z ≥ 17.9), so this task did not cause them. Preload (round 2) shows the same
Tensioner overlaps, plus the M6 screw-in-nut thread (41.6 mm³), the primary string on the BoltGuide walls (2.0 mm³ each
side, BAL-05's cut) and a 0.15 mm³ sliver of cord along the cam groove (also in Load).

## 3. Left for later (not in this task's acceptance)

- Strings by the coordinator's method: one external part per string, built from `string_paths.py`'s numbers, with no
  live references. Then suppress (not delete) the virtual strings. The in-context strings meet the acceptance and
  rebuilt cleanly in round 2. Proposed as a separate task, not done here.
- The limbs re-posed for the knob at (b), so that Load and Preload close on one cable length (decision 2).

## Decisions

1. **Knobs at (b), not at today's post (STR-03 A1).** TENS-OPT (Gabriel chose (b)) and TENS-ROOT2 supersede STR-03's
   "no move". Alternative: keep (a) (the poses would match the anchor). The acceptance names TENS-OPT's change list.
2. **Strings drawn on CAD-A2's poses; the limbs are not re-posed for (b).** At (b) the pick's solved poses move 0.67 mm
   (full draw) and 2.6 mm / 5.1° (brace) from CAD-A2's. So the CAD cable reads 157.94 at full draw and 155.33 at brace,
   against TENS-OPT's 157.58. Re-posing the limbs is CAD-A2's scope, not this task's (idea below).
3. **Nut kink: a virtual corner 1.5 mm from the frozen NutV2 side face (y 3.3125, measured; DESIGN_LOCK's 6.8 mm nut is
   6.625 wide), with an R2.0 bend.** The sweep fails at R1.5 (the bend radius equals the cord radius). R2.0 is the cord
   radius plus the nut's R0.5 edge round. The string x at the nut is x_B −183.643 (the pick's full-draw string x)
   from the origin. Effect against the twin: +0.08 mm on Lp.
4. **Cable: the cam side in the cam's cable-groove plane, the knob eye in the knob groove plane.** The two planes are
   1.217 mm apart; the step is taken at the knob throat (+0.006 mm on length, negligible). Alternative: one plane, which
   puts the cord 1.2 mm out of one groove.
5. **Broken string features re-created rather than redefined.** The old sweeps would not rebuild on a valid path, and the old
   planes were mid-planes between faces of the old cam. Names kept where possible.
6. **External-reference option turned off during the in-context string edits.** With it on, converted edges carry no
   relation, so the sketches cannot reference the parts they bear on. It must be switched back on (section 3).
7. **Tensioner, S-joggle removed whole (D1).** Its cut, its 8 fillets, and Boss-Extrude3 shortened 11.0 → 2.0 to sit
   inside R1. Deleting Boss-Extrude3 removes Sketch6's plane, so it is kept. The S's plate-front R16.5 (old Fillet23)
   is now sketch geometry in R1, so the plate front TENS-ROOT2 analysed is kept.
8. **Chamfer1 and Fillet21 re-created by hand** (same names, same sizes). SolidWorks deleted them as children of the
   S features. `fillet_reapply` would have put the S fillets on unrelated edges (Fillet11 onto 13 edges), so it was
   not applied.
9. **Fillet_RootIn keeps to TENS-ROOT2's four edges.** It excludes the convex bottom edge of R1's front face
   (−196.54, 15.5)→(−195.50, 17.03), which the FE model does not round.
10. **Knob located by a point on the slot's dial at 0.53 mm from F** (TENS-OPT §8 "(b): 0.53 behind F"). Alternative:
    a slot mate, which SolidWorks only supports on straight slots.
11. **Round 2: only PX2 was saved.** After the configuration switches every loaded part reads "modified" (rebuild only).
    Re-saving them would add about 100 file dates with no geometry change. Alternative: `save_dirty()`. Not done, to keep
    the audit diff to what this task edited.
12. **Round 2: string lengths checked from the solid volumes, not from the sketches.** Round 1 hung while reading the
    sketches through PX2. The volume of a Ø3 sweep is π·1.5²·L, so the Load − Preload difference checks that the sketches
    re-solved at (b) without opening them again.
