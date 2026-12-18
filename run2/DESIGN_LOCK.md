# PX2 Prototype 2 — design lock for Run 2

**Goal of the run:** a machinable Prototype 2 in SolidWorks and numbers that can be trusted. Real over pretty, strong over minimal, numbers first. Progress is measured in closed engineering questions and edited parts, not in documents.

This file is the only place where Gabriel's decisions live for Run 2. A decision written here stays decided: do not re-derive it for its own sake. It is reopened only under section 0, when your own result shows it no longer holds.

## Gabriel's own rules (12-13)
Gabriel, 12-13: "my rules are : scientifically honest, looks like I want. You can take care of formalizing them, but those
formalized rules shouldn't override mine later". Corrected wording, 12-13: "looks like I want it to".
1. **Scientifically honest.** Numbers say what was computed, measured or assumed, and how sure they are; a failing or
   unconverged result is reported as it is.
2. **Looks like he wants it to.** The twin's look is his (the 12-09 lock).
The rest of this file is a formalization of these two rules and of his decisions about the bow. When a formalized rule
seems to work against either of them, or against something he asks for directly, bring it to him with the conflict in
plain words: he decides, and the formal rule does not win by default.

**Design rules (Gabriel 12-18):**
- "Solve the problem in context, don't hyper focus on a specific detail"
- "Keep what's already been solved as much as possible, preserve what can be preserved"
- "keep in mind this is a *hobby* project not a nasa spacecraft that will carry thousands of people over years"
- **CAD read-back first** (Gabriel 12-18, "Do what Fable said" on `docs/incident_stale_geom/REPORT.md`): before any
  study, review or question to Gabriel on a geometry margin, the geometry used must be confirmed against his current CAD
  (read-back by a needs_sw task, or a recorded CAD hash that still matches). Review packets carry the read-back.

## 0. How choices get made (Gabriel, 12-03)
**Current goal (Gabriel, 12-03 20:15):** a 3D digital twin with plenty of important simulations, all correct, with components optimised and ready to manufacture. Things that don't matter for the twin's simulations are set aside for now (shop logistics, ordering, the low-load test trigger, bench paperwork beyond what calibrates the twin). When a task has a choice of where to spend effort, spend it on simulation correctness and component optimisation.

Gabriel: "Take the option that's most viable, disturbs existing costly stuff the least, and if it's blocked by a rule that's too arbitrary or not relevant anymore, rethink the rule." That is the default for every choice in this run.

- **Decide it yourself** when a choice comes up: pick the option that works (with the margins this file sets) and changes the least of what is already done (finished tasks, merged results, CAD already edited, parts already made). A choice that adds safety margin is yours to make.
- **A decision or rule in this file that your evidence disproves** (for example, an assumption it rested on turned out false) is rethought, not obeyed blindly. Say in one line what changed and why, and pick the replacement by the same rule.
- **Record every such choice** in the `## Decisions` section of your handoff (`docs/handoffs/<ID>.md`), and start your result block's `summary` with "Decided: ...": one line each, what you chose, the alternatives in a few words, and why. The auditor checks them. Gabriel can reverse any of them. (There is no `"decisions"` field in the result block: `prompts/builder.md` is the contract.)
- **`needs_human` is only for:** lowering a safety margin or a limit in section 1 or the hard limits below (600 N latch, 0.77 % strain, 120 N hand force); spending money or committing to physical manufacturing he hasn't approved; changing his goals (energy, size, look and feel); or two options that are truly equal on everything above. Anything else, decide.
- **When you do stop for him**, write for a smart non-specialist. In the decision card, `"plain"` comes first: the problem in two sentences without jargon or symbols, each option as what physically changes on the crossbow, and your recommendation in one sentence. The numbers go in `"question"` and `"options"` after it.

## Hobby hardware (Gabriel 12-14)
"Overall since this is a hobby project, try to make my life easier and save me money." And: "I'm not ordering a dowel
as a custom made part."
- Bought parts are stock items from his sources, in this order: Amazon.fr, AliExpress, a French site, a European site.
  No Amazon.de. No part made to order, and no turning or hardening steel; a part that has no stock source gets
  redesigned around stock hardware.
- Make it easy and cheap: prefer a common stock part to a hand-made step, one stock length cut to size over several
  lengths, and fewer orders. Screws come from his kits: list them, don't buy them.
- **Hardened parts: garage work only (12-14).** "especially me having to make or modify precision hardened stuff:
  that's not really in my abilities". Gabriel 12-14, refining it: "I can do some cutting and sanding on hardened steel but it's only stuff anyone can do in
  their garage with modest tools and aptience".
  - OK: cutting with an abrasive disc or cut-off wheel, sanding or filing on a flat plate or a diamond plate, breaking
    edges, checked with calipers. Plan for a tolerance of about ±0.1 mm on such a length or width, and a few parts at most.
  - Not OK: anything needing a tolerance tighter than about 0.05 mm, a ground running surface (a raceway, a bore, an OD that
    rolls), a jig-ground roundness, lapping to size, or a batch of tiny parts each brought to size.
  - Prefer as bought. When garage work is used, say exactly what he does, with which tool, and to what tolerance.
- **Screws are his (12-14):** "I said to just list the screws and I'll take care of it, the simplifications I'm looking
  for are mostly springs, dowels, rollers etc." List screws with size, head, grade and where they go; don't optimise their
  grade or length. Simplification work goes to springs, dowels, rollers, pins and similar hardware.
- Margins still hold: a simpler part is checked against the same loads and limits as the one it replaces.

