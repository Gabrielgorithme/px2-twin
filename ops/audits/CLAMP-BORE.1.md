# Audit CLAMP-BORE #1 — PASS-WITH-NOTES
Run 2, 2026-12-23T18:59:20+01:00, branch `run2/CLAMP-BORE`.

The clamp bore result holds up, and nothing I found would lead to a wrong part, number or unsafe mechanism. The numbers match the files and the cached solves, and CAD was not changed.

- **Geometry:** the solves use `LimbClamp_s31.step`. DRYFIRE-GAINS' change log records it as identical to the saved part (0.0 mm3 boolean difference).
- **Balance:** the x/y reactions sum to 2267 N, which is half of the 4534.5 N axle load.
- **Axle bending:** a hand estimate of 2267 N at about 19.5-21.6 mm on 21.2 mm3 gives 2080-2310 MPa. The solve reads 2162-2241 MPa.
- **Old axle row:** the superseded 695 MPa follows from the 17.2 mm span with the load spread over the 8.4 mm cam.
- **Dent:** taking the elastic part out linearly gives 16 um and 4 mrad, as the handoff says.

```run2_audit
{
  "verdict": "PASS-WITH-NOTES",
  "c1_blockers": [],
  "notes": [
    {"severity": "follow_up", "text": "Mark docs/established/DRYFIRE-GAINS.md's 'slot face over the axle bore 449 MPa, u 0.98' as superseded; the builder's superseded list leaves it out. It came from the same model with the axle's inner end held to ground. With that end free, this branch reads 484-504 MPa elastic-plastic at 460 yield, so the spot does yield: up to 0.20 % at a node, 0.12 % element mean, about 0.3 mm deep on the finer mesh. Gabriel accepted a small mark there at 0.10 % down to 0.3 mm, so give him the new figure with the dent question. DRYFIRE-GAINS' wall row by the slot (433-437 MPa, u 0.95) has the same problem: my read of the cached fields gives 475-505 MPa at a node at z -9, next to the dent, with 0.1-0.3 % permanent strain."},
    {"severity": "follow_up", "text": "After AXLE-BEND, put the clamp bore dent to Gabriel with docs/cards/CLAMP-BORE.png. It is not covered by his 12-23 acceptance, which was for the slot face only, and this task closes with the question deferred on the coordinator's order. If the axle or its seat changes, re-solve the dent first, on two densities with full cap contact."},
    {"severity": "info", "text": "The recorded 1.9 / 2.0 mm3 and 0.7 / 0.8 mm come from the model where the cap touches the axle only up to z -11.4. With full cap contact, on one density, they are 1.65 mm3 and 0.61 mm, so the recorded values are slightly high, on the safe side. The handoff says so; the fact line does not."},
    {"severity": "info", "text": "The handoff's 'Unloaded, up to 175 MPa of tension stays' is read with 15 % of the load still on, not at zero load."},
    {"severity": "info", "text": "The cached fields also show 610-720 MPa and about 10 % permanent strain at a node near part (19.6, -6.5, -16.9). That is beside the model's axial stop, which carries 220-264 N, so I read it as an effect of the hold and not a real spot."}
  ],
  "summary": "Checked bore.json and cycle.json against the handoff and facts, the clamp STEP's origin, the force balance (2267 N), a hand estimate of axle bending (2080-2310 MPa against 2162-2241 solved), the dent extrapolation, and the cached fields around the bore.\nThe mark is sized on two densities with a rounded axle end, tension apart from compression, CAD unchanged, picture ready; the question to Gabriel is deferred to after AXLE-BEND. PASS-WITH-NOTES."
}
```
