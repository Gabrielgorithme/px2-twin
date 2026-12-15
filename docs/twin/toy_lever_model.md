# The lever model of Play mode (TOY-LEVER-REF)

`px2_twin/sims/toy_dynamics/lever_model.py` is the Python reference of the live lever in Play mode: you pull the
cocking lever, let it go anywhere, and it snaps back under the string. The browser port (TOY-LEVER) copies
`lever_step` line for line and is tested against it step for step. It is not a sim of the DAG; its tables are
baked from the build's sims and served as `GET /api/twin/toy_pack?build=&part=lever` (`toy_pack.BAKERS["lever"]`).

## Coordinate and equation

One coordinate: the lever angle theta (rad), carriage_statics' |atan2| of the crank tip about the pivot, increasing
towards the rear stop (the pulling sense). Kinetic energy T = 1/2 I(theta) theta_dot^2, so (Lagrange)

    I theta_ddot + 1/2 I'(theta) theta_dot^2 = Qc + Q_friction + Q_hand

| Term | What it is | Source | Label |
|---|---|---|---|
| I | lever about the pivot + midarm (its real plane motion: m v_G^2 + I_G phi_dot^2) + carriage with its sliders (translation and tilt) + the bow referred to the hooks M_bow(s) (ds/dtheta)^2 | CAD export masses on the closure's kinematics; M_bow from the shot family | assumed (masses), simulated (kinematics) |
| I' | slope of the I table inside the cell | the I table | (as I) |
| Qc | -(pull + return)/2 of carriage_statics' lever torques | draw_force on the hooks + return_stroke.solve_point_sense | simulated |
| Qf | (pull - return)/2 >= 0, the friction capacity | same | simulated (mu assumed 0.2) |
| U | -integral of the linear Qc table from the catch | the table | simulated (reduced model) |
| hand | implicit spring-damper to the target, K = 25 N/mm at the grip, c = 2 sqrt(K I), limit 150 N at the grip | THE_SCHEME | assumed (it is the user) |

On the return stroke Qf is the returning sense of carriage_statics (return_stroke.solve_point_sense with -mu), not a
copy of the pulling one: the band [Qc - Qf, Qc + Qf] is exactly [return, pull]. Friction is mu |N| in the slots
only; no friction at the pivots or the hooks (as carriage_statics).

The bow's mass: the shot family (`shot_dynamics.sim.family_setup`, as TwinService builds it) gives the bow referred
to beta per body (`referred_bow_mass_beta`, BAL-01 bodies) and the string's own term at the nock; with
dbeta/ds = H / (2 Tp) of each static state, M_bow(s) = mu(beta) (dbeta/ds)^2 + m_str(s). It is zero at brace apart
from the string's term, so the catch costs the lever only the string's share.

**The kink bridge.** The shot family is solved with the string on the nock (its kink), the cocking curve on the
hooks (kink 4.4 mm). The model takes the string force and the stored energy from the hooks curve and the bow's
referred mass from the nock family at the same draw. Its cost is the difference of the two families' energies at the
same draw, reported in the pack (`elastic_check.rows[].U_hooks_minus_nock_J`).

## Tables

Two uniform tables on theta, selected by comparing theta with the catch angle:
- `hooks`: catch -> rear stop, 1025 nodes (0.105 deg). String on the hooks.
- `stow`: stowed -> catch, 259 nodes on p2_sized, the cell chosen so that the stow path's junction (straight run -> arc)
  and the catch are nodes; it may start a fraction of a cell below the stow stop (the stop is a clamp).

Every node and every midpoint is solved from the sims (draw_force probes on the hooks at the node's string x,
carriage statics in three senses and three mu, the closure and the inertia evaluated there); the T-grid error of
every column is measured at the midpoints and the pack is refused if one is over its bound
(`toy_pack.refusals`). Columns: I, Qc, Qf (mu 0.2, and 0.1 / 0.3 for the band), U, the string torque alone, the
string force and the bow energy, draw, ds/dtheta and its derivative, the bow's referred mass, the statics hand
forces at the grip. I' is not a column: it has real kinks (the stow junction; the bow mass where the cam wrap
changes) where a tabulated derivative cannot meet a pointwise bound, and the slope of the I table is the exact
derivative of what the step interpolates.

## The step (THE_SCHEME, run2/specs/TOY-LEVER-REF.md)

`lever_step(P, state, h, target, scheme)`, at h = 50 us:
1. look-up at x (baseline) or at x + h v / 2 (half-step variant): I, I', Qc, Qf;
2. hand, if holding: the implicit spring-damper; clamped at 150 N at the grip (then an explicit constant force);
3. friction as a limit on the speed change: j = h Qf / (I den); |v_free| <= j gives v = 0 exactly;
4. x += h v_new (baseline) or h (v + v_new) / 2 (variant); stops are clamps (x at the stop, v = 0, arriving energy
   recorded): stow stop at the stowed angle, rear stop at the rear stop;
5. the catch is a before/after comparison: forward, the string reaches brace and leaves the hooks, the lever keeps
   its speed and the bow keeps its own kinetic energy (ledger `E_bow`; it rings at brace, which the shot sims own);
   backward, the hooks take the string up at rest with the generalised momentum kept (ledger `E_pick`);
6. a step that does not change x (h v below one float64 ulp of theta) sets v = 0;
7. ledger: E = 1/2 I v^2 + U against E0 + hand work - friction - stops - bow - pick-up. If a step would end with
   more energy than that budget (a first-order step can, where U is convex), its speed is scaled down to the budget
   and the difference is booked as the scheme's own loss (`E_num`). The scheme can lose energy, never create it.

The hand only applies a force. Released means K = 0. `simulate_lever` runs step-stamped events;
`run_frames(P, script, fps)` is the browser's frame loop (accumulator, whole substeps, the target ramped across
the substeps of a frame by their time, the drawn angle interpolated by the remainder; grabs and releases carry
their own time stamps, as pointer events do).

## What is not modelled

- The stops themselves (compliance, rebound, the load on the stop): clamps; the stow stop brings the lever to rest
  (assumed).
- Gravity and unloaded slot drag on the stow range (the statics give zero there).
- The carriage's own inertia force in the slot normals during fast motion (bounded in the handoff).
- The string's elasticity (measured against the shot model's elastic-string equations: the pack's `elastic_check`).
- The latch hand-over (TOY-LATCH-TAB).

## Results

The numbers for p2_sized are in `docs/handoffs/TOY-LEVER-REF.md` and in the pack's manifest (`t_step`,
`stability`, `no_self_lock`, `release_band`, `invariance`, `hand_vs_fall`, `elastic_check`, `inertias`).
