# FE-RISER2: the riser solves that waited for Winder (sessions 1-3)

**Plain summary (for Gabriel).** Every number is `simulated` (CalculiX on Winder) unless marked. Loads, supports and
the fused-assembly model are FE-RISER's, unchanged (`docs/handoffs/FE-RISER.md` §2-3). Riser bodies quoted at
7075-T6, Sy 503 MPa (FE-RISER-MAT, Gabriel 12-09).

- **The whole-riser dry fire now converges.** Peak **346.7 MPa** at the R1.5 end of the lightening window nearest
  the body seat, (-285.59, 24.22, 26.03), **+0.4 %** from local h 0.3 to 0.15 mm (two densities, 488k → 493k nodes,
  PARDISO, 12.56 GB on Winder). On 7075-T6: **u 0.689, margin 1.45** (with FE-RISER-MAT's +4.1 % stiffness bound:
  360.9 MPa, margin 1.39). It does not yield.
- **It confirms the submodel.** FE-RISER session 4 read the same corner on a submodel driven by the old,
  unconverged global solve: 344.7 MPa. The converged whole riser gives 346.7 MPa (+0.6 %). The slot-end answer
  stands; the 344.7 row in FE-RISER's spot table is the submodel, this one is the whole riser.
- **The twin has a dry-fire riser field now**, RiserLeft and (mirrored, see below) RiserRight: twin peak 339.5 MPa
  vs FE 346.7 MPa (-2.1 %), 187 coinciding points, peak vertex within one element. Registered in
  `data/fe_fields/manifest.d/FE-RISER2.json`.
- Every other spot the whole dry-fire riser reads above the slot end sits on a support-model edge already masked
  in the field: the singular rear corner next to the RearLimbHolder's butt lip (524 MPa, FE-RISER §4b, +42 % per
  mesh halving) and the corner of the bonded body-seat face (892 MPa at a vertex). Neither is a stress.
- **The riser clamp holds the converged dry-fire seat load easily** (session 2): 2406 N per side (was 2390 N),
  clamp peak **43.0 MPa** (was 42.9), u 0.156 of 276 MPa, **margin 6.43** on 6061-T6, +1.0 % from local h 0.188 to
  0.094 mm (key 039cefc0597ad924, 3 passes, 1.9 GB). Field still held back (FE-RISER decision 19).
- **RiserRight solved on Winder (session 2).** Full draw (latched, 7c3070cfe0b150e9): converged -4.9 %
  (h 0.525 -> 0.263 mm), peak **25.9 MPa** vs the mirrored RiserLeft 26.0 MPa (-0.4 %), twin +1.3 %, reactions
  within 2 %, the singular rear corner 374.6 vs 369.0 MPa (masked). Vertex by vertex the mirror does *not* pass the
  frozen 5 % rule: p95 difference 3.8 % of the peak but max 12.3 MPa (48 % of a 26 MPa peak) on 62 vertices around
  the flange ring (-270, -70) and the bonded body-seat corner (-306, -17), steep-gradient support-model spots.
  So RiserRight's latched field is now its own solve (moved to `manifest.d/FE-RISER2.json`, no approximate tag).
- **RiserRight shot solved and converged (session 3, 4154930fc8d03446).** The first shot solve (3beeac592c37e423)
  peaked at 41.9 MPa in a gap of the 30-deg flange-ring mask (+22.8 %, not converged); with the dense 10-deg ring
  mask of the dry fire (`riser_flange_ring_dense`) it converges: peak **31.1 MPa** at (-267.53, -63.39, 23.16),
  +1.0 % from local h 0.37 to 0.185 mm (3 passes, 460k nodes, 11.75 GB), vs the mirrored RiserLeft shot 31.0 MPa
  (**+0.3 %**, 0.045 mm apart), twin +0.3 %, u 0.062 of Sy 503. Vertex by vertex the mirror fails the frozen 5 %
  rule again (p95 4.0 %, max 33.7 % of the peak at support-model spots), so the shot is now its own solved field
  too (`manifest.d/FE-RISER2.json`, no approximate tag). The unmasked 475.8 MPa at (-342.29, -57.19, 28.64) is the
  mirror of the singular rear corner (masked, FE-RISER §4b).
- **RiserRight dry fire:** see `## Next steps` (own solve launched in session 3).
  Every RiserRight stress in latched and shot is under 7 % of Sy 503 at the governing spot; nothing there is near a
  limit.

## Dry-fire spots at Sy 503 MPa (7075-T6 riser body)

