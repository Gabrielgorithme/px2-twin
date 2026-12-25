# PLAY-SHOT-START: established (audit round 1 passed, 2026-12-22)

- Lever angle up to which Play runs a shot with a bolt on: 9.0 deg (stow stop 7.0) when the run's string stays behind the carriage's hump (farthest forward x at most -8.5 mm; 250 gr: -24), 7.2 deg when it goes over it (100 gr: +33). Carriage 1.51 mm clear of the drawn bolt at 9.0, contact near 10.1 deg; string over the hump 1.03 mm clear at 7.2, contact near 8.2 deg. Simulated from the drawn CAD meshes; px2_twin/web/3d/toy/mode.js clearDeg, measured by test_toy_shot.py CLEAR_JS (the 7.2 deg part added 2026-12-24, not audited)

## Superseded: do not use any more

- TOY-SHOT D5: a break with the lever anywhere above the stow stop does not fire (now only above the limits above)
- One limit of 9.0 deg for every bolt (the string of a light bolt went 0.87 mm into the carriage there)
