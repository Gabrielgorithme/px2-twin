# FE-RISER2: the riser solves that waited for Winder (sessions 1-6, handed in)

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
- **RiserRight dry fire stays the mirrored RiserLeft field, tagged approximate** (coordinator 05:20, decision 14).
  Its own solve (key b79bbefd629a3999, ~15 min of Winder) is the first of the Next steps. The mirror is justified by
  the two RiserRight states solved on their own: governing peaks agree within **-0.4 %** (latched, 25.9 vs 26.0 MPa,
  2.0 mm apart) and **+0.3 %** (shot, 31.1 vs 31.0 MPa, 0.045 mm apart); p95 vertex difference 3.8 % and 4.0 % of
  the peak; the vertex maxima (48 % and 34 % of the peak) sit only at support-model spots (flange ring, bonded seat
  corner), not at the slot end that governs the dry fire. So RiserRight's dry-fire slot end is quoted as the
  mirror of RiserLeft's: **346.7 MPa, margin 1.45 at Sy 503** (`simulated` on RiserLeft, mirrored to RiserRight).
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

14. **(Session 6) Hand in with RiserRight's dry fire as the tagged mirror** (coordinator 05:20 under DESIGN_LOCK
    section 0, acceptance narrowed). The whole-riser dry fire is solved and converged, RiserRight latched and shot are
    their own solved fields, and their peak agreement (-0.4 %, +0.3 %) carries the mirror for the dry fire. Not queued
    behind FE-MOVE2's ~2 h of solves. The `PX2_FE_TIMEOUT` override (decision 13) stays in the riser client; the
    `tools/fe` default wait is unchanged. Alternative: hold the session for the solve (past its ceiling, see 13).

## Next steps

1. **RiserRight dry fire own solve, in the next Winder window** (key **b79bbefd629a3999**, ~1 min meshing, then
   3 passes of ~265 s CalculiX, 13.2 GB on Winder; cannot run on the MSI). First check that
   `C:/PX2work/fe_cache/_winder_queue/req_*` holds no request with that key (none at 05:20 on 12-10; a `pid` in
   `C:/PX2work/fe_cache/b79bbefd629a3999/progress.json` that is no longer running is stale). Then, in the background:
   `PX2_FE_TIMEOUT=10800 python -u docs/fe/riser/run_fe_riser.py --stage s3:right:dry_fire_EA300_E40 > scratch/right_dry.log 2>&1`
   (the override lets the client wait up to 3 h in the queue). Never launch it twice while one runs.
2. Then `python docs/fe/riser/compare_right.py` (keeps latched and shot, compares the dry fire),
   `python docs/fe/riser/register_fields.py` (registers the solved field if the vertex rule fails, as for latched and
   shot, which drops the last *approximate* tag on RiserRight), `python -m tools.fe export-all` twice (second run
   0 exported), and `python -m pytest tests/test_line_endings.py tests/test_fe_riser.py`. Quote the RiserRight
   slot-end peak at Sy 503 next to RiserLeft's 346.7 MPa.

Session history: sessions 3-5 each queued this solve and released it behind FE-MOVE2's 55-67 min solves (one pass 1
finished on Winder for nobody after the client's 3720 s wait ran out: decision 13). Every stopped client's request
went to `_winder_queue/_archive/`. Older detail is in this file's git history (`git log -p docs/handoffs/FE-RISER2.md`).
