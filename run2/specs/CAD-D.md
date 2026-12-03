# Spec for CAD-D: what Run 1's board said

Frozen copy made on 2026-12-02 from `ops/BOARD.json` (commit f3cedb7d), so that nobody has to open that 477 kB file.
These lines are background and constraints learned in Run 1. Your acceptance lines are the ones in your prompt; where the two differ, your prompt and `run2/DESIGN_LOCK.md` win.
Mentions of lanes, requests, the helper, `ops/reports/<ID>.md` as an output, or the supervisor describe Run 1's process: ignore the process, keep the engineering.

## Board task CAD-05: Trigger v3.1 parts and plate changes

Outputs named by the board: NutV2, Sear, TriggerLeft/Right, plate holes and reliefs, midarm change from TRIG-05

- built from docs/trigger_v3/handoff.md with true lines and arcs
- new backup zip before the first edit
- CAD audit checklist passes
- part sanity (E) on every touched part
- the material named by the handoff is assigned to every new or changed latch part (today NutV2, Sear and the triggers carry 6061-T6); the change log lists each part's material before and after
- from CAD-02 and request TRIG-1796084562: the nut pivot bore is where TRIG-14 / the handoff put it, in the nut, the screw and every plate, and stays coaxial (today z 16.0 in all); the nut's open and closed stops exist as features (today none; empty d3 hole in MidPlate2 at B(-184.79, 19.82)); the closer bushing's mate lets it take the orientation TRIG-05 states along the slot (today Parallel14 holds it vertical, 5.9 mm tall against the 4.2 mm slot at z 17). Change log: before and after for each
- SUP 2026-12-01 03:50 (request SUP-1796092313, CAD-10, in audit): the OutPlateV2 face holes at the nut and sear pivots are dia 3.0 on +Y and dia 2.5 on -Y today. The handoff (TRIG-10) names the pin, its diameter and the fit in each plate; CAD-05 makes the holes what the handoff says and lists before and after. Not changed before that: it is in the latch zone
- Gabriel 2026-12-01 (ops/requests/done/gabriel-answers-2026-12-01.md): materials: nut 7075-T6, sear 4140 steel, triggers as the handoff advises. Nut stop: first whether a dia 3 dowel in the empty hole at B(-184.79, 19.82) works (TRIG-05); design another only if not. The dia 2.5 -Y pivot hole is a spring-anchor screw; the sear tail dia 1.6 hole is a spring screw (reads as tapped M2, inference). Pivot screws threaded under the parts: Gabriel fixes them, note only
- SUP 2026-12-01 13:20 (request SUP-1796122879, CAD-12 pivot_pins): the three pivot screws M3x35-23-1/2/3 (nut, sear, trigger) are 23.0 under the head and end flush at y -10.5 with the only tapped (d2.5) holes, in MirrorSliderBody_OutPlateV2 (y -12.5..-10.5): 0.0 mm of thread engaged and nothing retains them. After this task every pivot screw is retained, with numbers in the change log: either a through screw with a nut (or locknut) on the -y face, or a tapped plate with at least 2 x d of full thread engaged; screw length a stock length; head and nut clear of every moving part over the whole cycle. Choice given with its reason; the latch handoff (TRIG-10) is followed where it names one
- SUP 2026-12-01 20:20 (request CAD-1796148268 from TRIG-14, derived from the CAD-01 envelope): SliderBody_MidPlate2-1/-2 leave 1.00 mm of wall between the d3.0 nut-screw hole at B(-185.9867, 16.0) and their front end arc R2.5 (Cut-Extrude2, centred on the hole), under the 2 mm look-closely line on a plate that carries the nut pivot load. The change log gives the arc radius read from the feature and either grows the plate end (e.g. R3.5, 2.0 mm wall) or states with numbers why it cannot; strong over minimal (North Star 5.6). The CAD's 6061-T6 on NutV2, Sear and the triggers is already covered by the materials line above

