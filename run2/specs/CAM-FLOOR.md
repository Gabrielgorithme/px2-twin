# CAM-FLOOR: the cam floor-end re-shape, proved on a copy, steps for Gabriel (Gabriel 12-20 ~09:05)

Added 2026-12-20 by the coordinator. Tier 2, after CAM-H1-OVAL. Tight scope: only the floor end. `needs_sw: false`
since 12-20 ~12:00: its SolidWorks work runs on Winder (section "SolidWorks on Winder"), copies only.

## Gabriel's approval
"Re-shape + Koyo (Recommended)" (`run2/lock/2_build.md`, 12-20 ~09:05) to MARGIN-SWEEP's card
(`docs/cards/MARGIN-SWEEP_involved.png`; `docs/handoffs/MARGIN-SWEEP.md` "Open for Gabriel"; `docs/margin_sweep/REPORT.md`
rows 3-5). The bearing half (Koyo HK0608) is HW-LIST6's, not this task's.

## Today (190 gr design case, simulated)
Floor-end R0.2 step foot: fatigue u 0.945 (352.9 MPa x 0.9606 = 339.0 vs 358.9 MPa allowed, 25 000 cycles); the R4.5
corner top edge 2 mm away u 0.903; string clearance at the floor end 1.032 mm (minimum 1.0). An R0.5 alone costs about
0.24 mm of clearance (estimate), so the floor end is re-shaped as a whole: FE-1212's option A, a ramped floor end (3D,
his r 0.75 / r 0.5 from +z, swept run-out, tip >= 0.3 mm with the tool's plan radius; `docs/handoffs/FE-1212.md` at
"Proposed: (A) a ramped floor end", its machinability table and `docs/fe/fe1212/machinability/edge_wedges.py`).

## Build on CAM-H1-OVAL (merged results; `docs/handoffs/CAM-H1-OVAL.md`, `docs/cam_h1_oval/`)
Reuse its copy-and-read-back route, its FE batch (`run_fe.py`: model, loads, mesh recipe, Ts scaling to 190 gr) and its
`string_clear.py` timelines. Its finding: an edit to LeftCam can make Fillet4 drop the string-groove rounds while
rebuilding "without error": check Fillet4's faces after every edit. It read his cam as 6240.4473 mm³ / 238 faces and
called it FE-1212 trial 18; MARGIN-SWEEP called the same file (sha d5ce3f0b) trial 13: settle which in the read-back, and
take the reference numbers from the cam he actually has.

## SolidWorks on Winder (Gabriel 12-20: SolidWorks work in parallel)
This PC's SolidWorks belongs to SEAR-BACKER, which edits Gabriel's CAD. This task uses Winder's SolidWorks 2025 (same
build) and nothing else:
- Only through `run2/coord/winder_sw.py`, run with
  `C:/Users/gabri/Documents/GitHub/GG-SolidWorks-MCP/sw2025/.venv/Scripts/python.exe` (it needs mcp v2). Never the local
  SolidWorks MCP tools (`mcp__solidworks*`, `mcp__SolidWorks_2025*`), not even `sw_ping`. Usage is in the tool's
  docstring and `run2/coord/README.md` "SolidWorks on Winder". `sw_run_script` code runs on Winder: every path in it is
  a Winder path.
- Copies only: `winder_sw.py job-copy CAM-FLOOR Components/LeftCam.SLDPRT` (add any other file you need, e.g.
  `Components/MirrorLeftCam.SLDPRT` to read how it follows). It checks that each file's SHA-256 on Winder's OneDrive\PX2
  equals this PC's (= his CAD inventory) and copies it to `C:/PX2work/sw_jobs/CAM-FLOOR/<same relative path>` on Winder;
  a mismatch (OneDrive lag) stops it with nothing copied: wait 10 min, try once more, then park needs_human. Open, edit
  and save only inside `C:/PX2work/sw_jobs/CAM-FLOOR/`; never open or save anything in Winder's OneDrive\PX2. The
  read-back of step 1 (volume, faces) is made on the byte-identical copy, as CAM-H1-OVAL did.
- STEP exports, pictures and JSON are written in that job folder, then brought here with
  `winder_sw.py fetch CAM-FLOOR <rel> <dest in your worktree>` (scp, `-r` for a folder). FE stays `tools/fe` as before.
- No deletes on Winder except files this task created inside `C:/PX2work/sw_jobs/CAM-FLOOR/` (forward-slash full paths,
  one file at a time). Leave the job folder in place at the end; list its files in the handoff.
- Tunnel or Winder's SolidWorks down (`winder_sw.py` exit 2 or 3, or SolidWorks not answering): park `needs_human`
  with the message. Never fall back to the local SolidWorks.
- His CAD inventory before and after: SHA-256 of the files you read, on this PC (`winder_sw.py check <files>` compares
  both PCs).

## Reading CAM-H1-OVAL's results with MARGIN-SWEEP's
Two 190 gr load bases are on main: CAM-H1-OVAL scaled FE-1212's Ts 1404.0 N basis to BOLT-190's Ts 1404.3 N (floor-drop
corner 349.4 MPa on trial 18, factor 1.027, u ~0.97); MARGIN-SWEEP scaled trial 13's 352.9 MPa by today's cable ratio
0.9606 (u 0.945). Take the loads from today's twin, name the basis in the table, and give the other basis's u in one
line, so the old -> new comparison is like for like.

## Do
1. CAD read-back of his `Components/LeftCam.SLDPRT` (read-only: SHA-256, volume, faces); work on a COPY only.
2. On the copy: floor-end step foot R0.2 -> R0.5 (his r 0.5 cutter) with the floor end ramped (option A). Each new face
   with its tool, setup and direction; no knife edge (edge_wedges.py); nothing else on the cam moves.
3. String clearance >= 1.0 mm at the floor end over the shot, draw, latch and dry-fire timelines.
4. Converged FE (tools/fe, Winder, two densities) at the 190 gr design case, today's cam re-run on the same mesh as the
   reference: floor-end corner and R4.5 top edge old -> new u, the cam part max, dry fire against Sy 503. Target: both
   floor-end spots below 0.90 (MARGIN-SWEEP's line; ~0.64 estimated for the corner) with no other spot rising; if not
   reached, how far it gets.
5. End with the exact edit steps for Gabriel (he edits his cams himself, `run2/lock/6_solidworks.md` "Gabriel's own
   edits"): feature, sketch or face, value, tool, in order, for LeftCam and how MirrorLeftCam follows; one picture of the
   floor end today vs re-shaped with clearance and u on it, `docs/cards/CAM-FLOOR_steps.png`. Only a shape that passed
   goes into the steps; then ready (he already approved the re-shape). No passing shape: `needs_human` with the best one
   and the picture.

## Rules
His CAD never saved (inventory identical before and after). No limit lowered, no check redefined. Numbers labelled
simulated / estimate / measured in CAD. Handoff `docs/handoffs/CAM-FLOOR.md`: plain summary first, old -> new table,
the steps, `## Decisions`.
