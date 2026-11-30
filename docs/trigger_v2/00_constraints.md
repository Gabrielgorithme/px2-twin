# PX2 Trigger & Latch v2 — Gate 0: constraints and rules (draft for Gabriel)

2026-11-30. Sources: TRIGGER_AGENT_BRIEF v2 §2–§3; `Handoff_2026-11-29/` (read-only): CAD_CHANGES §3/§4/§9/§10, HANDOFF §3–§7, TRANSLATION_SHEET, `data/cad_temp/px2_outlines.json`; the twin's CAD snapshot `2026-11-29_baseline`; twin runs after the §5 fixes.

## Gate 0 closed: decisions (2026-11-30, 09:45)

Gabriel's answers: the midarm/trigger stack is already resolved in CAD; nut fit, pivot fit and the three rules are my call; the Ø3 hole at (−201.14, 8.25) is for a safety pin that blocks the trigger.

| # | Decision | Reason |
|---|---|---|
| D1 | **Widths from the PX2 STEP (in Frame B):** sear 10.5 (y ±5.25); trigger = TriggerLeft + TriggerRight, 2 × 5.25 touching at y 0, pinned together as one 10.5 part; midarm plates y 0…6.45 / −6.45…0. So the midarm shares y with the trigger and clears it in side view via its pocket. | Data, not a choice. The STEP is mid-November, but these parts haven't changed since. |
| D2 | **Nut 6.6 mm thick** (was 6.8 in CAD) → 0.20 mm per side in the 7.0 mm gap; claws 1.8 mm/side around the 3.0 groove. | 0.10 mm/side is a rubbing fit once plate flatness, burrs and pin clearance add up. 6.6 keeps the 2.5 mm tang in a 3.0 groove with 1.8 mm claws. |
| D3 | **Pivots: Ø3 H7 reamed bores** in nut, sear and trigger; **Ø3 h6 hardened ground pins**; clearance 0–0.016 mm. Pins held in the plates (H7 holes, clip or plate retention). Buy one Ø3 H7 machine reamer. | Today's CAD habit (Ø3 in Ø3.1, 0.1 mm clearance) is worse than the ±0.05 mm tolerance cases on its own. ISO 8734 dowels are m6, too tight to pivot. |
| D4 | **Safety pin keeps its function:** a Ø3 pin through both plates that blocks trigger rotation with ≤ 0.7° free play. Its hole moves with the new layout (Gate 1 §6). | Today's position collides with the new sear tail. |
| D5 | **R8** = 15–30 N at μ 0.15; ≥ 10 N at μ 0.05; ≤ 45 N at μ 0.30 (all at 517 and 600 N). | §3a: the old wording was infeasible with R6. |
| D6 | **R9a allowable = 3000 MPa** static line contact, hardened blade/dowel steel (ISO 76 4000 MPa for ≥ 58 HRC bearing steel, derated 25 %). | §3b |
| D7 | **R14** as implemented (§3c tolerances). | §3c |
| D8 | **Twin corner check = R1/R4:** nut–sear 1.0 mm, sear–trigger 0.3 mm (stricter than the §5 default of 0.3 for both). Implemented. | §3c. Baseline still FAILs (0.000 / 0.012 mm). |
| D9 | **Envelope (R13):** new sear and trigger stay within today's sear/trigger side-view envelopes except where flagged; flagged growth is checked against the midarm sweep (Gate 2 if the outline is available, else CAD agent at Gate 4). | The midarm pocket was shaped around today's parts. |

Rules R1–R14 are frozen with D5–D8.

### Decisions after Gate 2 (2026-11-30, delegated by Gabriel: "it's your call")

