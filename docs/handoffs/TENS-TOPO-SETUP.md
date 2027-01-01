# TENS-TOPO-SETUP: the Tensioner's problem is ready for Fusion, and plain loads give his bar its known stresses within 1.4 %

## Result (session 1, 2027-01-01)
Status: ready. No CAD file opened or changed; no optimiser run.
- `docs/tens_topo/`: 16 STEP files in frame B (3 keep bodies, 11 no-go bodies, the box, today's bar), `setup.json` (role, load, hold, units), `README.md` (today's figures, room, Fusion recipe).
- **Plain loads are good enough.** Knob and screw as a solid post, the cable as one force on it, the mount's side faces fixed: rear corner, low rear edge, root and middle of his bar within 1.4 % of the known values at 5050 N. With the real hole instead of the post: within 9.2 %, hole's edge 261 against 263 MPa.
- **Not in the recommended set:** the hole's edge (filled by the post). The seat is a keep body; check it on the final shape.
- **Ringing as a plain force:** 160 N up beside the pull gives the low rear edge 418 MPa (ringing study 405), 60 N down the corner's top 355 (346). True for today's bar only: another shape rings differently, so the result needs `knob_b/ring.py`.
- Safety factor for Fusion: 1.25 on 460 MPa (target 0.85 is 1.18, the rest covers the plain loads).
- **Yardstick:** 78.8 g, worst u 0.88 (low rear edge, ringing), sink 0.42 mm at the knob.
- **His bar itself breaks the spec's 0.3 mm gap** in places, and overlaps the middle body plates by about 4 mm3 each. Old and known (CAD-A3, CAD-D5); it sits in the keep body, so the result inherits it.

Auditor first: `simple.py` `case()` (post, hold), then `check.json`'s distances.

## Numbers
| Quantity | Value | Limit / target | Margin or u | Label | Source file |
|---|---|---|---|---|---|
| Plain set against known, 4 spots, fine mesh | -0.8 to +1.4 % | 10 % | | simulated, two densities | `docs/tens_topo/simple.json` |
| Same, top face fixed | -0.4 to +3.8 % | 10 % | | simulated, two densities | same |
| Real hole, plain forces | -2.5 to +9.2 % | 10 % | | simulated, two densities | same |
| Low rear edge, 5050 N and 160 N up | 418 to 419 MPa | 460 MPa | 0.91 | simulated, two densities | same |
| Same, ringing study | 405 MPa | 460 MPa | 0.88 | simulated | `docs/dryfire/knob_b/ring.json` |
| Shot, 1520 N and 140 N up, low rear edge | 230 MPa (shot study 226) | 338 MPa | 0.68 | simulated, two densities | `simple.json`, `shot.json` |
| Sink at the knob, 5050 N: contact / plain | 0.42 / 0.41 mm | | | simulated | `results.json`, `simple.json` |
| Today's bar | 78.8 g | | | computed | `docs/dryfire/knob_b/export.json` |
| Free room / today's bar | 82 500 / 28 000 mm3 | | | computed | `docs/tens_topo/check.json` |
| Gap left to moving / fixed parts, least | 1.0 / 0.3 mm | 1.0 / 0.3 | | computed, 502 samples of the cycle | same |
| Keep bodies inside no-go bodies | 0.2 mm3 each or less (facets of the check's meshes) | 0 | | computed | same |

Faces that touch on purpose read 0 in `check.json`: riser, side handles and bolt holder on the mount. `HandleMiddle` reads -0.04: its known overlap with the mount's rear face (DRYFIRE-PARTS-CAD). `MirrorSliderBody_MidPlateV2` reads 0.14 at the box's rear wall: a film of no thickness where two bodies share that plane; the point itself is inside the no-go body (checked).

## Decisions
- 2027-01-01 Decided: knob and screw as a solid post with the cable's force on its wall; alternative the real hole with a bearing force and a couple; why: one force, nearer the known values, no thin contact edge to steer the optimiser.
- 2027-01-01 Decided: the two side faces fixed; alternative the top face under the riser's lip; why: whole faces, nothing to split in Fusion, same stresses. How the mount is really held stays with our own ringing model (lip).
- 2027-01-01 Decided: box 11 mm past the nose and 9.6 mm past the side, not out to the limb; why: nothing pulls out there.
- 2027-01-01 Decided: the space outboard of the mount behind x -224 is closed; why: handle, riser and lever fill most of it and the pull never goes there.
- 2027-01-01 Decided: 0.5 mm under the cable, not 1.0; why: today's gap, and cable and arm move together.
- 2027-01-01 Decided: a shell round the box as a no-go body; why: to my knowledge Fusion has no input for "fill only this box". Not tried in Fusion.
- 2027-01-01 Decided: the shot enters as a load scaled by 460/338; why: Fusion judges one strength. It does not govern.

## Next steps
None here. TENS-TOPO starts from `docs/tens_topo/README.md`, "Recipe for Fusion".
