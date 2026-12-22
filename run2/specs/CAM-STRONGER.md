# CAM-STRONGER: the cam's fatigue-critical corners and window edges get more metal, proved on a copy

## Why
Five cam spots sit at u 0.918-0.955 in fatigue at the 190 gr shot (338 MPa allowed since ALLOWABLE-7075, 358.9 before; up to 0.994 on BOLT-190's Ts). Two inputs changed since CAM-FLOOR: the allowable, and Gabriel's 12-21 rule that a floor corner has no upper radius (ball end mills). His standing rule: geometry that buys strength and is not much harder to machine is done.

## Inputs to use, not re-derive
- `docs/mfg/FLOOR_FILLETS.md` (proposals A and B, room at each corner); `docs/cam_floor/`, `docs/cam_h1_oval/` (copy route, `run_fe.py`, `string_clear.py`, Ts bases); `docs/handoffs/FE-1212.md` (hub blend R4 + R0.2 trials; decision 30: plate thickness is the lever for the window edges); `docs/handoffs/GAB-CAM-EDIT.md` (his cam today, sha ff360b5a, 6240.45 mm3).

## Lock lines
`run2/DESIGN_LOCK.md` "A short margin is fixed with geometry first"; ledger #23, #24, #26, #33, #33b; `run2/lock/2_build.md` (cam: 7075-T6, solid R4.0 primary post, fixture holes kept, dry fire).

## Files
- Read: above, `Components/LeftCam.SLDPRT`, `MirrorLeftCam.SLDPRT`
- Change: copies on Winder only (`run2/coord/winder_sw.py job-copy CAM-STRONGER ...`, as `run2/specs/CAM-FLOOR.md` "SolidWorks on Winder" describes), `docs/cam_stronger/`, `docs/cards/CAM-STRONGER.png`, `docs/handoffs/CAM-STRONGER.md`
- Must not change: his CAD (hashes equal before and after); the string and cable tracks; bearing bore; posts' outer diameters where the string or loops sit; any limit or check

## Numeric rules
- u <= 0.85 (#23) at every cam spot in the 190 gr shot, fatigue, 338 MPa: target. Cam margin >= 1.3 (#26, u 0.77): report how close it gets.
- String clearance >= 1.0 mm (guideline, his cam study); bolt energy > 11 J (real limit).

## Steps
1. Read back the copy: volume, faces, Fillet4's faces. Output: equals his cam.
2. Shape: wide low blends at the H1 and string-post roots; raised-floor plate thicker and its floor-to-lobe round larger away from the track. Screen on a coarse mesh, at most 6 trials. Output: table shape -> u at the five spots, clearance, mass, inertia.
3. The best shape: two mesh densities, his cam solved the same way beside it, also at the dry-fire load of DRYFIRE-EA-LOAD (3005 N) against 460 MPa. Output: old -> new u for every spot over 0.80.
4. Clearances over shot, draw, latch and dry fire: string, cable loops, neighbouring plates. Mass and inertia into the shot: bolt energy old -> new.
5. Every new face with its tool and set-up. Output: harder to machine or not, in one line.
6. The exact edit steps for the CAD task that follows, for LeftCam and how MirrorLeftCam follows; one picture, old against new, quick style.

## Done when
A shape passes on the copy with steps ready, or the handoff says how far shape alone gets and what stops it.

## Size and budget
- Size: 3 agent-hours.
- Test budget: 5 min.
- Memory class: medium (solves on Winder)
- needs_sw: none (copies on Winder only)
- Audit tier hint: full

## Depends on
- TOOL-RULE-SWEEP: the ranked list.

## Out of scope; stop and park if
The only passing shape is clearly harder to machine, changes the cam's look from outside, or moves a track: give the best shape without that, and the other one as an option.
