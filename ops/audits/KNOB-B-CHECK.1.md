# Audit KNOB-B-CHECK #1 — PASS-WITH-NOTES
Run 2, 2027-01-01T01:12:51+01:00, branch `run2/KNOB-B-CHECK`.

Both round-1 blockers are fixed. I re-derived the stack-up by hand from the README's tolerances, and it matches `thread.json`:

| Check, worst case | Result |
|---|---|
| Metal left under the top | 4.4 + 5.35 - 8.65 = 1.1 mm |
| Thread spare past the longest screw's end, thinnest arm | 19.95 - 19.82 = 0.13 mm |
| Unthreaded length under the head the knob can take | 14.9 - 12.9 = 2.0 mm (2.5 mm with the 1.9 bore) |
| Hand check limit against the mounted distance | 4.55 - r, limit 4.5 - r, so 0.05 mm spare |
| Load that strips the least engaged thread, 1.54 mm | 8.4 kN against 4.3 kN, u 0.51 |

The new contact-solve numbers in the handoff and the facts match `results.json`. I found one peak the handoff leaves out. It doesn't change a pass or fail, so it is a note.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "KNOB-B-CAD / README spigot row: the drawn fit allows 0.03 mm of play, where the largest knob reads u 0.91 (two meshes) against the 0.85 target; at 0.02 it reads 0.80. Before drawing, either make 0.02 the maximum play or find a geometry cure at the first thread, because a hand-fitted spigot can easily end at 0.03."},
    {"severity": "follow_up", "text": "Bar's low rear edge with ringing: u 0.88 at 2 % damping misses 0.85, and reads 1.02 (just over yield) with frequencies 3 % higher. Decide on the cure already solved, a bar 0.5 mm thicker (0.75 to 0.78, one density; 0.87 with the frequency shift), before KNOB-B-CAD cuts the bar."},
    {"severity": "info", "text": "Unreported peak: P_neck155_fit03_fine (bore 1.9, play 0.03, fine mesh) has a screw node at 876 MPa, u 0.93 of 940, against 487 near the same place on the coarse mesh. It sits at z 12.83, where the head's cone meets the shank, modelled as a sharp corner; the highest element average is 404 MPa. The handoff's 1.9-bore table has no screw row. It changes no verdict: the knob already misses there at 0.92, and the README limits that bore to 0.02 play, where the screw reads 517 MPa."},
    {"severity": "info", "text": "With the 1.9 bore, the largest knob was solved on the coarse mesh only (372 / 408 MPa); the handoff labels it so. The smallest knob has two meshes."}
  ],
  "summary": "Round 2: both blockers fixed. I re-derived by hand the head-end limit (2.0 mm, 2.5 with the 1.9 bore), blind-end spare 0.13, metal 1.1 mm, hand-check limit and stripping load, and they match thread.py/json with the arm's thickness included.\nThe new FE figures in the handoff and facts match results.json, and the diff touches only knob_b and the handoff; the misses at 0.03 play and at the rear edge are reported as misses. Pass with notes."
}
```
