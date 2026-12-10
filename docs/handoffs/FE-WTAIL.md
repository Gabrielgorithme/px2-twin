# FE-WTAIL: Winder's last hours (12-10, until 10:00)

All numbers are `simulated` (CalculiX on Winder) unless marked. Limits, checks and CAD unchanged.

## 1. RiserRight dry fire, its own solve (done, 07:54-08:17)

Key **a5dae517d31dbcd2** (decision 1), 3 passes, 739.5 s in CalculiX, 1,586 s in all, 12.30 GB peak on Winder.

| Spot | Model | vM (MPa) | Two-density | u / margin at Sy 503 |
|---|---|---|---|---|
| RiserLeft#1, R1.5 window end (-285.59, 24.22, 26.03) | 508ec309ab445a78 (FE-RISER2) | 346.7 | +0.4 % | 0.689 / 1.45 |
| RiserRight#1, same corner (-285.56, -24.38, 26.03) | a5dae517d31dbcd2 (this task) | **347.3** | **+0.0 %** (h 0.3 → 0.15) | **0.690 / 1.45** |
| RiserRight#1, +4.1 % E bound (FE-RISER-MAT) | same | 361.5 | | 0.719 / 1.39 |

Mirror comparison (`docs/fe/riser/right_vs_mirror.json`, `dry_fire_EA300_E40`): FE peak **+0.17 %**, peak spots
**0.064 mm** apart (element 0.167 mm), twin peak -0.28 % (338.6 vs 339.5 MPa), p95 vertex difference **0.88 %** of the
peak over 6,057 unmasked vertices. The frozen vertex rule (every vertex within 5 % of the peak) fails on **7
vertices**, all on the edges of the faces modelled as bonded: body-seat edge (-305.73, -15.38, 23.06) 175.8 vs 335.2
MPa (47 % of the peak), its neighbours 38 %, 35 %, 15 %; clamp-seat edge (-243.85, -18.15, 27.0) 209.9 vs 228.1 MPa
(5.4 %); nearest one 22.3 mm from the slot end. Seat reactions 2423 / 2454 N vs RiserLeft's 2400 / 2406 N; equilibrium
0.00 %. The unmasked 557.1 MPa at (-342.39, -57.58, 18.27) is the singular rear corner (RiserLeft 524.4 MPa,
FE-RISER §4b), masked in the field.

So, as for latched and shot, `register_fields.py` registers the dry fire from its own solve
(`manifest.d/FE-RISER2.json`), and **no RiserRight field carries the approximate tag any more**. `export-all`: 1
exported, then 0. `docs/handoffs/FE-RISER2.md` updated in place (summary, spot table, Next steps: none).

## 2. FE-MOVE2's frame-83 and convergence rows (already done, nothing changed)

FE-MOVE2 continuation 6 filled them before this task started, and that was merged and audited (commits 87e30a70,
106607ca; `docs/established/FE-MOVE2.md`): frame 83 on `dd773fbd7626445a` passes (far field 0.0211 vs 0.03, governing
peak +2.40 % vs 5 %), front-hole convergence from the cached pair `f69554c6311862dc` (du <= 0.0025), label stays
approximate. `be26a6588f043041` (h 0.125) failed on Winder with a CalculiX allocation error at 06:05; it is not
re-queued (FE-MOVE2 decision 17). Nothing to fill; `docs/handoffs/FE-MOVE2.md` is left as it is.

## Decisions

1. **Solved under key a5dae517d31dbcd2, not the handoff's b79bbefd629a3999.** The case dicts differ only by
   `geometry.step`, the worktree path of the same `RiserRight_assembly.step` (`wt2\w1` vs `wt2\w3`); the cache key
   hashes that path, so the old key could not be reused from this worktree. b79bbefd's own folder had no result
   (pid 1712 dead since 05:05, an orphaned pass `.frd` but no `result.json` or `fields.npz`), so nothing was solved twice. Alternative: hand-copy the result under
   the old key: rejected, it would fake a cache hit.
2. **The own solve is registered, not the mirror with a `mirror_check`.** The rule FE-RISER2 froze (register the
   solved field when the vertex rule fails) applies unchanged: the mirror agrees at the governing spot (+0.17 %) but
   7 support-edge vertices differ by more than 5 %. Registering the solve disturbs nothing else and is the more exact
   field. No rule or threshold edited.
3. **FE-MOVE2 item reported as already done, not redone.** The spec assumed the rows were pending; the merged
   handoff shows them filled. Re-running `move2.py finish` would only rewrite the same rows.

## Next steps

None. Nothing of this task is queued on Winder (`_winder_queue` has no `req_*` from it).
