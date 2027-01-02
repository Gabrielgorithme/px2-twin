# STOP-98A-CAP: log

Session 1 (2027-01-02). Model, cases and run commands: `docs/fe/stop_block/{squash,brick,post,room,toe_room}.py`.

- CAD check: `StopBlock98A.SLDPRT` sha256 0a837c42..., flat landing face 27.135 mm², volume 166.666 mm³ with every 0.2 round (CAD 166.667). The solves keep only the two landing-face rounds.
- The old law used the block's former back (kinked, 4.4 deep at r 9.75); the CAD is one straight line, 2.848 to 5.507. Law on the saved shape at E 42.3: 0.353 / 0.464 against 0.357 / 0.471.
- The steel flat starts at r 6.785, so the block's inner 0.785 mm has nothing behind it. A back held all along (`bar5`) is not better: x0.68 at E_c 40.3.
- Rubbers: a measured printed-95A squeeze curve scaled up (governs), neo-Hookean, and the Flexfill sheet's tensile curve. E_c for x1.25: 59.5, 52, 55.3.
- Tetrahedra (`squash.py`) fold past 7 to 10 deg; bricks go the whole 15.1 deg. Torque of the two agrees within 7 to 14 %. With the hook the full block follows the half block within 2 % from 4 deg.
- Curvature-refined tetrahedra passed 12 GB and were stopped by the guard; the mesh was coarsened.
- Fatigue neighbour, tension not squash: printed 95A PCU (Georgia Tech thesis, A.T. Miller, read off figures) broke at about 61 to 119 % stretch near 5 000 cycles. The block's largest stretch at 408 N, softest: 0.93, mesh-dependent.
- Lip at friction 0.05: diverged past 9 deg, no result.
