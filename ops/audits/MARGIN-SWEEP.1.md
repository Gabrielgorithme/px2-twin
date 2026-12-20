# Audit MARGIN-SWEEP #1 — PASS-WITH-NOTES
Run 2, 2026-12-20T06:16:52+01:00, branch `run2/MARGIN-SWEEP`.

The MARGIN-SWEEP branch passes with notes. The numbers the builder wants recorded check out against their sources and against my own twin run. The branch only adds files under `docs/`, the CAD was left untouched, and none of the problems I found changes a verdict, a class or a fix.

- **Files changed:** 8, all under `docs/margin_sweep`, `docs/cards` and `docs/handoffs`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`.
- **Loads (independent check):** I re-ran the twin myself (p2_sized, 190 gr). It gives Ts 1348.74 N, Tp 615.49 N and axle 1728.57 N, the same as the builder. In the model code, the axle figure is the force the cam puts on its pin, which is the load on the bearing.
  - Bearing: SKF 1728.6 / 1730 = u 0.999; Koyo 1728.6 / 1950 = u 0.886.
- **Cam:** FE-1212's final trial 13 table has the floor-end R0.2 step at 352.9 MPa, converged within +0.4 %.
  - Scaled to today's load: 352.9 × 0.9606 / 358.9 = u 0.945. Scaling by the cable ratio rather than the lower primary-string ratio (0.944) is the conservative choice.
  - The H1 root R0.5 at 334.3 MPa gives u 0.895. So the "superseded" fact is right: bolt_190 F1's 352.8 MPa is the floor-end value, not the H1 root.
  - The "about u 0.64 after" figure is labelled an estimate and comes from the 557 → 376 MPa drop in FE-1212 (ratio 0.675).
- **CAD:** I hashed LeftCam, 25mm Limb, Sear and SearSpring in OneDrive; all match the hashes the report gives. The LeftCam re-read gives 17.5357 g and 6240.447 mm³, which is trial 13.
  - No SolidWorks edit was made, so rebuild, mates and backup zip don't apply.
- **Card:** it shows both fixes before and after, with the margins and labels written on it.
- **CHEAP classification:** I agree there is no CHEAP fix. The cam fix touches the string track, the bearing is a bought part, the sear rows belong to SEAR-MARGIN and the limbs would cost stored energy. An empty `proposed_tasks.json` is consistent with that.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "REPORT row 1 (limbs) shows 'u now' 0.992 (0.764 %), but LIMB-TWIN's own latched table and line 15 say 0.764 % was the 12-09 rigid-clamp value and today's full-draw strain is 0.7366 % (u 0.957). The row should show 0.957, with 0.992 named as older. The difference is under 5 % and the row stays at u >= 0.90 as a design point.",
    "REPORT row 2 (limb root crown) gives the worst case as -0.695 % (u 0.903), but LIMB-CROWN2 also has -0.717 % at the rear stop (u 0.931). Name the rear-stop number or say why it is left out. The class does not change.",
    "scratch/ms/run_twin.py and inv.py are not committed. I reproduced the twin loads exactly (Ts 1348.74, Tp 615.49, axle 1728.57 N), but a short committed script would make the inventory claim repeatable.",
    "Bearing: as the card says, neither HK0608 meets Schaeffler's C0 >= 3 x load (Koyo gives 2.66). The Koyo swap only moves u from 1.00 to 0.89; the CuSn8 fallback (P32) could be named on the card as a further option."
  ],
  "summary": "Re-ran the twin at 190 gr (Ts/Tp/axle match the report to 0.1 N), checked the cam numbers against FE-1212's final trial 13 table (u 0.945 floor end, 0.895 H1 root, scaling conservative), hashed the current CAD parts against the report, and checked the card, the empty proposed_tasks and the protected paths. All recorded facts hold; the only issues are a superseded limb strain shown as current and a limb rear-stop case left out, neither of which changes a class or fix: PASS-WITH-NOTES."
}
```
