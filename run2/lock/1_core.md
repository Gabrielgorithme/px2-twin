# Decision log, sections 0 and 1: the core (old `run2/DESIGN_LOCK.md` text, moved word for word on 2026-12-21)
History, not a reading assignment. The standing rules are in `run2/DESIGN_LOCK.md` (6 KB); this file keeps the full wording, Gabriel's quotes and the exceptions behind them. Search it (`git grep -n -i "<part or MM-DD>" run2/lock`). Where it and DESIGN_LOCK.md differ, the newer dated line wins: on 2026-12-21 Gabriel set the design target (u <= 0.85, cam 1.3, tests u < 1), the precision rule, and retired the 12-08 "no resize" line (section 2).

**Goal of the run:** a machinable Prototype 2 in SolidWorks and numbers that can be trusted. Real over pretty, strong over minimal, numbers first. Progress is measured in closed engineering questions and edited parts, not in documents.

This file, with the section files in `run2/lock/` that it indexes at the end, is the only place where Gabriel's decisions live for Run 2. A decision written here stays decided: do not re-derive it for its own sake. It is reopened only under section 0, when your own result shows it no longer holds.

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
- **Never delete.** Superseded files move to an `_archive/` folder next to them. Committed files stay under 50 MB.
- **Frozen files stay frozen:** `frozen_*`, `cad_baseline`, `2026-11-29_baseline.json`, `OneDrive\PX2\Handoff_2026-11-29`. New values go in new presets.
- **`ops/` is Run 1's record: read it, never write it.** It holds what was learned (reports, audits, the board's acceptance lines). Use it; do not redo it.
- **The repository is public.** Nothing private, no credentials.
