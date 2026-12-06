# Audit TWIN-SMOOTH #1 — PASS-WITH-NOTES
Run 2, 2026-12-06T04:26:54+01:00, branch `run2/TWIN-SMOOTH`.

I'm passing this with notes: no blockers.

**What I checked**
- **Protected paths:** the branch changes 13 files and none is under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes`. No theme or colour code was touched.
- **Last round's notes:**
  - The checker now asks for the smoothed answer by default; `--no-smooth` gives the raw one.
  - The handoff now says the after-shot ends at 177 ms.
- **Checker, smoothed answer (what the viewer plays):**
  - No jumps at stage changes.
  - The bolt is drawn on 205 samples in a row, from the stow tilt (sample 167) to the last ring-down sample (371), where it is at x 6889 mm.
  - 9 blend samples are marked (release, rest), which matches the recorded fact.
- **Checker, raw answer:** 15 jumps at stage changes, worst the left cam at 19.6 mm going from release into launch, plus 3 snaps at the loop back. The bolt shows only on samples 216–230. So the before/after difference is real.
- **Jumps left inside a stage:** two remain, the string at 6.99 mm in the pull-away and the trigger at 11.6 mm in the release. Both are named in the handoff and left on purpose (the string one belongs to TWIN-SNAP). The acceptance line only covers stage changes.
- **My own sanity check:**
  - Between samples 300 and 371 the bolt moves 4470 mm in 0.1090 s, which is 41.0 m/s. That matches the shot sim's 40.9 m/s.
  - A 250 gr bolt (16.2 g) at 40.9 m/s carries 13.5 J. The answer's shot energy is 15.07 J, so about 90 % of it goes into the bolt, which is plausible.
  - The bolt flies at a constant z of 24.95 mm with no gravity added, as Decision 6 says.

**Two small things for the notes**
- The checker's docstring still says it reads `TWIN_REQUEST`/`TWIN_RINGDOWN` and doesn't mention `TWIN_SMOOTH` there.
- The recorded mismatch at release (string 14.6 mm, cam 19.7°) is slightly above what the samples show. In the raw answer, sample 215 (end of release) to 216 (launch) is a 12.9 mm string step and a 17.5° cam step. The difference probably comes from where the release samples fall inside the latch sim's own frames. It is a display-only number and changes nothing that gets built.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "tools/twin_motion_check.py docstring 'What it reads' still cites TWIN_REQUEST / TWIN_RINGDOWN only; add TWIN_SMOOTH (the --smooth flag text below it is right).",
    "Recorded mismatch at release (string 14.6 mm, cam 19.7 deg): the raw answer's sample 215->216 step is 12.9 mm string_x_B and 17.5 deg cam_left; the recorded values presumably use latch_contact's end frame rather than the last sample. Display-only, not material.",
    "Two jumps left inside a stage (latch.pull_away string 6.99 mm, owned by TWIN-SNAP; release trigger 11.6 mm from latch_contact frames) are disclosed in the handoff; acceptance covers stage changes only."
  ],
  "summary": "Checked that no protected path was touched and that last round's notes are fixed, then re-ran the checker: raw 15 jumps at stage changes -> smoothed 0, bolt contiguous from stow.tilt to x 6889 mm at t 177 ms, 9 marked blend samples. Hand check: bolt flight 4470 mm / 0.109 s = 41.0 m/s vs the sim's 40.9 m/s, 13.5 J of 15.07 J shot energy is plausible. PASS-WITH-NOTES."
}
```
