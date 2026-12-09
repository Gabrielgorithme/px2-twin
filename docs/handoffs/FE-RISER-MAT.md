# FE-RISER-MAT: the riser bodies in 7075-T6

**Plain summary (for Gabriel).** You said on 12-09, after the riser's dry-fire slot end came out at 344.7 MPa on
6061-T6: **"In this case I'll make it 7075"**. RiserLeft and RiserRight are now quoted in 7075-T6 (yield 503 MPa,
the value the repo already uses for the cam and the trigger). The retainers, both limb holders and the RiserClamp stay
6061-T6. The CAD still says 6061-T6: **7075-T6, Gabriel 12-09; CAD material to change at the next CAD pass.**

- **Nothing on the riser fails any more.** The slot end in a dry fire is 344.7 MPa against 503 MPa: margin **1.46**
  (it was 0.80 on 6061-T6). Even with the stiffness effect at its upper bound (below) it is 358.7 MPa, margin 1.40.
- **The stiffer metal barely moves the stresses.** 7075 is 4.1 % stiffer than 6061 (E 71.7 vs 68.9 GPa). The riser
  carries the whole limb load to the body on its own, so its stresses are set by the loads, not by its stiffness: they
  move between 0 and +4.1 % (bound), inside the ±5 % accuracy every quoted number already carries. No re-solve.
- **The test exemption you approved for the failing riser spot is removed**: every quoted solve is again below its
  limit (u < 1).
- The twin's riser fields (both sides, full draw and normal shot) now show u against 503 MPa; every other field is
  byte-identical.

## Riser-body spots, re-quoted (vM `simulated`, unchanged; allowable 7075-T6 Sy 503 MPa)

| Spot | Case | vM (MPa) | u / margin, 6061-T6 (276) | u / margin, 7075-T6 (503) | Worst case with E +4.1 % |
|---|---|---|---|---|---|
| RiserLeft#1 slot end (R1.5 window end, submodel 39b2262dad764fcf) | dry fire EA 300 | 344.7 | 1.249 / 0.80 (failed) | **0.685 / 1.46** | 358.7 MPa, margin 1.40 |
| RiserLeft#1 pocket window and web (9abccd86303280ac) | latched E40 | 26.0 | 0.094 / 10.6 | 0.052 / 19.3 | 27.1, 18.6 |
| RiserLeft#1 web between the retainer seats (187d6b9e4ad2e1cc) | 154 gr shot E40 | 31.0 | 0.112 / 8.9 | 0.062 / 16.2 | 32.3, 15.6 |
| RiserLeft#1 global dry fire (606b230d42945f75) | dry fire | 102.8 | held back, not quoted | held back, not quoted (u 0.204 recorded) | — |
| RiserLeft#1 rear corner check (a98333ef82ea54bc) | latched E40 | 984 | singular, not a stress | singular, not a stress (u 1.96 recorded, never quoted) | — |
| RiserRight#1 | latched, shot | mirror of RiserLeft (approximate) | as RiserLeft | as RiserLeft | — |

The only riser record with u > 1 is the rear-corner check, which is a sharp-corner singularity listed in
`not_converged` and never quoted (FE-RISER §4b); the test skips it as before.

## Stiffness effect (E 68.9 → 71.7 GPa on the riser bodies only)

- Ratio 71.7 / 68.9 = **1.0406** (+4.06 %); riser-body deflections drop by up to 3.9 %.
- **Bound on the stresses: 0 to +4.1 %.** In a linear model loaded by forces, scaling E of every part by the same
  factor changes no stress. Only the stiffness *ratio* between the 7075 riser and the fused 6061 parts changes, by
  4.06 %; a stress can move by at most that ratio (riser in parallel with a 6061 path at the same strain, it attracts
  4.06 % more load), and by 0 where the riser is in series (it carries the load alone).
- **The slot end is in series.** It sits between the limb pocket and the body seat; both supports (body seat, clamp
  seat) are on the riser itself, and the fused 6061 parts attach upstream (retainers y ≈ 70, rear holder x < −313),
  outside the submodel box (x −298..−266, y 10..36). Every newton from the limbs crosses the riser section at the
  slot end; the split between the two seats depends on the riser's own stiffness distribution, which a uniform E
  change on the riser does not alter. Expected change ≪ 4 %; bound +4.1 %.
