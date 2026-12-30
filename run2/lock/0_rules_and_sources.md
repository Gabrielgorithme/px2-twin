# Numeric rules and their source (standing; from the rules ledger of 2026-12-21)

Every number the run judges PX2 against, with where it comes from and what kind of rule it is. Row numbers follow the 12-21 audit's rules ledger (`docs/audit_next_run/rules_ledger.md`, with each rule's origin and reasoning), so a handoff or audit can quote "ledger #19".

**Before you report a breach of a numeric rule** (Gabriel 12-21, for builders, auditors and spec writers): trace where the number comes from and whether it is a real limit or a guideline, and quote its row here. A **real limit** is his decision, a published source or a physical derivation: a miss is a finding, and lowering it is his. A **guideline** is an agent's default: a design may depart from it with a stated reason, and a miss is reported as "below the default, designed" or "not designed", never as a breach. Specs don't list guidelines among his limits.

**Load case for minimums.** 517 N and 600 N come from the 11-29 target build. The bow as built latches at 323-408 N (simulated; low end 331 N until STRETCH-ON, 12-25: strings that stretch). 600 N stays the strength case. A minimum that scales with string force is judged at the real band: the trigger-pull floor at the lowest force (323 N) and lowest friction (μ 0.05); the self-hold R6 also at 323 N with μ 0.30. The pull floor's value (10 N, 12-21) and the dry-fire cord stiffness (EA 313 kN, 12-22) are his: rows 1 and 28.

