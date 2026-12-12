# Spec for TWIN-STRINGS: the strings look like the real ones, serving included

Added 2026-12-12 17:05 by the coordinator. Gabriel 12-12: "Also to add as a task, to get the strings in the twin looking
like how the actual strings will be, with serving and all". This is the by-name request the look lock needs, for the
strings and cables only.

## What the real strings are (docs/handoffs/STR-SIZE.md, docs/handoffs/STR-MODEL-CAD.md, data/string_spec.json)
- Main string: Dynaflight 97, 10 strands, endless, twisted; bare 1.895 mm; served centre and ends 2.673 mm (Halo .017,
  0.432 mm thread); loop legs at the eyes 2.117 mm, served.
- Cables: 14 strands; bare body 2.243 mm; cam eye leg 2.363 mm (Halo .017); knob eye leg 2.957 mm (Halo .030, 0.762 mm).
- Where each serving starts and ends: read it from those handoffs, the string CAD parts' exported meshes and STR-SIZE's
  build sheet. Where no length is given, derive it from the contact (the served zone must cover every place the string
  touches the cam, nut, hook, bolt or post, with margin) and mark it `assumed`.

## Do
- Draw bare lengths as twisted strand bundles, and served lengths as a tight wrap of thread at the real pitch, each at
  its real diameter, with a visible step where serving ends. The loops at the cam posts and the knob are two separate legs
  closing in an eye.
- The detail moves with the string: it stays fixed to the cord's own length while the string bends, wraps on the cam and
  stretches. No swimming texture.
- Prefer shader or normal-map detail on the existing tubes over more triangles. The tubes' centrelines, wrap and end
  points (TWIN-FIX4) do not change.
- Colours: one value per cord and per serving in one data file, so Gabriel can change them. Default: black cords and
  black servings with enough sheen to read the thread, unless Gabriel has named colours in DESIGN_LOCK or the night log.
- Under the effort and FE stress views the strings keep the colours those views give them today.

## Rules
- **No test, budget, threshold or gate changed** (not authorised): `test_perf.py` and `test_string_wrap.py` pass as is.
- No sim number changes. Only strings and cables change look.
- **Draw budget (FIX-PERF2, 12-12):** with the FE view on the twin draws 517 calls, exactly its 517 limit, and 0 buffer
  uploads per step are allowed. Add no draw call and no per-step buffer upload: merge into existing meshes, and use
  uniforms or textures. See docs/handoffs/FIX-PERF2.md.

## Acceptance
- Screenshots: whole bow at brace and full draw; close-ups of the served centre at the nut, the string in the cam groove,
  a cam post eye and the knob eye. Drawn diameters against the spec, within 2 %.
- `docs/handoffs/TWIN-STRINGS.md` with the serving table (start, end, source or `assumed`) and `## Decisions`.
