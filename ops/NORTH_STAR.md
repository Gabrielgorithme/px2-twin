# PX2 North Star

Read this first, in every session. It is what Gabriel wants, so that you can decide without asking him.

Written 2026-11-30 from his answers. Lines marked **(default)** were chosen by Claude where he gave no answer or left it open; he can change them. Everything else is his.

## 1. The project

- PX2 is a pistol-scale reverse-draw compound crossbow, a plate sandwich machined in 7075/6061 with fibreglass limbs. It is Gabriel's third crossbow and his own design.
- It is a serious engineering build and a portfolio piece. He is an experienced maker and machinist in his final year of engineering school. Write for that reader: numbers, no fundamentals, no hedging.
- Prototype 2 is next. The digital twin exists to find failures before metal is cut.

## 2. What "the complete digital twin" means

**Order of work.**
1. One simulation per subsystem, developed independently: slider/carriage, strings and cams, trigger and latch, stow, ballistics.
2. Each one is audited (`AUDIT_STANDARD.md`).
3. The CAD is updated and checked.
4. Only then are they aggregated into the 3D showcase.

**One tool.** The twin he engineers with is the one he shows. Nothing is displayed that isn't simulated. Every number carries its provenance: `assumed`, `simulated` or `measured`. "Validated" is said only of things physically tested.

**3D twin.**
- Local app (Python back end, browser front end). No hosted version for now.
- One timeline of the full cycle: cock, latch, stow, trigger pull, release, bolt leaves, limbs settle. Zooms into sub-mechanisms from that timeline.
- A switch between a realistic look (brushed aluminium, steel, fibreglass, Dyneema) and an engineering look.
- Toggles for force vectors, contact points, stress or pressure colouring and similar overlays.
- Geometry is the real CAD, re-exported whenever the CAD changes.

**Ballistics.**
- In scope: launch (sear release to bolt departure), after-shot loads on limbs, cams, strings and stops (dry fire included), and bolt behaviour on the rail.
- Out of scope for now: external flight.
- Two models that check each other: an energy balance and a time-domain model. A disagreement is a finding, not noise.
- No physical measurement is planned yet, so everything is labelled `simulated`.

**Knobs he wants to turn**, with everything downstream updating: strings and cable anchors, limbs (width, thickness, stiffness), bolt, friction and tolerances. Response: an instant approximate preview while dragging, the exact chain on demand **(default)**.

**Two features he asked for by name.**
- A drift detector: an automatic comparison of the CAD against the twin's parameters after every CAD pass.
- One measurement updates everything: entering a measured value (limb stiffness, a friction coefficient) reruns the whole chain and changes the provenance labels.

## 3. Power intent

His words: something impressive and cool, powerful enough to call a real crossbow, but not so powerful it becomes impossible to build. Optimising for efficiency is the right way to get there. The benchmark he chose is commercial pistol crossbows.

Benchmark, from advertised figures (energies computed by Claude):

| Crossbow | Draw / stroke | Speed, bolt | Bolt energy |
|---|---|---|---|
| Classic 80 lb pistol | 80 lb, 6 in | 175 fps, 100–120 gr | 9–11 J |
| Ek Cobra R9 | 90 lb, 7.5 in | 240 fps, 155 gr | 27 J |
| Ballista Bat | 130 lb limbs, 6.75 in | up to 330 fps, bolt weight not published | unknown |

Sources: tenringarchery.com (Cobra R9), marine-deals.co.nz and a FF78000 spec sheet (80 lb pistol), pyramydair.com (Ballista Bat).

Where PX2 stands (from `Handoff_2026-11-29/HANDOFF.md` §3.1):
- Target build today: 517 N at the nut, 19.8 J stored, 1.00 % limb strain, 145.6 mm stroke. At an assumed 65 % efficiency that is about 13 J at the bolt.
- The mean draw force is about 26 % of the peak (19.8 J / (517 N × 0.1456 m)). A linear spring gives 50 %. The curve stacks because the cam lever ratio stays near 32.5/24.4 and the limbs work as beam-columns near buckling.
- Before derating (25 mm limbs, E 40 GPa, Load strings) the same bow stored 44.4 J at 1054 N and 1.19 % strain. That overloaded the carriage.

So the working target **(derived by Claude from his answers)**:
- Floor: clearly above the classic pistols, more than 11 J at the bolt.
- Aim: Cobra R9 class, about 27 J at the bolt, which needs about 41 J stored at 65 % efficiency.
- The preferred route is a fatter draw curve under the same peak force, then higher launch efficiency. More peak force is the last resort.
- Cam geometry is frozen. If the evidence says the target cannot be reached without a cam change, write that up as a proposal with numbers. Do not put it in the baseline.

## 4. Limits are defaults, not laws

