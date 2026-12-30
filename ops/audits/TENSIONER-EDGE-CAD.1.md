# Audit TENSIONER-EDGE-CAD #1 — PASS-WITH-NOTES
Run 2, 2026-12-30T11:47:17+01:00, branch `run2/TENSIONER-EDGE-CAD`.

The saved Tensioner meets the acceptance lines as cut down on 12-30, so this passes with notes. The one new number worth knowing: the two highest of the 30 dry fires sit right at yield (u 1.006), while the task's 0.97 is the nine-in-ten value.

- **CAD:** his saved file matches the recorded hash, dimensions, volume and mass. The part has 0 errors, as does PX2 in Load and Preload. Both edited sketches rate "editable yes, agent standard yes". The backup zip tests good, and the 241 other listed files are byte-identical.
- **Dry fire:** I recomputed the ringing with my own time stepping on the builder's solved shapes. Level cable gives 0.967 at 2 % damping and 0.949 at 5 %. The cable 0.5 degree down gives 1.09.
- **Normal shot:** I read the 0.73 and its two mesh densities in `fe.json` but did not recompute them.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Tensioner arm against the body's middle plates in a dry fire: forward of the corner the underside sinks 0.31 mm level and 0.36 mm with the cable 0.5 deg down (highest of 30 runs), against a drawn gap of 0.30 mm. No model includes the plates, and PARTS-RING's audit found an early landing makes the low edge worse (1.46 with a pad at 0.10 mm). The low edge has only 3 % left to yield, so solve the light touch once on the new shape, or give the plates local relief if they are ever re-cut. The contact was already possible before this edit."},
    {"severity": "follow_up", "text": "When the Effort row for the Tensioner's low edge is made at the CAD resync, show the spread as well as the nine-in-ten value. Level cable, 2 % damping, fine mesh: 0.967 is nine in ten, but the highest of the 30 runs is 1.006 and 2 of 30 pass 460 MPa (coarse mesh 1.002, also 2 of 30). With the cable 0.5 deg down, 15 of 30 pass it. The handoff gives only the nine-in-ten values."},
    {"severity": "info", "text": "ring.py's zones miss the rear of the middle block (x about -221, y about 1, z 17 to 23). My whole-arm check, level cable, 2 %, nine in ten, puts everything outside the low edge at 0.81 (old shape 0.82), highest run 0.87. With the cable 0.5 deg down it is 0.88 on the fine mesh and 0.92 on the coarse (old 0.93), highest run 0.99 to 1.00. It is under yield and no worse than before the edit, but the mesh is not refined there."},
    {"severity": "info", "text": "The side-grip hold was not solved on the new shape; the handoff says so. The lip hold used is the one PARTS-RING's audit identified as the real one, with two M4 screws through the riser's lip."},
    {"severity": "info", "text": "The normal-shot fatigue result (0.73 level, 0.77 with the cable down, at 1520 N and 2 %) was read in fe.json and agrees between the two meshes. I did not recompute it. The firing-cycle table's 0.0 mm to 'M4 Nut#1' is explained by the builder as a name mix-up; I did not check that separately."}
  ],
  "summary": "Checked his saved Tensioner read-only in SolidWorks (hash, 9 dimensions, volume, 0 errors in the part and in PX2 Load and Preload, sketches editable, backup good, the 241 other listed files unchanged) and recomputed the dry-fire ringing with my own time stepping on the builder's cached CalculiX shapes: 0.967 at 2 %, 0.949 at 5 %, 1.09 with the cable 0.5 deg down.\nThe low edge is under yield nine times in ten with a level cable on two meshes, the recorded normal-shot value is under 0.85, and the 1.09 is reported as known: pass with notes."
}
```
