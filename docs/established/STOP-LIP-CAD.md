# STOP-LIP-CAD: established (audit round 1 passed, 2027-01-02)

- StopBlock98A has a lip over the steel bar's lower edge since 2027-01-02: 0.70 x 1.20 mm, 0.25 mm from the block's edge, full length 8.1 mm, volume 173.401 mm3 (read from the CAD): data/cad_snapshots/2027-01-02_STOP-LIP-CAD.json
- With the lip the 600 N shot is held x1.32 at friction 0.20 and x1.23 at 0.15; without it x0.23 and x0.13 (simulated on the draft lip, block 65 MPa; no-lip values coarse mesh): docs/fe/stop_block/lip.json
- Lip to sear, least gap 0.36 mm with the sear turned -6 to 33 deg in the saved CAD (simulated, rigid): docs/cad/STOP-LIP-CAD/CHANGE_LOG.md

## Superseded: do not use any more

- StopBlock98A volume 166.667 mm3, SHA-256 0a837c42... (now 173.401 mm3)