| Spot | Model | vM (MPa) | Two-density | u / margin (503) | Note |
|---|---|---|---|---|---|
| RiserLeft#1, R1.5 end of the window nearest the body seat (-285.59, 24.22, 26.03) | whole fused riser, 508ec309ab445a78 | **346.7** | +0.4 % (h 0.3 → 0.15) | **0.689 / 1.45** | governing riser spot in a dry fire; +4.1 % E bound: 360.9, margin 1.39 |
| same corner | submodel 39b2262dad764fcf (FE-RISER s4) | 344.7 | -0.3 % | 0.685 / 1.46 | driven by the old global 606b230d42945f75; agrees within 0.6 % |
| riser rear end, R≈1.8 slot-face corner (-342.39, 57.48, 18.27) | 508ec309ab445a78, outside peak_in | 524.4 | — | not quoted | singular (FE-RISER §4b, 369 → 984 MPa per halving), masked in the field |
| corner of the bonded body-seat face (-306.08, 17.65, 23.0) | field vertex | 892 | — | not quoted | end of a face held bonded to a rigid body: support-model edge, masked |

Seat reactions (dry fire, per side): body seat 2400 N, clamp seat 2406 N (the old unconverged record: 2390 N);
applied 3790 N, equilibrium 0.00 %.

## What changed

- `docs/fe/riser/run_fe_riser.py`: `riser_dry_case` and `riser_right_case` use ccx's iterative Cholesky only for
  local solves (`PX2_FE_WHERE=local`); on Winder the default PARDISO, like every other riser solve.
