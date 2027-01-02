# STOP-98A-CAP: is the rubber stop block really at 0.89 of its limit?

From the follow-up of CAD-RESYNC-TRIM. `StopBlock98A` (printed Flexfill TPU 98A, the sear's soft stop) squashes to 0.357 strain in the 408 N shot and 0.471 at 600 N (law estimate at the softest 98A, `docs/cad/CAD-RESYNC-TRIM/block_strain.json`). The caps 0.40 and 0.60 are assumed, nobody sourced them. So u 0.89 and 0.79 are not yet findings.

## Do
1. Source the squash a printed or moulded TPU 98A takes: for repeated knocks (5 000 shots) and for one overload, without tearing, bulging out of its seat or a lasting set that matters to the sear. Maker's data sheets and papers first; say what each number was measured on (moulded or printed, print direction, speed, shape factor). If sources disagree, give the range and use its careful end. If none fits a printed block, say so plainly: the cap stays `assumed`, with a better reason or a lower value.
2. Check the strain itself by a second way: a short solve in CalculiX (hyperelastic, the block as saved in the CAD with its 0.2 mm rounds, the hook and its seat) at the softest and the stiffest 98A the lists allow. Compare with the law estimate; bulge against the room round the block.
3. u old against new. At or under 0.85 with a sourced cap: done. Over it: size the smallest shape change that brings it under (more rubber depth, landing width, a round kept off the landing face's outer edge), checked against the room to the sear and the Tensioner, the stop's 1.25 energy floor (real limit, `run2/lock/0_rules_and_sources.md` row 15) and the sear's angle at rest. Hand over the sizes; the CAD edit is a later task.
4. The bench test that settles it (coupon or the block itself, with a caliper and a scale): check that `docs/trigger_hw/bench_sheet.md` item 7 covers it, add what is missing.

## Don't
His CAD, any limit. His 0.2 mm rounds stay unless point 3 needs otherwise. Nothing bought.
