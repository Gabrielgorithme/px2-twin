# Audit TOY-SHOT #1 — PASS-WITH-NOTES
Run 2, 2026-12-18T06:20:16+01:00, branch `run2/TOY-SHOT`.

I found no blockers. My verdict is **PASS-WITH-NOTES**.

- **Protected paths:** the branch changes nothing under `run2/`, `ops/`, `docs/established/`, `CLAUDE.md` or `.gitattributes`.
- **Replay port:** `toy/replay.js` matches `toy_shot_pack.replay` / `bow_at` line for line, with the same arithmetic in the same order, so the reported 0.0 differences are believable. The test computes its reference with the Python `replay` on the same pack JSON, at 200 times per pack.
- **Energy check (my own, from the cached packs):**
  - **154 gr:** 0.5 × 9.979 g × 48.4245² m²/s² = 11.700 J. The sim's stored energy at the break is `bow_PE` 15.15 J, and 11.70 / 15.15 = 0.772, the reported efficiency.
  - **203 gr:** 12.604 J at 0.8317 also gives 15.15 J, so the stored energy is the same.
  - **Where the energy goes (154 gr):** about 3.01 J stays in the stretched string, and the rest is small losses.
  - **203 gr is its own run:** its exit speed of 43.775 m/s is not the 43.780 m/s you would get by interpolating between 200 and 210 gr, and its pack names 203 gr.
- **Dry-fire fact:** checked directly in the pack. The last stored record is at 7.010 ms and the model's end event at 7.0195 ms, less than one 10 µs record step apart, so decision 12 holds.
- **Timeline agreement:** the HUD's exit speed, exit time and peak loads are asserted equal (`==`) to the timeline values the test fetches. The 10-time comparison uses bounds the test computes itself; no number is hard-coded.
- **Changed checks:**
  - The three `test_toy_trigger.py` lines checked the old "no shot yet" behaviour. They now check the shot that replaced it, and the rest of that test is unchanged.
  - The test-only `queueDraw` flag is off by default, so the normal page draws as before.
  - `test_perf.py` is untouched.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "Release seam: the acceptance line quotes 0.268 mm / 0.89 deg from TWIN-SMOOTH (250 gr, an older state; TWIN-SNAP later zeroed the string-x seam). The page computes and marks the seam live (0.272 mm, 0.361 deg cam). This is display only, and the handoff says so (decision 8). A later task could re-measure the seam on the timeline for the same build so the two agree on one source.",
    "Decision 3: at lever 20 deg 'Load bolt' is enabled (12.5 mm clearance), yet the break is 'blocked: carriage in the string path'. It is conservative (no shot without a model) and correctly marked, but a user may find it inconsistent. Consider wording the blocked note as 'lever not at the stow stop' or loading only at the stow stop.",
    "The load-rule test takes `latched` from the page's own loadRule(). The clearance and BOLT_SHAFT_R_MM are computed independently in Python. Checking the holder against the latch model's state as well would make the test fully independent.",
    "The recorded fact '273 draw calls, 267k triangles, 514 geometries' is a measurement from the builder's session with no stored script or output; only the handoff holds it. It is not material (no part or limit depends on it).",
    "HUD row 'tip' takes its peak from clamp_peak_N, and 'axle' from the pin peak (1950 N), not the cam peak (2044 N). This follows the timeline's existing labels and is consistent with it, but the naming could mislead a reader of the HUD."
  ],
  "summary": "Read the diff; confirmed replay.js is a line-for-line port of toy_shot_pack.replay/bow_at and that the tests compute their references in Python; read the changed test_toy_trigger.py lines (not weakened), confirmed no protected path is touched; hand-checked 154 gr (KE 11.70 J = 0.772 x 15.15 J), the 203 gr own run, and the dry-fire end 7.010 vs 7.0195 ms in the cached packs. PASS-WITH-NOTES: no wrong number, part or unsafe mechanism; notes on seam provenance, the blocked-vs-load rule, and test independence."
}
```