| Limit | Default | Notes |
|---|---|---|
| Limb strain at full draw | 1.0 % | He wants to stay out of the fibreglass fatigue zone, but a life around 10⁵ cycles is plenty. May be relaxed with fatigue evidence. |
| Peak string force | about 520 N | Trigger, nut and carriage are sized for 517 N nominal and 600 N overload. Going higher means re-sizing them. |
| Cocking hand force | about 100 N | At the lever grip. |
| Stock and tooling | what he has | 5 mm pultruded strips (25 and 30 mm wide, 6 mm also exists), Ø3 dowels, Ø2 mm smallest end mill, Genmitsu 3030 plus the school mill. |

The supervisor may overrule any of these if it has understood this document and can show it knows better. The overrule goes in the decisions log with the reason and the knock-on checks that were rerun.

The twin's own `LimitsSpec` is currently looser (hand force 150 N, strain warn 1.2 % / fail 1.5 %). Reconciling the two is board task CORE-02.

**Exception (default).** Anything that holds or releases the string, that is the nut, sear, trigger, latch closing and safety, is not negotiable. Rules there are only ever tightened.

One point Gabriel has delegated (2026-11-30): he does not mind whether the sear–trigger contact passes dry (μ 0.30) or needs oil. The supervisor decides. Whatever it decides, the dry numbers are still reported and the handoff says plainly if the contact must be oiled.

## 5. How to decide without asking

1. **Reversible:** decide, write one line in the decisions log, continue.
2. **Irreversible, or outside PX2:** prepare everything, park it for Gabriel, move to the next task.
3. **Ambiguous:** build two or three alternatives in parallel and compare them side by side. Pick by this document. Keep the losers on their branches.
4. **A check fails or two simulations disagree:** explore alternative fixes. Never touch a threshold, a check definition or a test to get a pass.
5. **The night is for throughput.** Unfinished work is acceptable in the morning. Undocumented work is not.
6. **When you can't tell what he would want:** he prefers real over pretty, strong over minimal, numbers taken from the CAD over assumptions, and a hard-to-machine part over a weak one. He sets himself machining challenges on purpose. Impossible to machine is still a defect.

## 6. Initiative

Gabriel expects agents to notice what is missing and fix it without being told. His example, from 2026-11-30: the trigger parts are 2.5D stacks (a sear made of a centre plate and two cheeks, a trigger in two halves, inserts, dowels), and the twin's views give no way to see those layers. Nobody had put that on a list.

- If you see something missing, wrong or misleading that he would obviously want fixed, and it is in your lane, fix it and say so in your report.
- If it is in another lane, file a request. Do not leave it unsaid.
- **When the planned work is finished, the run does not stop.** The supervisor keeps the lanes busy making things better: a second, harder audit of whatever the build will rely on most, sensitivity studies, tolerance and robustness runs, tests where they are thin, a clearer and better-looking twin, faster previews, open items from the fix list. Better means closer to this document, not more features for their own sake.

## 7. What bad work looked like (case law)

- **Trigger v1.** Passed every check. The sear and trigger tips were knife edges and the nut bore on its corner 0.03 mm from the sear's edge. Deleted. The agent optimised for its tests and stopped looking at the part.
- **Trigger v2/v3.** Much better, but one part was left fragile for no reason when it could easily have been made far stronger. Gabriel caught it before the audit did.
- **Independent review of v3** (`docs/trigger_v2/05_review.md`). The geometry reproduced exactly and five things still blocked release:
  - the CAD midarm eye sits where the twin modelled a bushing, so the nut may not close (B1);
  - a stress rule was checked on the flat land only, not on the real edge it names (B2);
  - an insert pocket is open at one end, so the bond alone holds the insert at release (B3);
  - results change with the solver step, in both directions (B4);
  - a rule that says "at 517 and 600 N" was checked at 517 N only (B5).

The lesson he draws: the goal is a mechanism that can be machined and trusted, not a green scorecard.

Lessons from the 2026-11-29 handoff, still in force:
1. Check frames first. P and B differ by 5.24 mm; N points rearward.
2. Don't back-solve a force from one CAD pose when the structure is near buckling. Solve the whole mechanism.
3. Configurations hide inconsistencies. The Load and Preload strings are different strings.
4. Don't copy an old motion law onto new geometry.
5. Don't relax a safety requirement to make a design fit.

## 8. Never, however sure you are

- Post or send anything: LinkedIn, email, messages. Pushing code to GitHub is fine.
- Touch anything outside PX2. Ambiance Lumière and school folders are off limits.
- Delete files. Move old versions to an archive folder instead (confirmed by Gabriel, 2026-11-30).
- Lower a threshold, redefine a check or edit a test so that something passes.
- Rename SolidWorks files or titles. Leave an assembly with rebuild errors or missing mates.
- Change cam geometry in the baseline.
- Present an assumption as a simulation, or a simulation as a validation.
- Buy anything, create accounts or change account settings.

## 9. Standing preferences

- If a tool connection drops or the PC becomes slow, say so at once. At night that means: log it, let the operator act, and put it at the top of the morning report.
- SolidWorks: ping before any work, save after every step, keep few windows open (the PC is short on memory), zip a backup before structural changes.
- Frame B everywhere (mm, N, MPa, deg). Convert only at boundaries.
- Reports: dense, numbers first, plain words. No hype.
- Phone alerts for milestones and for blockers.
