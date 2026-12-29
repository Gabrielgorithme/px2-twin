# Audit MAGNET-DISC #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T15:10:59+01:00, branch `run2/MAGNET-DISC`.

The block magnet replaces the steel strip with nothing to make, and pull, gaps and plate stress hold up. I found no blockers. I reran no pytest and opened no SolidWorks.

- **Pull:** my own calculation gives 2.51 N folded with N52 magnets, against the builder's 2.53 N. With N35 magnets it gives 1.74 N, against 1.75 N.
- **Grip in the plates:** the worst-size hold of 1.05 mm is right, as is the 12625.46 mm³ plate volume.
- **CAD:** the plate, mirror and bar file hashes match the 12-28 CAD snapshot.
- **Bought part:** a web search confirms the [supermagnete block magnet](https://www.supermagnete.fi/eng/block-magnets-neodymium/block-magnet-10mm-3mm-2mm_Q-10-03-02-HN) is 44H, magnetised through the 2 mm, ±0.1 mm.
- **Protected files:** nothing changed under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or the tests.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Slot in SliderBody_MidPlateV2 for the block magnet: 'always fits at +0.1' (shape.json) assumes a nominal 2.2 mm slot. A 3.1 x 2.1 block then has only 0.04 mm play up and down, and a slot milled 0.05 mm narrow (R1.075) would jam it by about 0.01 mm. In BOW-EDITS-CAD / docs/mfg/MACHINING_NOTES.md add: try the bought block in both slots before the plate leaves the set-up, and open the slot by about 0.05 mm if it is tight; never press it, it chips."},
    {"severity": "info", "text": "The lower 6 x 2 disc relies on epoxy at the lever's hard stop (bar pulls 5.8 N, magnetism alone holds 3.9 N; my grid check gives 4.1 N). About 2 N net on roughly 18 mm2 of glue is around 0.1 MPa. The handoff discloses this, and its computed fallback is that nothing jams if the glue lets go."},
    {"severity": "info", "text": "The front bound's finer mesh and the dry fire's middle case were not solved, as the handoff says. The slot is about a third of that plate's worst spot, and the dry fire's front case is unchanged at 489.3 MPa per 100 N, so neither decides anything."},
    {"severity": "info", "text": "The recorded 413 MPa is per 100 N on one side and is not a pass of the landing itself. LEVER-LAND's verdict (over yield if the lever is let go right after the click) still stands."}
  ],
  "summary": "Checked by hand: pull (2.51 N against 2.53 N claimed), slot volume, worst-size hold 1.05 mm, frame conversion, gaps, FE rows against the strip's; file hashes match the 12-28 CAD snapshot, and a web search confirms the magnet's grade, axis and tolerance.\nNo steel part to make, pull and clearances at least as today, plates no worse at their worst spot, sizes complete for the CAD: pass with one follow-up on slot fit."
}
```

Sources:
- [supermagnete Q-10-03-02-HN, Finnish page](https://www.supermagnete.fi/eng/block-magnets-neodymium/block-magnet-10mm-3mm-2mm_Q-10-03-02-HN)
- [supermagnete Q-10-03-02-HN, Hungarian page](https://supermagnete.hu/block-magnets-neodymium/block-magnet-10mm-3mm-2mm_Q-10-03-02-HN)
