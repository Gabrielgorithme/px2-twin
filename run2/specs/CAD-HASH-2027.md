# CAD-HASH-2027: the records know the CAD files saved by SolidWorks 2027, after a proof that no shape changed

## Why
On 31 December the CAD was saved in SolidWorks 2027. Every file has a new hash, so `python -m px2_twin.cad_stale` lists 20 stale files, one governing
row and 74 effort rows, although the whole-bow read of that day (`data/cad_sync/records/2026-12-31_sw2027.json`, guard PASS) differs from the one of
30 December by 0 in all 136 parts and 213 places. A real change would now go unseen among false ones.

## Inputs to use, not re-derive
- Records `2026-12-30_resyncriser.json` and `2026-12-31_sw2027.json` in `data/cad_sync/records/`: 212 files with hashes before, 242 after (30 more: the
  folder `SDSliderTest` is read since `e2f2853fc`).
- 81 of the 212 files (8 assemblies, 73 parts, the Preload limb and strings among them) are not measured one by one in that read.
- The files as they were before 2027: `C:/PX2work/_archive/SW2025_last/PX2_all_SolidWorks_files_before_2027.zip` and its `.sha256`. Read only, never moved.
- A checked re-stamp to copy: `docs/cad/CAD-RESYNC-NEXT/colour_save_restamp.py`.

## Lock lines
`run2/lock/3_trigger.md`, search `NutV2`; `run2/lock/6_solidworks.md`.

## Files
- Change: `data/cad_sync/derived.json`, `px2_twin/effort/geometry.json`, a script and its evidence in `docs/cad/CAD-HASH-2027/`, the handoff.
- Must not change: any CAD file, `FROZEN_CAD` in `px2_twin/cad_stale.py`, any test, any stress number, `reference.json` values.

## Numeric rules
Same shape means: volume, area, centre of mass, box and face count equal within the rounding of the records. Anything else is a difference, reported as such.

## Steps
1. Unpack the archive into `C:/PX2work/sw_jobs/CAD-HASH-2027/before`, check it against its `.sha256` and against the 30 December hashes.
2. In SolidWorks, read-only, nothing saved: for each of the 81 files measure the old copy and the file of today in the same way and compare; assemblies by
   their components, places and mates in the states the twin uses (Load and Preload). A file that cannot be measured is named with the reason.
3. The nut `NutV2`: the same comparison, plus every face and bore, on its own page of the evidence. Its frozen hash stays as it is: that is not yours.
4. The script gives a source its new hash only if (a) the recorded hash is the one of 30 December, (b) today's file is the one the 31 December read saw,
   (c) its shape was shown equal. It writes the reason beside it, refuses anything else, and by default writes nothing (`--write`).
5. `cad_stale` before and after. What was stale for another reason stays stale and is listed.

## Done when
The acceptance lines hold.

## Size and budget
- Size: 1.5 to 2 agent-hours.
- Test budget: 20 min.
- Memory class: medium. needs_sw: read. Close every document without saving; the CAD file list is identical before and after.
- Audit tier hint: full.

## Depends on
- none

## Out of scope; stop and park if
Any shape that differs, however little: name the part and the numbers, stamp nothing for it, and park. No people's names or addresses in the files.
