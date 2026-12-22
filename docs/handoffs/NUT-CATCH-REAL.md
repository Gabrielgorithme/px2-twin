# NUT-CATCH-REAL: the squeezed string is a simulation artefact; the hang is the known dry slow-push lock, and grease clears it

## Result (session 1, 2026-12-22)
Status: ready.
- **Squeezed string (2.36 mm): artefact.** The sim failed to open the nut before cocking (it started at 6.3 deg, not 51.6), then drove the string into a closed nut.
  Started open, the squeeze is 0 at both step sizes. A nominal, greased build started at 6.3 deg squeezes the same 2.36 mm.
- **Unfinished release: real physics, not a catch-height fault.** It is SEAR-CAD's release lock: dry, pushed slowly, the nut cannot turn the sear past
  its tightest point. The nominal nut hangs too (sim at mu 0.34; from about mu 0.23 with pivot friction counted). sh13 sat 0.1 deg past the edge, so its result flips with the step.
- **Sign corrected: sh13's catch is LOW, not proud** (0.077 mm low, plus 0.032 of nut pivot). Low hurts release; proud helps it.
- **Failing heights, 331 N, friction the same everywhere:** mu 0.05: none down to 0.6 mm low. mu 0.15: 0.48 low (0.24 with everything else at its worst).
  mu 0.30: a slow push locks at the drawn height already. Latching fails from 0.35 mm proud (0.22 with everything else worst), at any friction.
- **The drawing allows +-0.05.** With that and all else worst, the greased release (mu 0.15) keeps 2.2 deg. Not parked.
- **A real dry shot at mu 0.30 fires in every build tried**, worst included; the worst one hangs at 0.40 (estimate, +-0.1 on mu, so dry has little in hand).
- **Check and remedy:** "Bench line" below.

Auditor first: the sign (`catch.py sign`, `trigger_v3.py:390`), `Path_` and `lock`, `sim_row`'s `start`.

## Numbers
All in `docs/nut_catch_real/nut_catch.json` (`catch.py`). Rest -1.00. "Dip" = tightest angle at the nut-sear contact; friction's cone must stay under it.

| Quantity | Value | Limit / target | Margin | Label |
|---|---|---|---|---|
| Squeeze, sh13 and `latch` corner, nut started open, steps x1 and x0.5 | 0 / 0 mm | < 0.05 | - | simulated |
| Same, sim's own start, x1 / x0.5 | 2.359 / 2.363 mm | < 0.05 | artefact | simulated |
| Release, sh13 408 N mu 0.30, steps x1 / x0.5 / string step x0.25 | hangs / releases / hangs | - | on the edge | simulated |
| Release, `latch` corner, 331 and 408 N, mu 0.30, all 16 variants (steps, overlap 0.002-0.008 mm, string 0.2 mm smaller) | hangs | - | - | simulated |
| Same corner at mu 0.15, 408 N | releases | - | - | simulated |
| Dip: nominal / sh13 as TRIG-TOL-REAL had it / `latch` corner, 331 N | 18.5 / 16.6 / 15.0 deg | 16.7 (mu 0.30, contact only) | +1.8 / -0.1 / -1.7 | computed |
| sh13 with the nut itself moved, not the dowel | 17.1 deg | 16.7 | +0.4 | computed |
| Dip per mm of low catch | -10.7 deg/mm | - | - | computed |
| Slow-push margin mu 0.15: nominal / 0.10 low / all worst in drawing | 5.4 / 4.4 / 2.2 deg | > 0 | as left | computed + hand |
| Largest mu for a slow push: nominal / all worst | 0.23 / 0.18 | grease 0.08-0.15 (handbook) | - | computed + hand |
| Contact-only mu 0.30: height where the sim locks | 0.16 low (408 N), confirmed at 0.20 low with the string step x0.25 and x0.1 | - | - | computed, simulated |
| Dry shot, mu 0.30 contact and pivot, 331 and 408 N | fires, 5 builds | - | worst build: 0.35 fires, 0.40 hangs | estimate |
| Hold at half travel / pull (331 N, mu 0.30 / 0.05), 0.10 low | -1.42 deg / 13.9 N (nominal -1.45 / 14.5) | <= 0 / >= 10 | - | simulated |

