# Spec for TRIG-HW: the small parts the latch needs (stops, springs, safety, pins), designed for Gabriel's machine

Added 2026-12-03 20:00 by the coordinator, from the independent trigger review: `C:\PX2work\run2_state\research\trigger_review.md`. **Read it first, sections 2 to 5.**

## Why
About twelve tasks checked contact stresses, but none designed the parts the latch needs to work:
- **There is no trigger rest stop.** The model fixes the trigger at 0° and the CAD trigger hangs on its pin. The stop's position sets the engagement (about 0.3 mm per degree), so it is the most important dimension in the trigger.
- No springs in the CAD; the sear spring seat has no material left; spring values are assumed.
- The sear and trigger stops are undesigned; the nut stop is only a "first try" line.
- No safety. The old safety-pin hole now cuts about 0.5 mm into the new sear.
- The Ø3 pivot pins were last sized at a third of today's load: an estimated 600–1200 MPa in bending.

## Gabriel's inputs (DESIGN_LOCK sections 0 and 6, 12-03)
- **Current goal (20:15):** a complete digital twin with the important simulations correct and components optimised and ready to manufacture. Anything that doesn't matter for the twin's simulations is set aside: keep the buy list and the bench sheet short (one page each), and don't design the low-load 7075 test trigger now.
- **Nut:** bought or made makes no difference to the design. Keep TRIG-NUT's one-piece steel nut. Note in the handoff that it can be made at home from annealed O1, then hardened; the trigger review's section 6 has the method. Don't spend more than a paragraph on that.
- His machine: a Genmitsu with a VFD, linear rails and ball screws, AliExpress end mills, no gage blocks. Design for what works realistically.
- **A trigger pull force that ends up too high is fine.** The pull window becomes **15 N minimum, 45 N maximum** (it was 15–30 N).
- Don't redo contact-stress, pull-window, tilt, Monte Carlo or mesh-convergence work. The latch geometry (nut, sear, block, angles, pivots) is kept.

## Design
1. **Adjustable trigger rest stop.** An M3 set screw or an eccentric bush, about ±1.5° of adjustment, so the engagement can be set on the bench. Give the nominal setting and how to adjust it.
2. **Overtravel stop** that allows ≥ 18° (re-cocking pushes the trigger to about 17.5°, TRIG-FIX). Also the **sear stop** and the **nut stop**.
3. **Springs:** trigger return, sear and nut, as catalogue parts (wire, OD, rate, free length, a stock source). Restore the sear spring seat.
4. **Safety: the cross-bolt button** (Gabriel's pick, 12-03 20:15): a Ø5 cross bolt with a groove, through holes square to the plates, blocking a trigger tab, with a detent and a red ring. Check what happens if someone cocks with it on (re-cocking pushes the trigger to about 17.5°): say whether the design can enforce "cock first, then set the safety" or must just survive it. CAD-D4 draws it.
5. **Pivot pins:** size them at today's loads (600 N proof, real load 331–408 N per STR-03). Use through-hardened catalogue dowels (h6) in H7 holes reamed through **both plate stacks in one pass**; bonded-in pins only as a fallback.
6. **A buy list** of every bought part (hardened parts: nut, release block, sear, roller and needles, dowels, springs, screws), with a source type and a rough cost. **Hardened steel parts go in one order**, so they all go in the same quote pack as the nut (CAD-D1's `Quotes\` folder).
7. **A build and bench sheet:** assembly order, the machine-calibration coupon (7075 measured over pins with calipers), and the bench tests from review section 5 (catch 20/20, creep, self-return with the trigger spring unhooked, marker test, a 600 N hold for 5 min, a 15–45 N pull, knock and drop, the safety holding 150 N, 50 cycles, then 20 shots).

## Rules
- `run2/specs/TRIG-MFG.md`'s machining rule applies to the 7075 parts: lying flat, corners ≥ R1.1, R0.6 strict minimum, no side milling or second set-up.
- **Keep every existing function** of the latch, with numbers before and after.
- **Before removing or moving any feature,** say why it is there.
- No needs_sw: this task produces a drawing table for **CAD-D4**, in the CAD-D format, frame B, and CAD-D4 draws it.

## Output
`docs/handoffs/TRIG-HW.md`:
- the parts and their sizing;
- the safety variants, with a recommendation;
- the drawing table for CAD-D4;
- the buy list;
- the build and bench sheet (also written as a stand-alone `docs/trigger_hw/bench_sheet.md`);
- `## Decisions`.
