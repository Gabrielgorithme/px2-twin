# PX2 design lock: the standing rules

The rules every task follows. Numeric rules with their source and kind: `run2/lock/0_rules_and_sources.md`. The history (his decisions, dated) is the log in `run2/lock/`: search it (`git grep -n -i "MidPlateV2" run2/lock`, or `12-19`), don't read it whole. A newer dated line wins. "DESIGN_LOCK section N" means `run2/lock/N_*.md`; sections 0 and 1 are this file (full text: `lock/1_core.md`).

## Gabriel's two rules (12-13)
"my rules are : scientifically honest, looks like I want [it to] ... those formalized rules shouldn't override mine later".
1. **Scientifically honest.** Every number is labelled `assumed`, `simulated` or `measured` ("validated" only for a physical test), with how sure it is. Failures are reported as they are.
2. **Looks like he wants it to.** The twin's look is locked at git tag `twin-look-2026-12-09`. A visual change ships as an option, off by default; speed work changes nothing visible. Caveats are a quiet marker explained on click (12-13).
   **Visible shapes are designed, not patched** (Gabriel 2027-01-01, on a rippled wood surface: "They need to think and work like sports car or luxury industrial designer"): the few lines that make the shape first, then one large clean surface over neighbouring parts, their edges cut from it last, never a surface forced onto old edges. Check stripes and curvature in place on the bow before showing anything; he is not the one who finds the ripple. Method: `run2/specs/HANDLE-SKIN.md`.
   **Where new metal meets kept metal is a shape too, hidden or not** (Gabriel 2027-01-02, on the ledge and hollow under the cable bar's neck: "It looks chopped up exactly like I said not to"): the original is redrawn through the joint, never a new body stuck onto an old one. Cuts across every joint are looked at before a shape is shown, approved, saved or audited as done; a ledge or a kink nobody drew on purpose fails it, also when the part matches its target file.

Everything below formalizes these two. When a formal rule works against either, or against something he asks for, bring him the conflict in plain words: the formal rule does not win by default.

## How choices get made (12-03, 12-18)
- Goal: a 3D twin with correct simulations, parts optimised and ready to make.
- "Take the option that's most viable, disturbs existing costly stuff the least, and if it's blocked by a rule that's too arbitrary or not relevant anymore, rethink the rule." Record each choice in your handoff's `## Decisions`.
- "Solve the problem in context, don't hyper focus on a specific detail"; "Keep what's already been solved as much as possible"; "this is a *hobby* project not a nasa spacecraft".

## Design target and limits
- **Design target u ≤ 0.85, static and fatigue, against sourced allowables (Gabriel 12-21). The cam keeps its margin ≥ 1.3. u < 1 stays the tests' fail line.**
- **A short margin is fixed with geometry first** (shape, thickness, fillet, contact area), within his machining and the room (Gabriel 12-19). **Do it without asking** (Gabriel 12-21: "we should do geometric improvement to part strength whenever it's possible, not much harder to machine and buys some margin"): a worker applies it to his CAD with a backup and he is shown old against new after. Ask only if it is clearly harder to machine, costs money, changes the look, or touches a frozen part. A narrower material or bench window only if geometry can't, and then ask him. This replaced the 12-08 "no resize during Run 3" line (retired by Gabriel 12-21).
- Real limits, lowered only by him: limb strain 0.77 % at full draw (cocking peak reported, up to 0.81 %); string force at the nut ≤ 600 N at the design case (strength case; 517 / 600 N are the 11-29 target build's, the bow latches 331-408 N, where minimums such as the pull floor are judged); hand force ≤ 120 N at the ArmSpacer grip; metal fatigue at 25 000 cycles (5 000 shots × 5); one accidental dry fire with no yield and no fracture.
- **Bolt energy: 11 J is a target, no longer a real limit.** Gabriel 12-24: "Don't worry about 11J, that number was made by a previous agent and I gave it my ok. As long as it's the real deal power wise I don't mind, like if I shoot at a wooden target it goes in the wood like my previous crossbow". A few tenths under 11 J is no breach and no question to him; a change that clearly costs power is still shown to him.
- **Worst cases are chosen for a hobby bow** (Gabriel 2027-01-02, on a corner at 97 to 99 % only when the strongest dry fire we assume and a 3 % error in the vibration came together: "We have to take into consideration the context of the project when choosing margins for worst case scenarios, this is a hobby project"). Coordinator's reading: the accidental dry fire is judged at the design load (cable 5050 N) with one thing at its worst at a time, never several stacked. No yield there is a pass. Stacked cases get no solve, no gate, no follow-up and no redesign; if one is already known it is one line in the handoff. Normal shooting, fatigue and the limits above stay as they are.
- Design case: limb E 37 GPa (35 nominal), 190 gr bolt with vanes (250 and about 400 gr beside it when the bolt matters).
- **Before reporting a breach of a numeric rule** (Gabriel 12-21), trace its source, real limit or guideline, and quote its row in `0_rules_and_sources.md`. A guideline miss is never a breach.

## Precision (Gabriel 12-21)
Two-mesh convergence only where u ≥ 0.6 or the spot decides something. Below that, one mesh, labelled "simulated, one density". Two densities within 5 % are converged (tighter only where u > 0.9). Results to 3 significant figures. Lengths to 0.05 mm on machined parts, 0.1 mm on printed parts and garage work. A difference below that is not a finding and not a question.

## Frozen and protected
- The trigger nut `NutV2` is frozen as ordered (12-04; its file's SHA-256 is in `run2/frozen_cad.json`; a file SolidWorks re-saved with the same shape is taken by the coordinator after a face by face check, Gabriel 2027-01-01): nothing changes its geometry, material or bore. A misfit is fixed on the other parts.
- Frozen files: `frozen_*`, `cad_baseline`, `2026-11-29_baseline.json`, `OneDrive\PX2\Handoff_2026-11-29`. New values go in new presets.
- Frame B (mm, N, MPa, deg) everywhere, via `px2_twin/core/frames.py`.
- Never delete: superseded files go to `_archive/`. `ops/` is read-only. The repo is public.

## CAD and hardware
- **Shape optimisation runs on this PC, not in Fusion** (Gabriel 2027-01-01: "Yes make that the rule, as far as I know there's no reason local ones would be less reliable"; whole bar about 3 min here, Fusion's cloud at 52 % after 2 h). Tools: our own (`docs/tens_topo/whole/wholeopt.py`, milling from above and below built in) and TOF3D on the graphics card (`C:/PX2work/tools_ext/tof3d/NOTES.md`). They look for stiffness: an optimised shape counts as strong only after the usual CalculiX check. Fusion stays for toolpaths.
- **Edit the original sketch or feature, never stack a patch on top** (Gabriel 12-03). It holds for whoever designs a shape outside SolidWorks, for the one who puts it into his CAD and for the auditor, not only for a SolidWorks edit. If a spec or a target file asks for the opposite, the rule wins: stop and say so (2027-01-02: the bar's CAD agent had read this rule and followed the coordinator's spec instead; the designers and the auditors never had it in front of them).
- **CAD read-back first (12-18):** geometry for a study, review or margin question is first confirmed against his current CAD.
- **A sim outline of a CAD part is generated from the CAD export with `px2_twin/cad_outline.py` and tested within 0.05 mm, never drawn by hand** (12-21: TRIG-INSERT's was 0.8 mm off).
- Approved CAD edits are applied by a worker through SolidWorks, never left as steps for him (12-20: "If there's no reason have a worker do it"). How-to: `run2/lock/6_solidworks.md`.
- His shop: 3-axis; flat end mills with a corner radius, ball end mills and the T-cutter. **A floor-to-wall corner has no upper radius limit** (ball end mills): a stressed corner gets a larger fillet where there is room. The corner-radius sizes listed on 12-13 (r 0.2, 0.5, 0.75) were about the cam and are a lower bound, never a maximum (Gabriel 12-21); internal corners ≥ R1.1 (R0.6 minimum); **he cuts a round with a cutter smaller than it, not exact size** (Gabriel 2027-01-01, a 3 mm ball for an R2: "I think it's good practice to not go exact size if I have time for the extra passes"), so a round's radius is a little over a stock cutter's and the reach is checked for that smaller cutter; plates milled flat in one set-up unless the log names an exception. No anodizing (12-18).
- Bought parts are stock (Amazon.fr, AliExpress, a French or European site; no Amazon.de), nothing made to order, no turning or hardening steel; hardened parts get garage work only, about ±0.1 mm. Screws are listed, not optimised (12-14).

## Tests: who may change what
- Never lower a threshold, redefine a check or edit a test to make it pass.
- The coordinator's (a worker proposes): housekeeping such as which files a check reads (12-12); pins regenerated by the test's own path after a change he approved, shown old vs new (12-13 "Yes, if shown"; 12-21); noise-level tolerances and obsolete tests (12-20); temporary exemptions with a queued task to remove them (12-16).
- His: limits, allowables, margins, budgets; weakening a check; accepting a failure; a pin change the design change doesn't explain. Full scopes: `lock/5_test_edits.md`.

## Decide or ask
- **Decide, record, tell after:** the option that works within these limits and disturbs least; anything that adds margin; a small mechanism quirk with a clearly preferred answer, the coordinator's call (12-20: "Don't ask me anymore for stuff like that"); a rule your own evidence disproves.
- **Ask him** (`needs_human`, one picture, "Are you okay for changing X, for purpose Z?"): lowering a real limit or margin; money or manufacturing he hasn't approved; his goals (energy, size, look and feel); a new CAD change that isn't a follow-on of one he approved; truly equal options; a conflict with his two rules.
