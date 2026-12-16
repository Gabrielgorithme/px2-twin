# Audit TOY-SHOT-REF #1 — PASS-WITH-NOTES
Run 2, 2026-12-16T04:12:00+01:00, branch `run2/TOY-SHOT-REF`.

I found no blockers, so the verdict is **PASS-WITH-NOTES**.

**What I checked**
- **Diff:** the branch changes four files: the new `toy_shot_pack.py`, its test, the handoff, and the `part=shot` route plus a shutdown hook in `server.py`. Nothing changed under `px2_twin/sims`, `run2/`, `ops/`, `tests/`, `CLAUDE.md` or `.gitattributes`. No existing test was weakened.
- **The sim's own output:** the code calls the same `simulate(...)` that `rerun_shot` calls. The ring-down history comes from `ringdown.ringdown`, unchanged, run through a copy of its globals that keeps the `simulate_losses` result. No module is patched.
- **Bolt weight checks:** `validate_request` only accepts whole grains from 100 to 600, so a fractional weight can't be cached under a whole-grain file name.
- **My own replay of 154 gr:** I re-baked the run and replayed all 14 245 records of 10 µs with the portable `replay()` against the stored 3 658-point pack.
  - Every column is inside its bound. The worst are `v_nock` at 0.99997 of 0.01 m/s, `clamp_y` at 0.999 and `cam_x` at 0.989.
  - Positions are within 0.00066 mm.
  - Every peak replays exactly at its stored time.
  - These match the handoff's table to the digit.
- **My own replay of the dry fire:** all 668 records are inside their bounds (worst 0.988 of bound).
- **Headline numbers:** the re-bake gives bit-identical peaks (Tp 652.0011 N at 7.786 ms; dry 676.96 N at 6.512 ms).
- **Energy check:** a 154 gr bolt (9.98 g) at 49.11 m/s carries 12.03 J of the 15.15 J shot energy. That is an efficiency of 0.79, which is plausible for this bow.

I didn't re-run the targeted tests, as instructed. My scripts are in `scratch/aud/`, which git ignores, and nothing is still running.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The bow table (~1 MB) is repeated in every pack; serving it once per build (part=shot_bow, as the handoff suggests) would cut the 78.6 MB grid by about two thirds.",
    "ShotPacks._grid_run updates the progress dict outside self._state, so a progress() read can see half-updated fields. Display only; harmless.",
    "Load tolerances are 0.1 % of the peak over the 10 us records, not the slightly higher exact-step peak stored as a knot (651.94 vs 652.00 N for Tp): conservative and immaterial.",
    "Several columns sit at 0.98-1.00 of their bound by construction; a port with different float rounding (e.g. float32 in JS) could step just over on v_nock. Keep float64 in the port."
  ],
  "summary": "Re-baked 154 gr and dry fire independently (headline peaks bit-identical), replayed every 10 us record with the portable replay() (all columns inside bounds, peaks exact, matching the handoff table), KE/E_shot 0.79 plausible, confirmed no sim, test or forbidden-path change. PASS-WITH-NOTES."
}
```