| # | Rule | Kind | Source |
|---|---|---|---|
| 21 | Peak string force at the nut ≤ 600 N, design case E37 | real limit (strength) | 11-29 brief, held by him (lock 2) |
| 29 | Limb strain 0.77 % at full draw; cocking peak reported | real limit | Gabriel 12-09, 12-14; bench 12-09 |
| 31 | More than 11 J at the bolt | target since 12-24 (an agent's number he had approved; not a limit) | Gabriel 12-24 |
| 22 | Hand force ≤ 120 N at the ArmSpacer grip; crank 140°; over-travel 1.8 mm | real limit | held as his (lock 2) |
| 25 | Metal fatigue at 25 000 cycles: 5 000 shots his, scatter 5 a guideline | real limit + guideline | Gabriel 12-14 |
| 28 | One accidental dry fire: no yield, no fracture, at his real cord's stiffest: EA 313 kN (top of its band 272 x 1.15 for shot speed), cable 5050 N true peak, band 4620 to 5350 (DRYFIRE-SETTLE 12-24, two separate models; it replaces 3585 and 3481 N), string 3100 N (its second swing with the bolt guide in its way; nine dry fires in ten stay under it, band 2300 to 3460: STRING-SWING 12-25; it replaces 2630 N, the first swing only), axle 4750, limb end 4080 N (nine dry fires in ten, every swing: SHOT-SWING 12-29; it replaces 3920 N), push at the limbs' root 4380 N a side (nine in ten, on parts behind the root: POST-SWING 12-30; ringing comes on top). Accepted: the string and cables may break and are replaced after every dry fire (Gabriel 12-26, the coordinator's recommendation he accepted); the cams keep a small permanent mark, the knob screws may bend and are replaced after a dry fire; the limb clamps' slot face may keep about 0.1 % strain if no easy fix is found (12-23); the one-piece limb clamp may keep a small dent where the axle presses (12-28); the limb posts may keep a hidden mark under 0.1 mm deep inside the pin hole, at the pin's end only (12-28 17:24) | real limit; load simulated on a sourced, not measured, cord stiffness | Gabriel 12-03, 12-13, 12-22, 12-23; DRYFIRE-REJUDGE, DRYFIRE-GAINS, DRYFIRE-SIGN, DRYFIRE-SETTLE |
| 15 | Sear soft stop, 98A block ≥ x1.25 at the soft end | real limit | Gabriel 12-19 |
| 23 | u ≤ 0.85, static and fatigue | design target; u < 1 is the tests' fail line | Gabriel 12-21 |
| 26 | Cam margin ≥ 1.3 | kept for the part hardest to remake | Gabriel 12-21 |
| 24 | 7075-T6: yield 460 MPa, fatigue at 25 000 cycles 338 MPa (369.8 x 460/503), for every 7075 part | real limit: the standard's guaranteed minimum for 6-50 mm plate; one value for the whole build | Gabriel 12-21 "pick a realistic value and stick to it for the whole build"; `docs/audit_next_run/material_7075.md` |
| 8 | Nut-sear line contact 3000 MPa | real limit | ISO 76 static 4000 MPa, derated 25 % |
| 37, 38, 39 | HSS backer, 7075 release-block shakedown, hardened Ø3 dowels | real limits | HSS-FATIGUE, TRIG-NOBLOCK, ISO 8734 (lock 3, 4, 7) |
| 13 | Solver convergence: step and half step agree, one bisection tick allowed | real limit | Gabriel 12-20 |
| 33, 34 | Profile corners ≥ R1.1 (R0.6 min), one set-up; garage work ±0.1 mm | real limit | Gabriel 12-03, 12-14 |
| 33b | Floor-to-wall corner radius: no upper limit (ball end mills); r 0.75 is the smallest corner radius on his flat end mills. The 12-13 list "r 0.2, 0.5 and 0.75 only" was a cam line read as a maximum for every part | not a limit (corrected) | Gabriel 12-21; 12-13 line in lock 2 |
| 3 | Self-hold R6, two parts: hold at latch ≤ −2°; and never above 0° within 50 % of break (a part-pulled trigger is pushed back, not opened) | real limit, judged at the real band (323 N since 12-25, was 331; mu 0.30 is the worst cell). 12-21 simulated: latch −4.54° passes; second part −0.03° on the twin model (0.03° left; +0.07° = self-opening with the rest 0.1° light), −0.77° on the SEAR-CAD model: TRIG-SELFHOLD settles which | brief R6, Gabriel 12-14; TRIG-REAL-LOAD |
| 4 | Creep to break ≥ 1.5° (real limit); ≤ 4° (guideline) | mixed | brief R7 |
| 1 | Trigger pull: 10 N hard minimum, 15 N target, judged at the real band (323 N latch since 12-25, was 331; mu 0.05) at the lower finger position (r 38 mm) with the rest setting named | real limit (minimum) + target | Gabriel 12-21 "Yes if 10N is reasonable, I have no idea what a normal trigger pull force is"; 10 N = 2.25 lb, at the light end of published crossbow triggers (about 2.4 to 5.7 lb; from a search summary, not each article); TRIG-REAL-LOAD |
| 2 | Pull cap 45 N | guideline (feel; "too high is not a problem", 12-03) | brief R8 |
| 19 | 0.2 mm clearance, in-plane between different moving outlines over the swing | guideline; guided side fits and spring legs are designed fits, stated with their stack, not flagged | agent convention, 12-12 on |
| 14 | Sear cocking balance ≥ 1.5 | guideline; fails safe, the bench check governs | TRIG-HW, 12-03 |
| 5, 6, 10, 11, 12 | Contact ≥ 1.0 / 0.3 mm from edges; engagement 0.8-1.0 mm; walls ≥ 1.5 / 2.0 mm; closer push ≥ 12°; envelope 0.5 mm | guidelines (screens; FE u decides) | trigger brief |
| 9 | 7075 bearing 250 MPa | guideline | brief R9b |
| 17 | Finger groove ±3.0 mm | guideline, re-derived if the pull window changes | TRIG-CHK1 |
| 20, 32 | Close-stop pad gap 0.2 mm; string ≥ 1.0 mm at the cam floor end | guidelines (his approved geometry) | 12-18, 12-20 |
| 30 | Limb crown compression 0.77 %, interlaminar shear ≤ 15 MPa | guideline (assumed values) | coordinator 12-11 |
| 35 | FE convergence: two densities agree within 5 % | guideline; tighter only where u > 0.9 | common practice |
| 36 | Release reliability, 300 draws | guideline, don't raise | SEAR-CAD |
| 27 | HK0608 static safety | closed by his choice of the Koyo | Gabriel 12-20 |
| 16 | TPU stop strain 0.40 / 0.60 | open: no source found | — |
| 18 | Jar-off level | reported, no limit; a rule for it waits for him | SEAR-CAD |
| 7 | Tooth ≥ 1.5 mm, backing ≥ 1.0 mm | cut: the FE u rows judge the teeth | — |
