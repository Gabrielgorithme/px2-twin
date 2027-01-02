# Audit STOP-98A-CAP #1 — PASS-WITH-NOTES
Run 2, 2027-01-02T03:07:39+01:00, branch `run2/STOP-98A-CAP`.

The verdict is PASS-WITH-NOTES. The squash numbers and the move of the bench line to 65 MPa hold up, and his CAD, the limits and the tests are untouched.

**Checked**
- **Squash:** the results agree across three meshes: 0.308-0.309 at 408 N and 0.423 at 600 N for the two finer ones. The law gives 0.353 and 0.464, so the two methods are reasonably close.
- **Old bench line:** 40.3 MPa really does give only about x0.85 at 600 N, so raising it is right.

**Friction is the weak point.** The builder solved 0.05, 0.15, 0.3 and 0.6, so I ran 0.20 and 0.25 on the same model (coarse mesh, hook left out). I also solved the bench coupon at each friction.

| Friction | x of the 600 N shot held at a 65 MPa reading | Against x1.25 |
|---|---|---|
| 0.30 (builder, same coarse mesh) | 1.38 | ok |
| 0.25 | about 1.22 | just short |
| 0.20 | about 0.26 | block slides out |

At friction 0.20 the 408 N shot is not held either, at about x0.45.

This does not block the merge. A search summary of a 2025 study gives about 0.37 for printed 98A at 100 % infill on steel, so 0.3 dry is a fair assumption. I did not open the paper. The handoff also warns about grease and proposes the lip.

Sources: [MDPI Coatings 15(1) 84](https://www.mdpi.com/2079-6412/15/1/84) and [MDPI Polymers 17(19) 2716](https://www.mdpi.com/2073-4360/17/19/2716) came up in that search; its summary did not say which one gives the 0.37.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "StopBlock98A: draw and print the proposed lip (0.68 x 1.2 mm over the flat's inner end) before the first loaded release, not as an optional later task. Without it the x1.25 floor (row 15, real limit) depends on friction staying at about 0.27 or more. Auditor's solves (brick, 3795 nodes, no hook, coupon solved at the same friction, reading 65 MPa, 600 N): friction 0.25 holds about x1.22, friction 0.20 about x0.26 as the block slides out; at 0.20 the 408 N shot is not held either (about x0.45). The builder's table jumps from 0.3 to 0.15 and does not show this cliff."},
    {"severity": "follow_up", "text": "Bench sheet section 5, item 7 or 9: add a quick friction check of the printed 98A on the HSS flat and on the lug's 7075 face, clean and dry (for example the tilt angle at which a loaded coupon slides). Do not fit a block without the lip if friction reads under 0.3 (about 17 deg). The coupon force test alone cannot catch a slippery pair, and friction 0.3 is assumed."},
    {"severity": "info", "text": "The established fact 'at least 60 MPa dry for x1.25' should be read as: at assumed friction 0.3, printed-95A rubber curve, block without hook or lip. The 46-60 range in the handoff covers friction 0.3-0.6 only."},
    {"severity": "info", "text": "A web search summary of a 2025 MDPI study gives a friction of about 0.37 for printed TPU 98A at 100 % infill against steel, which supports 0.3 as a fair dry value. Paper not opened; static or sliding not stated, and contact pressure not compared."}
  ],
  "summary": "Read the diff, model scripts, squash.json, bench sheet and shopping list; the squash agrees on the two finer meshes (0.309 / 0.423) and reasonably with the law, and the old 40.3 line does give only x0.85. Own solves at friction 0.20 and 0.25 show a cliff just under the assumed 0.3, already partly disclosed and answered by the lip: pass, with the lip and a friction check as follow-ups."
}
```
