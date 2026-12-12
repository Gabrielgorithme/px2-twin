# TWIN-STRINGS: the strings and cables look like the real ones

Branch `run2/TWIN-STRINGS`. Spec `run2/specs/TWIN-STRINGS.md` (Gabriel 12-12, by name: "get the strings in the twin
looking like how the actual strings will be, with serving and all"). Display only: no sim number, test, budget or gate
changed. Frame B, mm.

## What changed
- **Served and bare lengths at their own diameters.** Each cord is drawn at its zone's diameter from
  `data/string_spec.json` (STR-SIZE), on the same centrelines, wraps and end points as before (TWIN-GAB4 / TWIN-FIX4).
  The rings change radius where a serving starts or ends (the step), and a fine dark ring marks the exact edge.
- **Twisted strands and serving thread** in a shader patch on the existing tube meshes (`animate.js cordMaterial`):
  bare lengths show the strands on a helix (10 strands primary, 14 cable, twist 30 mm per turn `assumed`); served
  lengths show a close-wound thread, one thread diameter per turn (Halo .017 0.432 mm, Halo .030 0.762 mm). The pattern
  fades to the plain colour where it is finer than a pixel (no shimmer at whole-bow zoom).
- **Eyes as two legs.** The cam-post, H1 and CableKnob loops are drawn at the eye-leg diameter (5 or 7 strands per leg,
  served), from the throat round the post and back to the throat, where the legs meet.
- **The detail stays on the cord.** Every drawn point carries the cord's own coordinate u (mm from the cam-end eye
  throat): eye (u < 0), tail, cam wrap, free span, knob eye (u > L). The free span is scaled each frame so its far end
  (string centre, knob throat) sits at L, so a serving edge or a thread turn is one material point of the cord: it
  turns with the cam on the wrap and rides the span as it stretches.
- **Colours in one file:** `data/string_look.json` (one hex per cord and per serving, roughness, twist). Default black
  cords and black servings, the servings a little glossier so the thread reads. Gabriel has not named colours.
- **Under the effort and FE stress views** the cords keep the plain material they have today (`setPlainCords`, set in
  `viewer.js applyAppearance`). The engineering look keeps its flat orange. An assumed (translucent, dashed) shape keeps
  its translucent tube.

## Serving table (u from the cam-end eye throat toward the centre / knob)

Primary string, each half, L = 265.42 mm (eye throat to string centre on the twin's pitch line,
`string_spec.json runs[primary].build.half_twin_pitch_mm`):

| zone | u start → end, mm | thread | drawn Ø mm (spec) | source |
|---|---|---|---|---|
| cam post eye, two legs | loop (u < 0, 37.9 mm drawn loop) | Halo .017 | 2.117 (loop leg) | STR-SIZE §4: the whole loop, legs served before closing the throat |
| end serving | 0 → 139 | Halo .017 | 2.673 | STR-SIZE §4: 139 mm from the throat over the tail and the whole track to 10 mm past the brace tangent point |
| bare | 139 → 215.42 (L − 50) | none, 10 strands | 1.895 | STR-SIZE §4 (76.4 mm bare here; the build sheet says 76.7 on its 264.63 build length) |
| centre serving | 215.42 → 265.42 (centre) | Halo .017 | 2.673 | STR-SIZE §4: 100 mm, ±50 mm about the middle |

Cable, each, L = 151.58 mm (cam eye throat to knob eye throat: twin pitch 165.58 knob centre → cam throat, less the
CAD-STR knob throat 14.0 from the knob centre):

| zone | u start → end, mm | thread | drawn Ø mm (spec) | source |
|---|---|---|---|---|
| H1 cam eye, two legs | loop (u < 0) | Halo .017 | 2.363 | STR-SIZE §4: the whole H1 loop |
| cam throat binding | 0 → 5 | Halo .017 | 3.021 `assumed` | length: STR-SIZE §4 (5 mm each throat); Ø: bare 2.243 + 2 × 0.9 × 0.432 (STR-SIZE's serving rule, its §3 gives 3.02) |
| bare body | 5 → 146.58 | none, 14 strands | 2.243 | STR-SIZE §4: body bare (R11 groove) |
| knob throat binding | 146.58 → 151.58 | Halo .017 | 3.021 `assumed` | as the cam binding |
| CableKnob eye, two legs | loop (u > L) | Halo .030 | 2.957 | STR-SIZE §4: the whole knob loop |

Twist pitch 30 mm per turn and the colours are `assumed`. The thread diameters are BCY's (measured per DESIGN_LOCK §2).

## Checks (numbers)
RESULTS_PLACEHOLDER

## Options and default view
- No new toggle. Gabriel asked for this by name (DESIGN_LOCK §1 exception), so the realistic look's strings change.
  Everything else on the page is as before: layout, panels, other parts, the effort and FE views (cords plain there),
  the engineering look.
- Draw calls: unchanged (no mesh added; the detail is in the material of the tubes that exist). Per-step buffer
  uploads: unchanged. The cord coordinate rides in the position buffer (stride 4, one interleaved buffer), and the
  angle round the tube comes from `gl_VertexID`. The rings are written once a frame, as before.

## Decisions
1. **u in the position buffer (interleaved, stride 4), not a second attribute or a texture.** Alternatives: a separate
   `aU` buffer (one more `bufferSubData` per tube per step, against FIX-PERF2's "no per-step upload"), or a data
   texture per cord (also an upload per step). One interleaved buffer uploads exactly as the old position buffer did.
2. **Diameters stepped on the rings (CPU), detail in the shader.** Alternatives: displacing the vertices in the
   shader (same result, harder to check by numbers) or extra rings at every serving edge (changes the point counts and
   rebuilds geometry). The step spreads over one ring spacing of the drawn polyline; the dark edge ring marks the exact
   place.
3. **Free span scaled to L each frame.** Alternative: u = plain arc length from the cam end (no scaling). That lets
   the centre serving slide along the cord with stretch and with any length difference between the model and the
   build. Scaling pins both ends of the span; the scale k is reported (Checks).
4. **L from the twin pitch lengths** (265.42 primary, 151.58 cable), not the build sheet (264.63, 151.32), because the
   twin draws the cords on the twin pitch line. The 0.3 % difference moves a serving edge by under 1 mm.
5. **Throat bindings drawn at 3.021 mm** (STR-SIZE's own rule, `assumed`), because STR-SIZE gives no diameter for them.
6. **Effort and FE views keep today's plain cords.** The spec asks for this. The served diameters still show there,
   because they are geometry.
7. **Eye legs are the existing loop polylines at the leg diameter.** The drawn loop already runs throat → post →
   throat as two legs. No new geometry was needed.

## Tests
TESTS_PLACEHOLDER
