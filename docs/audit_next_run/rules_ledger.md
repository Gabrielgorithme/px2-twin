# Rules ledger: every numeric rule the run judges PX2 against, traced and judged (rules_ledger, 2026-12-21)

Read-only. Nothing run, nothing edited outside this folder. Sources and URLs: `sources.md`. Use counts: `scripts/counts.txt`
(files that cite the rule, by regex; approximate, file-level: L lock, S specs (216), T tests (149), E established (158),
H handoffs (240), A audits (361)).

Origin classes: **G** = Gabriel's own decision (quote, date); **P** = published source or standard; **D** = physical
derivation in the repo; **A** = agent's choice with no stated basis (often "proposed default" in a brief, later read as law);
**G\*** = an agent proposal Gabriel approved in one sitting, without the number itself being his.

Verdicts: **real limit** / **guideline** / **wrong condition** / **revise** / **cut**.

## Key facts behind the trigger rows (verify before quoting)
- 517 N and 600 N are the **11-29 target build** (1.00 % limb strain, 19.8 J stored, `ops/NORTH_STAR.md:57,72`), carried
  into the trigger brief as "517 N nominal, 600 N overload". The build picked on 12-03/12-09 runs at 0.77 % strain and
  latches **331-408 N** (TRIG-REVIEW-CHK 12-14, simulated) / **363-369 N** on `p2_sized` (twin). So 517/600 N is now a
  capacity margin of about 1.3-1.8x over the real latched load: conservative for strength, **non-conservative for any
  minimum** (pull floor, self-hold), because pull and hold torque scale with string force.
- The pull floor was **≥ 10 N at μ 0.05** in Gate 0 (D5, 11-30); by TRIG-FIX/TRIG-HW (12-03/04) it was being applied as
  15 N at μ 0.05; the twin check said 5-45 N until TWIN-REVIEW-FIX raised it to 15 (12-16). The ratchet 10 → 15 N at the
  lowest friction is not traced to a Gabriel sentence; the 12-03 lock line "Trigger pull window 15-45 N" is a coordinator
  summary of his 20:15 sitting (his message of that day is not in the extracts, so unverified either way).
- Gabriel on pull, verbatim in the lock: 12-03 "A trigger pull force that ends up too high is not a problem"; 12-14 "I
  don't care if the trigger pull force is above some abritrary value, as long as it's reasonable for a trigger pull force.
  If i can get more safety within that I want it." The words "the 15 N floor stays" in lock 3 line 36 are the
  coordinator's, written after that quote.
- What actually protects against a jarred release is the **cross-bolt safety** (lock 3) and the jar-off level. SEAR-CAD
  computed jar-off at **92-168 g** with the safety off and recorded "no limit" (`SEAR-CAD.md:1514,1650`).

## The ledger

