# Spec for CAD-GAB3: Gabriel's SolidWorks fixes, 12-11 (left cam tilt, string at the knob, the GAB-RELIEFS reliefs, 7075 release block)

Added 2026-12-11 by the coordinator. Gabriel 12-11:
- "From GAB RELIEF, task an agent/agents to do the fixes they can themselves. Add to that : String doesn't align with the knob, left cam assembly completely tilted to be fixed."
- "Trigger release block : Fix the material in CAD, I'll keep it a separate block for now so I can swap it out if needed."

His two screenshots are in `docs/cad/CAD-GAB3/refs/`:
- `gabriel_2026-12-11_knob_string.png`: a cable loop sits off its knob's groove.
- `gabriel_2026-12-11_left_cam_tilt.png`: the left cam assembly is tilted.

DESIGN_LOCK section 6 applies in full:
- backup zip first;
- edit the original sketch or feature;
- fully defined design-intent sketches (`tools/sw/define_sketch.py`);
- the toolbox recipe (`docs/cad/toolbox/CAD_TOOLBOX.md`);
- save after each feature;
- zero rebuild errors and no missing mates at the end;
- never rename or delete a file.

The nut is frozen (section 3). Do the items in this order, and save clean after each one.

## 1. Left cam assembly tilted
- Find why the left (mirror) cam assembly sits tilted in `PX2` while the right one doesn't. Show the tilt in degrees about which axis, with the right side as the reference.
- Suspects:
  - the `MirrorA.Cam` mirror ("create opposite hand", Concentric1/2/4/5/6/7, DESIGN_LOCK section 6 "Gabriel's own edits");
  - a mate lost or flipped in CAD-GAB2B;
  - a flexible-subassembly solve.
- Fix it at the source: the mirror definition or the mate, never a new orientation mate on top. Read the subassembly's flexible and path mates first (section 6, crash note 1).
- Check both cams in Load and Preload: axle coaxial with its bore, cam plane parallel to the right cam's mirror image within 0.1°, with the numbers before and after.

## 2. String at the knob
- The cable loop must lie in its knob's toroidal groove, as CAD-STR built it (`docs/handoffs/CAD-STR.md`, section 1: "each cable lies in its knob's toroidal groove").
- Find what moved: the knob, the cam pose after item 1, or the string sweep.
- Rebuild the strings with `docs/cad/CAD-STR/HOWTO.md` (`string_paths.py` → `string_geometry.py` → `sw_build_strings.py`), for both sides, in Load and Preload.
- State:
  - the groove-to-cable offset before and after, which should be ≤ 0.05 mm;
  - the string span before and after;
  - the smallest clearances, as in CAD-STR's table.

## 3. GAB-RELIEFS (the four reliefs CAD-Z flagged; `docs/handoffs/CAD-Z.md` items 2–4; `data/cad_exports/2026-12-07_p2/README.md`)
First check what Gabriel may already have done: GAB-EDITS listed the stow relief. Then:
1. `PlateMidarmV2` / `PlateMidarmV2_M`, about 0.8 mm sear-boss clearance relief at rear-stop over-travel. Today it is a 1.05 mm³/side clash with the Sear-1 R3.05 pivot boss in the final 0.5 mm.
2. `PlateMidarmV2` / `_M`, about 0.7 mm top-edge nut-closing relief at the rear stop. Today it is 1.8867 mm³/side, 0.367 mm deep, against the frozen NutV2-1, and blocks closing at +0.84°. Blend it with relief 1 where they meet.
3. `PlateMidarmV2` / `_M`, the top-edge stow relief: 4.0°, ≥ 2.47 mm. Today it is a 25.9 / 17.2 mm³ clash with `SliderBody_MidPlateV2`.
4. `HandleLeft` / `HandleRight`:
   - the 140° crank relief for `PlateArm` / `_M`. Today it is 0.14 / 58.5 mm³ per side at full draw / rear stop.
   - re-centre the `3x27 Dowel-1`, which today protrudes 9.1 mm³ past the HandleLeft-1 pocket wall.

The plates are Gabriel's flat-milled 7075 (section 6): run `flat_mill_check` on each edited part, with internal corners ≥ R1.1. Keep every wall ≥ 2.0 mm on a loaded section, and state the smallest one.

Re-run CAD-Z's pose interference (`cadz_pose_interference.py`, with its corrected nut sign) on the poses it used. Each clash above must be 0, and no new one may appear.

If a relief can't be done cleanly, leave it for Gabriel with its dimension table in frame B, and carry on with the rest.

## 4. Release block in 7075 (TRIG-NOBLOCK section 6, DESIGN_LOCK section 3)
- `TriggerReleaseBlock.SLDPRT`:
  - material 7075-T6 (SolidWorks library);
  - dowel hole Ø1.05 → Ø1.10, same centre B(−198.0791, −0.8558);
  - width 7.0;
  - profile, face R6, release arc R1.5 and 0.65×45° chamfer unchanged.
- **It stays a separate part** (Gabriel: so he can swap a hardened block back in).
- Its drawing in the CAD-Z pack:
  - material note "7075-T6, made by Gabriel, milled flat";
  - profile ±0.02;
  - hole Ø1.10, ±0.03 on position;
  - assembly note "push against pocket end wall before the dowel";
  - remove the "hardened 58–62 HRC, wire-EDM, blank ground" supplier note.
- Leave unchanged: the trigger halves, `TriggerBlockDowel`, the nut, the sear, the roller and the sear pivot.

## 5. Into the twin
- Export with `python -m tools.cad_sync cosmetic` (how-to: `docs/cad/CAD_SYNC.md`). The release block's mass falls by about 64 % (steel → aluminium), and the reliefs remove a little. Where the guard refuses:
  - accept a part only when no sim uses its mass, and say why;
  - otherwise run `sim <part>` and give its verdict.
- New snapshot under `data/cad_snapshots/`, and a change log at `docs/cad/CAD-GAB3.md`.

## Size
This is four areas in one task to save merge time. If it doesn't fit one session:
- save what is clean;
- write the remaining items as a table;
- stop with `needs_human`, proposing the split (section 6).

## Acceptance
- Left cam not tilted (numbers), string in the knob groove on both sides (numbers), the four reliefs drawn and their clashes 0, the release block in 7075 with Ø1.10 as a separate part.
- Zero rebuild errors, no missing mates, `inventory_diff` lines explained, the export done.
- `docs/handoffs/CAD-GAB3.md` with `## Decisions`. Its first lines list anything left for Gabriel (GAB-RELIEFS then covers only that).
