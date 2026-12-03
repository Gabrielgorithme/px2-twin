# Spec for TRIG-MFG: trigger parts made the way Gabriel can make them

**This is design A (12-03 12:15).** Design B (TRIG-MFG-B, a flat block ground at home) runs in parallel; Gabriel picks one (GAB-PICK). Don't edit shared modules or data files in place: copy them, so the two branches don't conflict.

Added 2026-12-03 11:40 by the coordinator, from Gabriel's review of the CAD-D insert pictures (`C:\PX2work\visuals\CAD-D\`).

## Why
The nut and insert as drawn (TRIG-FIX, checked by TRIG-CHK1/CHK2, tabled in `docs/cad/CAD-D.md` section 3) can't be made on Gabriel's machine. His words, 12-03:
- The aluminium trigger parts are **machined by him, lying flat**: the tool axis is along the part thickness (the pivot axis, y). So **no internal corner sharper than the tool, as seen from the side** (in the x–z profile, the view of the CAD-D pictures). There is one where the insert sits. A second operation (Op2) can't reach there: the 0.85 mm slot under the hook, side-milled from both faces with a Ø0.8 cutter, is out.
- **Minimum internal corner radius: R1.1 preferred (Ø2 end mill), R0.6 strict minimum (Ø1 end mill).**
- **Steel inserts come from the cheapest source** (PCBWay is likely far cheaper than a European shop: this is a hobby project). They are wire-EDM cut from a hardened blank (DESIGN_LOCK section 3), so the insert's own outline can be any shape the wire can cut.

## Rule (DESIGN_LOCK section 6, "Gabriel's aluminium parts")
- Every internal corner of a 7075 trigger part's profile: **≥ R1.1, R0.6 only where R1.1 does not fit** (say why). Any gap or slot the tool must enter: wide enough for that tool (≥ 2.2 mm for Ø2, ≥ 1.2 mm for Ø1, with clearance).
- Profile-through features and pockets cut from a face only. No side milling, no undercut that needs a second set-up or a special cutter. A feature at a depth from one face (a pocket floor) is fine if a flat end mill reaches it from that face; its corners seen along y follow the same radius rule.
- Where a steel part sits in such a pocket, its corners clear the pocket's radii (chamfer or larger radius on the steel part); the steel part may also take a shape (round lobe, dog-bone, dovetail with radiused corners) that the end-mill pocket captures.

## Scope
1. **Nut (NutV2) and its catch insert:** a new way to hold the insert with **metal in every in-plane direction** (lift, slide inboard, slide outboard, push down; DESIGN_LOCK section 3: glue is filler only), using only profile geometry under the rule above. Sideways (along y) is held by adhesive: Gabriel's choice, not a check. Ideas to compare (not a list to pick from blindly): a round or dog-bone heel lobe on the insert in an end-milled pocket; a dovetail with radiused corners where its outward force component is acceptable (TRIG-FIX §4 note 7 rejected a single-sided dovetail for the R9b shoulder: re-check with the new geometry rather than assume); a pocket whose walls capture the insert's outline with clearance chamfers. Choose under DESIGN_LOCK section 0 and say why.
2. **Trigger halves (7075):** the release block pocket and the 0.8 mm lips over its ground steps (TRIG-FIX §5.5, CAD-D table 3.5–3.6): check them against the rule; change what fails the same way (block outline may change, wire-EDM from hardened O1).
3. **Every other internal corner of the nut and trigger halves** (closing reliefs, horn trim, land relief, hook riser, finger groove...): list each with its radius; raise it to ≥ R0.6 (R1.1 preferred) unless a validated clearance forbids, then show the number.
4. The **sear (4140)** is outsourced (cheapest CNC): list its internal corners and what radius a typical online CNC service needs; change nothing unless one is plainly impossible.

## Preserve every existing function (Gabriel, 12-03)
The redesign changes **how the parts are made, not what they do**. Keep every function and validated result of the current design fully, as long as it is physically possible:
- Before designing, **list every function** the current nut, insert, trigger halves and block provide (from TRIG-FIX, TRIG-03, TRIG-CHK1, TRIG-CHK2, DESIGN_LOCK section 3). For example: insert retention in each in-plane direction; the riser as the inboard stop with the pocket end kept clear; the insert slides in along y and can be replaced; insert first, pocket milled to it; nut closing and capture on the real midarm eye; the block trapped when the halves are screwed together; the roller never touching the lips; tilt control; the finger groove; wall thicknesses; part envelopes and mass.
- For each one, show in the handoff that the new design keeps it, with the number before and after. A validated margin may stay equal or improve; **a margin may drop only if there is no other way, and it must still pass**. Say why, and name the alternative that was rejected.
- A function that can't be kept at all is not decided by you: stop with `needs_human`, in plain words (DESIGN_LOCK section 0 reserves losing a function for Gabriel).
- Prefer the change that disturbs the least: the smallest geometry change that meets the machining rule, before a new concept.

## Keep (do not reopen)
- The latch: catch face, the R0.1 catch edge (R0.05–0.20 allowed), sear nose contact, latch angles, pivot positions (nut bore at z 16.0), tilt control. Only the retention features and corner radii change.
- Materials and hardness (DESIGN_LOCK section 3: insert 58–61 HRC, hardened before shaping; nut 7075-T6; block O1).

## Checks (re-run, with the existing tools, on the new geometry)
- TRIG-CHK2 pass 3's **metal-only retention table** (lift, inboard, outboard, down) at 600 N μ 0.30 and 517 N, glue counted as zero, tolerance spread; the 250 MPa 7075 bearing allowable; the insert free to settle in its clearances.
- TRIG-CHK2's **thin sections** of the nut (pocket to pivot bore and every wall the new pocket creates), and the **nut closing on the real midarm eye** if any relief radius changed (least gap, captured/released).
- TRIG-CHK1 rows that depend on the insert's position or the nut outline (R9a/R9b at the sear contact): show they don't move, or re-run them.
- Trigger block: lip and floor bearing at N_st, block retention in every in-plane direction.
- If a check fails with no geometry fix that keeps the latch, stop with `needs_human` in plain words (DESIGN_LOCK section 0).

## Output
- `docs/handoffs/TRIG-MFG.md`: the new retention design and why (alternatives with numbers), the results table (part, check, value, limit, pass/fail, tag), the full corner list (part, corner, radius, tool), and a `## Decisions` section.
- **A drawing table for the CAD tasks** in the CAD-D format (frame B, true lines and arcs with dimensions): the nut, insert, trigger halves and block as changed. It supersedes `docs/cad/CAD-D.md` section 3 and `docs/cad/CAD-D/trigfix_lines_arcs.md` where they differ; say so at its top. CAD-D1 and CAD-D3 draw from it.
- For the steel parts: a short drawing note per part for the supplier (material, hardness, process, critical dimensions and tolerances), so Gabriel can order from PCBWay.