| # | Rule (value, applied to, condition) | Where / uses | Origin | Protects against; cost of a miss | Right for this build? | Verdict | Consequential |
|---|---|---|---|---|---|---|---|
| 1 | **Trigger pull floor 15 N** at the finger groove (r 38 mm), judged at **517 N, μ 0.05** (SEAR-CAD rows 15.81-18.50 N) | lock 3 l.11, 36; twin `sim.py:2974` (WARN); S 13, H 24, A 8 | A (pre-run brief R8 "proposed default" 15-30 N) → G\* (Gate 0 D5 made it ≥ 10 N at μ 0.05, 11-30) → lock 12-03 "15-45 N" (coordinator summary) → "the 15 N floor stays" (coordinator, 12-14) | A light touch or a knock firing a cocked bow (safety), and feel. Missing it by 3-4 N: the bow still needs ~11-12 N (2.5-2.8 lb), inside the range of commercial crossbows (1.65-5.7 lb measured, sources §1). Drop safety in practice is a mechanical block plus a drop test, not a pull minimum (sources §2) | Value: 15 N (3.4 lb) is ordinary, at the heavier end of commercial crossbows; fine as a target. **Condition is wrong**: a minimum must be judged at the lowest real latched force (331-408 N) and lowest μ, not at 517 N. At the real load the design gives 11.5-16 N (TRIG-REVIEW-CHK, 12-14) / 12.3 N (twin) | **wrong condition** (judge at the real latched band, μ 0.05); value 15 N kept as the target, with ~10 N (D5's original low-friction floor) as the hard minimum, plus a jar-off figure reported beside it | **Yes** (a safety line and its load case) |
| 2 | Pull cap 45 N (μ 0.30, 600 N); twin FAIL above 70 N | lock 3 l.11, 36; S 34, H 39 | A (brief R8 "never > 45 N") | Uncomfortable or jerky trigger, accuracy. A miss is a feel issue only; Gabriel: "too high is not a problem" | Judged at 600 N μ 0.30 is the right worst case for a maximum | **guideline** (a feel target; a worker may exceed it with a reason) | No (Gabriel already said high pull is not a problem) |
| 3 | **R6 self-hold**: hold ≤ −2° (string pushes a part-pulled trigger back), never > 0° within 50 % of break; −5° end dropped by Gabriel 12-14 | lock 3 l.32-37; tests 9 files; H 31 | A (brief R6) → G (12-14, kept "only its safety end") | The trigger creeping open on its own under string load = a self-firing latch. Real safety | Value fine. **Condition**: judged at 517/600 N, but TRIG-REVIEW-CHK found it **self-opening (+0.14°) at 331 N μ 0.30** with the old springs (−0.05/−0.27° with the accepted pair). Unverified whether SEAR-CAD's 300 draws check it at the real band | **real limit**, **wrong condition**: also judge at the lowest real load (331 N) and μ 0.30 | **Yes** (load case of a safety rule) |
| 4 | R7 creep 2-4° to break, ≥ 1.5° at every tolerance case | lock 3 l.36; S 6, H 26 | A (brief R7) | ≥ 1.5°: no hair trigger (safety). ≤ 4°: feel. Missing the 4° end by 0.03° (SEAR-7075D 3.97°) is nothing | Lower end is the useful one. Creep grows at lower load (3.46-4.12° at 331 N vs 2.8° at 517 N), so the 4° end is also load-dependent | **guideline** for the 4° end; **real limit** for ≥ 1.5°; judge both on the real band | No for the 4° end; the 1.5° floor's load case goes with #1/#3 |
| 5 | R1 nut-sear contact ≥ 1.0 mm from any edge; R4 sear-trigger ≥ 0.3 mm (within 50 % of break, D10) | twin `latch_corner_contact`; trigger_v2 D8, D10 | A (brief), confirmed by agent at Gate 0 (D8, "my call") | Load on an edge: Hertz goes from ~1.4 GPa to ~5 GPa (pre-run V2 failure), edge chips, release angle drifts. Real failure mode | Sound as a design rule; the exact 1.0 / 0.3 are judgement | **guideline** (keep; a departure needs the contact stress on the real edge) | No |
| 6 | R3 engagement 0.8-1.0 mm after 0.1 mm edge breaks | brief R3; D13 | A | Too little: slips off under shock; too much: long creep. Tied to R7 | Reasonable; it is a means to R7 and R1/R4 | **guideline** | No |
| 7 | R5 tooth ≥ 1.5 mm inside the engaged zone; backing ≥ 1.0 mm | brief R5 | A | Thin tooth cracks. FE now judges the teeth directly (u rows) | Superseded in practice by FE stress rows | **cut** as a separate rule (FE u covers it) | No |
| 8 | R9a 3000 MPa static line contact on hardened steel | D6; S 6, H 12 | P→D: ISO 76 4000 MPa for ≥ 58 HRC bearing steel, derated 25 % by the agent | Brinelling / pitting of the nut-sear edge. A miss by 10 % = a dent, then rougher release | Citation sound; derate is judgement. The ISO 8734 nose dowel (52-58 HRC) is below the 58 HRC the source assumes (TRIG-REVIEW-CHK #1) | **real limit** (cite ISO 76 static rating, 4000 MPa, derate stated) | No (sourced, unchanged) |
| 9 | R9b 7075 bearing allowable 250 MPa (≈ Sy/2) | brief R9b; `verdicts.py:11` | A ("≈ Sy/2") | Local crushing of a pocket wall. Mild | Conservative; typical bearing yield of 7075 is well above Sy (MMPDS gives bearing yield ~1.5x tensile yield; not looked up here) | **guideline**; SLOT-TBONE already judges "on average bearing" with Gabriel's yes | No |
| 10 | R11 bore wall ≥ 1.5 mm; lock 4 "every metal wall ≥ 2.0 mm" (loaded), nut "no ligament under 2.0 mm" | brief R11; lock 4 l.5; S 7, H 7 | A (brief R11); 2.0 mm from TRIG-22 framing (12-02), not a Gabriel number | Tear-out of a thin wall. FE now judges walls directly | Blanket wall figures duplicate FE; useful as a CAD-time screen | **guideline** (screen; FE u decides) | No |
| 11 | R12 closer push ≥ 12° at ±0.4 mm / ±2° | brief R12 | A (existing twin check) | Nut not closing reliably | Fine as a kinematic check | **guideline** | No |
| 12 | R13 envelope ≥ 0.5 mm to frame/handles | brief R13; CAD-10 decision (12-01) | A | Rubbing on non-moving frame parts | Superseded by #19 in practice; 0.5 is larger than needed for static neighbours | **guideline**, fold into #19 | No |
| 13 | R14 solver convergence: identical at step and half step (forces 1 %, angles 0.02°, one bisection tick allowed) | brief R14; lock 2 l.37 | A, then G (12-20: one tick, "don't get hung up on a decimal") | A result that is a step artefact (it caught the 3.5° vs 2.375° break, D17) | Keep; Gabriel has already set the noise line | **real limit** (numerical honesty, his rule 1) | No |
| 14 | **Sear cocking balance ≥ 1.5** (sear-spring torque / latch closing torque) at the worst tolerance corner; today 1.48 (1.63 nominal) | SEAR-CAD row l.68; SEAR-MARGIN spec; H 7 | A ("TRIG-HW's 1.5", 12-03/04; no basis stated) | Sear not dropping in = no latch = bow will not cock. **Fails safe.** 1.48 vs 1.5 is ~1 % | A spring factor of 1.5 over friction is a sensible default; the bench item 8 (kitchen scale) measures the real ratio | **guideline**; the bench check governs, 1.48 is not a finding | No (lead's) |
| 15 | Soft stop: 98A block energy ratio ≥ x1.25 at the soft end | lock 7 l.141; T 10 | G (12-19 ~14:25) | Sear stop bottoming out | His number, in context | **real limit** (his) | Yes if changed |
| 16 | TPU stop strain limits 0.40 / 0.60 | SEAR-7075B, TRIG-STOPS2 | not traced in the time (A or D) | Printed TPU block tearing | Unverified | **open**: source needed (a datasheet or the coupon test) | No |
| 17 | Finger groove ±3.0 mm (arms 26.08-32.16) | lock 3 l.5 | D (TRIG-CHK1, 436 tolerance runs) → lock 12-03 | Pull out of window by finger position | Derived from the window; follows #1/#2 | **guideline** (rederive if #1 changes) | No |
| 18 | Drop / jar-off: **no limit**, reported (92-168 g safety off) | SEAR-CAD rows | (absence) | This is the quantity the pull floor stands in for | A real safety figure exists and nothing judges it. With the safety on, the trigger is blocked | **revise**: add a reported line "safety blocks the trigger" as the safety rule, and keep the g level as information | Yes (adds a safety rule; goes with #1) |
| 19 | **0.2 mm moving-part clearance** | lock 7 l.147; S 6, H 8, A 3 (SEAR-BACKER audit applied it to the sear's side faces) | A: first as `assumed` cutter clearance (DRY-LOADS, 12-12), "TRIG-HW's clearance rule" for **in-plane sweep trims** (TRIG-STOPS/2, 12-15), "the 0.2 mm rule" in specs from 12-17. Never sourced | In-plane: a part rubbing another moving part's outline because of profile error (his outlines ±0.02-0.05, D12). 0.2 mm covers two milled outlines plus pivot play: sensible. **Out of plane (side faces between plates), a guided running fit is designed, not "cleared"**: ISO free running at 10 mm is 0.04-0.11 mm diametral (sources §3) | Fine as an in-plane default; **wrong parts** when applied to guided side faces (sear bosses in the slot, spring legs between spacers) | **guideline**, scoped: "0.2 mm in-plane between different moving outlines over the swing; guided side fits and spring legs are designed fits, stated with their stack, not flagged" | No (agent convention; lead's) |
| 20 | Close-stop pad gap ≥ 0.2 mm, bore-datum stack 0.156 | SEAR-CAD coordinator note 12-18 | G\* (Gabriel "Yes" 12-18 to the pad drawn 0.25 "for keeping 0.2 mm clearance") | Pad hitting the sear before the latch closes | He approved the geometry, not a general rule | **guideline** (the geometry is his; the number is #19) | No |
| 21 | **600 N hard limit at the nut** (design case E37), **517 N nominal** | lock 2 l.30; S 45/15, T 15/12, H 75/39, A 73/52 | A (11-29 target build, pre-run brief) → G (lock 0 lists 600 N among the hard limits Gabriel reserves) | Latch overload, the one catastrophic failure (string release in the hand). As a **capacity margin** it is good: 600 / 408 = 1.47 over the real peak | Right as the strength case. Wrong as the condition for minimums (#1, #3, #4) and misleading as "nominal": the bow's nominal is ~369 N | **real limit** for strength (keep); rename 517 N "legacy target, not nominal"; minimums judged at the real band | Yes (it is in his reserved list; the rename is wording only) |
| 22 | Hand force ≤ 120 N at the ArmSpacer grip; crank 140°; rear-stop over-travel 1.8 mm | lock 2 l.32; S 4, H 16 | G-held (lock 0 reserved list); first number not traced in the time | Cocking effort / ergonomics; over-travel is geometry | His ergonomics; Play gauge labels 150 N as "limit" (notes_triage 2.11) | **real limit** (his); fix the 150 N label | No (label fix is the lead's) |
| 23 | **u ≤ 0.85 design target** ("about 15 % margin") on stop parts, plates, backer | MARGIN-SWEEP spec l.57; SEAR-CAD/-MARGIN; S 5, H 11; brief §6 calls it "the u ≤ 0.85 stop line" | A (SEAR-CAD sessions 13-14 and MARGIN-SWEEP, 12-19), then treated as Gabriel's in the audit brief | Gives margin over load and material scatter. On top of the 600 N case (1.47x the real peak) and the scatter factor 5 on life (≈ 1.26 on stress at b −0.143), the effective static factor on typical Sy is ~1.7 and on fatigue ~1.5. Textbook: 1.5-2 for well-known materials, readily determined loads (sources §4) | Reasonable at hobby scale; stacking it on 600 N and on the life factor makes it closer to 2 than to 1.15. Gabriel's own line (12-19): no point "barely shaving" a limit when a fillet gives margin | **guideline** (target for new geometry; u in 0.85-1.0 is reported, fixed by cheap geometry if any, never a FAIL) | Mixed: lowering it is his (brief §6 lists it); stating it as a target, not a hard line, is the lead's |
| 24 | Static u < 1 against 7075-T6 **Sy 503** (plates, risers, cam) but **460 MPa minimum** on the sear | `verdicts.py:8`; SEAR-7075B | P/D: 503 is a typical value, 460 the guaranteed minimum Rp0.2 | Yield at the one-off loads | Inconsistent between parts (9 %). With #21 and #23 on top, either is safe | **revise**: one allowable, 460 (minimum), stated once; most rows have room (u ≤ 0.85 at 503 = 428 MPa < 460) | No (makes it stricter; noise-level) |
| 25 | Fatigue at **25 000 cycles** (5 000 shots × scatter 5); 7075 369.8 MPa (Goodman/SWT, Dowling Basquin σf' 1466, b −0.143, ka 0.838) | lock 2 l.11-16; S 13, H 17 | G (5 000 shots, 12-14) + A (scatter 5, the coordinator's in the same line) + D/P (Dowling textbook constants) | Cracks at holes/fillets over the life. Gabriel: "never more than 500 times", then "5000 is good" | Sound and already lenient. Scatter 5 on life is a common aerospace-style choice; at hobby scale 3-5 is usual | **real limit** (his life) with the scatter factor as a **guideline** | No |
| 26 | **Cam margin ≥ 1.3** (stress allowable / peak, converged) | FE-1212 handoff; coordinator 12-12; A 7 | A (coordinator to FE-1212, 12-12 21:05; not in the spec). Possibly his "3% margin is a bit too low" (12-11) turned into a number | Cam root fatigue/yield, a part he machines and cannot easily remake ("difference between changing strings ... and machining new cams", 12-14) | Higher than #23's 1/0.85 = 1.18; justified for the part hardest to remake. Today's cam: 1.44 (FE-1212), CAM-FLOOR u ~0.64 est. Lead's background notes show an answer "cam keeps 1.3" today (question text not seen) | **guideline** for the cam, kept at 1.3 for the reason above | Already answered (if the note is his) |
| 27 | HK0608 static safety S0 ≥ 3 (Schaeffler) | lock 2 l.21-24; notes | P (manufacturer guidance, not verified by me) → G (Koyo at 2.66, decided 12-20) | Needle brinelling the axle/cup under the shot peak | Decided by him with the number in front of him | **real limit** as sourced guidance; **closed** by his decision | No (decided) |
| 28 | Dry fire: no yield, no fracture, "at the worst end of BAL-04's band (EA 1200 kN)" | lock 2 l.49; T/H many | G (12-03, 12-13) | One accidental dry fire breaking a part near the face. Real safety | **Wrong condition in the lock text**: the build cord is EA 222.5 kN, band 140-272 (`STRING_EA_2026-12-10`); MARGIN-SWEEP already judges at EA 222.5 (u 0.69 cam). EA 1200 rows (FE-RISER at EA 300-600) are outside the real cord | **wrong condition**: judge at the top of the real cord band (EA 272) with a stated dynamic-stiffening allowance | **Yes** (his dry-fire rule's load case) |
| 29 | Limb strain 0.77 % at full draw (10⁵ cycles); cocking peak WARN, FAIL above 1.5 % | lock 2 l.5-8; S 15, H 31 | G + measured (12-09 bench: first damage 0.78-0.79 %; "Damage is fine let's keep 0.77", 12-14) | Limb surface damage, then fracture | His, with a measurement next to it | **real limit** | Yes if changed |
| 30 | Limb compression face under the crown ≤ 0.77 %; interlaminar shear ≤ 15 MPa (0.6 × 25 MPa polyester) | lock 2 l.39-46 | A (coordinator under his delegation 12-11, reasons listed) | Microbuckling / delamination at the root | Sound reasoning, assumed values, labelled | **guideline** (assumed; a coupon would settle it) | No |
| 31 | Energy > 11 J at the bolt | lock 2 l.10; NORTH_STAR l.62 | G (goal: "clearly above the classic pistols") | Not a safety rule; a goal | Fine | **real limit** (goal) | Yes if changed |
| 32 | String clearance ≥ 1.0 mm at the cam floor end | lock 2 l.24 (CAM-FLOOR, approved 12-20) | G\* (part of the option he picked) | String rubbing the cam floor | Sensible for a moving cord | **guideline** (his approved geometry) | No |
| 33 | Machinable corners R1.1 default, R0.6 strict minimum; his cutters r 0.2 / 0.5 / 0.75; no edge thinner than ~0.3 mm; one set-up | lock 6 l.8-9; lock 2 l.51; S 21, H 35 | G (12-03, 12-13) | A part he cannot make | His tools | **real limit** (his shop) | Yes if changed |
| 34 | Garage work on hardened parts ±0.1 mm; nothing needing < 0.05 mm | lock 0 "Hobby hardware" | G (12-14) | A step he cannot do | His | **real limit** | Yes if changed |
| 35 | FE convergence: two densities, < 5 % at the governing spot (some specs 1-2 %) | S 8, E 7, H 39 | A (common practice) | Reporting a mesh artefact as a stress | 5 % is ordinary practice; tighter only where u is near 1 | **guideline** (5 % default; tighter only when u > 0.9) | No |
| 36 | Release reliability: worst of 300 builds +3.7°; Wide 300 draws, 0 failures (95 % bound < 1 %) | lock 3 l.17; SEAR-CAD A6 | D (Monte Carlo in repo) | A trigger that does not release, or releases in some builds | Sound statistics for "one build"; he builds one | **guideline** (300 is enough; do not raise) | No |
| 37 | HSS backer: 1300 MPa one-off line; fatigue 951.6 MPa (sourced, HSS-FATIGUE) | lock 7 l.145 | P/D (HSS-FATIGUE sourced) | Backer bar cracking | Sourced | **real limit** | No |
| 38 | 7075 release block shakedown 1162 MPa | lock 3 l.40 | D (TRIG-NOBLOCK, not re-checked here) | Contact surface ratcheting | Not re-checked | **real limit** pending one check of the derivation | No |
| 39 | Ø3 dowels hardened ISO 8734, Rm ~1300 MPa; 0.6 Rm shear/bending lines | lock 4 l.6 | P (ISO 8734) + A (0.6 factor) | Pin bending/shear | Sourced value; factor is ordinary | **real limit** | No |

Count: 39 rows.
**By origin:** Gabriel's own (G) 11 (#15, 22, 25 life, 27 decision, 28, 29, 31, 33, 34, plus #13's tick and #3's 12-14 change);
agent-proposed then approved in a sitting (G\*) 4 (#1, 17-adjacent, 20, 32); published or sourced (P) 5 (#8, 24, 27 source,
37, 39); repo derivation (D) 4 (#17, 25 constants, 36, 38); agent choice with no stated basis (A) 15 (#2, 4, 5, 6, 7, 9,
10, 11, 12, 14, 19, 23, 26, 30, 35); not traced 1 (#16). (Several rows mix classes; the main one is counted.)
**By verdict:** real limit 15; guideline 16; wrong condition 3 primary (#1, #28, and #3 as real-limit-plus-wrong-condition;
#4 and #21 carry the same load-case fix); revise 2 (#18, #24); cut 1 (#7); open 1 (#16). Rows 1, 3 and 28 are the ones
where the verdict changes a result.

## What this changes

**The four (five) open points from the notes triage, redone under these verdicts:**

1. **Trigger pull under the 15 N floor (1.1): a real question, but about the load case, and smaller than it looked.**
   The floor was judged at a string force the bow never holds (517 N, the 11-29 target build). At the real 331-408 N
   the trigger pulls about 11.5-16 N at μ 0.05 (TRIG-REVIEW-CHK 12-14) and 12.3 N in the twin. 11-12 N (2.5-2.8 lb) is an
   ordinary commercial crossbow pull, and the cross-bolt safety is what stops a jarred release. So: not a defect of the
   design, but the rule as written is not met at the real load, and the sister rule R6 (self-hold) was found
   self-opening at 331 N μ 0.30 with the old springs. **The real concern is R6 at the real load, not the 15 N.** The 1 h
   numerical task (pilot C) should judge R6, R7 and R8 at 331 / 369 / 408 N, μ 0.05-0.30, on SEAR-CAD's latch, and say
   how much rest-stop adjustment (the eccentric bushes, ±1.585°; the −5° hold end that blocked this was dropped 12-14)
   brings pull back to 15 N without breaking R7's 4°. That is cheap and settles it.
2. **Sear to MidPlateV2 walls 0.07 mm (1.2): disappears.** It is the designed side fit: sear 10.5 + two 0.18 bosses in
   the 11.0 slot leaves (11.0 − 10.86)/2 = **0.07 mm per side**, and SEAR-CAD specified "faced at assembly to 0.05-0.08 per
   side" because the linear stack can bind (−0.07 mm). It is a free-running fit by ISO standards. The 0.2 mm rule was an
   in-plane sweep convention applied to the wrong faces. Keep only the bench item (face the bosses to the measured slot,
   check the sear swings free by hand, grease per lock 3). The S1 wire ~0.01 mm to the lug-flank round is a spring
   leg, a designed fit too: one hand check at assembly, no task.
3. **Tensioner stress rows stale (1.3): stays real.** No rule problem: the dry-fire/no-yield rule is his and real; there
   is simply no number on the part he will cut. TENSIONER-RESOLVE stands, judged at the real cord band (EA 222.5, top
   272), not at EA 1200.
4. **RearLimbHolder dry fire (1.4): mostly disappears.** Its alarming rows (350 MPa) are at EA 600, outside the real cord.
   Under #28's corrected load case it is low; the unquantified M4 slip assumption is the only residue, worth one line in
   TENSIONER-RESOLVE's scope, not a task.
5. **Cocking balance 1.48 vs 1.5 (1.5): disappears as a finding.** Agent convention, fails safe, measured at the bench.

**Other changes if the verdicts are applied (lead's, not Gabriel's):**
- Lock: add a short "Rules and their source" table (the verdict column above); label agent conventions as guidelines a
  worker may depart from with a stated reason; scope the 0.2 mm rule to in-plane sweeps between different moving
  outlines; mark 517 N as "legacy target (11-29), not the bow's nominal", 369 N as nominal; write the allowable once
  (7075 460 MPa minimum) and u ≤ 0.85 as a target for new geometry, not a FAIL line.
- Specs: stop copying "pull floor and cap, 0.2 mm, cocking 1.5, u 0.85" into every trigger spec's "nothing lowered"
  list as if they were his (SEAR-7075D l.55, SEAR-MARGIN l.18/44, SEAR-CAD l.68); quote the ledger row instead.
- Tests: `px2_twin/sims/latch_contact/test_sim.py:43` asserts 5 < pull < 45 while the sim warns at 15: obsolete
  bookkeeping, align after Gabriel answers #1. No threshold changes before his answers on #1, #3, #28.
- Audits: an auditor flagging a number against a guideline writes "below the default, designed / not designed", not
  "against the rule"; the SEAR-BACKER-style finding would not have been raised.
- R5 (tooth thickness) can be dropped from latch tables: FE u rows judge the same thing directly.

## Questions for Gabriel (consequential; his template, recommended answer first)

1. **Are you okay for changing where the 15 N trigger-pull floor is judged, from 517 N (the old 11-29 target bow) to the
   bow's real latched force, 331-408 N, for purpose of checking the trigger you will actually shoot?**
   - (Recommended) Yes: judge it at the real force; keep 15 N as the target, reached by the rest-stop bush setting at the
     bench if the twin shows it fits the creep window; 10 N (2.2 lb) as the hard minimum; the safety button stays the
     drop-safety line.
   - Yes, and keep 15 N as a hard minimum at the real force (may need a trigger geometry change).
   - No, keep judging at 517 N.
   The number he needs: pull at the real force **11.5-16 N** (μ 0.05, 12-14) / **12.3 N** twin, against 15.8-18.5 N at
   517 N; commercial crossbows measure 1.65-5.7 lb (7-25 N). Picture: one bar chart, pull at 331 / 369 / 408 / 517 N with
   the 10 and 15 N lines (the worker running pilot C makes it).
2. **Are you okay for changing the self-hold rule (trigger pushed back to rest by the string) to be checked also at the
   lowest real latched force, 331 N, for purpose of making sure the trigger never creeps open on its own?**
   - (Recommended) Yes: R6 at 331-408 N and μ 0.05-0.30, in the same 1 h task as question 1.
   - No, 517 / 600 N only.
   The number: +0.14° (self-opening) at 331 N μ 0.30 with the old springs, −0.05 to −0.27° with the springs now listed
   (TRIG-REVIEW-CHK, simulated). Picture: hold angle vs string force, with the 0° and −2° lines.
3. **Are you okay for changing the dry-fire check's string stiffness from EA 1200 kN to the top of your real cord's band,
   EA 272 kN, for purpose of judging the dry fire on the string you will use?**
   - (Recommended) Yes, EA 272 kN with a stated allowance for the cord's stiffening in a millisecond event.
   - No, keep EA 1200 kN.
   The number: build cord EA 222.5 kN, band 140-272 (STRING_EA 12-10); the cam's dry fire at EA 222.5 is u 0.69 today
   (MARGIN-SWEEP). Picture: none needed beyond that one-line table.

Not for Gabriel (lead's, reclassification of agent conventions): 0.2 mm scoped as an in-plane guideline; cocking 1.5,
R7 4° end, R9b 250 MPa, R10/R11 walls, R13, FE 5 % as guidelines; R5 cut; 517 N renamed; one 7075 allowable (stricter).
u ≤ 0.85 stays as written in the brief's reserved list; describing it as a target (not a FAIL line) is wording, but if
the lead reads it as a change of a line he named, it goes to him as a fourth question.

## Unverified or open
- Gabriel's 12-03 message behind "Trigger pull window 15-45 N" is not in the extracts (they start 12-08).
- Whether SEAR-CAD's 300-draw latch twin judges R6 at the real band (not checked; pilot C settles it).
- TPU strain limits 0.40/0.60 (#16) and the 1162 MPa shakedown (#38): source not traced in the time.
- Schaeffler's S0 ≥ 3 not confirmed on the web (decided by Gabriel anyway).
- The "cam keeps 1.3" answer seen in the lead's background notes: question text not seen.
- 120 N hand force first appearance not traced (held by the lock as his).
