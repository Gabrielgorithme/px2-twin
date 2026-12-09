# Audit FE-LIMB #1 — PASS
Run 2, 2026-12-09T12:29:52+01:00, branch `run2/FE-LIMB`.

Round 2 passes with no blockers. The only change of the builder's own since the last audited commit (`119350cd`) is decision 7 in `docs/handoffs/FE-LIMB.md`. Every other file in that delta came in with the merge of `main` (`ed23d877`).

- **Protected paths:** `git diff main...HEAD` shows no change under `run2/`, `CLAUDE.md`, `.gitattributes` or `ops/`. The `run2/` lines in the delta are `main`'s own commits.
- **Fields and tests:** nothing changed after round 1. The limb fields, `manifest.d/FE-LIMB.json`, the results json and `tests/test_fe_limb.py` are as I audited them. The latest commit adds lines to the handoff only.
- **The recorded fact (self-test timing), checked against the files:**
  - There are 20 limb fields: 4 limbs × 5 cases (brace, latched E35, latched E40, shot peak, dry fire).
  - Each field file is 1932 bytes, which is 966 vertices × 2 bytes (f16), so the "966 vertices, about 1.9 kB per file" claim holds.
  - Each limb folder takes 84 kB on disk, 336 kB for the four, as stated.
  - 279.3 − 252.5 = 26.8 s, so "about 27 s" is right.
  - The fact is labelled measured, and the handoff says it is one run of each. That matches what it is: a timing, not a design number.
  - I did not re-run the roughly 10-minute browser test. The timing changes no strain, margin or pass/fail, so it can't make a part or a number wrong.
- **Decision 7:** keeping the latched_E40 fields rather than dropping them for about 5 s of page time removes nothing and lowers no margin. That is the least disruptive option.

```run2_audit
{
  "verdict": "PASS",
  "c1_blockers": [],
  "notes": [],
  "summary": "Round 2: the delta since 119350cd is the main merge plus decision 7 in the handoff only; no protected path differs from main, the limb fields and tests are as round 1 passed them, and the timing fact matches the files (20 fields, 1932 B = 966 vertices x f16, 336 kB, 279.3-252.5 = 26.8 s) and is labelled measured. No blockers: PASS."
}
```
