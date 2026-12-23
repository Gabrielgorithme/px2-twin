# CAM-STRONGER-CAD: the stronger cam shape (s13) in his CAD, both cams

## Why
At the real shot load (Ts 1415.75 N) today's cam is at u 1.02 in fatigue in a normal 190 gr shot. CAM-STRONGER's shape s13 gives 0.76 (margin 1.32) on a copy, +0.2 g, no harder to machine. Gabriel's standing rule: geometry that buys strength is done without asking, shown after.

## Inputs to use, not re-derive
- `docs/handoffs/CAM-STRONGER.md` ("Edit steps for the CAD task", volumes after each step, "Tools"), `docs/fe/inputs/LeftCam_STRONGER_s13.brep`, `docs/cam_stronger/`, its `run_fe_bal.py` (split hook load; never session 1's `run_fe.py`).

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #19, #23, #24, #26, #28, #33b; `run2/lock/2_build.md` cam lines; `run2/lock/6_solidworks.md`.

## Files
- Read: above
- Change: `LeftCam` and `MirrorLeftCam` in his CAD (the s13 features only), `docs/cad/CAM-STRONGER-CAD/`, the cam fatigue test's load and pins, `docs/cards/CAM-STRONGER-CAD_done.png`, `docs/handoffs/CAM-STRONGER-CAD.md`
- Must not change: outline, both tracks, bore, posts, floor-end ramp; any limit; `cad_sync` accepts

## Numeric rules
- Cam margin >= 1.3 (#26), judged at the design case as before: limb E 37, the 222.5 kN cord, Ts 1415.75 N. Give the value at EA 313 kN beside it, labelled; do not redefine the limit.
- 0.2 mm between moving outlines (#19).

## Steps
1. Edit steps of the handoff on a copy, volume checked after each, `Fillet4` keeps its 14 edges. Compare the copy's export (worktree scratch) with the s13 brep. Output: volume and largest distance.
2. One confirming shot solve on that real export with `run_fe_bal.py`: two densities at the hub step and at the pad's run-out by the window tip (1.27, 11.25, -0.52), with the R1 round and the CAD lobe round in it. The run-out is touchy: s12 read 499-538 MPa at the groove end after a small change. Output: MPa, u, margin.
3. If the hub step allows a slightly larger round for free, take it (margin at the stiff cord is about 1.27, a hand estimate). One try, no new study.
4. Margin >= 1.3 confirmed: his CAD, both cams. Backup, hashes, 0 rebuild errors, read-back, mirror check, clearance with the strings and nearby parts on a small copy (the check on the full PX2.SLDASM has crashed SolidWorks).
5. Dry fire on the final shape at 3481 N, one density. Output: u (a small permanent mark is accepted, 12-13; he checks the cams after any dry fire).
6. `test_bolt190_cad_cam_fatigue_factor`: load 1404.3 -> 1415.75 N and the new shape's values by the test's own path. The threshold stays. Old and new pins in the handoff.
7. One picture, old against new, quick style.

## Done when
Both cams in his CAD carry the shape, margin >= 1.3 confirmed on the real export, or parked with what missed.

## Size and budget
- Size: 2.5 agent-hours.
- Test budget: 10 min.
- Memory class: heavy
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: full

## Depends on
- CAM-STRONGER: the shape and the model.
- CAD-RESYNC-NEXT: the edits so far are read into the twin first.

## Out of scope; stop and park if
Margin under 1.3 on the real export after one small correction; a face his tools cannot reach.