- **Why not a re-solve.** The slot-end submodel is driven by the global displacements: re-solving it alone with
  E 71.7 would give exactly 344.7 × 1.0406 (homogeneous body, prescribed displacements), which is the bound, not new
  information. The honest re-solve is the global two-material assembly, which does not fit on the MSI (12 GB, and
  the fused assembly is one solid body, and `tools/fe` gives one material per body: a two-material run needs the parts kept as separate bodies with tied faces).
- **The 6061 parts' quoted spots do not depend on the riser's E at all**: the retainers, both limb holders and the
  RiserClamp were each solved alone, held on a rigid riser or loaded by the riser's seat reactions (resultants set by
  statics). Their numbers stand unchanged.
- **Inside FE-RISER's convergence band (±5 %): the existing solves are kept.**

## What changed

- `docs/fe/riser/run_fe_riser.py`: `ALLOW_7075 = 503`, `RISER_BODY_MATERIAL`, `is_riser_body`,
  `requote_riser_bodies` (stage `mat7075`, no solve, idempotent; it also runs before every `results.json` write, so a
  later stage cannot put the 6061 value back). `FAILING_SPOT_KEYS` removed. The solve case dicts keep
  `material="6061-T6"` and `allowable=276`: both are in the cache key, and changing them would re-solve the same
  stresses.
- `docs/fe/riser/results.json`: the five riser-body records get `u = peak_vm / 503`, `allowable_MPa 503`,
  `material` (the 7075-T6 line); the 6061-T6 value is kept as `u_6061`.
- `docs/fe/riser/register_fields.py` → `data/fe_fields/manifest.d/FE-RISER.json`: the four RiserLeft/RiserRight
  entries at 503 MPa with Gabriel's words; the other 27 entries unchanged.
- `python -m tools.fe export-all`: **4 exported** (RiserLeft and RiserRight, latched and shot; twin peaks 25.6 / 31.0
  MPa, u 0.051 / 0.062), second run **0 exported**. SHA-256 of every file under `data/fe_fields/` before and after:
  only the 8 riser `.json` / `.u.f16` files changed; every `.vm.f16` and every other field byte-identical.
- `tests/test_fe_riser.py`: the failing-spot exemption in
  `test_every_solve_in_equilibrium_and_quoted_peaks_converged` removed (acceptance line 3); it now also checks every
  riser-body record is quoted at 503. New `test_riser_bodies_7075_other_parts_6061` (riser entries 7075-T6 503,
  every other entry 6061-T6 276).
- `docs/handoffs/FE-RISER.md`: riser margins re-quoted in place, the 6061 values struck through (history kept).

## Decisions

1. **Re-quote, no re-solve.** The stiffness effect is bounded at +4.1 %, inside the 5 % two-density band, and the
   slot end is in series (expected ≪ 4 %). Alternatives: re-solve the submodel at E 71.7 (gives exactly the bound,
   344.7 × 1.0406, nothing learnt); re-solve the global two-material assembly (12 GB, not on the MSI, and the fused assembly
   is one body, so one material). Chosen: the bound, stated, with the worst-case margin 1.40.
2. **The solve case dicts keep 6061-T6 / 276.** Material and allowable are part of the `tools/fe` cache key;
   changing them would orphan the cached results the twin export reads and force re-solves of the same stresses.
   The 7075 allowable is applied after the solve (results records and manifest entries), with the solved E stated in
   the material line. Alternative: change the case dicts and re-solve everything (hours, same stresses within 4 %).
3. **Re-quote runs on every `results.json` write**, not only in its own stage, so a later re-record of a riser case
   cannot bring back u at 276 MPa.
4. **Exemption removed, rear-corner skip kept.** Nothing quoted fails; the rear-corner check (u 1.96 on 7075, a
   singularity, never quoted) keeps its existing skip, which was never the failing-spot exemption.
5. **The global dry-fire record stays held back** (Gabriel 12-09), its u re-quoted for consistency only.