Notes: SUP 2026-11-30 23:55, from CAD-01: NutV2, Sear and the triggers are rotationally free in the CAD today (one concentric mate each), so their saved angles are arbitrary. The new parts get a defined pose per configuration (latched in Load), by a mate or a limit mate that the handoff's angles drive.

## Geometry sources, coordinator 2026-12-03 (from the visuals agent's cross-check)
Use, in this order: TRIG-CHK2's final handoff (pass 3: metal-only retention, the inboard-stop fix P3-3, the pocket ends made with a real cutter), TRIG-CHK1's decided finger groove, then TRIG-FIX's handoff for everything else. TRIG-FIX's text about R9c and a bonded hook face is superseded (R9c retired, DESIGN_LOCK section 3). Two places where the TRIG-FIX handoff and `trigfix_parts.json` disagree: the nut closing relief zone A depth (handoff 0.96 mm, json max_depth_mm 0.05, area 1.0315 mm²) and the block spine end (handoff (−196.4698, 1.3964), json (−196.5661, 1.423)). Resolve each from the script that generated the json, record which you used and why in your change log, and never pick by guesswork.

## Split into four drawing sessions (coordinator, 2026-12-03 10:40)
CAD-D stopped with the drawing too large for one session and handed over the geometry (`docs/cad/CAD-D.md` section 3, `docs/cad/CAD-D/trigfix_lines_arcs.md` and `.json`). Decided under DESIGN_LOCK section 0: CAD-D is re-scoped to what it delivered (materials assigned, the frame-B line/arc table, the two source disagreements resolved) and merges as that. Its handoff's "hand it to Gabriel" is superseded: four agent sessions draw it, in this order, each from that table:

- **CAD-D1, nut:** NutV2 outline (closing reliefs A and B, land relief and hook riser), the hook slot, the insert rebate and hold-down; the new nut catch insert part (table 3.3).
- **CAD-D2, sear:** Sear outline (4140 / 1.7225 already assigned); the new roller and axle parts.
- **CAD-D3, triggers:** TriggerLeft/TriggerRight outline with TRIG-CHK1's finger groove on the CAD R26 front edge (CAD-D decision 6); the new release block part, the block pocket and lips.
- **CAD-D4, plates and assembly:** plate bores, Ø3 h5 pivot pins in H6 line-reamed plates replacing the M3 pivot screws (CAD-D decision 7), the SliderBody_MidPlate2 front arc (table 3.7), the new parts placed and mated, the latch mates, interference at catch, rest and release.

Rules for all four:
- The geometry comes from the table, never from a CAD pose; latch angles from TRIG-FIX. Existing parts are changed by editing their original sketches (`sketch_define`, design-intent dimensions); new parts go in `Components` with fully defined sketches. Materials as table section 3.
- **Between sessions the trigger is part old, part new.** That is expected: nothing reads it until CAD-D4 and CAD-Z. Each session still ends with zero rebuild errors. A mate broken by a new outline is re-pointed to the equivalent new face when that is unambiguous; otherwise suppress it and list it in the change log for CAD-D4. CAD-D4 ends with no suppressed or missing trigger mates.
- Nothing outside the trigger moves (snapshot and compare positions in Preload and Load).
- D1 to D3 build part files and may leave new parts out of the assembly; CAD-D4 places them.
- If a session runs short, it saves what is clean, commits the change log with what is left, and stops with `needs_human` proposing how to split the rest; it never hands the drawing to Gabriel.
- Change log per session: `docs/cad/CAD-D1.md` .. `docs/cad/CAD-D4.md`.

**Update 12-03 11:40 (coordinator):** Gabriel found the nut/insert retention can't be made on his machine (internal corners in the profile, a side-milled slot). TRIG-MFG (`run2/specs/TRIG-MFG.md`) redesigns it with end-mill corners (>= R0.6, R1.1 preferred) and re-runs the checks. CAD-D1 and CAD-D3 wait for it and draw from `docs/handoffs/TRIG-MFG.md` where it supersedes this table; CAD-D2 (sear) runs first.