## 1. Rules that never bend
- **Frame B everywhere** (mm, N, MPa, deg). Convert only through `px2_twin/core/frames.py`.
- **Every number is labelled** `assumed`, `simulated` or `measured`. "Validated" is reserved for a physical test.
- **Never lower a threshold, redefine a check or edit a test to pass.** The single authorised test edit is in section 5.
- **The twin's look is locked (Gabriel 12-09 ~21:45): "I really like the look of the Twin interface right now. Any visual change should be an option so we don't lose this."**
  - The reference is git tag `twin-look-2026-12-09` (main 94b65eb5): layout, panels, colours (Abaqus rainbow, grey #6f747c), the black theme, fonts and controls as they are there.
  - **Browser compute (Gabriel 12-14):** "The 'no compute in the browser' rule is a bit arbitrary. The real intent is
    'it should run smoothly on any modern laptop or phone'." The viewer may compute (interpolate baked tables, integrate
    small models), as long as each computed number is tested against its Python source within a stated tolerance and the
    twin runs smoothly on a modern laptop and a mid-range phone. This replaces the "viewer computes nothing" rule
    (docs/twin/HOWTO.md, TWIN-PLAN §3.2, NORTH_STAR) for new work; existing timeline code need not change.
  - Any change to how the twin looks or is laid out ships as an **option that is off by default**: a toggle, a setting or a URL flag. With every option off, the page looks as it does at the tag.
  - New information in an existing panel stays in that panel's current style.
  - **Caveats behind a click (Gabriel 12-13, by name): "Be careful about the approximate warning, should be explained if I
    click on it but not put a bunch of text all over the interface".** An approximate, not-converged or failed-check spot
    is shown by a small, quiet marker (an icon or a subtle mark on the region), and its plain explanation opens on click
    or tap. No new always-visible caveat text or banners. Honesty is kept: the marker is always there where it applies,
    and the full story is in the handoff and the established facts.
  - Exceptions are only what Gabriel asks for by name, and corrections where the twin shows something wrong. Examples: TWIN-MEAS (the measured count, the curved slots) and the removal of an "approximate" tag once a field is solved.
  - Speed work (PERF-*, GPU-*) must leave the picture unchanged.
  - **Front-page build (Gabriel 12-10, "Queue a task to fix the three things"):** the twin opens on `p2_sized`, the BCY-sized strings at EA 222.5 kN, instead of `p2_pick` with its 300 kN placeholder. `p2_pick` stays selectable. The numbers change; the look does not (TWIN-FIX3).
  - **FE mesh default (Gabriel 12-11, by name):** "MESH should be on by default in the twin when viewing FE stress, off by default when you switch to another viewing mode. Mesh should be white or black selectable" (TWIN-GAB4).
  - **Strings round the cams and knobs, and a limb display allowable of 0.78 % (Gabriel 12-10, by name, queued 12-11):** TWIN-GAB4. The 0.78 is for the colour scale only. The limb design rule stays 0.77 % at full draw (section 2).
  - Say in the handoff which options were added and that the default view is unchanged.
- **Play mode queued (coordinator 12-15, under Gabriel's 12-14 instruction "have Fable pick out the clever additions and move on to queuing without me unless something really needs my decision").** Fable's plan merged with Gemini Argon's (docs/twin/TOY_PLAN.md, TOY_ADOPTED.md); 17 TOY-* tasks queued, 5 optional held (docs/twin/TOY_OPTIONAL_TASKS.json). Decisions D2-D10, B1-B3, M1-M4 taken as recommended in docs/twin/TOY_DECISIONS.md: Play is an off-by-default mode, the timeline stays as it is; Play takes the trigger from the build (no toy-only rest); slow motion always shown; unmodelled cases show a marker, no invented motion; the lever-chain stress carries the quiet marker until TOY-FE-ARM. Gabriel can rename "Play" or override any of these.
- **Never delete.** Superseded files move to an `_archive/` folder next to them. Committed files stay under 50 MB.
- **Frozen files stay frozen:** `frozen_*`, `cad_baseline`, `2026-11-29_baseline.json`, `OneDrive\PX2\Handoff_2026-11-29`. New values go in new presets.
- **`ops/` is Run 1's record: read it, never write it.** It holds what was learned (reports, audits, the board's acceptance lines). Use it; do not redo it.
- **The repository is public.** Nothing private, no credentials.

