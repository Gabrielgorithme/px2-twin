# Audit DRYFIRE-RING #1 — PASS-WITH-NOTES
Run 2, 2026-12-22T09:48:10+01:00, branch `run2/DRYFIRE-RING`.

The round 1 blocker is fixed, and I confirmed the new depth independently.

**What I ran:** I requested the p2_sized dry run (EA 222.5 kN) from the service. I then tested every string position against the vertex-merged parts of mesh px2_2026-12-21, using my own script and a 0.1 mm grid.

| Check | My result | Builder's value |
|---|---|---|
| Dry run end | settled at 189.03 ms | 189 ms |
| Energy residual | 0.80 mJ | 0.8 mJ |
| String into BoltGuide front cradle | 1.29 mm, centreline inside the wall | 1.34 mm |
| Where it crosses | x -25.1 to -13.0 mm | x -25.1 to -12.9 mm |

The 0.05 mm depth difference comes from my grid rounding the string height from 24.942 to 25.0 mm.

**Other parts:**
- The slider and mirror plates stay more than 1 mm clear, and the carriage never came within 1.1 mm.
- The nut overlap I saw is only the string at the latch, with the nut held at its CAD pose.
- I did not repeat the cam clearance, because my script left the cams at their CAD pose.

**Corrected text:** the recorded fact, the handoff's Result and Numbers table, `DRY_ASSUMED` and `DRY_AFTER` all now give 1.34 or 1.3 mm.

**Test guard flags:**
- Both removed asserts are still in force for the bolt.
- For the dry fire, the join check is now two checks: the load match holds until the bow reaches brace, and motion at the join stays under 0.1 mm.
- The extrapolation marker is gone for the dry fire because its poses are now solved.
- Neither change weakens a check without a reason.

No protected file was changed.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "BoltGuide front cradle (x -25.1 to -12.9 mm, y about +/-4.2 mm): on a dry fire's rebound the string path goes 1.34 mm into the wall (simulated, contact not modelled). Lower or relieve the cradle by more than 1.34 mm plus a clearance, or judge the hit acceptable, because the string would strike the guide at about 91 m/s. Main's log already names BOLTGUIDE-WALLS; make sure it uses 1.34 mm, not 0.89 mm."},
    {"severity": "info", "text": "string_clearance.py now runs its winding-number test on meshes that stay open after merging (cams, some plates) and reports mesh_closed. Read a centre_inside result on an open mesh with that flag in mind."},
    {"severity": "info", "text": "The two removed asserts in test_twin_ring.py are kept for the bolt and replaced for the dry fire by checks that match its solved past-brace poses (load < 0.5 N until the bow reaches brace, motion < 0.1 mm at the join, no extrapolation marker). Not a weakened check."}
  ],
  "summary": "Re-ran the p2_sized dry timeline (settled at 189.03 ms, residual 0.80 mJ) and measured the string against the merged px2_2026-12-21 meshes with my own script: BoltGuide 1.29 mm on a 0.1 mm grid (1.34 claimed, x range matches), slider plates and carriage clear; cam clearance not re-measured.\nThe round 1 blocker is fixed in the tool, the recorded fact, the handoff and both texts, and the flagged test changes are justified: PASS-WITH-NOTES."
}
```
