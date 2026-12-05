# Spec for BOLT-G and CAD-E: redesign the BoltGuide

Added 2026-12-05 by the coordinator, from Gabriel.

## Gabriel's request (his words)
"Change CAD-E to just redesigning the bolt guide, because I basically made it with little thinking in the first place."

So the BoltGuide is redesigned from its functions, not patched. The old CAD-E (cut the walls below the string line, BAL-05) becomes one input among others: the new guide must not put any wall in the string's path.

Two tasks, like CAR-W / CAD-CARW:
- **BOLT-G:** the design study, with no SolidWorks.
- **CAD-E:** draws the chosen design in SolidWorks.

## BOLT-G: design study (no SolidWorks)
1. **List the BoltGuide's functions first** (rule 8a). Ask "why is this here?" for every feature of today's part (walls, floor slope, holes, the BoltSpring and its mount, lead-ins, fixings), and write each function with its numbers today. They include at least:
   - holding and aligning the bolt from loading to the shot (the trough, its slope, the bolt's nock on the string at the latch);
   - keeping the bolt in place before the shot, held at any angle and carried (BoltSpring);
   - guiding it during the shot without lift or pitch (BAL-05: nose and tail lift, exit angle), with low friction;
   - staying clear of the string and cables over the whole shot, the latch and cocking (today the walls stand about 1.9 mm into the string line: TWIN-1B, CAD-A3, CAD-STR);
   - loading the bolt: how a hand puts it in and seats the nock;
   - fixing to the frame, and clearance to the carriage over its stroke (CAR-W's new inward plates, which keep a 0.50 mm gap to today's BoltGuide wall at |y| 3.40: the new guide must not come closer to the carriage than that), the nut at every angle, the safety (CAD-SAFE) and the trigger parts;
   - anything else the CAD or the docs show it doing.

   If a feature's purpose can't be found, say so in the list; don't assume it is free to remove.
2. **Read the inputs:** today's BoltGuide and BoltSpring geometry (exported meshes, parts.json, CAD handoffs: CAD-A3, CAD-STR, CAD-SAFE), the bolt chosen (BAL-05 recommends B250, Ti-6Al-4V, Ø5, 201.9 mm: confirm what DESIGN_LOCK and the twin use), the string line at the latch and through the shot (BAL-03, STR-SEAT if merged), `docs/ballistics/bolt_rail.md` and the rail model `rail.py` / `rail_study.py`.
3. **Design the new BoltGuide.** Start from the functions, not from today's shape. Offer **two options side by side** (rule 8b): the one you recommend, and a simple, cheap one, for example today's part with only what's needed changed. For each: geometry, material, how it is fixed, what it costs in parts and effort. Gabriel picks; CAD-E draws the recommended one unless he says otherwise.
   - Machinability counts (rule 22a): an aluminium part made flat, tool along the thickness, internal corners ≥ R1.1, R0.6 strict minimum, no undercut needing a second set-up. A bought or printed part is fine if it's better, with the reason.
4. **Check both options with numbers:**
   - re-run BAL-05's rail model on the new geometry: nose and tail lift, exit angle, friction cost in speed, under both slack bounds (hold and rest);
   - the bolt stays put before the shot (tilted, carried, light knock), and the BoltSpring or its replacement does its job;
   - clearance to the string and cables over the whole shot, the latch and cocking (no contact), and to the carriage, nut, safety and frame;
   - strength where the guide carries load (fixing, any spring force, a dry fire if the guide is in its path: DESIGN_LOCK §21).
5. **Output:**
   - `docs/handoffs/BOLT-G.md`: 3–5 plain lines for Gabriel at the top; the functions table before and after for both options; the checks; renders of both options next to today's part (PNG only, no STEP files); `## Decisions`;
   - `docs/cad/BOLT-G_design.md`: a dimensioned description of the recommended option that CAD-E can draw (sketch planes, design-intent dimensions, which features change on which parts, new parts if any).

## CAD-E: draw it in SolidWorks (after BOLT-G and the CAD chain)
- Draw BOLT-G's recommended design (or the one Gabriel picked: check `docs/handoffs/BOLT-G.md` and the task note) on the BoltGuide, the BoltSpring and any new part, following DESIGN_LOCK §6 in full:
  - a backup zip first;
  - edit the originating sketches, don't stack new features on top;
  - fully defined sketches with design-intent dimensions (sketch tool);
  - save after each feature;
  - zero rebuild errors.
- New mates unsuppressed in Preload and Load; the frame stays grounded (CAD-GND).
- Interference table: the string and cables at the latch, mid-shot and stowed; the carriage over its stroke; the nut at its angles; the bolt seated. Zero interference with the bolt seated and the string latched.
- Write `docs/cad/CAD-E.md` and `docs/handoffs/CAD-E.md` with `## Decisions`.
