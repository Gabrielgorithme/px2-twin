# CAM-DRYPROOF-CAD: the stronger cam (d12) in his CAD, both cams

## Why
CAM-DRYPROOF's shape d12 takes a dry fire from u 1.43 to about 1.00 for +1.9 g per cam and -0.06 J. Shown to Gabriel 12-23 ("right at the bending limit", 0.5 % of the energy), asked whether to put it in his CAD: **"Yes"**. His cutter: **"T cutter : D6 R1.5 shaft 2.7"**.

## Inputs to use, not re-derive
- `docs/handoffs/CAM-DRYPROOF.md`, `docs/cam_dryproof/`: `shapes.py` d12 (built on the export of today's cam, so every added solid is there with its numbers), `cutter.py`, `fe.json`, `price.json`, `clear.json`.
- `docs/handoffs/CAM-STRONGER-CAD.md`: how today's cams were edited, read back, mirrored and solved.

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; `run2/lock/2_build.md` cam lines and the 12-23 lines (cutter, stronger cam, axle steel); `run2/lock/6_solidworks.md`; ledger #19, #26, #28.

## Files
- Change: `LeftCam` and `MirrorLeftCam` in his CAD (d12's additions only), `docs/cad/CAM-DRYPROOF-CAD/`, the cam fatigue test's pins by its own path, `docs/cards/CAM-DRYPROOF-CAD_done.png`, the handoff
- Must not change: both string tracks, bore, posts, outline that meets another part, any limit, the twin's shapes (CAD-RESYNC-LAST reads them), `cad_sync` accepts

## Steps
1. Cutter with his numbers: shank 2.7 (radius 1.35), edges R1.5. The grooves are 3.0 mm wide and full R1.5 edges need at least 3.0 mm, so the head is 3.0 mm thick: say so, it is no longer an assumption. Re-run `cutter.py` for d12. Output: head overlap in 3D and shank gap per post.
2. The head clears the new rib round by nothing (0.006 mm overlap). If moving that round 0.05-0.1 mm away is free (rib round u stays at or under the post neck's), do it: a small real gap is worth more than the last percent.
3. d12's additions as ordinary SolidWorks features on a local copy, volume checked after each, compared with the d12 solid (largest distance under 0.05 mm, except step 2's change). Every sketch defined. Every face reachable with his tools (`cutter.py`, ball mills d 3 and 4) in the set-ups he already uses.
4. The copy's real export solved: dry fire at d12's own load (cable 3434 N, string 1706 N per side) on two densities at the post neck and the rib round; the 190 gr shot at Ts 1415.75 N, margin >= 1.3 on fatigue 338 MPa.
5. His CAD, both cams: backup, hashes, 0 rebuild errors, read-back, mirror check, gaps to clamps, axle, bearing, limbs and cords on a small copy (the check on the full PX2.SLDASM has crashed SolidWorks).
6. New mass, centre of mass and inertia of each cam written where CAD-RESYNC-LAST will read them (handoff table).
7. One picture, old against new, quick style ("this bent, this holds").

## Numeric rules
- Dry fire: u about 1.00 at the post neck is what he said yes to (zero permanent strain in the elastic-plastic solve). Clearly worse than d12 (over 1.03) after one small correction: park.
- Cam margin >= 1.3 in a shot (#26). 0.2 mm between moving outlines, cords as in `clear.json` (#19).

## Done when
Both cams in his CAD carry d12, confirmed on the real export, or parked with what missed.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 10 min. Memory class: heavy (this PC only while Winder is Gabriel's: at most about 112 000 nodes per solve, behind `tools/fe/memgate.py`). needs_sw: edit. Audit tier hint: full

## Depends on
- CAM-DRYPROOF: the shape and its model.

## Out of scope; stop and park if
Any change of a track; a face his tools cannot reach; bolt energy lower than d12's by more than 0.05 J.
