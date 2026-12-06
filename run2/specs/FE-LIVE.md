# Spec for FE-LIVE: a changed setting arrives in one fast answer

Added 2026-12-06 by the coordinator, after Gabriel's goal "about 15 FE parts displaying live". Part of the TWIN-GPU
plan (`run2/specs/TWIN-GPU.md`, read section 9 first). FE line: needs GPU-1 merged, runs before FE-DMESH.

### Why
With 15 FE parts the drawing is no longer the limit (section 9: 15 parts on FE surfaces draw in about 2 ms per
frame, a sample change costs nothing). What Gabriel waits for when he changes a setting is the data. Measured on
today's code, a setting that was already solved, PC, two FE workers busy:

| Step | Today | Why |
|---|---|---|
| Shot answer reaches the page | 525 ms | 400 ms of it: the web server compresses the same 9.9 MB of JSON again at every request (plain: 81 ms) |
| Page reads it | 71 ms | `JSON.parse`, unchanged by this task |
| FE scale request, 2 fields | 207 ms | 135 ms: the server parses its own 5 MB cached answer again; the rest evaluates and encodes |
| FE scale request, 15 fields | not built yet | answer 914 kB, evaluation 69 ms, at every call |

Between the two requests the page holds a new shot with the old FE scales (and the wrong sample count when the
ring-down switch changed). After this task the FE scales arrive **inside** the shot answer, computed once per setting,
and a setting seen before is sent as bytes kept in memory: about 6 ms on the server instead of about 700 ms, one
request instead of two.

### The code already exists
- `docs/fe/twin_gpu/fe_live_reference.py`: `transpose`, `expand`, `compact_scales`, `expand_scales`,
  `fields_signature`, `gz_hit_body`, and the two patches written out (`SERVICE_PATCH`, `ENDPOINT_PATCH`). Its
  self-test ran against the live server with 15 generated fields covering all six statuses; numbers at the end of
  this card.
- `docs/fe/twin_gpu/fe_live_reference.js`: `expandRows`, `expandScales`, and `loadScales(req, block)` in a comment.
**Copy them. Do not redesign the block:** it is a lossless transpose of the list the old endpoint returns, so no
number is computed twice and a later change to `evaluate_field_scale` (GPU-2) needs no change here.

### Work, backend
1. `px2_twin/twin/fe_fields.py`: add `transpose`, `expand`, `compact_scales`, `expand_scales`, `fields_signature`
   as written. `fields_signature` took 10 ms for 16 files on the busy PC: keep its last result for one second
   (module-level `(time, key, value)`), with a function to clear it for tests.
2. `px2_twin/twin/service.py`: `timeline(..., fe: bool = False)` following `SERVICE_PATCH`: the FE block is built
   from the same parsed answer as the effort block (the body is parsed at most once, and only the first time a
   setting is asked for), kept per request key, dropped when the field-set signature changes. New
   `timeline_gz(...)` with the same arguments: the bytes of `gz_hit_body` for a memory or disk hit, `None` for the
   request that computed the answer. Put what the two methods share into one private method; do not copy the body
   of `timeline`.
3. `px2_twin/api/server.py`: `TwinTimelineRequest.fe: bool = False`; the endpoint follows `ENDPOINT_PATCH`.
   `FEScaleRequest.compact: bool = False`: when true the endpoint returns `compact_scales(compute_fe_scales(...))`.
   Without `fe` and without `compact` both answers are byte-for-byte what they are today.
4. FE file endpoint (`/api/fe_fields/{path}`): when the request carries `?k=...`, add
   `Cache-Control: public, max-age=31536000, immutable`. The catalogue (`discover_fe_fields`) appends
   `?k=<size in hex>-<mtime_ns in hex>` of each file to the URLs it lists. A rewritten file gets a new URL; an
   unchanged one is never asked for again after the first load (15 parts are about 90 files).

