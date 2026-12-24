# BOLT-CARRIAGE: a bolt can only go on when the carriage is out of its way, and a safe order when the bow hangs

## Why
Twin review 12-24 (`C:/PX2work/scratch/twin_review/FINDINGS.md`, finding 1): Play and the timeline put the bolt on the rail from about 28 degrees of lever, while the carriage's middle spacer is up to 2.5 mm inside the shaft until about 10 degrees. The bench sheet's "The bow hangs" (`docs/trigger_hw/bench_sheet.md`, section 6) then says to take the string back on the lever and only afterwards take the bolt off: with the bolt on, the carriage meets it long before it holds the string.

## Inputs to use, not re-derive
- Script `C:/PX2work/scratch/twin_review/story/carriage_bolt.py` (sections of the drawn parts). Check it.
- `px2_twin/core/cycle_adapters.py:1581`; `px2_twin/web/3d/toy/mode.js` (`loadRule`, `CLEAR_DEG`); `docs/established/` notes on hang fire, letting down and the bolt.

## Steps
1. Repeat the overlap on the drawn parts for the whole stroke: where does the carriage touch the shaft, the nock and the point, for the 190 gr bolt and the longest and shortest bolts we show. One picture, side view, at the worst position.
2. Is it really so in the bow, or does the carriage lift the bolt or run beside it? Read the design notes on the carriage before calling it a fault of the bow.
3. Twin: the bolt goes on only when the carriage is clear; with a bolt on, the lever stops where the carriage would meet it, and the page says why in one short line. The same rule in the timeline and in Play, from one source. Tests that failed before.
4. **The hanging bow** (trigger pulled, string still back, bolt on): work out what can really be done, step by step, with positions from the twin: can the bolt come off first with the hands out of the string's path; from the side, the front or upwards; does anything touch the nut or the string; what if the string goes during it. Two or three orders with what can go wrong in each, and the one you would recommend.
5. Do NOT write a new order in the bench sheet: it is a safety text and Gabriel decides. Put one line above today's order: "Under review 12-24: with a bolt on, the carriage meets the bolt before it reaches the string. Do not follow this order with a bolt on." and park the question for him in his template with the picture.
6. Check the other orders in the bench sheet and in the page's notes the same way (cocking, letting down, loading, unloading).

## Done when
Bolt and carriage can no longer pass through each other in the twin, and Gabriel has a short question with a picture and a recommended order.

## Size and budget
- Size: 2 agent-hours. Test budget: 20 min. Memory class: light. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
His CAD. Any change of the bow itself.
