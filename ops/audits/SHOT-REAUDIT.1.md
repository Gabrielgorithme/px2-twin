# Audit SHOT-REAUDIT #1 — PASS-WITH-NOTES
Run 2, 2026-12-19T06:02:05+01:00, branch `run2/SHOT-REAUDIT`.

**Verdict: PASS-WITH-NOTES.** Nothing blocks. The new limb frame for shot_energy is right, the audit is recorded honestly, and no design number moves.

- **Physics checked in the code.** `virtual_mass` (`px2_twin/sims/shot_energy/masses.py:722-727`) takes the limb end from `limb_xy[-1]`. On crown_tpu that end is TipGrip's: free length 212 mm, axle offset (10, 7.76) mm. The old snapshot frame measured the tip rest, the rigid tip and the free-limb mass from an end 30 mm inboard of that, so those parts sat 30 mm too far out. `limb_frame_cad` (`px2_twin/sims/draw_force/sim.py:1079-1090`) puts them back, keeping the same axle and the same total limb mass. For rigid builds it returns the snapshot object unchanged. `hook_pin_y_B` is a riser-frame height, so it is not affected.
- **Diff.** The branch changes only a comment in `sim.py`. Its new hash `904b099e…` matches the file. The registry entry changes only shot_energy (sim.py's hash plus a new audits[0]). Nothing under `run2/`, `ops/`, `CLAUDE.md` or `.gitattributes` was touched, and no test was edited.
- **Registry against the files.** I hashed every registered file at `cc2c28a7^` and at HEAD:
  - shot_energy matches at both.
  - bolt and shot_dynamics were already 'changed' before cc2c28a7, from other tasks' files. So the builder was right not to re-audit them here.
- **Hand checks on the main numbers.** These are simulated values with assumed masses, as the handoff says.
  - ½ × 9.979 g × 50.74² m²/s² = 12.85 J, and 15.346 J × 0.837 = 12.84 J. Both agree.
  - The old 48.92 m/s gives 11.94 J, which also agrees.
  - The referred tip-rest mass falls from 45.67 g to 31.18 g, a ratio of 1.465. That fits moving the body 30 mm inboard on an arc of about 143 mm effective radius, since referred mass scales with radius squared.
  - E_shot is unchanged, as it should be: it comes from draw_force.

My own full re-run of the p2_sized build hit the 20-minute background limit without finishing (the comment changed the code fingerprint, so there was no cache), and I did not restart it. Nothing of mine is still running.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    "My independent full p2_sized twin re-run did not finish (uncached build stopped at the 20 min background limit, after the comment changed the code fingerprint), so 50.74 m/s / 80.60 g were not reproduced end to end. They were checked by hand: KE = 0.5*9.979 g*50.74^2 = 12.85 J = 15.346 J*0.837; old 48.92 m/s -> 11.94 J; referred tip-rest mass ratio 45.67/31.18 = 1.465, which fits a 30 mm inboard shift on an arc of about 143 mm effective radius.",
    "The registry's audits[0] names commit bb0c31ec rather than the branch tip. It is acceptable: sim.py's bytes are the same at bb0c31ec and HEAD (verified), as the handoff explains.",
    "bolt and shot_dynamics were already 'changed' at cc2c28a7^ (verified by hashing every registered file at that commit). Leaving them out of this audit is right, but they still need their own re-audit task to turn the chain green."
  ],
  "summary": "Verified the frame physics in masses.py/limb_frame_cad, the comment-only code diff, sim.py's registry hash, the registry hashes of shot_energy/bolt/shot_dynamics at cc2c28a7^ and HEAD, and the old->new energies and speeds by hand (KE, efficiency, ratio of referred masses). No defect found: PASS-WITH-NOTES."
}
```
