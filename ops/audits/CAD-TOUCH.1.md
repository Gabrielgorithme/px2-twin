# Audit CAD-TOUCH #1 — PASS-WITH-NOTES
Run 2, 2026-12-14T13:58:18+01:00, branch `run2/CAD-TOUCH`.

The latest change (session 4) fixes what made the merge fail, and nothing new blocks. Verdict: PASS-WITH-NOTES.

- **What session 4 changed:** the merge failed because `tools/drift.py` stopped with exit 3: two new CAD-TOUCH snapshot files had no entry in `data/cad_snapshots/classification.json`. Session 4 adds both, labelled "not read yet". I opened both files and their contents match what the new entries say.
- **Drift now:** it runs to the end and returns exit 1. That comes from DRIFT rows on the linkage angles and the crank pin (alpha_full_draw, crank_pin_stow_B and others). The branch touches none of the files drift reads them from (preset, snapshot reader or drift code); it changes only snapshots, cad_sync records, `docs/cad_touch`, the handoff and `animate.js`. So those rows were not caused by this branch; the merge failure was exit 3 alone.
- **Decision 15:** classifying the two files is the right call. Running drift with `--allow-stale` instead would also hide the next CAD pass nobody has classified, as the handoff says.
- **Read-only paths:** nothing changed under `run2/`, `CLAUDE.md`, `.gitattributes`, `ops/` or `docs/established/`.
- **Earlier notes:** the tip-mass figure now cites the cad_sync `tip_mass` recipe, so that note is closed. The p2_pick note still stands.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "p2_pick shot sim still not re-run (only p2_sized); acceptance asks for those sims re-run. Immaterial: same tip-mass change, effect below 0.02 % of bolt speed. Command is in the handoff.",
    "tools/drift.py now gets past the classification check but exits 1 on linkage DRIFT rows (alpha_full_draw, alpha_rear_stop, crank_pin_stow_B...). This branch does not touch their inputs (preset, snapshot reader, drift code), so they were not caused by it, but the orchestrator should not expect exit 0 from drift at merge.",
    "The CAD limb goes 1.32 mm into the TPU vs the lock's 0.85 mm, and the CAD crown preload shows 0. This is a drawing only and LIMB-CROWN still applies. Worth telling Gabriel. Take no limb curvature from the CAD limb's R65/R124 return arc."
  ],
  "summary": "Checked the session-4 change: the two new CAD-TOUCH snapshot entries in classification.json match the files' contents, drift no longer stops on exit 3 (its remaining exit 1 comes from linkage rows whose inputs this branch does not touch), and nothing read-only was changed. Earlier notes rechecked: tip mass now cites the cad_sync recipe; only p2_pick not re-run stays open, below 0.02 % of bolt speed. PASS-WITH-NOTES."
}
```