| # | Decision | Why |
|---|---|---|
| D10 | **R4 window:** the sear–trigger contact must stay ≥ 0.3 mm from any convex corner at latch and at every held trigger position up to **50 % of the break angle**. Beyond that the dowel is meant to roll over the release edge. The value at the window edge is interpolated between the two trigger steps around it (twin `latch_corner_contact`). | Any sear lets go by rolling over an edge, so R4 as first written failed every possible design in the last held frames. 50 % keeps the load off the edge for the first half of the creep, where the part sits while cocked. The interpolation makes the value independent of the step grid (it failed R14 without it, by 0.04 mm). |
| D11 | **R6 check:** hold angle in −5…−2° at latch, and never > 0° at any held position inside the same 50 % window (twin `latch_hold_angle`, new). | Same reason as D10. The new check FAILs on today's design (+1.82° at latch). That is the self-opening tendency `latch_self_hold` already reported as a WARN. The golden test now lists it. |
| D12 | **Tolerance bands for Gate 3:** insert faces ±0.08 (engraved/filed pocket ±0.05 + bond line ±0.03); dowel centres ±0.02/axis; milled outlines ±0.02; edge breaks 0.05–0.20; pivots ±0.02/axis in the part + ±0.02/axis in the plate + 0–0.008 radial clearance (Ø3 H7/h6); friction at both band ends (μ 0.05 and 0.30). | Your machine and process (Ø2 end mill, reamed pivots, engraved + filed pockets), stacked worst-case per pivot. |
| D13 | **Sear–trigger contact: tail dowel Ø2 (was Ø3), engagement 0.88 mm.** | R3 (≤ 1.0 mm) and R4 at μ 0.30 pull in opposite directions: friction makes the dowel roll further over the edge before it lets go, so the 50 % point creeps toward the edge. A smaller dowel rolls a shorter distance for the same angle. Ø2 bought ~0.06 mm of R4 at μ 0.30 with R3 and R7 kept. Ø1.5 was worse (contact moves down the face). Hertz on Ø2 is 1363 MPa at 600 N (SF 2.2). |
| D14 | **Nut periphery span 52° (was 60°) and the closer face set back 0.06 mm.** | At the rear stop the closer drove the nut to −11.4° and squeezed it against the rear bushing on the periphery's tail (0.04–0.09 mm interference with the nut pivot 0.01–0.05 mm off). With 52° the periphery ends before the bushing. The CAD closer then pushes the nut on at a flattening angle (push 15.2° with the pivot 0.048 forward, below atan 0.30 = 16.7°). The 0.06 mm set-back of the closer face ends the closing at −5.5° (today's sear stopped it at −4.6°) and the push angle never drops below 25.9° in any tolerance case. |
| D15 | **Midarm keep-out:** the region the midarm plates sweep near the rear stop (rear-pin x < −178), coupled to the latch motion with ±2° / ±0.25 mm margins and 0.3 mm clearance, is cut from what the redesign adds (sear plates, trigger pad and bridge). For CAD it is one arc on the sear centre plate and one line on the trigger pad. Today's trigger outline is not cut: its own clash with the midarm is an interface item (handoff IF-2). | R13. The midarm is the only moving neighbour, and the tooling agent's export gives its exact layered sections. |
| D18 | **Trigger web under the hook** (Gabriel's review): the trigger is filled between the pad, the bridge and the body, down to a chord above the midarm keep-out, clear of the tail dowel's coupled motion + 0.3. | The pad hung on a thin bridge, which looked fragile and was. Nothing in the twin needed that space. |
| D17 | **Trigger step 0.125° for this design** (preset `solver.latch_trigger_step_deg`; R14 then compares 0.125 with 0.0625). | At μ 0.05 the Ø2 dowel lets go on the stoned R0.1 spine within ~0.1° of trigger travel. The 0.25° step jumped over it and reported 3.5° where the converged break is 2.375°. R14 caught it. |
| D16 | **Trigger insert face stands 0.15 mm proud of the 7075 around it** (as on the nut). | Gate 3 found that with the insert face 0.08 mm low (or the 7075 outline 0.02 mm big) the tail dowel landed on the aluminium next to the insert: pull rose to 46–64 N and R4 went to 0. |

---

## 1. Constraints

| Item | Value used | Status |
|---|---|---|
| Frame | B: mm, N, MPa, deg. +X forward, +Z up | fixed |
| Nut pivot | B (−185.99, **16.0**), matches CAD NutV2. The `frozen_2026_11_29` preset still uses z 17.0. The candidate preset will use 16.0 | decided |
| Nut thickness | **6.8 mm** (midplane ±3.4), CAD_CHANGES §10 (`D1@Boss-Extrude1`). New twin field `latch.nut_thickness_mm` (default `None` keeps the legacy 6.5) | decided; see the clearance note below |
| MidPlate gap | 7.0 mm (y ±3.5) for x ≥ −189.5; **11.0 mm (y ±5.5)** behind x −189.5 | Consistent with CAD_CHANGES §3 (MidPlateV2 4 mm only for x ≥ −189.5, rear keeps 2 mm) and TRANSLATION_SHEET (MidPlates y 3.5–7.5). Confirm the CAD hasn't moved since |
| Bolt groove | 3.0 wide, floor z 22.5, flat tang 2.5 × 12 | out of scope |
| Tooling | Ø2 mm smallest end mill → milled inside corners ≥ R1.05. Engrave + hand-file allowed, flagged, ±0.05 mm | decided |
| Bodies | 7075-T6, no heat treatment. E 71 GPa, Sy ≈ 503 MPa | decided |
| Contact faces | Hardened snap-off blade inserts (SK5/1095, Rc ~58–62, 0.65 or 0.5 mm, pairs may be stacked). Ground flat face = contact. Edge stoned ~0.1 mm and kept out of contact. Bonded with EA 9492 / DP460. Load presses into the pocket; backing wall carries the bearing load; pocket depth sets face position | decided |
| String load | 517 N nominal, 600 N overload | decided |
| Pull radius | r_finger 38 mm | decided |

### Facts from the baseline geometry (twin, CAD snapshot)

- **Sear:** pivot B (−195.093, 14.313); body x −208.7 … −190.1. It sits entirely behind x −189.5, so it can be up to ~10 mm wide.
- **Trigger:** pivot B (−215.890, 6.000); body x ≤ −202.0. It also sits behind x −189.5.
- **Nut:** body x −191.5 … −178.7, so it straddles x −189.5. The nut–sear contact is at x ≈ −190.3 … −191.4, behind the step, but the nut body ahead of it must pass through the 7 mm gap. **A 6.8 mm nut in a 7.0 mm gap leaves 0.10 mm per side.** HANDOFF §6/Step 6 asked for "about 6.5 wide (|y| ≤ 3.25)"; CAD_CHANGES §10 then kept 6.8 ("keep the nut width, narrow the groove"). Is 0.10 mm/side intended? If it is, the nut–sear contact width is capped at ~6.8 mm (insert slightly narrower) unless the nut widens locally behind −189.5 and that widening clears the 4 mm plate step over the full nut rotation (−15° … +46°).
- **Shelf today:** the CAD nut–sear shelf is at z_B ≈ 16.65–16.95, full width (CAD_CHANGES §10). The only CAD interference is 0.007 mm³ Sear–NutV2 at z_B 16.93–16.95, i.e. the same corner contact the twin flags.
- **Body plate holes** (px2_outlines, all Ø3): nut pivot (−185.99, 16.0), sear pivot (−195.09, 14.31), trigger pivot (−215.89, 6.0), lever pivot (−229.89, 6.0), and an unexplained one at **(−201.14, 8.25)**. Plate outline bottom edge is z −3.54 in this region; the trigger's finger lever leaves the body below it (trigger body down to z −43).
- **Other pins in this CAD** are Ø3 dowels (3x33 rear pin, 3x27, 3x7.5 closer stubs) in Ø3.1 clearance holes (midarm equation D+ = D + 0.1). So the CAD default fit is 0.1 mm clearance, worse than the twin's assumed Ø3.05.
- **Lever arms at latch** (z16 preset): nut contact is 4.67 mm from the sear pivot. Trigger contact is 14.39 mm from the sear pivot and 9.01 mm from the trigger pivot.

### Twin status of the CAD-pivot preset (`frozen_cad_nut_z16`), relevant to R12

- `latch_interference` **FAIL**: closer bushing into nut, 0.284 mm.
- The nut latches at +10.6° (vs −0.4° at z 17).

So with the real CAD nut pivot, the current nut outline clashes with the closer bushing. The nut redesign has to fix this. It is not only a sear/trigger problem.

---

## 2. Open items: I need your answers

0. **Midarm sweep through the trigger zone (new, blocking).** TRANSLATION_SHEET puts the midarm plates (PlateMidarmV2 + _M, ~3 mm each, holes Ø3.1) in the central gap: y 0.5–7.0 / −6.0–0.5 before narrowing. The midarm runs from the rear pin (z 6, x −180.8 at full draw) to the crank pin on the lever (pivot (−229.89, 6), R 86.4, crank capped at 140°, crank pin below the body). At full draw it therefore crosses the sear/trigger x–z region, about x −200 … −235 below z ≈ 0, where the trigger body reaches down to z −43. Sear/trigger and midarm can only coexist if they are separated in y. **That probably explains "TriggerLeft/Right": two trigger plates outside the midarm.** It caps the usable width per trigger plate well below 10 mm and decides item 2. I need the y-positions of TriggerLeft/Right, Sear and both midarm plates (CAD agent), or your word on how they're stacked.
1. **MidPlate gap 7 / 11 mm and the x −189.5 step.** Please confirm with the CAD agent. Also confirm the 0.10 mm-per-side nut clearance above.
2. **Sear and trigger: one part or two plates?** Depends on item 0.
   - If nothing passes through the trigger zone in y: **one solid 7075 part each, ~9–10 mm wide**. One part keeps both halves of an insert face coplanar.
   - If the midarm passes between them: the trigger stays two plates joined behind the midarm's swept zone, and the sear–trigger insert sits on a bridge between them. Two separate contact faces would share load badly, since any misalignment puts it all on one plate.
   - The sear (z 6–21, behind the rear pin) may be clear of the midarm's sweep; I'll check that once I have the y stack.
3. **Pins and bores.** The twin assumes Ø3.0 in Ø3.05: 0.05 mm clearance, which alone moves the pivots more than the ±0.05 mm tolerance cases. Do you have a Ø3 H7 reamer and ground dowel pins (clearance ~0.01–0.02 mm)? What is the bore length per part (= part width)? I'll put the real fit into the tolerance sweep.
4. **Envelope around the trigger.**
   - What goes in the Ø3 hole at B (−201.14, 8.25)? It sits 6.6 mm in front of and 2.25 mm above the trigger pivot, so it looks like a trigger stop or a spring post.
   - Handles: HandleLeft is at y 10…23.6, x −324.7…−220.9 (TRANSLATION_SHEET), outside the trigger plane. Is anything in the trigger plane below the body (a guard)? HandleSwivel / TopHandle are still unlocated in CAD.

---

## 3. Rules: three I think need a decision before freezing

The rest of §3 (R1–R5, R9b–d, R10–R13) I'd freeze as written.

### 3a. R6 and R8 can't both hold over μ 0.05–0.30

Pull force to break is roughly F ≈ N_st · r_t · (μ + k) / r_finger, where k = |tan(hold angle)|. The return spring adds < 1 N at 38 mm. For a self-closing hold of 2–5°, k = 0.035–0.087, so:

- F(μ 0.30) / F(μ 0.05) = (0.30 + k) / (0.05 + k) = **2.8 to 3.9**.
- R8's window 15–30 N allows a ratio of 2.0. That needs k ≥ 0.20, i.e. a hold angle ≥ 11°, which contradicts R6.

This understates the problem: friction at the nut–sear face also raises N_st with μ, so the real ratio is higher.

Example: tuned to 22 N at μ 0.15 with a −3.5° hold, μ 0.05 gives ~12 N and μ 0.30 gives ~38 N.

Options:
- **(A, my proposal)** R8 = 15–30 N at nominal μ 0.15; ≥ 10 N at μ 0.05; ≤ 45 N at μ 0.30.
- (B) Narrow the μ band (e.g. 0.10–0.20) and specify the lubrication state of the blade faces.
- (C) Keep R8 and accept a smaller self-closing angle. Not recommended: R6 is the safety rule.

### 3b. R9a needs a stated allowable for the blade steel

My proposal: static line-contact allowable **3000 MPa** for SK5/1095 at Rc ~58.
- Basis: ISO 76 uses 4000 MPa for through-hardened bearing steel at ≥ 58 HRC under static load.
- I derate it for a non-bearing-grade blade steel with unknown core hardness and decarb.

Alternatives: 4000 MPa (ISO 76 as is) or 2500 MPa (more conservative). Pick one; it gets frozen with its source.

### 3c. R14 and the twin's corner threshold

- **R14 "identical".** Implemented as follows. Discrete results (captured, released) must be identical. The half-step sear-break angle must fall inside the full-step interval (break − step, break]; the trigger is now stepped too, so 7.75° then 7.625° counts as converged. Continuous results must agree within: hold/latched angle 0.02°, forces 1 %, neutral angle 0.05°, interference 0.005 mm, push angle 0.2°, corner distance 0.02 mm. OK, or do you want it stricter?
- **R1 vs the twin check.** Per §5.2 the twin's `latch_corner_contact` FAILs below **0.3 mm** for both contacts. R1 (nut–sear ≥ 1.0 mm) is only enforced in the audit. Once the rules are frozen, should the twin check use 1.0 mm for nut–sear and 0.3 mm for sear–trigger? I won't change it without your yes.

### Consequence of R3 + R7, for information (not a conflict)

- Creep ≈ engagement / (distance from the trigger pivot to the sear–trigger contact).
- 0.8–1.0 mm of engagement in 2–4° needs that distance to be **~11.5–14.5 mm**. The baseline is 9.0 mm, which would give 5–6.4°.
- So the sear–trigger contact moves away from the trigger pivot (or the trigger pivot moves). Pull force rises with that distance, which is why 3a matters.

---

## 4. Twin fixes done (§5)

| # | Fix | Result |
|---|---|---|
| 5.1 | `latch_contact` cache key includes sha256 of the resolved `profile_spec_file` contents | Test: same file name, edited contents → cache miss and new geometry |
| 5.2 | New check `latch_corner_contact`: FAIL if any contact point (latched frame + every held trigger-pull frame) is < 0.3 mm from a convex corner of either body. A corner is any boundary stretch turning ≥ 30° within 0.25 mm, so discretised edge breaks and tips below ~R0.5 count | Baseline FAILs: nut–sear 0.000 mm, sear–trigger 0.012 mm, both on the sear nose. Matches the brief and the independent `latch_audit` (0.0 / 0.013) |
| 5.3 | Latch re-run at half travel step **and** half trigger step (the trigger increment is now `solver.latch_trigger_step_deg`, default 0.25°; before, it was hard-coded and never refined). New check `latch_convergence` | `frozen_2026_11_29` converged. `frozen_cad_nut_z16` **FAILs**: min push angle 26.15° vs 25.81° at half step |
| 5.4 | `profile_spec.py`: specs must carry `generator` + `parameters`. Tests regenerate every committed latch spec and compare to 1e-6 mm, and reject presets pointing to non-generator specs | No spec exists yet, so the parametrized test skips until Gate 2 |
| 5.5 | Dynamics | None in the twin; `latch_release` is the quasi-static kinematic release. Nothing to remove |
| — | `latch_nut_sear_stress` provenance | Changed from `simulated` to **`assumed`** (hand Hertz with an assumed R1 crown); note says it's meaningless on a corner |

Test changes:
- `tests/test_golden.py`: the frozen preset no longer has `fail_count == 0`. It now asserts the FAILs are **exactly** `{latch_corner_contact}`. That is a new honest FAIL, not a relaxed threshold.
- Suite: 25 pass, 1 skip.

`tools/latch_audit.py` is untouched. Its own convergence comparison halves only the travel step, not the trigger step. For the reviewer to decide.