## 2. Build: limbs, cams, strings (STR-14 → STR-03)
- **Measured 12-09 (Gabriel's bending tests, `docs/tests/limb_bending_2026-12-09.md`):** E 35.5 GPa (Instron 3-point, 25 mm blank), so E 35 is confirmed as the nominal value. First damage, a tension-face layer coming off, at **0.78 % strain**, the same as the limit below. That one specimen then carried about 1.6 % without breaking. **Gabriel 12-09: "Damage is fine let's keep 0.77".** The limit stands and the surface damage is accepted.
- **What counts as measured (Gabriel 12-09):** the limb modulus (E 35 GPa nominal, 35.5 measured) and the first-damage strain from the 12-09 bench tests are **measured**. The string's maker datasheet values "can be trusted as measurements", so they are measured too. The twin's "measured" count and provenance labels follow this (TWIN-MEAS). The values themselves do not change: E stays 35.0.
- **Limb strain 0.77 % at full draw** (10⁵ cycles, factor 10 on life). Never relaxed. If no build reaches the energy floor at 0.77 %, stop with the best numbers; Gabriel decides.
  - **Gabriel 12-05: the brief peak while cocking is accepted.** With the string on the carriage the limbs go above 0.77 % on every cocking (STR-SEAT: 0.81 % at the rear stop today, 0.781 % with CAR-W's carriage; WARN in TWIN-CHK, FAIL above 1.5 %). His words: 'probably in the tens of thousands of shots, I don't care'. The 0.77 % rule stays on the latched/full-draw state on the nut; the cocking peak is reported, not a failure, and not escalated again unless it rises above today's 0.81 %.
- **The cam is no longer frozen for the build pick** (Gabriel, 12-02 08:30). The build is picked on STR-14's optimised cam; the frozen cam stays as the comparison row. Frozen-cam reference at 0.77 %: 15.89 J stored, 10.33 J at the bolt (η 0.65 `assumed`).
- **Energy:** more than 11 J at the bolt is the floor. Efficiency first.
- **Design life: 5 000 shots (Gabriel 12-14).** He said first: "this crossbow will never fire more than 500 times if
  it's a huge success for me", then, asked for a target for something "real, not disposable": "5000 is good". Fatigue of
  metal parts is judged at 5 000 shots with a scatter factor of 5 on life, so 25 000 cycles (was 20 000 shots / 10⁵
  cycles). Strings and cables are consumables, replaced on condition. Static strength, the 600 N latch load, the
  dry-fire "nothing breaks" rule and every one-off limit are unchanged. The limb strain rule (0.77 %, 10⁵ cycles) is
  not changed. E37-SWITCH re-judges the fatigue verdicts at the new life.
  - **Limbs confirmed (Gabriel 12-14):** "Let's keep current limb strain limit. If you look at the lab test we did,
    you'll see they fail at 0.79. I accept getting this close because they only failed by a thin strip coming off the
    surface with some fibers in it, and we could push way way past that and they kept bending, never snapping." The
    0.77 % limit stays as written, next to the 0.79 % first damage measured on 12-09.
- **No bigger cam bearing (Gabriel 12-14):** "Bigger bearing seems like a headache if current bearings should work."
  The HK0608 stays (CAM_BEARING research: nothing better fits the 12-12 cam; HN0808 would need a new cam layout).
  Koyo (JTEKT) HK0608 (C0 1.95 kN) is the preferred buy, as no part of this build is machined yet.
- **Design case for limb stiffness: E 37 GPa (Gabriel 12-14, "E37"; was E40).** E40 dated from before the 12-09 bench
  measurement (35.5 GPa, one sample). E37 keeps about 5 % over the measured value for limb-to-limb scatter and cold. Every
  check that said "at E40" is judged at E37 from now on; results already computed at E40 stay valid (they are
  conservative) and are re-judged at E37 by E37-SWITCH. Nominal stays E35.
- **Hard limit at the nut: peak string force ≤ 600 N at the design case (E37; written as E40 before 12-14)**, 517 N nominal, judged at full draw and at the rear stop. The latch is sized for 517 / 600 N and that is never relaxed.
- **600 N is not a wall for the carriage.** If the chosen build loads hooks, pins or sliders above 600 N, those parts are resized: list each one with its load. ~~Today's build puts 628.6 N on the hooks at the rear stop (E 35, `simulated`).~~ Superseded (coordinator 12-08): on STR-03's pick the worst hook force is 443.5 N at the E40 rear stop (`simulated`, `docs/established/STR-03.md`).
- **Hand force ≤ 120 N** at the ArmSpacer grip, hook-held value. Crank 140°. Rear-stop over-travel 1.8 mm.
- **Limb width (picked, STR-03):** 30 × 5 full-width stadium strip with R2.5 edges, no rip (`p2_pick`, preset `str03_pick_camD_30x5`), I 291.1 mm⁴ per limb, the same as the measured blank (CAD-A2 12-03, CAD-Z 12-07). The 25 × 5 full-width build stays as the comparison row (`str03_fallback_camD_25x5`). The `asbuilt_*` presets and `trigger_v3_candidate`'s limb fields are history (the 20 mm ripped plan, 11-29); no build reads them (LIMB-CLEAN, 12-10).
- **Bolts:** 154, 250 and about 400 gr, always side by side. **These are complete-bolt masses, including the vanes** (coordinator 12-11 under section 0, BOLT-WING's recommendation; Gabriel queued the vanes, "Yes, queue it"). The rod is shortened to hold the target (BOLT-VANES), so the twin's speeds don't change. Gabriel may veto.
- **Lightest bolt 190 gr, not 154 gr (Gabriel 12-17, "Both 190g bolt and study of oval (or slot shaped) boss").** This supersedes the 154 gr in the line above; 250 and about 400 gr stay. Why: the cam H1 root (the R0.5 fillet at the foot of the R8 cable-hook boss) is at fatigue factor 0.90 at 154 gr and reaches 1.0 at about 185 gr (about 190 gr with LIMB-PATH's +1.5 % cable force, estimate). Simulated 180 gr against 154 gr: bolt speed 46.9 against 49.5 m/s (-5 %), energy 12.81 against 12.25 J, efficiency 80.0 against 76.5 % (twin shot_dynamics 12-17, p2_sized, E37, as-built tip; docs/bolt/bolt_190/). BOLT-190 switches the design case and confirms the factor at 190 gr; CAM-H1-OVAL studies an oval / slot-shaped H1 boss.
- **Nut:** NutV2, 3 mm string groove; as ordered it is 6.625 mm wide (CAD-D1, width band 6.60-6.65; the build pick used 6.8). Today's CAD string (164.81 mm per half) is the build's.
- **Limb root:** the 0.85 mm squeeze (0.35 crown + 0.50 TPU) is intended preload. Tip clamp: fit clearance on the 5.0 mm slot and both exit edges radiused.
  - **TPU cushion pre-squeezed (Gabriel 12-11, "Yes the tpu is pre squeezed"):** it touches the limb at rest. It damps the wobble after the shot; it is not a draw-load support. LIMB-ROOT read 0.85–1.13 mm of overlap in the CAD against the 0.50 above. LIMB-CROWN models the cushion as preloaded and states which value the CAD really has.
  - **Local squeeze under the retainer crown (coordinator 12-11 under section 0; Gabriel: "I'll let you decide on the local squeeze at limb root. Use your best engineering knowledge"):** the 0.77 % limit also applies to the limb's compression face under the crown contact (bending plus contact), at full draw.
    - Why:
      - pultruded UD glass is usually weaker in compression than in tension (fibre microbuckling, worst with polyester resin);
      - this limb was never tested in compression;
      - repeated rolling contact adds surface wear;
      - the fix is a small retainer part.
    - LIMB-ROOT reads 0.99 % at full draw and 1.02 % at the rear stop (simulated), so it fails.
    - The interlaminar shear under the crown is held to ≤ 15 MPa (0.6 × the 25 MPa polyester value, `assumed`, because the resin is unknown).
    - The rear-stop cocking peak follows Gabriel's 12-05 brief-peak acceptance: report it and WARN on it, never FAIL.
    - LIMB-CROWN designs the gentler contact.
- **Dry fire (Gabriel, 12-03 morning):** PX2 survives one accidental dry fire with no yield and no fracture, at the worst end of BAL-04's string-stiffness band (EA 1200 kN) where a sensible size allows it; AS-SIZE sizes the parts nobody sized (CableKnob, Tensioner, tip clamp, axle bores, cam posts).
  - **No resize during Run 3 (Gabriel 12-08):** "Let's not resize anything right now. After the twin is complete I'll see for myself what I want to resize and how." FE tasks report stresses and margins on today's geometry, including failures; they propose no resize options and change no part.
  - **Dry-fire study (Gabriel 12-12):** "Yes, queue a study on how we could survivre a dry fire." DRY-LOADS and DRY-FIX may compare resize options; nothing is applied, and no other task proposes resizes. His machining limit: the rounded T-shaped end mill that cuts the cam's grooves has a 3 mm shank, "and it should be able to circle the post". **12-13:** "Oblong cam post is acceptable if it can help wisthand dry fire.  I was also thinking steel pin in the post": DRY-FIX studies both; still nothing applied before he picks. **12-13 10:15:** no stops: "No to : string stopper , limb stoppers, Yes to : cam rework" and "I meant tensioner rework". His corner-radius end mills: r 0.2, 0.5 and 0.75 only ("if fancy blends are needed and machineable ok"). **12-13 11:50, his pick:** "Dry fire : keep the 7075 cam, also make it stronger like oval post if it's easy enough." A small permanent mark after an unstopped dry fire is accepted (nothing breaks; inspect after one); the Tensioner wing gets +2.5 mm with a longer knob screw; the knob keeps its full slot; the oval post only if easy (DRY-FIX defines easy: post sketch only, string path and clearance unchanged, his cutters, >= 5 % at the post root). **12-13 13:45, machinable shapes only:** he opened FE-1212 trial 12 and saw "funky corner radius stuff that couldn't possibly be machined" (rounds ending in steps and wedges, knife edges). Every new face must be the shape one of his tools leaves (r 0.2 / 0.5 / 0.75 corner-radius end mills, the T-cutter), reachable on his 3-axis mill; no round ending in a step or wedge, no edge thinner than about 0.3 mm; each CAD trial lists each new face's tool, setup and direction before it is solved.
  - **Run 3 priority: animated FE first, accuracy later (Gabriel 12-08):** "My main priority is trigger system, cams, carriage and arm in cool looking FEA that looks good animated. Then I'll have weeks of Claude Ultra to make it all accurate. I'm fine with accuracy warnings as long as they don't clog the view and are elegantly placed to keep the design minimalistic."
    - A field that fails an accuracy check may go into the twin only by Gabriel's decision for that field. The check and its limits stay as they are, the failure stays written in the handoff, and the field carries `"accuracy": {"level": "approximate", "note": ...}` in its manifest.d entry.
    - First case: FE-MOVE, option (a). Its refinement is FE-MOVE2, held for later.
    - Accuracy notes are small and muted next to the part's name, with the details on hover or tap. Nothing goes over the 3D view.
    - A black (OLED) theme is wanted (VIEW-BLACK).
    - **FE colour scale (Gabriel 12-09):** the classic Abaqus 12-band rainbow, blue → light blue → cyan → green → yellow → orange → red, with no purple; above 1.0 it shows dark red #8B0000. The effort scale is unchanged.
    - **Riser (Gabriel 12-09, FE-RISER):** "Test change approved for failing riser": the RiserLeft dry-fire slot end (344.7 MPa against yield 276 MPa, margin 0.80, converged) is recorded as a failing spot, and only that spot is exempt from the u < 1 test. No resize until the twin is complete. "Riser mirrored I don't see any issue with that": RiserRight shows RiserLeft's fields mirrored, tagged approximate. Its own solve and the global dry-fire record wait for Winder.
    - **Riser bodies 7075-T6 (Gabriel 12-09):** "In this case I'll make it 7075". RiserLeft and RiserRight use 7075-T6, Sy 503 MPa, so the slot end is about 345 / 503, margin about 1.46. The retainers, limb holders and RiserClamp stay 6061-T6. The CAD still says 6061-T6 until the next CAD pass: use 7075-T6. FE-RISER-MAT applies it.
- **All plates 7075-T6 (Gabriel 12-14):** "all plates were always 7075 in my mind, and they have the darker shade
  corresponding in CAD too." Every plate of the frame and slider (mid, outer, slider and arm plates, and their mirrors) is
  7075-T6, Sy 503 MPa. The CAD material still says 6061-T6 on some of them; PLATE-FIX sets it. Analyses that judged a
  plate at 6061 (FE-COCK, FE-HANDLE, FE-MOVE3 and others) are re-judged at 7075; CAD-TOUCH's "plates left at 6061" is
  superseded.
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
  - ~~insert ground from pre-hardened stock, no heat treatment~~ **updated 12-03 11:20 under section 0 (manufacturing research, `C:\PX2work\run2_state\research\insert_manufacturing.md`):** the insert (and the release block) is **hardened before final shaping, no heat treatment after**: blank hardened and ground to width, profile wire-EDM cut (fine wire, skim cuts). Insert hardness **58–61 HRC** (was 56–58: the 3000 MPa contact allowable R9a, which the insert meets at 2883–2901 MPa, was derived for steel of at least 58 HRC, `docs/trigger_v2/00_constraints.md` D6). Width bands tightened so the insert never stands proud of the nut: **insert 6.56–6.58, nut plate 6.60–6.65** (both inside the old bands). Order 5–10 inserts and mill the nut pocket to the best one (TRIG-03 §3). **Steel inserts and the release block come from the cheapest source** (PCBWay likely; Gabriel 12-03: a hobby project). **Two insert designs in parallel (Gabriel 12-03 12:15):** A = TRIG-MFG (metal holds every in-plane direction, insert from PCBWay); B = TRIG-MFG-B (a flat block of standard stock ground at home, aluminium holding it only where a bond would be in tension or peel; **for B only, the adhesive may carry shear and compression**, checked). **Pick rule (Gabriel 12-03):** if B passes its audit with every check passing and every function kept, B is chosen; otherwise A, the more expensive but better option, is ready. The coordinator applies it (GAB-PICK); CAD-D1/CAD-D3 draw the pick, recorded here. **Pick (12-03 14:25): A.** B failed (7075 at the pocket's back corner 1084 MPa, TRIG-MFG-B). A's halves and release block pass (Ø1 dowel capture); A found that **the 7075 strip under the catch insert fails in bending with the glue at zero, on the current TRIG-FIX nut too (566 MPa vs Sy 503)**, so the nut goes to **TRIG-NUT**: the bending goes into a longer steel catch part or a thicker nut section. CAD-D3 draws A's halves and block; CAD-D1 draws TRIG-NUT's nut. **Nut decision (Gabriel 12-03 17:05):** TRIG-NUT found that no 7075 nut holds a steel catch piece with the glue at zero (1.7-5.5x over Sy, the TRIG-FIX nut included). **The nut becomes one hardened tool-steel part (A2 or D2, 58-61 HRC), bought from the cheapest source (Gabriel quotes PCBWay/JLCCNC), no insert** (option a, C-open: the riser step next to the catch opened into an R1.0 blend, subject to TRIG-NUT's latch re-check). Gabriel's machining rule no longer applies to the nut. ****12-03 evening:** TRIG-GLUE: not feasible; the independent trigger review (run2_state/research/trigger_review.md) found no 7075 nut works even at the real 331-408 N load. **Gabriel 20:15: bought or made does not change the nut design** (easy to make is cheap): the one-piece steel nut stays; it may be bought (D2) or made at home from O1 and hardened. **Safety: the cross-bolt button** (TRIG-HW designs it, CAD-D4 draws it). Trigger pull window 15-45 N. A low-load 7075 test trigger: yes, later, not a focus. In parallel, TRIG-GLUE studies an adhesive-retained 7075 nut with a steel catch piece** (glue in shear and compression only, bond-lost fail-safe); if it finds a sound design, Gabriel chooses between the two. These are drawing callouts for the CAD-Z pack; the geometry is unchanged. The audited A7n F1/F2 fixes are kept;
  - the route (which nut outline) is fixed in the same sitting, from TRIG-14's tables.
- **Gabriel 12-09, "this is a hobby project":**
  - The nut stays frozen as ordered.
  - No wear or 10⁵-release bench test.
  - The release block, `TriggerReleaseBlock` (O1/D2 58–62 HRC), is "almost impossible to make at home and very expensive to order". Study TRIG-NOBLOCK finds out whether the trigger can be **all 7075 without it**. If a hardened contact surface is still needed, the study finds out whether the block, or a simpler stand-in, can be made at home with relaxed tolerances (e.g. its dowel hole).
  - Keep it simple: no new test programme.
- **Oil:** allowed on the sear–trigger contact. **Rejected on the nut–sear contact.** (superseded 12-18, see below)
- **Grease or MoS2 film on the sear's nose dowel and pivot** (Gabriel 12-18: "Let's do this then"). The sear releases by lubricant plus shot momentum, not by geometry: worst of 300 builds +3.7 deg margin with dowel and pivot greased, slow push on dry steel can hang (docs/sear_cad/release_lock/). Procedure: one slow-release bench check per build; de-cock only with the cocking aid.
- **Materials (updated 12-06 by the coordinator; the lines above and below are the decisions):** nut = one bought D2 part, 58-61 HRC (frozen, next line); sear 4140 Q&T; sear nose dowel, pivot pins and every Ø3 dowel = hardened ISO 8734 steel (section 4); trigger halves 7075-T6; ~~release block hardened steel (line on the insert above)~~ **release block 7075-T6 (Gabriel 12-11, line below)**. The twin export's `parts.json` (mesh set px2_2026-12-04) still tags the pivot pins as aluminium: use steel. Its aluminium tag on the release block is now right.
- **Tensioner mount stays as is (Gabriel 12-14):** "Tensioner mount : let's keep it as is". The two M4 countersunk
  screws into the riser lip and the M4x30 cross screw through the side handles' front tips both stay (HANDLES option B,
  dropping the cross screw, not taken). HANDLES: the riser screws carry the load (2.5 shot, 1.26 dry fire with 8.8,
  2.16 with 12.9); the 2 mm handle tips beside the cross screw would tear out in an unstopped dry fire in 6061 (0.84)
  and in wood even in a normal shot (0.1), so wooden side handles would need that tip changed. No task changes the
  mount; SAFE-SOURCE keeps the cross screw where it is.
  - **No decorative cross screw (Gabriel 12-14):** "Let's just give up on the decorative screw, even with a slotted
    hole I don't want a nut and screw head rubbing". So with metal side handles the mount stays as is; if the side
    handles go wood, the front cross screw is dropped and the two riser screws carry the load alone (HANDLES option B:
    2.5 shot, 2.16 dry fire with 12.9).
- **No bolt-blocked latch (Gabriel 12-14):** DRY-FIX option (a) mentioned one ("small parts, about 3 g"), never designed.
  Gabriel: "Bolt locked latch : I don't see how this system could be simple". Not pursued; dry fires stay rare by
  handling, and DRY-FIX's "nothing breaks" result stands.
- **Trigger hold rule R6 (Gabriel 12-14):** asked about the −5…−2° hold window: "I don't care if the trigger pull force is
  above some abritrary value, as long as it's reasonable for a trigger pull force. If i can get more safety within that I
  want it." So R6 keeps only its safety end: hold ≤ −2° (the string pushes a part-pulled trigger back to rest, with
  margin). The −5° end is dropped. A more negative hold (held more firmly) is preferred, up to the pull cap of 45 N
  ("reasonable"; the 15 N floor stays) and the creep window R7 2-4°. TRIG-HOLD sets the rest stop for the most hold
  within those.
- **Sear plates (Gabriel 12-14):** SEAR-7075 says the sear stays steel (7075 fails fatigue at the pressed-pin hole edges
  and the 15 N pull floor). Gabriel: "I have steel plates at home, pretty hard. I can give it a try", then "I'll figure
  the sear machining out myself when I have time". So the sear is milled by him from his own steel plate; no quote
  order and no machining-plan task. Requirement: hardness about 28-45 HRC (Sy ≥ 655 MPa as assumed for 4140 Q&T needs
  at least about 22 HRC; above about 45 it is brittle at the holes and too hard for his mill). Checked by him at home
  (scratch test against 8.8 / 10.9 / 12.9 bolts, or a Rockwell reading).
- **Release block in 7075 (Gabriel 12-11, "Trigger release block : Fix the material in CAD, I'll keep it a separate block for now so I can swap it out if needed"):**
  - TRIG-NOBLOCK option 1: `TriggerReleaseBlock` becomes 7075-T6, milled by Gabriel. The geometry and the Ø1 dowel are unchanged; the dowel hole becomes Ø1.10 drilled; push the block onto its pocket end wall before fitting the dowel. Peak contact pressure is 906 MPa at 600 N against the 1162 MPa shakedown limit (`assumed`, docs/handoffs/TRIG-NOBLOCK.md).
  - It **stays a separate part**, so a hardened block can be swapped in later. The halves keep their recess.
  - CAD-GAB3 makes the CAD edit (TRIG-NOBLOCK §6). TWIN-GAB4 moves the block allowables in `docs/fe/trig/loads.py` to 7075.
- **Trigger nut FROZEN (Gabriel ordered it from PCBWay, 12-04 ~09:45):** `NutV2.SLDPRT` as of 2026-12-03 20:25 (SHA-256 9614f194...), quote pack `OneDrive\PX2\Quotes\TriggerNut\` (STEP 26183262..., drawing rev B), D2 at 58-61 HRC, bore Ø3.02 ±0.01. It is the fixed reference: **no task changes the nut's geometry, material or bore.** If anything later doesn't fit or fails at the nut (latch, sear, midarm, trigger halves, safety, pins), the fix goes on the other parts; a nut change needs Gabriel (it means a new paid order). Agents that touch the latch area check against this nut and say so in their handoff.

## 4. Carriage pin (CAD-16 → TRIG-22)
- The Ø3 rear pin is overstressed: 524–1104 MPa at 517 N and 626–1318 MPa at the rear stop, against 500 (`simulated` loads, limit `assumed`).
- CAD-16's read (12-02 08:51): a 6.2 mm slot fits all four slotted plates (least wall 2.9 mm; 1.43 mm at the MidPlateV2 rear-stop end over half its thickness). A Ø5 bore leaves 1.00 mm in the PlateSliderV3 boss (R 3.5) and 1.50 mm in the midarm eye (R 4.0): **Ø5 needs both grown.**
- Gabriel, 12-02 08:37: going to Ø4 or Ø5 needs a slight redesign of the slotted plates and a new iglidur cushion for the new slot.
- TRIG-22 therefore compares Ø4, Ø5 and the fallback A6 with every part change each one forces, and recommends one. Any loaded wall under 2.0 mm is flagged with its number.
- **Dowel pins (coordinator, 12-04 06:45, from TWIN-12):** every Ø3 dowel in the lever, midarm and carriage (3x27, 3x33 and the rest) is a **hardened ISO 8734 dowel (m6, through-hardened, Rm about 1300 MPa)**, not generic alloy steel. TWIN-12: the 3x27 crank pin reaches 581 MPa at the rear stop at E40, which is 0.94 of generic alloy steel (620 MPa) and 0.45 of a hardened dowel. Buy lists, CAD materials and the twin's allowables use the hardened dowel. Gabriel may veto.

- **Carriage head–spacer–plate screw, M2.5x16 12.9 (CAR-W §2a): assemble oiled (Gabriel 12-11, "Oiled thread").** Oil the thread and under the head, and tighten to 0.57 N·m. The no-gap margin at the E40 rear stop is 1.08 oiled and 0.96 dry (TWIN-FIX3, preload band `assumed`). This is a build-sheet rule; no CAD change.

## 5. Authorised test edits
**12-13 ~20:00 (Gabriel, his own words): "Yes, if shown"**, answering "Should honest, explained test-reference updates stop
needing your word?"
- Scope: a test's reference or expected values (recorded data, pinned numbers) re-recorded after a real change in the
  design or the data, such as a new mesh set, a re-solved field or edited CAD.
- Shown means: regenerated by the test's own recording path, never hand-edited; the handoff shows old vs new (the count,
  the largest change and why); and the coordinator checks and approves it. Quote this paragraph in the commit.
- Not covered (still his word): a limit, tolerance, margin or budget; weakening or removing a check; accepting a failed
  check; a reference change that the design change doesn't explain.

**12-10 ~21:20 (Gabriel): "Use your best judgment, make things efficient"**, in reply to the proposal of a machine-wide headless-browser lock in the test harness (BROWSER-LOCK).
- This is not a threshold edit: every wait, timeout, budget and check stays as it is.
- Each browser test now waits its turn before its browser starts, so its clocks run on the CPU it was calibrated on.

**12-10 ~08:35 (Gabriel, his own words): "Fix-fetex : A".** He answered FIX-FETEX's card with option (a): "Authorise one test edit: the hot-spot tolerance becomes 2.5 mm (one station plus the mesh's point spacing), everything else in the test unchanged".
- Scope: in FIX-FETEX only, the `moving.hot_spot_ok` tolerance in the FE-TEX browser self-check (`fe_check.js`, run by `test_fe_tex.py`) goes from 0.95 mm to **2.5 mm**.
- Every other key, wait and threshold stays as it is.
- Reason, measured by FIX-FETEX: the hot-spot pick is the highest vertex on a flat stress top. The 0.95 mm rule failed 27.2 % / 29.5 % of pin pairs on the new and old fields. At 2.5 mm it fails 0.8 % / 9.0 %.
- Quote this paragraph in the commit message.

**12-09 (Gabriel, his own words):** "Test change approved for failing riser". FE-RISER may exempt exactly the recorded RiserLeft dry-fire slot-end spot from `test_every_solve_in_equilibrium_and_quoted_peaks_converged`'s u < 1 check. Every other solve keeps u < 1, and the equilibrium and convergence checks stay. The coordinator's change to the `test_fe_tex` self-test page wait (300 s to 600 s, every assertion unchanged) was left to the coordinator by Gabriel the same morning.

**12-02 08:30 (Gabriel):**
In TRIG-22 only: scope the `slider_beam` all-PASS test to its 3 original rows and add the 2 rear-pin FAIL rows to golden. Nothing else in tests or checks changes. Quote this paragraph in the commit message.

## 6. SolidWorks (tasks marked `needs_sw`)
- **Backup first:** a zip of the CAD folder before the first edit; its path goes in the result block.
- **Edit the original sketch or feature, never stack a patch** (Gabriel, 12-03). A change that can be a sketch edit is a sketch edit. A separate feature is only for a real separate machining operation (a drilled or tapped hole, a pocket at another depth, a chamfer or fillet). Save after each feature (the PC is short on memory). Never rename a file or change a file title. Never delete a file.
- **Every sketch you create or edit ends fully defined, with design-intent dimensions** (Gabriel, 12-03): radii and diameters, slot widths, centre distances, wall thicknesses, angles, positions from a meaningful datum; relations where intent is clear; existing dimensions kept. No brute-force auto-dimensioning (coordinates of every point). Use the project's tool, `tools/sw/define_sketch.py` (how-to: `docs/cad/sketch_method/METHOD.md`): `sketch_define` once per part, `sketch_audit` before and after. Real lines and arcs only, never splines. A part whose sketches are under-defined when you finish is not done.
- **Machinable internal corners on plate parts** (Gabriel, 12-03): on parts profile-milled from plate (the sliders and plates), the internal vertical corners of the profile get a radius (default R1.1 mm, larger where there is room, R0.6 strict minimum only where the geometry needs it), in the sketch or as a Fillet feature afterwards; the features under it come from clean sketches, so each corner is one edge. Corners a square mating part sits into get a relief instead. On other parts, where the machining method isn't obvious, don't apply this blindly: leave the corner as it is and list it in your change log. This never blocks a task. CAD-R applies it to the sliders and plates already drawn.
- **Gabriel's aluminium parts** (Gabriel, 12-03 11:30): the 7075 trigger halves and the plates are machined by him (the nut was too until 12-03 17:05; it is now a bought steel part, section 3), **lying flat**, tool axis along the part thickness. Every internal corner of the profile seen along that axis is **≥ R1.1 (Ø2 end mill), R0.6 strict minimum (Ø1)**; every slot a tool enters fits it; no side milling and no undercut that needs a second set-up. Steel parts that sit in such pockets clear their radii (chamfer or larger radius). TRIG-MFG applies this to the trigger; CAD-R to the plates. On other parts, list the corner, don't edit blindly.
- **Gabriel's shop and priorities** (Gabriel, 12-03 19:20): his machine is a Genmitsu CNC with a real VFD spindle, linear rails and ball screws, AliExpress end mills, **no gage blocks or precision metrology**: design for what works realistically (drill undersize and ream, bought dowels and ground pins as references, adjustment or fit-on-assembly instead of tight bands; checks with calipers and pins). **A trigger pull force that ends up too high is not a problem.** A **cross pin at each limb tip** is approved (TIP-PIN). The limb life target stays as is: there is no reliable data on how much worse real limbs are than theory. A shootable Prototype 2 is about 4 months away (his machining time), so ordering is not urgent.
- **End with zero rebuild errors and no missing mates.** If you cannot get there, restore from the backup and stop with `needs_human`, giving Gabriel the geometry as a dimension table in frame B so he can apply it himself. He said so for the cams: try the CAD; if it is too hard, hand him the geometry. **If the only obstacle is the size of the job** (it doesn't fit one session), don't hand it to him: save what is clean, write the table, and stop with `needs_human` proposing a split into sessions; the coordinator splits the task (CAD-D, 12-03).
- If SolidWorks or its MCP connection stops answering, stop at once with `needs_human` and say so. Do not retry silently.
- **SolidWorks not running at all** (coordinator 12-04 23:55; no SLDWORKS.exe process, sw_ping says it is not in the running object table): start it yourself, once: `Start-Process "C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\SLDWORKS.exe"` from PowerShell, wait up to 4 minutes, then sw_ping. If it answers, carry on; if not, stop with `needs_human`. Never start a second copy while an SLDWORKS.exe process exists (a frozen one is the coordinator's).
- Commit a change log under `docs/cad/` and a new snapshot under `data/cad_snapshots/`.
- **Gabriel's own edits**, done by him before the final export: `MirrorA.Cam` (in MirrorComponent1 step 2, untick "create opposite hand" for the fasteners and the 6x25 dowel, then repair Concentric1, 2, 4, 5, 6, 7); `PlateMidarmV2` top-edge stow relief 4.0°, ≥ 2.47 mm.
- **BoltGuide walls** cut below the string line (BAL-05): allowed, low stakes, done last. It never blocks another task.
- **FE (FE-CCX, 12-06):** new FE studies use `tools/fe` (CalculiX, Winder by default), how-to `docs/fe/CALCULIX.md`; in-house Python FE only for quick estimates. Never send your own delete or `cd X && ...` to Winder.
- **CAD toolbox (CAD-TOOLS, 12-03; GG-SolidWorks-MCP branch `cad-toolbox`, loaded by `sw_helpers`).** Every CAD task follows the recipe in `docs/cad/toolbox/CAD_TOOLBOX.md`:
  - check `dialogs()` and `open_windows()` first and keep at most about 5 document windows open (`with opened(path) as d:`);
  - make the backup with `backup_zip`, then take `inventory`, plus `fillet_record` when a sketch under fillets or chamfers changes, and `snapshot_all` for assemblies, before the first edit;
  - edit inside `quiet()`;
  - after the edit run `fillet_reapply` where needed, `part_check`, `inventory_diff` against the before-inventory, and `flat_mill_check(d, "all")` on plates and Gabriel's aluminium parts; then `save_verified`, and export STEP after the last save.
  Every line `inventory_diff` prints, and every FAIL of the best set-up, is either fixed or explained in the change log. The CAD auditor re-runs `inventory_diff` against the backup and `flat_mill_check` on each edited part. Never measure a feature by suppressing it.
- **Two crashes on 12-03/04 night (coordinator):** (1) a Parallel mate between a latch part and a plate plane in the flexible `A. Slider` sent the mate solver into a loop (CAD-D4): read the subassembly's flexible and path mates before adding any orientation mate, prefer mates to the part's own pivot and the existing pose mates, and stop if one solve runs over about 60 s. (2) Deleting about 20 model dimensions from a drawing by API crashed SolidWorks (CAD-NUTDWG): to simplify a drawing, build a fresh sheet from the part and add only the needed dimensions as drawing (reference) dimensions. (3) `ShowNamedView2` / zoom in a script run with `fast=False` hung SolidWorks (CAD-FIX): take pictures with `sw_screenshot` only.
- **LimbClamp exception (Gabriel, 12-04):** LimbClamp and MirrorLimbClamp may be machined in **two set-ups (x, then z)**: the R3.025 axle half-bore from one side, the U-bottom and Fillet1 from the other (CAD-FIX decision 4, pre-Run-2 geometry). No task reworks it for a single set-up; audits and CAD-Z don't flag it. Any other part still follows the one-set-up rule.

## 7. Order of work
1. Close what Run 1 left open on its branches: CAD-16, TRIG-14, STR-14, STR-16, TRIG-22.
2. Decide: STR-03 (build pick), TRIG-03 (nut layout, with Gabriel).
3. Size and verify on what was decided: STR-08, BAL-04, TRIG-CHK1, TRIG-CHK2.
4. Cut the CAD, one area at a time, then verify and export.

Not in this run: the 3D showcase, refactors, efficiency tweaks under 5 %, anything not in `run2/QUEUE.json`. Ideas go in the `ideas` field of your result block, one line each.

- **Cocking lever, full-draw release (coordinator 12-16, Gabriel's answers).** TOY-STOP: a lever let go at full draw arrives with about 12 J (simulated) and damages the lever and plates; the hand-over kick (1.0-1.5 J) is covered since PLATE-FIX made the PlateArm pair 7075-T6 (first yield about 2.2 J). Asked "Are you okay for adding a pawl to the cocking lever, so it can't snap back if your hand slips at full draw?" Gabriel: "No". So no pawl or ratchet; the rule stands: never let go of the lever while cocking, lower it by hand after the catch. Play keeps the 'not modelled' marker for a hard stop.
- **TWIN-MESH test exemptions (Gabriel 12-16 "1. Yes").** Temporary: the limb position check measures from the re-centred line (bound 3.5 mm kept, raw value printed) until LIMB-TWIN (coordinator 12-17; was LIMB-RESHAPE-CHK, then LIMB-PATH), and the cam's FE body is listed as known-different until TWIN-REVIEW-FIX; both parts carry the twin's caveat marker meanwhile.
- **Temporary test measures (Gabriel 12-16).** His words: "Ok for temporary measures like this if you judge them useful and don't affect the final product" (and "it must be fixed eventually"). The coordinator may approve a temporary exemption, label or moved self-check when it unblocks work, changes nothing physical, no limit and no final result, is labelled temporary in code and handoff, and a queued task is made responsible for removing it. Permanent changes to checks, thresholds and limits stay his.
- **TOY-LEVER frame-time exemption (coordinator 12-18, under the rule above).** Temporary: `test_play_lever`'s physics time per held frame is measured, printed and reported against the unchanged 0.2 ms target but not asserted (it failed ~21 logs at 0.21-0.44 ms on the loaded PC and blocked TOY-PLAY-FIX), until PERF-LEVER makes the measurement reliable under load and puts the assert back. Changing the 0.2 ms number stays Gabriel's.
- **Limb path (Gabriel 12-16, "Option A", "next CAD task, priority").** CAD-TOUCH's 12-14 limb sweep path (S-bend, R65, up to 3.5 mm) was a drawing error. Both limb paths are redrawn from the beam simulation against the TPU pad (LIMB-PATH, which replaces LIMB-RESHAPE-CHK; the TWIN-MESH limb exemption is removed by LIMB-TWIN, coordinator 12-17). A drawn shape must be one the part can take: CAD shapes of flexible parts come from the simulation, never from a hand-picked radius.
- **Cable Tensioner kept (Gabriel 12-16, "Yes to both").** Take-up stays at today's setting (0.749 % limb strain, not the 0.769 % an extra 0.9 mm would give: no margin to 0.77 % and +6 % shot loads on the already-short cam H1 root). LIMB-PATH may re-pose the cams and strings in the Preload configuration to STR-REPOSE's pose. Knob position (c) (slot corner, wing fatigue 0.81) is not used: it needs a 5.1 mm longer cable and can't be reached by tightening the build cable (about 0.9 mm more take-up already reaches the 0.77 % limb limit); Gabriel 12-17: "Yes good it's fine as is".
- **Trigger stop bolt and bushes: TRIG-STOCK's version kept (Gabriel 12-17, "Yes, keep B").** Stock Ø4 × 24 dowel (ISO 8734) or cut Ø4 drill shank as the stop bolt, held by Loctite 641 at the +y bush; no detent wire (P04 out), no grooved bolt; eccentric bushes Ø6.0, held by friction then one drop of thin CA at the rim. This supersedes the detent-wire curved slot he picked 12-16 ("a"), which only kept the wire clear. Picture: scratch/detent_vs_ca/DETENT_VS_CA.png.
- **All-7075 home-machined sear is a priority (Gabriel 12-17).** His words: "Yes anything needed to make this work. See how Carbon found out of the box ideas that can make it work? Being able to machine this part myself is a priority. If it's close to working, they have to find ways to make it work 100%. I can make challenging multiple setups parts." Meaning: an all-7075-T6 sear machined by him (plus bought stock steel pins, dowels, needles, bush and axle; hardened parts get garage work only) is the target; when a route is close (SEAR-7075C's R3, two rows at the line), the study's job is to find ways to make it pass fully, never to lower a limit or redefine a check; multi-setup 3D parts are acceptable for the sear and for the parts its chosen route needs (e.g. R3's trigger hook): this relaxes the one-set-up rule for those parts only; his tools and corner radii still apply, and each new face names its tool, setup and direction. The nut stays frozen. SEAR-7075D carries it; until it passes, the 12-14 steel sear stays the drawn design.
- **No steel sear fallback (Gabriel 12-17).** His words, on keeping a steel sear as a fallback: "I really don't want it to be steel, as I told you I want to try everything to make it possible in 7075." Meaning: no steel-sear fallback is proposed or prepared; the studies (SEAR-7075D and after) keep working the 7075 route until it passes, and if a row still fails they bring the options that would make it pass in 7075, not steel.
- **No anodizing on any part (Gabriel 12-18):** "No anodizing, I thought that was a hard rule". Bare 7075, greased where parts slide.
