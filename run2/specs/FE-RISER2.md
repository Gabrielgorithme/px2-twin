# Spec for FE-RISER2: the riser solves that waited for Winder

Added 2026-12-09 21:15 by the coordinator. Gabriel lent Winder back until 12-10 10:30.
- The runner uses Winder until **12-10 10:00**; after that solves run on this PC.
- A Winder solve still running at 10:20 is stopped and re-run here (`fe_cache/_winder_queue/winder_away.json`).
- **Submit the big solves first, and make sure each finishes before 10:00.** On this PC the whole-riser solve took 13 GB and
  was stopped (12-09 07:04). It cannot run here; the 3 GB per-script rule holds.

## What is left from FE-RISER (`docs/handoffs/FE-RISER.md`)
1. **The whole-riser dry-fire solve (EA 300) did not converge** and was held back until Winder (Gabriel's 12-09
   call). There is no dry-fire riser field on either side.
   - Converge it on Winder: the support model corner, record `606b230d42945f75`.
   - Quote the dry-fire spots at 7075-T6, Sy 503 (FE-RISER-MAT).
   - Give the twin a dry-fire riser field for RiserLeft. RiserRight gets it by the same mirror rule if (2) shows
     the mirror holds.
2. **RiserRight's own solve** (full draw and normal shot, `riser_right_case`, right assembly STEP):
   - Today its twin fields are RiserLeft's, mirrored and tagged *approximate*. The assumption is that the right limbs
     load like the left ones.
   - Solve it on Winder and compare it with the mirrored fields: peak and location, field difference at the
     coinciding points.
   - If they agree within the twin check (5 %), drop the *approximate* tag. Otherwise use the solved fields.
3. **RiserClamp's twin fields** are held back: the peak sits on the central groove's small fillet, and the twin reads
   7–13 % low there.
   - Only if Winder time is left, refine the twin's sampling or the FE mapping so the twin check passes.
   - Never loosen the 5 % check.

## Rules
- Use `tools/fe` (CalculiX on Winder) and `docs/fe/CALCULIX.md`.
- Register the studies in `data/fe_fields/manifest.d/FE-RISER2.json`.
- Batch the cases and never relaunch a cached solve.
- Follow DESIGN_LOCK §5's riser exemption (12-09) and FE-RISER-MAT's 7075 re-quote.
- No resize (Gabriel 12-08). Report fails at Sy 503 plainly.

## Acceptance
- The dry-fire riser solve converged (two densities) or reported plainly with its residual, plus the dry-fire spots
  at Sy 503.
- RiserRight solved: mirror agreement by number, and the *approximate* tag dropped or replaced by the solved fields.
- `tests/test_fe_riser.py` passes.
- `docs/handoffs/FE-RISER2.md` with `## Decisions`.
