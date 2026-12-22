# ACC-TAG-BASE: the accuracy-tag page test fails on main (KeyError 'base')

## Why
`px2_twin/web/3d/ws_v/a/test_va_black.py::test_accuracy_tag` fails with KeyError 'base': on Winder at 604df09f (12-22 16:22) and here at 12d116bb (18:01, loaded PC). `acc_check.js` returned early, so its page object holds an `error` instead of `base`. Suspect, not checked: "the active part is already tagged on main" (a field of the active part now carries `accuracy` in the catalog), which would mean the check's choice of part is out of date, not the page.

## Inputs to use, not re-derive
- `px2_twin/web/3d/ws_v/a/acc_check.js`, `test_va_black.py`; commits 8bb12422 (DMESH-LITE-PEAK, last change of the test) and the FE registry entries merged since.

## Lock lines
`run2/DESIGN_LOCK.md` "Tests: who may change what", rule 2 (look locked).

## Files
- Change: whichever of the page code or `acc_check.js` is wrong; `docs/handoffs/ACC-TAG-BASE.md`
- Must not change: any assertion of the test, any `accuracy` or `light_accuracy` tag to get a pass, the look

## Steps
1. Run the one test once, print the returned object. Output: the `error` text and the active part.
2. Find the commit that made it fail (registry entry or code). Output: commit.
3. Page wrong: fix the page. Check's part out of date: let `acc_check.js` pick an active part with no real `accuracy`, every assertion kept. Then show that the check still fails when a mark is removed on purpose. If neither fits, stop and park with what it is.
4. Make the test print `error` when `base` is missing, so the next failure names its cause.

## Done when
The test passes three times in a row here, with the cause and commit named.

## Size and budget
- Size: 0.7 agent-hour.
- Test budget: 10 min.
- Audit tier hint: light

## Depends on
Nothing.

## Out of scope; stop and park if
Another test fails for another reason: name it, do not fix it.
