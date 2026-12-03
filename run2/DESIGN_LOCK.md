# PX2 Prototype 2 — design lock for Run 2

**Goal of the run:** a machinable Prototype 2 in SolidWorks and numbers that can be trusted. Real over pretty, strong over minimal, numbers first. Progress is measured in closed engineering questions and edited parts, not in documents.

This file is the only place where Gabriel's decisions live for Run 2. A decision written here stays decided: do not re-derive it for its own sake. It is reopened only under section 0, when your own result shows it no longer holds.

## 0. How choices get made (Gabriel, 12-03)
Gabriel: "Take the option that's most viable, disturbs existing costly stuff the least, and if it's blocked by a rule that's too arbitrary or not relevant anymore, rethink the rule." That is the default for every choice in this run.

- **Decide it yourself** when a choice comes up: pick the option that works (with the margins this file sets) and changes the least of what is already done (finished tasks, merged results, CAD already edited, parts already made). A choice that adds safety margin is yours to make.
- **A decision or rule in this file that your evidence disproves** (for example, an assumption it rested on turned out false) is rethought, not obeyed blindly. Say in one line what changed and why, and pick the replacement by the same rule.
- **Record every such choice** in your result block's `"decisions"` list: one line each, what you chose, the alternatives in a few words, and why. The auditor checks them. Gabriel can reverse any of them.
- **`needs_human` is only for:** lowering a safety margin or a limit in section 1 or the hard limits below (600 N latch, 0.77 % strain, 120 N hand force); spending money or committing to physical manufacturing he hasn't approved; changing his goals (energy, size, look and feel); or two options that are truly equal on everything above. Anything else, decide.
- **When you do stop for him**, write for a smart non-specialist. In the decision card, `"plain"` comes first: the problem in two sentences without jargon or symbols, each option as what physically changes on the crossbow, and your recommendation in one sentence. The numbers go in `"question"` and `"options"` after it.

## 1. Rules that never bend
- **Frame B everywhere** (mm, N, MPa, deg). Convert only through `px2_twin/core/frames.py`.
- **Every number is labelled** `assumed`, `simulated` or `measured`. "Validated" is reserved for a physical test.
- **Never lower a threshold, redefine a check or edit a test to pass.** The single authorised test edit is in section 5.
- **Never delete.** Superseded files move to an `_archive/` folder next to them. Committed files stay under 50 MB.
- **Frozen files stay frozen:** `frozen_*`, `cad_baseline`, `2026-11-29_baseline.json`, `OneDrive\PX2\Handoff_2026-11-29`. New values go in new presets.
- **`ops/` is Run 1's record: read it, never write it.** It holds what was learned (reports, audits, the board's acceptance lines). Use it; do not redo it.
- **The repository is public.** Nothing private, no credentials.

