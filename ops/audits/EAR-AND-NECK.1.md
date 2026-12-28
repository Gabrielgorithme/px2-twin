# Audit EAR-AND-NECK #1 — PASS-WITH-NOTES
Run 2, 2026-12-28T21:53:05+01:00, branch `run2/EAR-AND-NECK`.

The work passes, with three follow-ups for the coordinator. The main one is that the recorded neck stress leaves out higher readings on finer meshes. I committed nothing to the branch and left no solver running.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Lever neck, recorded fact 345/364 MPa (u 0.75/0.79 at 1670 N): these are the two coarser meshes. On finer local meshes the same point reads u 0.83 (0.06 mm) and 0.91 (0.04 mm, scaled from the 2708 N row), because it is a sharp corner in the drawing. The handoff says so but the fact does not. Add to the established fact: 'local corner, still rising with the mesh; u 0.64-0.67 more than 0.5 mm away'. In POSTS-SCREWS-CAD, put the 0.2-0.3 mm edge break at (-38.8, 7.9, 0) on the drawing of both halves, so it is not left to memory."},
    {"severity": "follow_up", "text": "Lever folded: the thicker neck leaves 0.70 mm to PlateArm (was 1.20), computed rigid and as drawn, without pin play or arm flex. When midarm_edit.py is run on the copy in POSTS-SCREWS-CAD, measure this gap in the folded pose in SolidWorks before the real files are edited."},
    {"severity": "follow_up", "text": "Bolt arm's M2 hinge screw: by the builder's hand estimate an 8.8 screw bends at about 118 N, against the 280 N dry-fire load used for the ear. With the full 280 N at the arm's real place the spring hole's rim reads 466 MPa (u 2.42). Whether 280 N reaches the hinge was never shown. Work out the real hinge load in a dry fire, and write 'M2 in 8.8, not 12.9' in the buy list until then."},
    {"severity": "info", "text": "'0.5 mm more on the neck' understates the change. R60 starts at about x -43.4, so at the weak spot (x -38.8) the back moves out about 1.1 mm. The edit script and the room check both use the real arcs, so no number is affected."},
    {"severity": "info", "text": "Bracket fact 'at most 120 MPa' holds for the model with the front screw head as a body. With both heads held rigid it reads 127 MPa (u 0.66), still well under 0.85; the handoff table lists it."},
    {"severity": "info", "text": "The slot figures 300 and 359 MPa in the bracket table come from runs not kept in ear_results.json. They only support a rejected option. The 'pin' hold described in midarm.py has no row in neck.json."}
  ],
  "summary": "Checked the diff, both edit scripts, the result files and the cached solves. Hand checks: bracket added volume 116.2 mm3 against the builder's 116.1; neck bending on sections cut from the solved meshes gives an old/new stress ratio of 1.24 against 1.23 in FE. My own neck model with the halves free to part gives 338 MPa at 1670 N against the builder's 345 (one density, first 25 % load step scaled by 4; the full step ran out of time).\nBoth spots are under 0.85 at two densities, the 2708 N case is honestly reported as over yield with a reason, both edit scripts carry the shapes marked never run, and no check was weakened: pass with notes."
}
```
