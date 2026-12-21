# PLAY-CONTACT-FREEZE: in Play, the first carriage-string contact never stops the page, on a busy PC too

## Why
Gabriel 12-21 (about 23:00): "In play mode first contact between carriage and string results in a freeze, this used to be a bug that was solved". Solved the same morning in 33a2bbb2, without a test.

## Inputs to use, not re-derive
- 33a2bbb2's message: the live peak of the two moving plate fields builds its candidate vertices once (3.4 s + 4.2 s on the main thread, inside the contact frame). A worker (`toy/fe_cand_worker.js`) now prepares them while Play is up with FE colours on.
- `toy/mode.js` `warmMv`: its code is still on main. **A contact before the worker answers still builds them on the main thread**, so the freeze returns when the worker is late. The run held this PC at 100 % CPU when he saw it. Not reproduced yet: this is the first thing to test, not a finding.
- Also there: a worker error, or a worker that never loads, is dropped and `mvAsked` keeps the record from being asked again; the records only go to the worker once their FE data is loaded.

## Lock lines
DESIGN_LOCK "Gabriel's two rules": honest labels; the look is locked.

## Files
- Read: above; `fe_moving_math.js`, `docs/handoffs/TOY-FE.md`
- Change: `toy/mode.js` (warmMv, liveFe), `toy/fe_live.js`, `toy/fe_cand_worker.js`, a Play test, `docs/handoffs/PLAY-CONTACT-FREEZE.md`
- Must not change: any field value or peak once shown; the candidates (bit-identical to the synchronous path); the timeline

## Numeric rules
- Display: no frame over 100 ms at the first contact (12-21 measured 42 ms, 68 ms worst over the pull)

## Steps
1. Reproduce and time the main thread's long tasks at the first contact, from a fresh page: contact at once after Play opens, contact after 30 s, worker delayed by 20 s, worker failing, FE colours on and off, second contact. Output: table (case, longest frame, what ran in it).
2. Remove the main-thread path for these candidates in Play: until the worker answers, the peak shows as being prepared, with no number and no old number, and appears when ready. A failed worker is started again; if it cannot run, the work is cut into slices of a few ms.
3. Anything else in the table over 100 ms gets its own cause and fix, or is reported with its time.
4. A test with the worker held back fails on today's code and passes after.

## Done when
In every case of the table the longest frame at the first contact is under 100 ms, the peaks after it equal today's to the bit, and the test guards it.

## Size and budget
- Size: 1.5 agent-hours.
- Test budget: 30 min.
- Memory class: browser
- needs_sw: none
- Audit tier hint: full

## Depends on
- none

## Out of scope; stop and park if
Other Play speed work. PLAY-SHOT-START changes other functions of `mode.js` at the same time: keep the edits local.
