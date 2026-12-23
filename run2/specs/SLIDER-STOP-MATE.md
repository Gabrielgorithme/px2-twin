# SLIDER-STOP-MATE: the sear's stop block and its steel backer stay in place when PX2 is rebuilt

## Why
CAD-RESYNC-NEXT found that any rebuild of PX2's Load configuration throws StopBlock98A-1 and BackerFlatHSS2x4-1 about 240 mm away: mate `Lock1` (backer to SliderBody_MidPlateV2-1, A. Slider) solves wrongly while the slider is flexible. The saved files are right. A task that rebuilds and saves would store the wrong place, and Gabriel may see it. This restores the approved place; no shape changes.

## Inputs to use, not re-derive
- `docs/handoffs/CAD-RESYNC-NEXT.md` (right and wrong transforms, how to reproduce), `docs/cad/SEAR-ASM.md` and `docs/handoffs/SEAR-ASM.md` (why Lock mates: two 0.05 mm face-distance mates over-defined the flexible slider), `docs/cad/SEAR-BACKER.md`, `docs/handoffs/CAD-D5.md` items 12-14 (Lock mates were already replaced once for this reason, and with what).

- Gabriel's save of 12-23 00:37: PX2 now opens in Preload with both parts right; opened in Load they are thrown at once, so take the right places from the table, never from Load as opened (`docs/cad/CAD-RESYNC-NEXT/colour_save_2026-12-23.json`).
- A rehearsal on copies on Winder (coordinator's agent, 12-23): `C:/PX2work/run2_state/rehearsals/SLIDER-STOP-MATE/README.md`, if it is there: mates, script, positions table. Check it, replay it, and skip steps 1 and 2 as far as it covers them.

## Lock lines
`run2/lock/3_trigger.md` SEAR-ASM / SEAR-BACKER; `run2/lock/6_solidworks.md`; `run2/DESIGN_LOCK.md` "CAD and hardware".

## Files
- Read: above
- Change: mates `Lock1` and, only if needed, `Lock2` in `Assemblies/A. Slider.SLDASM`; `docs/cad/SLIDER-STOP-MATE/`, `docs/handoffs/SLIDER-STOP-MATE.md`
- Must not change: any part file, any other mate, any other component's place; `cad_sync` accepts

## Numeric rules
- Both parts within 0.01 mm of the saved transforms, in Load and Preload, after three rebuilds. No other component moves by more than 0.01 mm.

## Steps
1. On a copy of the assemblies: reproduce, then replace the mate the way CAD-D5 round 4 did (coincident or distance mates to the backer's own planes, fully defining it once). Output: positions table, mate errors (0), What's Wrong empty.
2. Same on the copy with the slider flexible, both configurations, three rebuilds, close and re-open. Output: largest movement.
3. His A. Slider: backup, hashes, the edit, save, re-open PX2 and check again. PX2.SLDASM is saved only if SolidWorks needs it, and then only with every component at its saved place. No interference check on the full PX2 (it has crashed SolidWorks).

## Done when
A rebuild of PX2 leaves both parts where they are, in both configurations.

## Size and budget
- Size: 1 agent-hour.
- Test budget: 5 min.
- Memory class: heavy
- needs_sw: edit (this PC only; the orchestrator makes the backup)
- Audit tier hint: light

## Depends on
- CAD-RESYNC-NEXT: the transforms and the reproduction.

## Out of scope; stop and park if
Any other component would have to move or be re-mated.
