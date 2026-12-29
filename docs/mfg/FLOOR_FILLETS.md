# Floor fillets: where r 0.75 was taken as a maximum, and which corners a larger round would help

TOOL-RULE-SWEEP, 2026-12-22. **The rule (Gabriel 12-21, ledger #33b):** a floor-to-wall corner has no upper radius limit
(ball end mills). r 0.75 is the *smallest* corner radius on his flat end mills. The room decides the radius, not the cutter.
Wall-to-wall (profile) corners follow another rule, ledger #33: R1.1, R0.6 minimum.

No solve and no CAD edit here. Stresses are quoted from the named files, `simulated`, unless marked `estimate`.
u is on 7075-T6 at 338 MPa fatigue / 460 MPa yield (ledger #24). Target u 0.85 (#23), fail line 1.0.
Cam rows: solved at Ts 1404.0 N, scaled x 0.9606 to today's 190 gr shot (Ts 1348.7 N). On the BOLT-190 load, 1404.3 N, they
read 4 % higher.

## 1. Result: corners ranked by u

"Capped by the rule" = a note stopped at r 0.75, or at a smaller radius of the list 0.2 / 0.5 / 0.75, because of the cutter.

| # | Part, corner | Radius today | u (load) | Capped by the rule? | What limits the radius really | Would a larger round help? |
|---|---|---|---|---|---|---|
| 1 | Right carriage plate `PlateSliderV3_M`, lane to head | 0.75 when rated; 1.2 in his CAD since 12-22; **1.0 since 12-29, lane 2.25** | 0.951 -> 0.846 -> **0.78** (cocking, fatigue) | **yes**: PLATE-FIX, PLATE-R075-CHECK | liner and MidPlateV2 when folded; stress is flat from 1.2 to 1.3 and rises after | **done** by PLATE-ROUNDS-CAD (audit and merge pending) |
| 2 | Cam, H1 cable-hook boss root | 0.5 | **0.940** (shot, fatigue) | **yes**: "0.75, your biggest corner cutter" | cable-loop seat 0.6 mm below the face: a plain round stops at about 0.55-0.6 | **candidate A**, as a wide, low blend. Plain R0.6: about 0.89 (estimate) |
| 3 | Cam, raised floor to lobe wall | 0.5 | **0.937** (shot, fatigue) | **yes**: the 12-13 tool list; 0.75 never tried | string clearance (1.032 mm, guideline 1.0) near the track; floor strip 0.89 mm wide at the hot spot, 0.27 mm at its end | **candidate B**, small gain: 0.3 -> 0.5 gave only about 4 % |
| 4 | Cam, string-post root | 0.5 | **0.928** (shot, fatigue) | **yes**: DRY-FIX counted 0.75 as the best | string groove edge: floor z 0.1, groove from z 0.6, so 0.5 mm of height | **candidate A**, as a wide, low blend; a plain round has no room |
| 5 | Left carriage plate `PlateSliderV3`, lane to head | sharp in CAD, cut with 0.75 | 0.687, **0.62 since 12-29** (lane 2.25; cocking, fatigue) | **yes**, same notes | liner, 0.79 mm | no: 1.25 gives 0.686 |
| 6 | LimbClamp, blind end of the axle bore | 0.5 | 0.501 (190 gr), 0.567 (154 gr, E40), tension, fatigue | partly: "largest of your radii that the pin clears" | the pin's own R0.5 end: 0.015 mm clear, 0.75 touches by 0.02 | no: under target, no room |
| 7 | Sear, 28 centre/cheek layer steps | 0.75 | 0.498 at most (600 N latched, yield); 0.461 (408 N, fatigue) | **yes**: all 28, "largest cutter" | ledges 0-1.6 mm, nose-dowel bore, S1 spring leg | no for this load: the bores govern (0.598). See the note below |

Corners over 0.85 that a floor fillet does **not** govern, so nobody expects it to fix them:

- **Cam, window edges: 0.955 (R4.5 corner top edge, the cam's highest) and 0.953 (outline edge before the floor end).** They are
  outer edges of the 0.6 mm raised floor, with no inside corner to fill. FE-1212 decision 30 names plate thickness as the lever.
  **So larger fillets alone can't bring the cam under 0.85.**
- Cam hub blend 0.924: already R4 + R0.2, cut with a ball. The cable track fixes its 0.6 mm height, not the cutter.
- Cam ledge fill 0.918: R0.4 / R0.1 are the largest that SolidWorks builds there. Cam floor end 0.860: the peak is where the
  ramp meets the R0.5 round's end (its R0.5 foot is about 0.76); the 0.4 mm strip and the string set the shape.
- Right plate, screw recess floor: 0.984 with an assumed 0.2 mm cutter corner -> 0.836 with 0.30 mm in his CAD (PLATE-ROUNDS-CAD).
  The rule never capped it.
- Tensioner rear corner: 0.747 / 0.806 / **0.865** (dry fire 3005 / 3245 / 3481 N, yield), R3 with a R1.5 edge in his CAD. Its limit
  is room (his `Fillet25`), not a cutter.

**Over u 1, known and not new:** the cam in a dry fire. The same spots read 603-686 MPa in the linear model at Ts 2749 N, u 1.3-1.5 on
460 MPa, and about 9 % more at DRYFIRE-EA-LOAD's 3005 N (estimate). Gabriel accepted a small permanent mark on 12-13;
DRYFIRE-REJUDGE owns the load case. No corner is over 1 in normal use.

**Sear note.** The sear-stop case was last solved before the 0.75 rounds: 283 MPa at the nose-arm corner (u 0.837 fatigue, 408 N,
stiffest block) and 292 MPa at the nose-dowel hole edge, on the layer joint (u 0.865). The rounds add metal at that joint, so these
should drop, but that is not solved.

## 2. Proposed tasks (none queued)

| Order | Task | Corners | Why it could work | Needs |
|---|---|---|---|---|
| 1 | **A. Cam root blends**: the H1 and post roots get a wide, low blend (like the hub's R4 + R0.2) instead of a plain R0.5 | #2, #4 | At the hub, same 0.6 mm height, going from a plain R0.6 to R5 + R0.3 took 490 MPa to 313 (coarse mesh screens of successive trials). H1 needs -10 %, the post -8 %. Any ball end mill cuts it | study on a CAD copy, converged FE (about 10 GB per solve, Winder). Check the cable loop and string beside each blend |
| 2 | **B. Cam floor plate**: floor-to-lobe round 0.75 away from the track, blending back to 0.5 at its end; same study as the plate's thickness | #3 and the window edges | The round alone gives a few %. The window edges (0.955) must move too, or the cam's u stays there | same study as A; string clearance sweep |
| 3 | **C. Sear-stop case on the rounded sear** | #7 | two rows at 0.837 and 0.865 on the old sharp steps | one solve, no CAD |

A and B belong in one cam study, because the cam's u is the highest of all these spots. H1's hot spot is in compression (s1 -3,
s3 -372 MPa), where the fatigue check is on the safe side: if only one root is done, the post comes first unless its stress is
compressive too (not recorded).

## 3. Every hit, classified

**Used as a maximum (wrong rule).** Old handoffs, audits and specs are the record: listed, not rewritten.

| File:line | Corner | What it says |
|---|---|---|
| `docs/handoffs/PLATE-FIX.md:17, 134, 137, 198` | #1, #5 | "your largest", "a larger radius than his tools give" |
| `docs/handoffs/PLATE-R075-CHECK.md:14, 42` (and Next steps) | #1, #5 | "r 0.75 is his largest cutter", so no margin to gain |
| `ops/audits/PLATE-R075-CHECK.1.md:11, 18` | #1 | repeats it |
| `docs/handoffs/SEAR-EDGE.md:1, 42-48, 158`; `run2/specs/SEAR-EDGE.md:22` | #7 | "largest cutter", every step |
| `docs/cad/SEAR-EDGE/s2/card.py:48` | #7 | "his r0.75 bull-nose"; radius picked by the same rule |
| `docs/bolt/bolt_190/CAM_ROOT_TENSIONER.md:37` | #2 | "your biggest corner cutter" (also names the real limit, the seat) |
| `docs/dryfire/dry_fix_cam_reach.py:21, 24`, `.json:13, 21`; `docs/handoffs/DRY-FIX.md:42, 85-86` | #2, #4 | best case capped at 0.75. **Its verdict stands**: the hub step limits it (0.76), through the cable track |
| `docs/handoffs/FE-1212.md:602, 639, 847, 858` | #3, cam under-fillet | "tool radii 0.2 / 0.5 / 0.75 only". Line 1927 already corrects it for the under-fillet: a ball cuts any larger radius |
| `docs/handoffs/BOW-CAD.md:25, 153` | #6 | "the largest of your radii" that clears the pin |
| `docs/handoffs/CAD-A.md:80` | #2, #4 (12-03) | R0.25 dropped for R0.2, "needs a tool Gabriel does not have"; both are R0.5 since 12-12 |
| `docs/handoffs/SEAR-CAD.md:2864, 2874` | sear stop lug root | 0.75 as the next size up. No effect: drawn R1.5 (u 0.70 at 369.8 MPa, 0.77 at 338) |
| `docs/tens_resolve/geom.py:23`; `ops/audits/TENSIONER-RESOLVE.1.md:28` | Tensioner root | edge to be modelled with 0.2 / 0.5 / 0.75. No effect: he drew R3.5 himself |
| `run2/lock/2_build.md:51`; `docs/audit_next_run/rules_ledger.md:66`; `docs/audit_next_run/pilot_specs/PLATE-R075-CHECK.md:11` | all | the source line and two copies |

**Not used as a maximum: r 0.75 is a result, a requirement or a minimum.**

| File:line | Why it is fine |
|---|---|
| `docs/established/PLATE-FIX.md:3, 10`, `PLATE-R075-CHECK.md:3, 4, 8`, `SEAR-EDGE.md:3, 11` | stresses at 0.75, true as stated. "Requires the r 0.75 end mill" should read "at least r 0.75" |
| `docs/e37_switch/verdicts.md:20` (`.py:150`, `.json:351`), `docs/handoffs/E37-SWITCH.md:104`, `docs/margin_sweep/REPORT.md:67, 77`, `docs/allowable_7075/table.md:203`, `docs/audit_next_run/` (REPORT 253, follow_ups 72, 117, 118, 139, material_7075 49, 59, next_queue_proposal 11, 74, 129, 130) | quote the stress of corner #1 or name the task |
| `docs/next_phase_precut_notes.md:7-8` | "use r 0.75, not 0.5": a minimum. Overtaken by the 1.2 mm round on the right plate |
| `docs/handoffs/PLATE-CORNER-FILLET.md`, `docs/fe/plate_corner_fillet/`, `docs/fe/platefix/`, `docs/fe/sear_edge/latched.py`, `docs/cad/CAD-RESYNC-1220/`, `tests/test_fe_trig.py:210` | studies and read-backs of the shape as cut |
| `docs/handoffs/AS-SIZE-FE.md:39`, `FE-CCX.md:21`, `FE-SEAR-1219.md:38`, `docs/trigger_hw/bench_sheet.md:169` | "at least 0.2 / 0.25" |
| `docs/cad/MID-BR_design.md:15` | floor corner "R <= 0.5" in the stow groove, set by a 0.3 mm clearance to the tooth, not by a cutter; u 0.46 (157 MPa design value) |
| `docs/handoffs/CAM-FLOOR.md:63`, `CAM-H1-OVAL.md:75`, `docs/handles/3d/REAR_HANDLE_3D.md:75` | name the tool for a chosen shape |

**Wall-to-wall corners (ledger #33, untouched).** r 0.75 there is the side of a D1.5 end mill, above the R0.6 minimum.

| File:line | Corner |
|---|---|
| `docs/cad/SLOT-TBONE.md:36-62`, `docs/handoffs/SLOT-TBONE.md:36-59`, `SEAR-BACKER.md:54, 55, 214`, `SEAR-MARGIN.md:36`, `HSS-FATIGUE.md:77, 182, 253`, `docs/cad/SEAR-BACKER.md:37`, `run2/lock/7_order_and_later.md:19, 22` | backer-bar slot reliefs in MidPlateV2; average bearing u 0.25 on 338 MPa |
| `docs/cad/STOPS-CAD.md:20`, `docs/handoffs/STOPS-CAD.md:59, 115, 119, 174`, `SEAR-CHK.md:39, 173, 176, 202` | old sear tooth; "smallest inside radius", the right way round |
| `docs/cad/CAD-E.md:15`, `CAD-GAB3.md:240`, `CAD-STOW.md:53, 60`, `docs/handoffs/CAD-GAB3.md:61` | bolt-guide pocket and handle dog-bones |
| `docs/fe/fe1212/GABRIEL_CAM_EDIT.md:22, 45, 100-119`, `docs/handoffs/FE-1212.md:450-560, 717, 787-815, 1886, 1928` | cam window corners, plan radius |

## 4. Geometry behind the rows

SHA-256 of his files read on 12-22 (no SolidWorks): Sear adea466f, Tensioner b286aa92, PlateSliderV3 d0f6faed and MidPlateV2 b04fe3b2
match the hash recorded with their numbers. LeftCam ff360b5a is CAD-RESYNC-1220's read (6240.45 mm3, floor end re-shaped); #2, #4 and
the hub blend were solved just before that re-shape, on trials 18, 13 and 13, away from it. PlateSliderV3_M efde1ad9 was saved 12-22 05:50 by
PLATE-ROUNDS-CAD (branch commit 1295cac3). LimbClamp ae9f551f is the hash in `cad_sync`; its FE is BOW-CAD's of 12-14, whose own hash
was not traced.

Sources: `docs/cam_floor/factors.md` (cam #3, window edges, floor end), `docs/cam_h1_oval/fe_results.json` (#2, 330.6 MPa),
`docs/handoffs/FE-1212.md:409-410` (post 326.5, hub 325.0 MPa), `:723` (hub blend shapes), `:800` (0.3 -> 0.5 trend), `:1613` (root
heights), `docs/handoffs/PLATE-CORNER-FILLET.md`, `docs/fe/sear_edge/latched.json`, `docs/allowable_7075/table.md:219, 235` (LimbClamp),
`docs/handoffs/SEAR-CAD.md:132-139`. The plain-R0.6 estimate uses stress ~ r^-0.3, DRY-FIX's exponent (`assumed`).