## 2. Build: limbs, cams, strings (STR-14 → STR-03)
- **Limb strain 0.77 % at full draw** (10⁵ cycles, factor 10 on life). Never relaxed. If no build reaches the energy floor at 0.77 %, stop with the best numbers; Gabriel decides.
- **The cam is no longer frozen for the build pick** (Gabriel, 12-02 08:30). The build is picked on STR-14's optimised cam; the frozen cam stays as the comparison row. Frozen-cam reference at 0.77 %: 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`).
- **Energy:** more than 11 J at the bolt is the floor. Efficiency first.
- **Hard limit at the nut: peak string force ≤ 600 N at E 40 GPa**, 517 N nominal, judged at full draw and at the rear stop. The latch is sized for 517 / 600 N and that is never relaxed.
- **600 N is not a wall for the carriage.** If the chosen build loads hooks, pins or sliders above 600 N, those parts are resized: list each one with its load. Today's build puts 628.6 N on the hooks at the rear stop (E 35, `simulated`).
- **Hand force ≤ 120 N** at the ArmSpacer grip, hook-held value. Crank 140°. Rear-stop over-travel 1.8 mm.
- **Limb width:** the widest limb that holds 0.77 % and 600 N; show 25 mm and 30 mm full-width builds side by side. Prefer no rip. Widening the limb stack is allowed if needed.
- **Bolts:** 154, 250 and about 400 gr, always side by side.
- **Nut:** NutV2, 6.8 mm wide, 3 mm string groove. Today's CAD string (164.81 mm per half) is the build's.
- **Limb root:** the 0.85 mm squeeze (0.35 crown + 0.50 TPU) is intended preload. Tip clamp: fit clearance on the 5.0 mm slot and both exit edges radiused.
- **Dry fire (Gabriel, 12-03 morning):** PX2 survives one accidental dry fire with no yield and no fracture, at the worst end of BAL-04's string-stiffness band (EA 1200 kN) where a sensible size allows it; AS-SIZE sizes the parts nobody sized (CableKnob, Tensioner, tip clamp, axle bores, cam posts).
- **Cam: 7075-T6** (Gabriel, 12-03; the CAD's 6061-T6 was never confirmed). **Machining fixtures (Gabriel):** a 10 mm expanding pin in the bearing bore (bore stays ≥ Ø10) and one in a string post hole of at least Ø6: the H1 cable eye post keeps its Ø6.97 through hole; the R4.0 primary post stays solid.

## 3. Trigger (TRIG-14, TRIG-23 → TRIG-03 → TRIG-CHK1, TRIG-CHK2 → CAD)
- **Gabriel, 12-02 10:05: the trigger parts go to CAD only after a final check.** After TRIG-03 fixes the nut layout, two bounded verification tasks run on it: TRIG-CHK1 (every latch rule at 517 and 600 N, contact stress on the sear edge, tolerances) and TRIG-CHK2 (nut closing on the real midarm eye, insert peel, thin sections). They verify; they do not redesign and they edit no rule. A failure is decided under section 0. **Only the trigger's CAD task waits for them**: cams, limbs, carriage and bolt guide go to CAD as soon as their own tasks are done.
- Known before the check: the trigger pull is 36–39 N at μ 0.15 on every route, against a 15–30 N target and a 45 N cap (`simulated`).
- **Finger groove (12-03 06:05, section 0, TRIG-CHK1 pass 2):** the 15–30 N window is kept. With the finger free over ±4.5 mm, tolerance tails reach 14.1–31.1 N; the groove is narrowed so the finger sits within **±3.0 mm** (arms 26.08–32.16 mm), which passes all 436 tolerance runs. The finger band is `assumed`: Prototype 2 gets a spring-scale pull check on the bench.
- **TRIG-03 is one nut layout change**, done by Gabriel with one agent:
  - ~~bonded insert length ≥ 4.611 mm so that the bond alone stays ≤ 10 MPa (R9c)~~ **replaced 12-03 06:00 under section 0 (TRIG-CHK2 pass 2):** the glue line opens under load whatever the hook or lip design (deep-floor bond 295–312 MPa tension at 600 N μ 0.30), so no rule may rely on glue. **R9c is retired** and replaced by metal-only retention checks at 600 N μ 0.30 and 517 N, glue counted as zero: nut insert seated dry under its 7075 hook against its shoulder and inboard wall (shoulder, inboard wall, hook bearing each ≤ the 7075 bearing allowable used in TRIG-FIX, 250 MPa), and the trigger block seated dry under its 7075 lips (floor bearing and lip load), checked over the whole nut–sear contact travel with the insert free to settle in its pocket clearance. Glue stays as optional filler only;
  - ~~epoxy-only retention (12-02 20:40)~~ **replaced 12-03 under section 0:** TRIG-CHK2 found the bond in peel at 119–213 MPa at 600 N μ 0.30, far above epoxy strength, so the insert heel is **captured mechanically** (a 7075 hook over a ground step on the heel, TRIG-FIX) and the **metal carries every load; the bond carries nothing** (line above). Same choice for the trigger block (7075 lips) and the captive tail roller. The bond-lost root check stays as written for s <= 0.6 mm;
  - **nut closing (Gabriel, 12-03):** the real midarm top edge behind the eye blocks the nut at +1.34°. Relieve either the nut (bottom R8 periphery, 1.03 mm²) or the midarm top edge (1.51 mm²), **whichever undoes the least already-validated work** (checks and merged results each change invalidates, CAD already edited), with every margin kept (no ligament under 2.0 mm). TRIG-CHK2 compares, chooses, records it and reruns what the choice invalidates;
  - **the pivot bore does not move** (z 16.0, as built). The length comes from R11 and/or the nut outline: state R11's old and new value and what it protected, and rerun what it fed;
  - ~~insert ground from pre-hardened stock, no heat treatment~~ **updated 12-03 11:20 under section 0 (manufacturing research, `C:\PX2work\run2_state\research\insert_manufacturing.md`):** the insert (and the release block) is **hardened before final shaping, no heat treatment after**: blank hardened and ground to width, profile wire-EDM cut (fine wire, skim cuts). Insert hardness **58–61 HRC** (was 56–58: the 3000 MPa contact allowable R9a, which the insert meets at 2883–2901 MPa, was derived for steel of at least 58 HRC, `docs/trigger_v2/00_constraints.md` D6). Width bands tightened so the insert never stands proud of the nut: **insert 6.56–6.58, nut plate 6.60–6.65** (both inside the old bands). Order 5–10 inserts and mill the nut pocket to the best one (TRIG-03 §3). **Steel inserts and the release block come from the cheapest source** (PCBWay likely; Gabriel 12-03: a hobby project). **Two insert designs in parallel (Gabriel 12-03 12:15):** A = TRIG-MFG (metal holds every in-plane direction, insert from PCBWay); B = TRIG-MFG-B (a flat block of standard stock ground at home, aluminium holding it only where a bond would be in tension or peel; **for B only, the adhesive may carry shear and compression**, checked). **Pick rule (Gabriel 12-03):** if B passes its audit with every check passing and every function kept, B is chosen; otherwise A, the more expensive but better option, is ready. The coordinator applies it (GAB-PICK); CAD-D1/CAD-D3 draw the pick, recorded here. **Pick (12-03 14:25): A.** B failed (7075 at the pocket's back corner 1084 MPa, TRIG-MFG-B). A's halves and release block pass (Ø1 dowel capture); A found that **the 7075 strip under the catch insert fails in bending with the glue at zero, on the current TRIG-FIX nut too (566 MPa vs Sy 503)**, so the nut goes to **TRIG-NUT**: the bending goes into a longer steel catch part or a thicker nut section. CAD-D3 draws A's halves and block; CAD-D1 draws TRIG-NUT's nut. These are drawing callouts for the CAD-Z pack; the geometry is unchanged. The audited A7n F1/F2 fixes are kept;
  - the route (which nut outline) is fixed in the same sitting, from TRIG-14's tables.
- **Oil:** allowed on the sear–trigger contact. **Rejected on the nut–sear contact.**
- **Materials:** nut 7075-T6, sear 4140 steel, triggers as the twin advises. The CAD still assigns 6061-T6 to all of them; the CAD task corrects that.

## 4. Carriage pin (CAD-16 → TRIG-22)
- The Ø3 rear pin is overstressed: 524–1104 MPa at 517 N and 626–1318 MPa at the rear stop, against 500 (`simulated` loads, limit `assumed`).
- CAD-16's read (12-02 08:51): a 6.2 mm slot fits all four slotted plates (least wall 2.9 mm; 1.43 mm at the MidPlateV2 rear-stop end over half its thickness). A Ø5 bore leaves 1.00 mm in the PlateSliderV3 boss (R 3.5) and 1.50 mm in the midarm eye (R 4.0): **Ø5 needs both grown.**
- Gabriel, 12-02 08:37: going to Ø4 or Ø5 needs a slight redesign of the slotted plates and a new iglidur cushion for the new slot.
- TRIG-22 therefore compares Ø4, Ø5 and the fallback A6 with every part change each one forces, and recommends one. Any loaded wall under 2.0 mm is flagged with its number.

## 5. The one authorised test edit (Gabriel, 12-02 08:30)
In TRIG-22 only: scope the `slider_beam` all-PASS test to its 3 original rows and add the 2 rear-pin FAIL rows to golden. Nothing else in tests or checks changes. Quote this paragraph in the commit message.

## 6. SolidWorks (tasks marked `needs_sw`)
- **Backup first:** a zip of the CAD folder before the first edit; its path goes in the result block.
- **Edit the original sketch or feature, never stack a patch** (Gabriel, 12-03). A change that can be a sketch edit is a sketch edit. A separate feature is only for a real separate machining operation (a drilled or tapped hole, a pocket at another depth, a chamfer or fillet). Save after each feature (the PC is short on memory). Never rename a file or change a file title. Never delete a file.
- **Every sketch you create or edit ends fully defined, with design-intent dimensions** (Gabriel, 12-03): radii and diameters, slot widths, centre distances, wall thicknesses, angles, positions from a meaningful datum; relations where intent is clear; existing dimensions kept. No brute-force auto-dimensioning (coordinates of every point). Use the project's tool, `tools/sw/define_sketch.py` (how-to: `docs/cad/sketch_method/METHOD.md`): `sketch_define` once per part, `sketch_audit` before and after. Real lines and arcs only, never splines. A part whose sketches are under-defined when you finish is not done.
- **Machinable internal corners on plate parts** (Gabriel, 12-03): on parts profile-milled from plate (the sliders and plates), the internal vertical corners of the profile get a radius (default R1.1 mm, larger where there is room, R0.6 strict minimum only where the geometry needs it), in the sketch or as a Fillet feature afterwards; the features under it come from clean sketches, so each corner is one edge. Corners a square mating part sits into get a relief instead. On other parts, where the machining method isn't obvious, don't apply this blindly: leave the corner as it is and list it in your change log. This never blocks a task. CAD-R applies it to the sliders and plates already drawn.
- **Gabriel's aluminium parts** (Gabriel, 12-03 11:30): the 7075 trigger parts (nut, trigger halves) and the plates are machined by him, **lying flat**, tool axis along the part thickness. Every internal corner of the profile seen along that axis is **≥ R1.1 (Ø2 end mill), R0.6 strict minimum (Ø1)**; every slot a tool enters fits it; no side milling and no undercut that needs a second set-up. Steel parts that sit in such pockets clear their radii (chamfer or larger radius). TRIG-MFG applies this to the trigger; CAD-R to the plates. On other parts, list the corner, don't edit blindly.
- **End with zero rebuild errors and no missing mates.** If you cannot get there, restore from the backup and stop with `needs_human`, giving Gabriel the geometry as a dimension table in frame B so he can apply it himself. He said so for the cams: try the CAD; if it is too hard, hand him the geometry. **If the only obstacle is the size of the job** (it doesn't fit one session), don't hand it to him: save what is clean, write the table, and stop with `needs_human` proposing a split into sessions; the coordinator splits the task (CAD-D, 12-03).
- If SolidWorks or its MCP connection stops answering, stop at once with `needs_human` and say so. Do not retry silently.
- Commit a change log under `docs/cad/` and a new snapshot under `data/cad_snapshots/`.
- **Gabriel's own edits**, done by him before the final export: `MirrorA.Cam` (in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6, 7); `PlateMidarmV2` top-edge stow relief 4.0°, ≥ 2.47 mm.
- **BoltGuide walls** cut below the string line (BAL-05): allowed, low stakes, done last. It never blocks another task.

## 7. Order of work
1. Close what Run 1 left open on its branches: CAD-16, TRIG-14, STR-14, STR-16, TRIG-22.
2. Decide: STR-03 (build pick), TRIG-03 (nut layout, with Gabriel).
3. Size and verify on what was decided: STR-08, BAL-04, TRIG-CHK1, TRIG-CHK2.
4. Cut the CAD, one area at a time, then verify and export.

Not in this run: the 3D showcase, refactors, efficiency tweaks under 5 %, anything not in `run2/QUEUE.json`. Ideas go in the `ideas` field of your result block, one line each.
