# Spec for TRIG-NOBLOCK: can the trigger be all 7075, without the hardened release block?

Added 2026-12-09 by the coordinator, from Gabriel's words:
- "Let's not overcomplicate this, this is a hobby project."
- "Add a task to figure out if we can go without the release block for the trigger and have it full 7075. This trigger
  release block will be almost impossible to make at home and very expensive to order."
- "If the hole in the release block doesn't need to be that accurate, in this case making it myself can be possible."

Gabriel machines the 7075 trigger halves himself, lying flat (DESIGN_LOCK §2 "Gabriel's aluminium parts"). The nut is
frozen as ordered (§3). No wear or cycle test: hobby project (§3, 12-09).

## Today's design (read first)
- `TriggerReleaseBlock.SLDPRT`: O1 or D2, 58–62 HRC, 7.0 mm wide, in a recess of the 7075 trigger halves, held by a
  Ø1 × 9.30 dowel (`TriggerBlockDowel`).
- The sear's Ø6 bearing-steel roller (58–62 HRC, on needles) rolls on the block's R6 face arc. The load is N_st:
  380 N at the 600 N design case, 327.5 N at 517 N (`docs/fe/trig/loads.py`). Real latched string load is 375 N, so
  N_st is about 240 N in service (scale and state it).
- Roller–block Hertz pressure: 1261 / 1893 / 2109 / 2728 MPa at 0 / 1.3 / 2.0 / 5.6 mrad tilt
  (`docs/handoffs/TRIG-CHK1.md`). The block body peaks at 172.6 MPa von Mises (FE-TRIG); its floor bears 161.4 MPa on
  the 7075 against 250 (`docs/handoffs/TRIG-MFG.md`).
- Sources: `docs/handoffs/TRIG-MFG.md`, `CAD-D3.md`, `TRIG-CHK1.md`, `FE-TRIG.md`, `TRIG-NUT.md`,
  `run2_state/research/insert_manufacturing.md` and `trigger_review.md`.

## Answer, in this order, stopping at the first option that works
1. **All 7075, no insert.** Can the roller run directly on a 7075-T6 face?
   - 7075 has Sy about 503 MPa, about 150 HB. Its contact limit is to be set up front, from yield (about
     p0 ≤ 1.7 × Sy) or a published limit for aluminium against hardened rollers. State it.
   - What would bring the pressure under that limit with the nut, sear pivot and trigger geometry unchanged? Options:
     a wider contact (7.0 mm → the full trigger thickness?), a larger roller (if the sear's roller can change cheaply),
     a flat or concave face instead of the R6 arc (conformal contact), or the real 375 N instead of 600 N with a stated
     factor.
   - Check the trigger pull and release feel still meet DESIGN_LOCK §3 (15–30 N window, 45 N cap) with any face
     change, using the existing trigger tools.
   - Say plainly whether the face would dent (brinell) over the hobby life and how much, as a number. Light polishing
     or a small, stable dent is acceptable if the release still works. State what Gabriel would notice.
2. **A cheap hardened stand-in, if 1 fails.** For example a standard hardened ISO 8734 dowel or a needle roller, pressed
   or glued (glue counts as zero) into a reamed or drilled hole across the 7075 trigger, as the rolling face. Say
   whether it can be made at home with a drill press and a reamer: size, fit, position tolerance, and how the load is
   carried by metal only.
3. **Keep the block but make it home-makeable.**
   - How accurate does the block's Ø1 dowel hole, and its seat, really need to be? Do a tolerance stack on the roller's
     line of action and the release point.
   - Could Gabriel make it from O1 gauge plate (hacksaw/file, drill, harden with a torch and oil, temper)? Give the
     hardness actually needed by number: TRIG-MFG suggested about 46–50 HRC minimum.

## Rules
- **Study first.** Produce the recommendation with numbers. Change CAD only if an option is clearly better and is a
  small edit of the trigger halves, the block or the dowel (never the nut, never the sear's pivot). `needs_sw` is
  false for this task, so name the CAD edit precisely for a follow-up instead of doing it.
- Label each number `simulated`, `assumed` or `measured`. Use the existing `docs/fe/trig` tools and `tools/fe`
  (CalculiX) only if a quick FE is needed; keep it small.
- No new test programme, no wear model. "Hobby project" is the spirit.

## Acceptance
- `docs/handoffs/TRIG-NOBLOCK.md`:
  - the answer to 1, 2 and 3, the recommended option, its contact pressure against the stated limit, and the trigger
    pull check;
  - for a home-made option, a short how-to-make list (stock, tools, fits, hardness if any);
  - `## Decisions`.
- If the recommendation needs a CAD change, give the exact edit list for a follow-up task. Make no CAD change here.
