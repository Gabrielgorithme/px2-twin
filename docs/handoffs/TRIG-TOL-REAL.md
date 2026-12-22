# TRIG-TOL-REAL: every tolerance draw holds at the real latch force; set the rest at -1.00 deg so the all-worst build does too

## Result (session 1, 2026-12-22)
Status: ready.
- **All 28 draws pass every rule at 331 and 408 N, mu 0.05 and 0.30**, at today's rest (-0.80) and at -1.00. Worst at -0.80: hold at
  latch -4.85 deg (limit -2), hold at half travel -0.62 (limit 0), travel 2.89 deg (limit 1.5), pull 11.5 N (limit 10).
- **With every tolerance at its worst end at once, -0.80 fails:** the half-pulled trigger opens by itself (+0.02 deg) and the pull is 9.58 N.
  None of 200 000 random builds gets there (worst -0.43 deg, linear estimate). At -0.90: -0.10 deg, 9.98 N. At -1.00: -0.21 deg, 10.4 N.
- **Recommended rest: -1.00 deg. Never lighter than -0.90, never past -1.10** (the bench reads to about 0.1 deg).
- **Cost against -0.80:** travel +0.20 deg, pull +0.9 to 1.2 N, over-travel margin 1.93 -> 1.73 deg (needs 0.86 for the stack). It needs the
  trimmed halves (TRIG-STOP-TRIM, in his CAD, not merged yet); untrimmed, -1.00 leaves 0.54, too little.
- **4 deg guideline exceeded** at 331 N mu 0.30: nominal 4.25, longest draw 4.63 (4.05 / 4.43 at -0.80).
- **New firm-side limit:** a firmer rest closes the 0.25 mm gap between roller and trigger halves. All draws clear it at -1.10.
- **Open, not the rest's doing:** draw sh13 (nut catch 0.10 mm proud) squeezes the string at cocking at mu 0.30, and at 408 N the sim
  does not finish its release, at both rests. See Next steps.

Auditor first: `tol_real.make_spec` (block moves, halves stay), `ledge.py` `share()`, `tol_real.json` `summary` and `corners`.
All simulated on assumed bands unless said.

## Numbers
Files in `docs/trig_tol_real/`; plot `hold.png`. Pull at r 38 mm.

| Quantity | rest -0.80 | rest -1.00 | Limit | Label |
|---|---|---|---|---|
| Hold at latch: nominal / worst draw / all-worst | -6.14 / -4.85 / -3.70 | -6.64 / -5.34 / -4.19 deg | <= -2 real (ledger #3) | simulated |
| Hold at half travel, 331 N mu 0.30: same three | -1.21 / -0.62 / **+0.02** | -1.45 / -0.86 / -0.21 deg | <= 0 real (#3) | simulated |
| same, 408 N mu 0.30 | -1.54 / -0.94 / -0.31 | -1.78 / -1.18 / -0.55 deg | same | simulated |
| Hold at half travel, 331 N mu 0.05, worst draw / all-worst | -1.12 / -0.55 | -1.36 / -0.78 deg | same | simulated |
| Shortest travel, 408 N mu 0.05: worst draw / all-worst | 2.89 / 2.37 | 3.09 / about 2.57 deg | >= 1.5 real (#4) | simulated; last one +0.2 estimate |
| Longest travel, 331 N mu 0.30: nominal / worst draw / all-worst | 4.05 / 4.43 / 5.33 | 4.25 / 4.63 / settles near -0.80's | <= 4 guideline (#4) | simulated |
| Pull, 331 N mu 0.05: nominal / worst draw / all-worst | 13.6 / 11.5 / **9.58** | 14.5 / 12.3 / 10.4 N | >= 10 real, 15 target (#1) | simulated |
| Roller to halves pocket: nominal / worst draw / all-worst | 0.254 / 0.127 / -0.003 | 0.203 / 0.074 / -0.056 mm | > 0 | computed from CAD |
| Over-travel margin, trimmed halves | 1.93 | 1.73 deg | > 0.86 (TRIG-INSERT's stack without the rest) | computed, from TRIG-STOP-TRIM |
| 517 N bench test, mu 0.30: travel nominal / longest draw run | 3.57 / 3.95 | 3.77 / 4.15 deg | <= 4 bench rule | simulated |

- **Scatter of the half-travel value:** steps x0.5, 0.9, 1.13 move it by 1e-6 deg; neighbouring springs stay within 0.001 deg of a line
  (0.012 deg per N mm). Reading: +-0.005 deg. Used: +-0.05 deg, TRIG-SELFHOLD's model scatter (outline, sear deflection).
- **All-worst at -0.90** (hold -0.10, pull 9.98 N) is the lightest rest that holds by more than 0.05 deg; the pull sits on its limit. Hence -1.00 with -0.90 as the light end.
- **Roller friction:** TRIG-SELFHOLD wants 0.29 deg extra so the string beats the roller's own friction. Every draw has it; the all-worst build at -1.00 (0.21) does
  not. There the trigger spring does the rest; the ledger's limit is 0.
- **All-worst build on the firm side.** Past -0.80 its roller meets the halves' pocket before the block, and the sim, which fixes the trigger at its
  rest, finds no hold (10 error rows, `corner_errors`). The real trigger is free: it is pushed 0.21 deg in the pull direction, then block (174 N) and
  pocket (50 N) both carry (frictionless hand statics). So it sits as at -0.80, where that build holds by -1.99 deg at half travel. Not a self-opening.
- **CAD check:** block, sear and nut hashes are TRIG-SELFHOLD's. The halves changed on 12-22 (the trim); cuts of their new STEP at |y| 2.9, 3.45 and 4.5 differ
  from the export by less than 0.08 mm everywhere, and by less than 0.04 mm at the roller.

## Decisions
- 2026-12-22 Decided: judge 28 draws, SEAR-BUSH's 12 plus TRIG-SELFHOLD's 16; why: SEAR-BUSH's never move the block along its face, which matters most after the pivots.
- 2026-12-22 Decided: in a draw the block moves and the halves stay; alternative TRIG-SELFHOLD's whole-outline shift; why: it moved the pocket under the roller too.
- 2026-12-22 Decided: recommend -1.00, not the lightest passing -0.80 or -0.90; why: the all-worst build passes both real limits even read 0.1 light
  (9.98 N against 10, inside the 3 figures), and Gabriel wants more hold where the pull allows (12-14).
- 2026-12-22 Decided: replace the old "never past -1.0" (R6 block) by -1.10; why: every draw still clears the pocket by 0.047 mm there; at -1.20 only 0.020.
- 2026-12-22 Decided: not parked; why: no draw opens at -1.0 and none breaks under 1.5 deg.

## Next steps
- BUILD-DOCS-FIX, section 3: rest -1.00, never lighter than -0.90, never past -1.10, **only with the trimmed halves**. The bench rule "travel past 4 deg at 517 N:
  turn back up" can trigger on a long-travel build at -1.00 (4.15 deg on draw sh06). That is safe in itself: long travel goes with more hold (correlation -0.92 over the draws).
- A task on the nut catch: a catch about 0.10 mm or more proud of nominal (face, pivot and dowel errors added; one draw in 28) squeezes the string at
  cocking at mu 0.30 in the sim.
  It needs its own look; measuring the delivered nut's catch face would settle most of it.