### Work, page
5. `px2_twin/web/3d/cycle.js`, `loadTwinTimeline`: add `fe: true` to the request body.
6. `px2_twin/web/3d/fe_stress.js`: `expandRows`, `expandScales` (exported), and `loadScales(req = {}, block = null)`
   as in the reference comment. `this.scales` keeps today's shape, so no reader changes.
7. `px2_twin/web/3d/viewer.js`: **one line only**, line 1332:
   `S.feStress.loadScales(p.twin_request, p.fe_scales);`. This is the one exception to "the FE line does not touch
   `viewer.js`"; change nothing else in that file.
8. `ws_v/a/fe_check.js`: the checks below.

### Do not
- Change a number, a status or a reason text. The page must show exactly what the old endpoint gave.
- Change `evaluate_field_scale` (GPU-2 does).
- Touch `looks.js`, `effort.js`, `ws/workstation.js`, `overlays.js`, or any other line of `viewer.js`.
- Compress with a level above 6, or compress in the request that just solved a new setting (it has waited
  seconds already; the kept bytes are made on the first hit).

### Checks (numbers only)
Backend, new `tests/test_fe_live.py` (use the service fixture the existing shot-answer tests use, see
`tests/test_twin_api.py`):
- `expand_scales(compact_scales(full))` gives the same JSON text as `full` for the real field set and for a
  generated 15-field set that covers `exact`, `scaled`, `no_load`, `not_scalable`, `ratio_drift`, `past_yield` and a
  multi-load field (generator in the reference self-test). A missing key and a `None` value both survive.
- Shot answer with `fe` equals the answer without it plus exactly one key, `fe_scales`. With `effort` and `fe`
  together the effort block equals the one asked for alone.
- Second request of the same setting: zero `json.loads` of the answer body and zero `compute_fe_scales` calls
  (counted by monkeypatch).
- Rewriting one field `.json` changes the block on the next request (clear the one-second memo in the test).
- `timeline_gz`: the same bytes on two hits in a row; unpacked, it equals the plain answer except the `cache`
  field. Through the test client with `Accept-Encoding: gzip` the raw bytes on the wire equal the kept bytes (not
  compressed twice); with `identity` the text comes back.
- `?k=` gives the cache header, no `k` gives none; the path-guard tests of `test_fe_tex.py` still pass.
Page, in `fe_check.js`:
- After a setting change: zero requests to `/api/fe_fields/scale` (count through a `fetch` wrapper), and
  `fe.scales.fields` equals, as JSON text, what the old endpoint answers for the same request.
- Old server simulated (wrapper deletes `fe_scales` from the shot answer): the old request is made and the picture
  is the same (vertex probe).
- Same-run ratio, reported and asserted: a revisited setting (6 round trips, median) is at least 3 times faster
  with `Accept-Encoding: gzip` than the same request answered through the old path. Milliseconds are reported,
  never asserted.
- `test_fe_tex.py`, `tests/test_twin_api.py`, `px2_twin/web/3d/test_shot.py` pass.

### Output
`docs/handoffs/FE-LIVE.md`: the table above with the "after" column; sizes of the block for the real field set;
what is not verified (the phone over the network); `## Decisions`. `docs/fe/CALCULIX.md`: the `fe_scales` block
(format, where it travels) and the `?k=` rule.

### Numbers of the reference run (2026-12-06)
15 fields x 372 samples: old form 913,963 bytes, block 140,478 bytes, 18,720 bytes compressed; round trip text
identical; all six statuses present. `compute_fe_scales` 69 ms, `transpose` 15 ms (both once per setting).
Signature stable, moves on rewrite, on a new file and on another mesh set. Kept answer: 10,058,106 bytes of text
-> 857,185 bytes, made once in 273 ms; through `GZipMiddleware` the wire bytes equal the kept bytes; 6.1 ms per
request in the test client. Page side: `expandScales` equal to the old form as JSON text, 5 ms or less for
15 fields.
