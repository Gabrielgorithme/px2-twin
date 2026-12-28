# LIMB-PRESS: the clamp presses the limb gently enough, every shot and in one dry fire

## Why
LIMBCLAMP-ONE says yes to the one-piece clamp, but leaves the limb itself open: its sides are pressed at 182 to 234 MPa (peaks) in a dry fire against an assumed 100 MPa across the fibres, and an estimated 70 to 120 MPa in every shot. Today's clamp is not better. A crushed or split limb end is the failure that matters here, so this is settled before the clamp goes into his CAD.

## Inputs to use, not re-derive
- `docs/handoffs/LIMBCLAMP-ONE.md`, `docs/limbclamp_one/pocket.py` (contact model, cases `new:shot`, `old:shot`, `old:dry:0.7`) and `pocket.json`; today's clamp on the finer mesh may be finished in the Winder cache.
- `docs/handoffs/LIMB-ROOT.md`: strength across the fibres 100 MPa (70 to 140, assumed). Loads: `shot.json` there; dry fire limb end 3920 N, axle 4750 N.

## Steps
1. **The limit, sourced.** Strength of a unidirectional glass/epoxy limb pressed across its fibres: static, and repeated (25 000 cycles), from papers or data sheets with the page. Say what kind of value it is (whole coupon or local peak) and compare like with like: a node's peak at a tight edge is not a coupon's mean. State the averaging length or area used and where it comes from.
2. **The load, solved.** Shot and dry fire, today's clamp and the new one, two densities where u is 0.6 or more, both judged by the measure of step 1.
3. **If it is over u 0.85: geometry first.** Look for a shape that spreads the load at the mouth and at the line z 12.55 where the pocket's flat meets the end round: a long flat crown or relief instead of the R20 lead-in that failed, a longer pocket, or a thin bought liner (film, tape or shim, glued to the limb). It stays one pocket cut with his 4 mm cutter from the mouth side, one set-up, no made-to-order part. Keep the clamp's weight within about 1 g.
4. Yes or no for the clamp's final pocket, with exact dimensions to draw, and what to look at on the real limb ends (marks, whitening) after the first shots.

## Do not
Reopen the one-piece decision, the pocket's width, or the limb. Don't lower or raise the assumed strength without a source.

## Done when
One table: shot and dry fire, today, new and (if needed) improved, against a sourced limit with its band; the pocket's final dimensions; labels honest (`simulated`, `assumed`).

## Size and budget
- Size: 4 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: none. Audit tier hint: full
