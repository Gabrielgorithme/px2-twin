# Audit CAM-FLOOR #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T13:26:07+01:00, branch `run2/CAM-FLOOR`.

I'm passing this with notes. I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

- **Protected files:** the branch adds 18 new files, all under `docs/`. None are under `run2/`, `ops/`, `CLAUDE.md`, `.gitattributes` or `docs/established/`.
- **His cam's identity:** I hashed his LeftCam and MirrorLeftCam in OneDrive myself and both match the handoff (`d5ce3f0b…6333d2`, `159162db…a8587`). The 6240.447 mm³ read-back is the same as FE-1212's trial-18 figure (6240.4475), so "trial 18, not trial 13" holds.
- **Volumes:** my gmsh run on the two STEP files gives 6240.502 → 6240.506 mm³ (+0.004). The CAD reports +0.006, so the two agree.
- **Sketch for Gabriel's edit:** I recomputed the geometry. A 30° line from (0, 0.6) reaches z 0.467 at t 0.2304. An R0.5 arc centred at (0.4804, 0.9) is tangent to it there and ends tangent to z 0.4. The back-edge shift is 0.4804 mm along the wall direction (0.3713, 0.9285), which is perpendicular to the wall normal. The new D2/D3/D4/D5 values all follow from that shift.
- **Fatigue numbers:** the scaling checks out by hand: 346.7 × 0.9606 / 358.9 = 0.928, 302.6 → 0.810 and 336.0 → 0.899. In the FE results, every solve's reactions match the applied loads, and the peak locations make sense.
- **Mesh convergence:** the ramp's floor-end peak (pass-1 at 302.6 MPa) sits within the r 0.2 refinement ball from pass 0. The two finer meshes agree within 0.4 %. Today's cam re-run (346.7 MPa) is within 0.8 % of FE-1212's own 349.4.
- **String clearance:** the clearance tool only counts cam surfaces above z 0.605, but that's justified because the string rides on the z 0.6 floor (FE-1212, session 11). The ramp lies at or below z 0.6, apart from the R0.2 wall round, which the sweep does see (1.074 mm). The limit of 1.0 mm is not changed or redefined.
- **Dry fire:** both shapes go above Sy 503 at a few spots, as the cam does today. The design lock accepts a small permanent mark after an unstopped dry fire (section 2, 12-13), and the re-shape lowers the peak.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "'Cam part max' is the max over the whole model, but the mesh is coarse (about 1.1 mm) outside the floor-end box. The claim still holds because CAM-H1-OVAL's converged H1 root is 330.6 MPa on the same basis (u 0.885 twin), below the R4.5 edge's 336.0. Only 1.6 % separates them, so the handoff should name the H1 root as the next spot.",
    "The established fact cites clear_rampdown.json for the >= 1.032 mm string gap, but that file holds 1.074. The 1.032 comes from clear_trial18.json plus the argument that the corner is unchanged. The statement is true (1.074 >= 1.032), but the fact should cite both files.",
    "The R0.5 foot (about 266 MPa) sits partly outside the pass-1 refinement ball and is meshed only at the box size h 0.06. Even if it read 10 % higher it would stay below the ramp/round corner (302.6) and the R4.5 edge (336.0), so nothing changes.",
    "Dry fire: the floor-end peaks still move 13-20 % between passes 0 and 1. The table gives the pass-1 values, but the text says they are 'read with the shot's ratios'. They are above Sy as today and accepted by the lock, so this is wording only."
  ],
  "summary": "Verified LeftCam/MirrorLeftCam SHA-256 on OneDrive, STEP volumes (gmsh +0.004 vs CAD +0.006 mm3), the 30 deg / R0.5 sketch geometry and the Sketch_FloorDrop dims, the u scalings, FE spot tables, convergence and equilibrium, and the clearance filter's validity for a ramp below z 0.6. No limit was lowered and no protected file was touched: PASS-WITH-NOTES."
}
```
