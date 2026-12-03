# CAD-D handoff: trigger parts (2026-12-03)

Status: **needs_human** (DESIGN_LOCK §6 fallback). Materials assigned and saved. The TRIG-FIX geometry is handed to Gabriel
as a frame-B table in `docs/cad/CAD-D.md` §3, with fitted outlines in `docs/cad/CAD-D/trigfix_lines_arcs.md`.

## Decisions

1. **Hand over the geometry instead of half-building it.** The task is three outlines (nut, sear, triggers) rebuilt from
   211–337-vertex spec polygons as fully defined line/arc sketches. It also needs four new parts (insert, roller, axle,
   release block), the hook slot, the block pocket and lips, the groove, the plate bores, the pins and the latch mates.
   That is several sessions of SolidWorks work. A partial build would leave the latch inconsistent (a new nut against an
   old sear). Alternatives: build the nut only (leaves a mismatched latch and still ends needs_human); build everything
   (does not fit one session). Lock §6 names this fallback, and Gabriel said "try the CAD; if it is too hard, hand him the
   geometry".
2. **Keep the material assignments; no restore.** They are an acceptance item, independent of geometry, saved with zero
   rebuild errors. Restoring them would undo correct work. Alternative: restore all four parts from the zip (no gain).
3. **Sear material = DIN 1.7225 (42CrMo4)**, the SolidWorks entry equivalent to AISI 4140; the library has no 4140 card.
   Alternative: a custom 4140 Q&T card (adds a library file outside the part). Q&T Sy ≥ 655 goes on the drawing.
4. **Zone A depth: use the geometry; the depth is 0.711 mm**, measured on the generator's outline. The json's 0.05 is a
   vertex-only sampling artefact in `trigfix_parts.py:nut_checks`. The handoff's 0.96 is not reproduced. Both sources share
   the same vertices.
5. **Block spine end = (−196.4698, 1.3964)**, the outline corner (`back_hi` in `trigger_v3.py`). The json point is the
   contact chain end on the same line.
6. **Trigger front edge = the CAD R26 edge with TRIG-CHK1's groove**, not the generator outline there (TRIG-CHK1 §6.1).
7. **Pivot pins replace the M3 pivot screws** (TRIG-FIX §4: Ø3 h5 bonded in the part, H6 line-reamed plates). This
   supersedes the board's screw-retention line, as the spec's order makes TRIG-FIX the source.
