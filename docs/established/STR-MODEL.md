# STR-MODEL: established (audit round 1 passed, 2026-12-06)

- p2_sized twin centreline-offset cam geometry (cable disc R11 -> R10.621 mm, primary track -0.164 mm) and brace-matched length corrections (delta_Lp -0.326 mm/half, delta_Ls +1.122 mm), simulated/assumed in px2_twin/core/string_model.py and data/twin/builds/p2_sized.json
- p2_sized performance at E 35 GPa, EA 222.5 kN, 4.42/3.11 g/m: 317.6 N full-draw nut force, 14.554 J stored energy, 48.47/39.94/32.36 m/s bolt speeds (154/250/400 gr), 11.72 J least bolt energy (limit 11 J), 0.749 % full-draw strain (limit 0.77 %), simulated on assumed inputs in docs/handoffs/STR-MODEL.md
- CAD-GND P_TO_B_X_OFFSET = 5.24 applies only to pre-CAD-GND Run 1 Preload reads (documented in AGENT_GUIDE.md §1 without altering audited px2_twin/core/frames.py)

## Superseded: do not use any more

- p2_pick Ø3 cable disc lever arm R11.000 mm -> R10.621 mm in p2_sized (docs/handoffs/STR-MODEL.md)
- p2_pick placeholder EA 300 kN and 5.0/5.0 g/m string density -> EA 222.5 kN (band 158.9/270.2 kN) and 4.42/3.11 g/m in p2_sized (docs/handoffs/STR-MODEL.md)
- p2_pick full-draw 331.1 N / 15.108 J / 50.32 m/s (154 gr) -> 317.6 N / 14.554 J / 48.47 m/s in p2_sized (docs/handoffs/STR-MODEL.md)
