# SEAR-7075D: make the all-7075-T6 home-machined sear pass 100 % (Gabriel 12-17)

Gabriel 12-17, his words: "Yes anything needed to make this work. See how Carbon found out of the box ideas that can make
it work? Being able to machine this part myself is a priority. If it's close to working, they have to find ways to make it
work 100%. I can make challenging multiple setups parts."

Tier 1 study + design proposal. No CAD edit, no SolidWorks. Gabriel redesigns the sear himself from what this delivers.

## Where SEAR-7075C left it (docs/handoffs/SEAR-7075C.md, files under docs/sear_7075c/)
Only R3 (Gemini Carbon's trigger-pocket stop: a 3.2 mm TPU liner on a new trigger hook catches the sear's steel DIN 179
bush) lets an all-7075 sear pass, on paper. Open:
1. Pivot-bore S12 at 600 N: u 0.99-1.01 against 460 MPa, SEAR-7075B's 3D bound scaled, not computed for today's sear
   (2D bore-load estimate 321 MPa).
2. Trigger creep 3.97° against the 4.0° window once the rest moves +0.04° to hold the 15 N pull floor.
3. Trigger hook only hand-checked (251 MPa, u 0.55, assumed section): not drawn, not packaged, no FE.
4. Finger drag pulse 19-51 N for 1-2 ms (estimate).
5. A bare Ø3 close-stop dowel at B(−202.0, 14.0) in place of the deleted sleeve; sweep clearance 0.205 mm (rule 0.2);
   liner strain 0.388 against 0.40 on the softest reel.

## Inputs (read)
- docs/handoffs/SEAR-7075C.md and docs/sear_7075c/ (routes.json, latch_rows.json, cheek_fe.json and their scripts: reuse,
  do not overwrite).
- docs/sear_ideas/GEMINI_CARBON_IDEAS_2026-12-17.md: Gemini 4 Carbon's second pass, out-of-the-box ideas for exactly the
  open rows above. Its numbers are ESTIMATES: check every one you use. The coordinator's notes at its top say which
  ideas were rejected and why.
- docs/sear_ideas/GEMINI_CARBON_IDEAS_2026-12-16.md (first pass), SEAR-7075, SEAR-7075B, SEAR-CHK, SEAR-BUSH, TRIG-HOLD,
  TRIG-CHK1, TRIG-STOPS2 handoffs; run2/DESIGN_LOCK.md (nut frozen, hobby hardware, Gabriel's shop and machining rules,
  the 12-17 all-7075 sear bullet).
- docs/handoffs/TRIG-STOCK.md (12-16, kept by Gabriel 12-17 "Yes, keep B"): what the trigger hook must now package
  around. The stop bolt is a stock Ø4 × 24 dowel (or cut Ø4 drill shank) held by Loctite 641, TriggerRight has the same
  4.4 slot as TriggerLeft, the spring channel is 4.3 wide, and the eccentric bushes are Ø6.0 (was 6.5, 45° cap removed),
  locked with thin CA. Any idea that cites the old Ø6.5 bush or its 45° notch is out of date.

## Goal
Find and prove the best design of an all-7075-T6 sear machined by Gabriel (multi-setup 3D parts are acceptable: say
each new face's tool, setup and direction), plus bought stock steel parts (hardened pins, dowels, needles, bush, axle;
hardened parts get garage work only), that passes **every row with real margin**:
1. Every row of SEAR-7075C's table for the chosen route, re-run on the converged design.
2. **3D pivot-bore FE (S12) on today's sear** in 7075 (and on the proposed design), CalculiX through the project's FE
   path (tools/fe; on Winder when it is there, locally otherwise), converged, judged against 460 MPa minimum.
3. **The trigger hook designed**: outline in frame B, where and how it joins the trigger (away from the 2.94 mm neck
   that carries the latch), its setups; packaging check against the trigger body, the frame plates and every sweep
   (0.2 mm); 3D or converged 2D FE at 408 N / 25k and 600 N, plus the trigger pivot pin and its plate holes.
4. **The finger drag pulse simulated** (bush rolling in the liner, the tangential force about the trigger pivot over the
   stop's duration, on the accepted reels), and compared with the existing trigger feel numbers (pull window 15-45 N,
   TRIG-CHK1 / TRIG-HOLD pull values).
5. **A tolerance stack at Gabriel's machining tolerance** for creep, pull floor, clearances and every at-the-line row.
   Use TRIG-CHK1's Wide bands (outline ±0.05, holes ±0.04, seats ±0.03, faces ±0.08) as his home-CNC tolerance, D12
   beside it (the SEAR-BUSH / TRIG-HOLD basis), and ±0.1 mm for any garage-cut hardened length; say what you used.
6. Evaluate Carbon's new ideas plus R3 as is; converge on the best combination with margins. If a row is close, the job
   is to find a way to make it pass fully (Gabriel 12-17), not to report it at the line.

## Rules
Study only: no CAD edit, no SolidWorks. Nut untouched (it enters only through its fixed loads and its stop). No limit
lowered, no check redefined (allowables, Kt and fretting rule, TPU limits, creep window, pull floor and cap, 0.2 mm
clearance, the accepted reel band as SEAR-7075C used them). Label simulated / hand / estimate / assumed.
No steel sear fallback (Gabriel 12-17, DESIGN_LOCK): do not propose or prepare a steel sear. Keep working the 7075 route
until it passes; if a row still fails, bring the options that would make it pass in 7075.

## Handoff
docs/handoffs/SEAR-7075D.md, files under docs/sear_7075d/. Plain yes/no first ("the all-7075 sear passes with design X,
margins …" or "it does not, the closest is … because …"), a one-page table of every row with margins (nominal and at
the tolerance stack), outline pictures (sear, hook, trigger, close stop, over today's), then the **drawing-level
description Gabriel needs for his redesign**: each part's outline and key dimensions in frame B, holes and fits, the
stock parts to buy, the machining setups, and what changed from today's sear and trigger.
