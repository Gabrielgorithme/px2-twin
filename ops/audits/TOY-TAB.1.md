# Audit TOY-TAB #1 — PASS-WITH-NOTES
Run 2, 2026-12-15T03:20:40+01:00, branch `run2/TOY-TAB`.

The audit is finished: the branch passes, with three minor notes. Nothing I found would produce a wrong part, a wrong number or an unsafe mechanism.

**What I checked:**
- **Read-only files:** nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` changed. No existing sim, check or test changed either; the branch only adds new files and one new endpoint in `server.py`.
- **New return-stroke solve:** `return_stroke.solve_point_sense` uses the same equations as the existing `_solve_point`, with friction multiplied by +1, −1 or 0. Friction opposes the motion in each direction, so it adds to the hand force when pulling and helps hold the lever when it comes back.
- **Energy balance (my own check, p2_sized):** from rear stop to catch, the string does 16.8297 J of work on the carriage. The limbs' energy changes by 16.8298 J, and the frictionless hand work is 16.8294 J. On p2_pick all three agree at 17.826 J.
- **Virtual work:** the frictionless hand force matches string force × d(rear-pin x)/d(lever angle) ÷ grip radius to within 0.007 N. Pulling ≥ frictionless ≥ returning holds at every node. The returning force is never less than 0.534 of the pulling one, so the lever never locks on the way back.
- **Interpolation error at fresh points:** the builder measured the error at the midpoints between table nodes. I solved draw_force and the statics again at 32 different points, a quarter and three quarters of the way between nodes, including the brace gap and the over-travel. The largest errors were 0.0037 N on string force (bound 0.399), 0.0002 J on limb energy and 0.007 N on hand force (bound 0.1). All are 1–7 % of their bounds, which confirms the 0.5 mm spacing is fine enough.
- **Recorded facts:** 88.41 N pulling, 72.42 N frictionless (its peak is at draw 117.7 mm rather than 116), 56.87 N returning, and a worst error of 0.40 of the bound (stow lever angle/joint). All of these are in the cached packs.
- **Tests:** the tests are real checks. The coarse-table test does get a refusal, and the endpoint answers 409.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "manifest.bake_s in the cached p2_sized pack reads 0.02 s because solve_cocking was memo-hit from the tests in the same process; the real bake time (13 s) is only in the handoff. Measure bake_s around the uncached solve or store t_draw_force_s separately.",
    "The pack cache file name holds the build key and TOY_PACK_VERSION only: a later change to toy_pack.py code (columns, peak rule) without a version bump would keep serving the old cached pack. Bump TOY_PACK_VERSION on any bake change, or hash the module into the key.",
    "Some constant stow columns have no unit floor (J, MPa, %), so their bound is 0 and they pass only because the measured error is exactly 0. That is correct today but fragile if the brace state ever gets interpolated; a floor (e.g. the 0.1 % of the hooks peak) would be safer."
  ],
  "summary": "Read the diff, spec and handoff; independently checked energy conservation (string work = limb energy change = frictionless hand work to 3e-4 J on p2_sized and p2_pick), virtual work (0.007 N), the friction bracket, and T-grid at 32 fresh quarter/three-quarter points including the brace gap and over-travel (errors 1-7 % of bound). Recorded numbers match the cached packs, return_stroke reproduces _solve_point's equations, nothing protected or existing changed: PASS-WITH-NOTES."
}
```
