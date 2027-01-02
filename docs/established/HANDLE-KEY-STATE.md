# HANDLE-KEY-STATE: established (audit round 1 passed, 2027-01-02)

- Handle down, 400 N knock (assumed), odd mesh loaded in steps: lip u 0.74, key u 0.75, contact 0.0031 mm deep, simulated: docs/fe/handle_key_state/steps.json row odd
- Key pushed 1.4 to 1.5 deg the wrong way under the whole knock returns to +0.9 to +1.5 deg in 5 of 5 cases, simulated, one coarse density: docs/fe/handle_key_state/steps.json rows c_*push650*
- Holding the key 1.0 deg the wrong way takes 4.35 to 4.42 N.m, so it turns back by itself, simulated, rigid outlines: docs/fe/handle_key_state/planar.json held_at_a_tilt

## Superseded: do not use any more

- Lip u 6.27, key 2.86, left half 1.18 (handle_halves.json downK_left_5_spot): a solver state, now 0.74, 0.75, 0.71 on the same mesh
- Lip u 6.20, key 2.82 at 95 % load (downK_left_5_95_spot): the same solver state
