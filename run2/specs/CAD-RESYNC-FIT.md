# CAD-RESYNC-FIT: the bar's longer round and the trimmed middle plates reach the twin

After BAR-FLARE-CAD and PLATE-BAR-FIT. One read of the bow, new mesh set as CAD-RESYNC-BAR did it (`docs/handoffs/CAD-RESYNC-BAR.md`): only `Tensioner` and the two `SliderBody_MidPlateV2` may differ, anything else is listed by part. Masses old against new, both stress rows of the bar from BAR-TOP-LOAD's solves, clearances of the plates over the cycle, moving parts still move (`tools/twin_partmap.py` with its cam faces). Pins that change are shown old against new. Put the export's STEP of the bow where the last one is and name it in the handoff: the Fusion copy takes the three parts from it.

His CAD and the twin's look stay as they are. If Gabriel answers No to the plates, this task does the bar alone.
