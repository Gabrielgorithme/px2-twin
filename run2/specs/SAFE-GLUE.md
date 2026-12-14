# SAFE-GLUE: the safety bolt's sleeves glued on a Ø2 dowel instead of tapped on an M2.5 rod (Gabriel 12-14)

SAFE-SOURCE (docs/handoffs/SAFE-SOURCE.md) built the safety bolt from an M2.5 threaded rod and four Ø4 x 1 tube sleeves,
tapped M2.5. Gabriel 12-14: "tapping a tube seems a tiny bit dreading, So I'll go with the glue if there's no downsides."
So: the same four sleeves (same lengths, chamfers and positions, S1/S2 OD 3.98-4.00), bonded with Loctite 648 onto a
**Ø2 hardened dowel** (ISO 8734 or the Ø2 stock already on the list) that runs through the tube's Ø2.0 bore. The bare
dowel between S2 and S3 is the neck.

Check, with the same models SAFE-SOURCE used, and say plainly if any downside shows up:
1. **Fit and bond gap:** the tube's real bore tolerance (E235+C Ø4 x 1 as sold) against the dowel (m6 or h-class):
   slip fit with a gap inside 648's working range (and its strength at that gap), not an interference that needs a press.
   If the bore runs small, say what he does (a Ø2.0 drill or reamer through the tube by hand).
2. **Bond strength:** the worst axial load on each sleeve: the 9 N click push, and the end sleeves when he pushes the
   bolt hard against its stops (S2 against TriggerRight's face on over-push, S3 as the Fire stop), with a stated finger
   force (at least 100 N); 648 shear strength at the gap, a knock-down for a hobby bond, the margin.
3. **Neck and bending:** the 150 N yank in Safe with a Ø2 hardened core (neck stress, S2 bending with the core inside),
   against SAFE-SOURCE's rows (they must hold or improve).
4. **Stop geometry:** unchanged (the sleeves set it), but confirm the neck still clears the 3.00 slots over the trigger's
   travel and the lever sweep, and the detent click and groove are unchanged.
5. **Assembly:** how he positions four sleeves on a 2 mm pin with calipers before the glue cures (a simple jig or the
   plates themselves), cure time, and how to take it apart if needed (heat).
If every check passes, apply it to his CAD (the SafetyBolt part: core Ø2.5 → Ø2), with a backup zip checked before the
first save, mem_guard before saves, zero rebuild errors, interference check, twin re-read. Update the shopping list and
Excel (M2.5 rod P29 out, the Ø2 dowel and 648 in or already there; no tap needed). If a check fails, keep SAFE-SOURCE's
tapped design and say why. Hand in docs/handoffs/SAFE-GLUE.md, plain summary first, then ## Decisions.

## Added 12-14 17:30 from the queue review (docs/reviews/QUEUE_REVIEW_2026-12-14.md, model output, checked by the coordinator)
- **The core stock:** the Ø2 x 25 dowels on the list (P11) are too short for a 31.0 core. Find a Ø2 hardened stock
  part at least 32 long (ISO 8734 2 x 32 or 2 x 40, or similar) in his source order, cut with an abrasive disc if
  needed (garage work), and add it to the list.
- **The adhesive:** the list now has Loctite 641 (removable) for the trigger pins; 648 was dropped. Check whether 641
  holds the sleeves at your worst push with margin; if yes, use it (one bottle, and the bolt can come apart). If not,
  put 648 back on the list for this bond and say why.