- `docs/fe/riser/results.json`: `riser_RiserLeftAsm_dry_fire_EA300_E40` is now 508ec309ab445a78 (converged,
  `replaces` 606b230d42945f75, kept in the cache: the slot-end submodel's cut faces were driven by it).
- `docs/fe/riser/register_fields.py`: dry-fire RiserLeft field (mask: the dense flange ring, the rear corners,
  the model edges) and its mirror on RiserRight go to `manifest.d/FE-RISER2.json`; the RiserRight entries keep
  the *approximate* tag until `docs/fe/riser/right_vs_mirror.json` shows every solved state agrees within 5 %,
  then the tag is dropped and the check is recorded (`mirror_check`), else the solved fields are registered. It
  keeps the `display_mesh_note` FE-EXPORT edited by hand in FE-RISER.json (regenerated file byte-identical).
- `docs/fe/riser/compare_right.py`: RiserRight solve vs mirrored field, vertex by vertex (peak, location, max
  difference over the unmasked vertices), into `right_vs_mirror.json`.
- `tests/test_fe_riser.py`: the RiserRight test accepts the tag dropped only with a passing comparison (acceptance
  line 2 authorises it); new tests for the dry-fire record and FE-RISER2.json fields, and this handoff.

## Decisions

10. **(Session 3) RiserRight shot and dry fire mask the flange ring densely; latched keeps its 30-deg mask.** The
    shot peak sat in a gap of the 30-deg chain, exactly as the left dry fire did; the dense ring is the fix FE-RISER2
    already used there. Latched converged with the 30-deg chain, so it keeps its solved key (7c3070cfe0b150e9).
    `compare_right.py` and the own-solve twin entries use each solved case's own mask. Alternative: dense ring for
    every state (re-solves latched for nothing).
11. **(Session 3) `compare_right.py` keeps a state already compared with the same solve key.** Once a failing state
    registers its own solve, the twin field is that solve: re-comparing would compare it with itself and "agree".
12. **(Session 3) RiserRight shot registered from its own solve** (frozen vertex rule fails, peaks agree within
    0.3 %), same as decision 7.

7. **(Session 2) The strict vertex rule stands; RiserRight latched uses its own solved field.** The peaks agree
   (-0.4 %), but 62 vertices near the flange ring and the bonded seat corner differ by up to 48 % of the peak.
   Alternatives: widen the masks or loosen the rule until the mirror passes (that redefines a frozen check), or keep
   the mirror tagged (throws away a converged solve). Registering the solve disturbs nothing else.
8. **(Session 2) The unconverged RiserRight shot record is left out of `results.json`** and the shot keeps the
   tagged mirror until a re-solve with the dense flange-ring balls. Alternative: record it (two tests fail on an
   unconverged record) or quote 41.9 MPa (a ring-edge value, not a converged stress). Superseded by decision 12 (session 3: the re-solve converged).
9. **(Session 2) `tools/fe/ccx.py` retries the Winder heartbeat read for ~5 s.** One colliding read made the client
   drop a request the runner had already taken (the pass solved on Winder for nobody). Alternative: leave it (each
   whole-riser pass risks being solved twice).

13. **(Session 5) `PX2_FE_TIMEOUT` raises the riser client's wait; the session ran past its 90-min budget.** The
    client waits `timeout_s + 120 s` from submission, queue included: pass 1 came back at 05:03:32, 11 s after the
    client gave up (3720 s, 04:01-05:03, behind FE-MOVE2's 4002 s s83 draw). The timeout is not part of the case, so the
    key (b79bbefd629a3999, this worktree's path in the STEP name; d77bae93db29836a was the same case from w2) is
    unchanged. Session 5 first meant to stay past its budget while the solve moved (passes do not resume), but by 05:15
    FE-MOVE2 had queued a convergence solve and a second s83 draw (~67 min) behind pass 1, so pass 2 could not start
    before ~07:30, past the session's 180-min ceiling: it released its request at 05:16 instead of holding Winder for a
    pass nobody would use. Alternatives: edit `tools/fe` to reuse a finished .frd (shared tool, more risk than a 5-min
    re-solve), solve locally (12.6 GB, over the 3 GB cap). **The three passes need about 15 min of an otherwise idle
    Winder; they cannot be fitted between FE-MOVE2's 55-67 min solves in a 90-min session.**

1. **PARDISO on Winder, iterative Cholesky only locally.** The iterative solver was FE-RISER's way to fit the MSI;
   on Winder the direct solver is faster and is what the latched and shot riser solves used, so the dry fire and
   RiserRight are solved the same way. Alternative: keep the iterative key (also on Winder: slower, a different
   solver from the solves it is compared with).
2. **The converged whole riser replaces the held-back global record; the submodel row stays.** Both are listed;
   the whole riser is the governing number (346.7, the higher). Alternative: re-drive the submodel from the new
   global (the 0.6 % gap is inside the convergence band; no new information).
3. **Dry-fire riser fields baked (`mode: none`)**, like the shot: the bending pair and the 1.9 kN butt push do not
   scale together (FE-RISER decision 1).
4. **RiserRight's dry-fire field is the RiserLeft one mirrored**, under the same rule as its latched and shot fields
   (Gabriel 12-09 "Riser mirrored"; tagged approximate until the RiserRight comparison passes). Alternative: a
   RiserRight dry-fire solve (another ~35 min of Winder); only worth it if the latched/shot comparison fails.
5. **New fields in `FE-RISER2.json`, existing entries stay in `FE-RISER.json`** (one script writes both), so no
   (part, load_case) is registered twice. Alternative: move every riser entry to the new file (a large diff of
   unchanged entries).
6. **Order on Winder: the big dry fire first, then the clamp (minutes), then RiserRight.** Winder is shared by
   several agents; the RiserRight pair (about 30 min each, three passes at 12 GB) did not fit this session after
   the queue, so it goes to the next session rather than being killed half-way on Winder.

## Next steps

Session 5 (04:00-): queue had no request for d77bae93; FE-MOVE2's s83 (03:52) ran 4002 s. The first submit (04:01,
default 3600 s) timed out in the queue at 05:03:21; Winder finished that pass 1 at 05:03:32 (264 s, 13.2 GB) for nobody.
Re-submitted 05:05 as `PX2_FE_TIMEOUT=10800 python -u docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40
> scratch/right_dry.log 2>&1` (key **b79bbefd629a3999**), queued behind FE-MOVE2's s38 draw (started 05:03) and one
FE-MOVE2 convergence solve. By 05:15 FE-MOVE2 had also queued `femove2_conv_s83_h0p5_fh0p25` and a second
`femove2_ss4_s83_draw` behind it, which put pass 2 after ~07:30, past this session's ceiling. At 05:16 session 5
stopped its client (PID 1712) and moved its request `req_1796875541726_1712_f6ea6634.json` to `_winder_queue/_archive/`.
No RiserRight dry-fire result exists yet (`b79bbefd629a3999/progress.json` shows a dead pid: stale).

**Next session:** start only when the Winder queue (`C:/PX2work/fe_cache/_winder_queue/req_*`) is empty or holds
short jobs, i.e. once FE-MOVE2's big solves are done (best: the coordinator gives this task Winder's next idle stretch
of ~25 min). Check there is no `req_*` with `b79bbefd629a3999` in it, then run in the background
`PX2_FE_TIMEOUT=10800 python -u docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40 > scratch/right_dry.log 2>&1`
(about 1 min meshing, then 3 passes of ~265 s CalculiX each, 13.2 GB on Winder). The client now waits up to 3 h in the
queue, so a long queue no longer kills it; it only needs a session that lives until the third pass is back. Then the
post steps below.

Session 4 (03:05-04:35): Winder queue only, no new result. Session 3's client was gone but its request
(`req_1796865827510_23752_*`) was still in `C:/PX2work/fe_cache/_winder_queue`: the runner would have solved it for
nobody, so session 4 moved it to `_winder_queue/_archive/` and re-asked the same command (client PID 15788, request
`req_1796868513785_15788_70c31c46`, queued 03:08). Ahead of it were three FE-MOVE2 solves of about 3.3M nodes
(femove2 s38 draw took 3304 s, 02:23-03:18; then s107 latch, s83 draw, and a second s38 draw request from 02:41).
s107 took 2068 s (03:18-03:52); s83 started 03:52. The RiserRight dry fire could not start before roughly
04:30-04:50, with no room left for three passes, so at 04:00 session 4 stopped its own client (PIDs 21716/15788)
and moved its request to `_winder_queue/_archive/` (a client that has stopped leaves its request behind, and the
runner would solve it for nobody). By then the second s38 request had been withdrawn: once s83 is done the queue
is empty.

**Next session, first thing:** check that no `req_*` for `d77bae93db29836a` is still in
`C:/PX2work/fe_cache/_winder_queue` (also check `progress.json`: a `pid` that is no longer running is stale), then run
`python -u docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40 > scratch/right_dry.log 2>&1` in the
background. It meshes in about 4 min, then 3 passes of about 5 min each on a free Winder (pass 1: 287 s of
CalculiX). Watch for `solve start|done` in `C:/PX2work/run2_state/winder_runner.log`. `python -m tools.fe winder`
prints "unreachable" whenever the runner is busy with a long solve (the ping waits in the queue for 30 s and times
out). Read the heartbeat `winder_ok` in `_winder_queue/runner_alive.json` instead. After the solve: the steps below.

Session 3 (committed): RiserRight shot re-solved with the dense flange-ring mask, converged (4154930fc8d03446,
31.1 MPa, +1.0 %), compared (fails the vertex rule like latched) and registered as its own field; export-all run
twice (1 then 0 exported); targeted tests 17 pass. Latched and shot of RiserRight are now solved fields with no
approximate tag. Only the RiserRight **dry fire** is still the tagged mirror.
Left:
- RiserRight dry fire own solve: `riser_right_case(dry_fire_EA300_E40)` now carries the mirrored slot-end balls
  (refine h 0.3, peak_in, h_peak 0.15) and the dense ring mask; cache key **d77bae93db29836a**. Session 3 launched
  `python docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40` (pass 1 back at 02:22, pass 2 sent to
  Winder 02:23). Pass 2 had not come back after 41 min (pass 1: 287 s of CalculiX; the runner heartbeat was fresh
  and no request was left in the queue, so it was probably queued behind another agent's job). Session 3 stopped its
  client at 03:05 at the end of its budget: passes do not resume, so the next session solves from pass 1 again (about
  25-35 min if Winder is free; Winder is back only until 12-10 10:00). Re-ask the same command: `tools/fe` returns the cached result or resumes; never launch it twice
  while one is running (check `C:/PX2work/fe_cache/d77bae93db29836a/progress.json`). Then
  `python docs/fe/riser/compare_right.py` (keeps latched and shot, compares dry fire),
  `python docs/fe/riser/register_fields.py`, `python -m tools.fe export-all` twice, targeted tests. If the mirror
  fails the vertex rule (likely: latched and shot both did) the dry fire becomes its own field and the approximate
  tag is gone from RiserRight entirely. Quote the RiserRight slot-end peak at Sy 503 next to the left 346.7 MPa.

### Session 1 notes

Done in session 1 (committed): the converged whole-riser dry fire (508ec309ab445a78) recorded and quoted at Sy 503,
its RiserLeft field and the RiserRight mirror registered in `manifest.d/FE-RISER2.json` and exported (`export-all`:
2 exported). The code for the rest is in place and tested.

Left (Winder until 12-10 10:00; each whole-riser solve is 12.6 GB and about 30 min on Winder, it cannot run on the
MSI):
1. ~~RiserClamp dry fire~~: done in session 2 (039cefc0597ad924, 43.0 MPa, margin 6.43, +1.0 %); every targeted
   test passes.
2. **RiserRight's own solves**: `python docs/fe/riser/run_fe_riser.py --stage s3:right:latched_E40,shot_154gr_E40`
   (cache keys 7c3070cfe0b150e9 latched, 3beeac592c37e423 shot; PARDISO on Winder, nothing cached yet). Then
   `python docs/fe/riser/compare_right.py` (writes `right_vs_mirror.json`), then
   `python docs/fe/riser/register_fields.py` and `python -m tools.fe export-all` twice (second run 0 exported).
   If both states agree within 5 % the approximate tag is dropped on all three RiserRight entries (the mirror
   holds); otherwise the solved latched/shot fields replace the mirrors (dry fire stays the tagged mirror, or solve
   `riser_right_case(dry_fire_EA300_E40)` too, key 543db0569681a238, after adding the slot balls of
   `riser_dry_case`).
3. Targeted tests: `python -m pytest tests/test_line_endings.py tests/test_fe_riser.py`.
