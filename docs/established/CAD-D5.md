# CAD-D5: established (audit round 1 passed, 2026-12-04)

- SafetyStopBolt is 25.0 long, ends flush at y +-12.5 in B, a fixed rest/overtravel stop with no Safe position; 267.050 mm3, 2.056 g (measured from CAD; docs/cad/CAD-D5.md section 8)
- Over the lever travel alpha 7.0-139.7 deg, bolt, bushes and detent wire do not interfere with the lever crank plates in Load or Preload; the lever stops the bolt axially only after 0.3-1.0 mm when stowed and about 1 mm when open, so the detent wire is the axial retention (measured from CAD; data/cad_snapshots/2026-12-04_CAD-D5_trigger_hw.json)
- A. Slider has no Lock mates: plunger and trigger spring are mated to TriggerLeft's inner face, channel wall and seat (31.16 / 24.66), sear spring and detent wire by three plane distances to OutPlateV2-1 (measured from CAD; docs/handoffs/CAD-D5.md decision 19)

## Superseded: do not use any more

- SafetyStopBolt 32 long with Fire/Safe V-grooves and red band, 353.387 mm3 -> 25.0 flush, Fire groove only, 267.050 mm3
- Round 3 'the R5 boss covers the bolt 0.19 at every lever angle' -> at stow the cover starts at |y| 12.73 (plate edge break); with the lever open past ~10 deg only the boss reaches the bolt, after about 1 mm of axial travel
- Round 3 decision 14 'the remaining Lock mates hold identical poses in PX2' -> disproved: they re-solved 0.23 m off after an A. Slider edit; replaced by plane/face mates
