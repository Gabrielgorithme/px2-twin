# BAL-11 wip (session 1, 2026-12-01)
Done: `px2_twin/sims/shot_dynamics/losses.py` (option on BAL-03's model: Craig-Bampton limb modes, segmented string,
axle friction, hysteresis; off = BAL-03 bit for bit at 154 gr), `losses_study.py`, `test_losses.py` (4 pass).
Running: `python -m px2_twin.sims.shot_dynamics.losses_study docs/ballistics/losses_study_frozen_2026_11_29.txt --workers 4 --json audit_out/bal11_losses.json`.
First numbers (154 gr): off 58.388 m/s eff 0.869; modes4 58.330; string8 58.206; axle 0.15 58.137; hyst 0.005 58.254;
all nominal 57.698 eff 0.849. The added terms explain about 2 of the 33 points to BAL-06's mid 0.54.
Next: docs/ballistics/losses.md, report, full suite once, submit.
