# HANDLE-LIP-CAD: the hook's lip gets its slight round in the CAD

## Why
The key that locks the folding handle hangs on a small hook of the bow body (`HandleMiddle`). HANDLE-KEY-SEAT found that hook's flat lip over the target in a hard knock with the handle down, and solved a lip that is slightly round. Strength by shape, no added set-up: done without asking (lock, 12-21). Old against new is shown after.

## Inputs to use, not re-derive
- `docs/handoffs/HANDLE-KEY-SEAT.md`, the line "For HANDLE-LIP-CAD": round both ways, R20 along, R200 across, highest 1.2 mm behind the front end of the lip's flat, high line at the drawn height
- `docs/cad/HANDLE-LOOK-CAD/CHANGE_LOG.md`: state of the handle's files, and the script that saves PX2 and reads both cams' places before and after

## Files
- Change in his CAD: `HandleMiddle`, the cam mates of `PX2.SLDASM` in Preload (below), and the other assemblies that hold the part only if they ask for it; `docs/cad/HANDLE-LIP-CAD/`, change records with their lines in `classification.json`
- Must not change: every other file (hashes before and after), `NutV2`

## Steps
1. On a copy, then on his file, with a backup. The curve belongs in the sketch or feature that makes the hook if it is one curve; a round is a feature of its own. Sizes named and editable, sketches fully defined.
2. `Hook_C` (0.3 on the hook's two side edges, HANDLE-LOOK's list) goes in with it if the lip's form leaves room and it takes no tool change; else say why not.
3. Against the solved form: 0.01 mm on the lip. A. Handles down and folded, PX2 in both configurations: 0 errors, nothing moved, no new clash, both cams in place. The key still passes the hook over its whole travel, and the gap it needs to unlock is not smaller than before.
4. How the lip is cut: cutter from his list, which of the part's set-ups, how much the form may be off (HANDLE-KEY-SEAT's sensitivity). One line in `docs/handles/fold/mill/PLAN.md`.
5. One solve of the handle down at 0.05 mm slot error on the new exports of `HandleMiddle`, the key and both halves (from the copy, before saving on his file), finer mesh at the lip AND at the root of the key's hook. Why: the drawn place has one mesh only, the solves used the halves from before HANDLE-LOOK-CAD's bevels, and the key's 0.83 is read on coarse elements. Expect lip about 0.76, key 0.76 to 0.80; over 0.85 anywhere: stop and tell COORDINATOR.
6. Tell COORDINATOR "SolidWorks free", then one small picture old against new, records, handoff.

## PX2, configuration Preload (from HANDLE-LOOK-CAD's audit, 12-29)
HANDLE-LOOK-CAD gave the cams single-solution mates in Load. In Preload they still hang on the old angle mates (`AnglePreloadCam`, `AnglePreloadRightCam`); in a push test the right cam came back 0.06 mm / 0.28 degrees off. Give Preload the same plane and parallel mate, with the same proof (places within 0.001 mm and 0.001 degrees in both configurations, three saves, reopening, ten changes of configuration, his dragging of lever and carriage as before). Also add to `sw2025`'s save helper a read of both cams' places before and after every save of PX2, that stops the script on a difference, with a test.

## Size and budget
- Size: 2 agent-hours. Test budget: 10 min. Memory class: medium. needs_sw: edit. Audit tier hint: quick

## Out of scope; stop and park if
The final form needs a new set-up, or it takes contact away from the key's seat with the handle folded.
