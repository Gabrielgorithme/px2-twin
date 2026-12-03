# Spec for AS-SIZE: after-shot and dry-fire sizing of the parts nobody sized

Added 2026-12-03 by the coordinator under `DESIGN_LOCK.md` section 0, after BAL-04 and Gabriel's answers of 12-03 morning.

## Why
BAL-04 (`docs/handoffs/BAL-04.md`, section 3 table) computed the loads after the bolt leaves and in a dry fire. Several parts see far more than their static load and were never sized. Gabriel wants PX2 to **survive an accidental dry fire** (DESIGN_LOCK section 2).

## Decided before this task (do not reopen)
- **Cam material: 7075-T6** (yield about 503 MPa). The 276 MPa used so far was 6061-T6, only the CAD's unconfirmed assignment. In 7075 the solid R4.0 primary eye post sees 382 MPa at the worst dry fire (EA 1200 kN, scaled, linear): recheck it properly here, with the groove's stress concentration.
- **Machining fixtures (Gabriel):** the cam is held during machining by a 10 mm expanding pin in the bearing bore and one in a string post, with a hole of at least Ø6. The **H1 cable eye post (Cut-Revolve2) keeps its Ø6.97 through hole**; it has the most margin (20 MPa at the worst dry fire). The R4.0 primary post stays solid. The bearing bore must stay at least Ø10 and keep its walls; confirm both from the CAD pack or the cam proposal.

## Design load
Dry fire at the worst end of BAL-04's string-stiffness band (EA 1200 kN): Tp 1929 N, Ts 3690 N, axle 4785 N, as BAL-04 gives them. One accidental event: no yield, no fracture; fatigue is not required for dry fire. Normal shots (154 / 250 / 400 gr) must pass with the margins the project already uses for static parts. If a part cannot reach the EA 1200 case at a sensible size, size it for the largest EA it can take, state that EA, and list a measured-string-EA bench test for Gabriel (decide under section 0; only a part that cannot even take EA 300 is a question for him).

## Parts to size or check (BAL-04 table rows)
1. **CableKnob post, its screw, the Tensioner slot and plate** (Ts): not sized at all. At least 1.5 kN for normal shots, and the dry-fire case above.
2. **Cam primary eye post (R4.0, solid) in 7075-T6**, with the groove Kt.
3. **Cam H1 post with its Ø6.97 hole** (confirm BAL-04's hand result with the hole).
4. **Cam axle (Ø6 pin) bore walls** in the cam and the parts that carry the axle, at 2146 / 4785 N.
5. **Limb tip clamp** at 1407 N (154 gr) and 1775 N (dry fire, EA 300) and the EA 1200 value: STR-08 sized the root, not the clamp under these loads.
6. **The string itself:** BAL-04 says the dry fire at EA 1200 is a third or more of the assumed cord strength. State the cord strength you assume and the margin; if it is thin, recommend the cord, don't redesign the strings.

Change geometry only where a part fails, with the smallest change that keeps validated results (section 0), and give it as lines and arcs with dimensions for the CAD tasks. Materials per DESIGN_LOCK.

## Output
`docs/handoffs/AS-SIZE.md`:
- one table: part, load case, stress or force, allowable, margin, pass/fail, tag (simulated / assumed / hand);
- the geometry changes, if any, per part, written for CAD-A (cam, CableKnob, Tensioner) and CAD-B (tip clamp);
- a `## Decisions` section;
- the bench tests for Gabriel, if any.