At the normal step the sim jumps the lock at 0.20-0.30 low and reports a release: its `released` flag is not a safe check near the edge.

**Where the height comes from** (share of the dip's variance; chance that a build locks at mu 0.30, contact only):

| Catch band | nut face | nut pivot | sear pivot | nose dowel seat | chance mu 0.30 | chance mu 0.15 with pivots and springs |
|---|---|---|---|---|---|---|
| old +-0.08 (chk1 D12, insert days) | 53 % | 20 % | 20 % | 7 % | 0.21 % | 0 of 400 000 |
| nut drawing rev B, 2.04 +-0.05 | 30 % | 30 % | 30 % | 10 % | 0.03 % | 0 of 400 000 |

None of the 28 draws locks at mu 0.30 contact-only once the nut itself is moved. The rest setting and the release block do not touch the dip.

## Bench line (for BUILD-DOCS-FIX, CUT-GATE)
> **Nut catch, before the first full cocking (and after any lapping of the catch face).** Put a 3 mm dowel through the nut's bore, sticking out one side. Lay a 4 mm
> hex key (3.93-4.00 across flats) flat on the catch face, against the nut's wall, sticking out the same side. Hold a steel rule flat on the key's top, reaching over
> the dowel. **Pass: a 0.35 mm feeler goes between rule and dowel, a 0.55 mm one does not** (drawn: 0.39-0.46).
> 0.35 does not go = catch too low: grease does not excuse it, use the remedy. 0.55 goes = catch too proud, the nut may not latch: do not cock.
> **Before every cocking: nut rolled fully open.** Cocking onto a half-closed nut crushes the string, on any build.

- Gap = key - 1.50 - (bore centre to catch face). Reading error about +-0.03 (assumed). At the limits the catch is at most 0.11 low and 0.16 proud;
  with the error, 0.14 and 0.19, inside the 0.24 and 0.22 above. The key clears the nut wall and sits on the flat (computed). Whether PCBWay met +-0.05 is gap = key - 3.54 +-0.05.
- Greased slow-release check (12-18) stays: it tests the real thing. **Lapping the catch face lowers it**: 0.01 mm costs 0.1 deg.

## Remedy (recommended, not applied)
If the catch gauges low, **drill the sear's nose-dowel holes lower (toward the catch) by the same amount.** For 0.10 low: dip 17.4 -> 18.7 deg (drawn 18.5), nut latch angle back
to nominal, hold at latch unchanged (-6.64), hold at half travel -1.42 -> -1.47 deg, pull 13.9 -> 14.4 N. So gauge the nut before drilling those holes. In tolerance, do nothing: grease is enough.

## Decisions
- 2026-12-22 Decided: judge release by the exact contact path plus friction cone, not the sim's flag; why: the sim steps over the lock.
- 2026-12-22 Decided: move the nut's own face and pivot; alternative TRIG-TOL-REAL's shift of the dowel; why: same latch pose, but sh13's dip is 0.4 deg off that way.
- 2026-12-22 Decided: catch band is the drawing's +-0.05, old +-0.08 shown beside it; why: +-0.08 dates from the glued insert, the ordered nut carries 2.04 +-0.05.
- 2026-12-22 Decided: feeler, not calipers; why: pin and catch face both face the same way, caliper jaws cannot span them.
- 2026-12-22 Decided: remedy on the nose-dowel holes; alternatives: eccentric bush (moves only the trigger, no effect on the dip), a selected dowel (not run).
- 2026-12-22 Decided: no card; why: nothing changes for Gabriel, grease is already his rule.

## Limits
Rigid 2D contact. Sear and trigger springs 69 N mm and the pivot term are SEAR-CAD's hand values. The shot model is SEAR-CAD's two-body estimate with guessed string mass (20-80 g tried).
CAD outlines are TRIG-TOL-REAL's; the nut STEP hash still matches the order (26183262...).
