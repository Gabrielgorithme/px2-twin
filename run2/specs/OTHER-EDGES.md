# OTHER-EDGES: his soft edges back on the other parts, where the cutting stays the same

Gabriel, 12-28, on the list `docs/cad/TENSIONER-CHAMFER/OTHER_EDGES.md` (picture `other_edges.png`): **"Only where it doesn't add a machining op"**.

The seven rows: trigger halves, mid arms and mirror, RearLimbHolder, PlateSliderV3 and mirror, BoltGuide, FrontSpacer (the Tensioner has its own task).

1. **Count operations, edge by edge.** An edge comes back only if a cutter path the part already needs makes it: an outline or pocket path that simply follows the softer line, a corner the ball end already runs over, or an edge added to a chamfer pass the part already has from the same side with the same cutter. A new tool, a new pass of its own or a new set-up = the edge stays as today. Write for each edge the operations today and with it; in doubt it counts as added.
2. **It must not touch how the part works.** Trigger: pull, safety, sear and clearances as they are, and the finger place of the ergonomics study within its tolerance. Mid arms, slider plates: no less strength where it governs. Bolt guide: the bolt's and string's contact unchanged. Clearances with `tools/sim` as for any changed part.
3. **Strength:** solve where the edge lies in or beside a loaded spot; u 0.85 or less and not worse than today by more than 0.02. Where stress is far away, say why and don't solve.
4. **Result:** one table (edge, comes back or not, why in one line), a STEP per changed part, and the edit as sizes in his own features (sketch line or existing fillet corrected, no patch on top). One old-against-new picture of the parts that change.

Start from the parts as SMALL-EDITS-CAD saved them. An edge refused for an extra operation is final: no question to him.
Budget: 3 agent-hours; needs_sw none; the CAD part is OTHER-EDGES-CAD.
