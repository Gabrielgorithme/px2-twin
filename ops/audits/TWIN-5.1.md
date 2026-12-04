# Audit TWIN-5 #1 — PASS-WITH-NOTES
Run 2, 2026-12-04T03:51:22+01:00, branch `run2/TWIN-5`.

**Verdict: PASS-WITH-NOTES.** I found nothing that would give a wrong part, a wrong number or an unsafe mechanism.

**What I checked myself:**
- **Shot samples are the sim's own samples.** I ran `run_build('p2_pick')` in both shot modes. Every sample in the timeline mode (162 launch + 8 after_shot = 170) and in dry fire (128) equals its shot_dynamics source exactly for Tp, Ts and the pin load. The left and right arrows are labelled correctly, with the right side marked mirrored.
- **String and cable arrows are consistent with the sim.** Added together, they reproduce the sim's "strings on the cam" force with zero error. The string arrow points from the cam's tangent point toward the nock (worst angle about 7°, which is the string stretch the builder describes). The exported direction matches what the sim uses internally for its loads (`model.py:701`).
- **The recorded peak is correct.** On the 250 gr bolt the sim's Tp peak is 447.08 N at 8.1595 ms. The nearest timeline sample, at 8.150 ms, holds 446.913 N, which is −0.04 %. That peak falls after the bolt leaves the string (8.054 ms), as recorded.
- **Dry fire.** It ends at 6.330 ms against the brace crossing at 6.338 ms, with no bolt. The exact crossing loads are in the point result (Tp 858.38 N).
- **Release-to-launch seam.** It is reported, not smoothed: string x goes from −168.547 to −183.135 mm (−14.588 mm, as recorded), and bow energy above brace from 10.774 to 15.068 J.
- **Nothing before launch changed.** I rebuilt the reference hash from the pre-change code (commit `e14f34ad`) on its own. It gives the same stored hashes on both presets (frozen: 1503 samples, cad_baseline: 1507), and the branch's code reproduces them too.
- **Hand check on energy.** The bolt's kinetic energy is 13.73 J out of 15.07 J stored, about 91 %. That is plausible, and it is BAL-04's existing result rather than something this branch changed.
- **No old tests changed and no protected files touched.** No lines were removed from `tests/test_cycle_contract.py`. Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was changed.
- **Convergence.** Nothing here needs it: this task only re-indexes the sim's output and adds nothing to it.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "The release->launch seam is more than the 14.6 mm in string x: cam angle jumps about 19 deg (194.6 -> 175.3), cam y 7.7 mm and stored energy 10.77 -> 15.07 J. All are reported as Seams. The established fact names only string x; a later task reconciling latch_contact's fire frames with the shot start should know the size of the whole jump.",
    "tests/test_validation.py:639 (CORE-05) was edited outside the 27 frozen cycle-contract tests. It rests on coordinator decision 02:00 (Gabriel may veto) and still checks what CORE-05 meant (validation exists since 1.1.0). Fine as recorded; Gabriel should see it.",
    "Handoff Decisions are numbered out of order (9 before 8). Wording only.",
    "In dry-fire mode, string_tension_left in the last sample (6.330 ms) is 800 N against 858 N at the crossing (-6.8 %). A viewer must read the dry-fire peak from the point result (at_brace_Tp), as Decision 5 says, not from the arrows.",
    "Default shot=None keeps launch/after_shot unsimulated, so the API and the frozen tests behave as before. Reasonable and least disruptive. The CLI has no --shot flag yet (listed as missing)."
  ],
  "summary": "Independently re-ran p2_pick in both shot modes. All 170 timeline and 128 dry-fire samples equal the shot_dynamics source exactly; the string and cable arrows add up to the sim's strings-on-cam force with zero error; the Tp 447.08 N peak / 446.91 N sample (-0.04 %), the dry-fire end and the 14.588 mm seam match the handoff; the pre-launch hashes rebuilt from the e14f34ad code match the stored reference on both presets. No old test lines removed, no protected files touched: PASS-WITH-NOTES."
}
```
