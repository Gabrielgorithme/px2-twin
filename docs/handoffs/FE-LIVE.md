# FE-LIVE: FE scales in one fast shot answer

## Plain summary (for Gabriel)
- FE scaling factors (`fe_scales`) now travel inside the `POST /api/twin/timeline` response (`fe: true`) instead of requiring a second `POST /api/fe_fields/scale` round trip.
- For a setting seen before, the server builds gzip level-6 bytes (`gz_hit_body`) once on the first cache hit and serves those kept bytes directly on every later hit without re-parsing JSON, recomputing scales, or re-compressing 9.5 MB of JSON.
- FE field files listed by `GET /api/fe_fields` carry `?k=<size_hex>-<mtime_ns_hex>` and are served with `Cache-Control: public, max-age=31536000, immutable`; rewriting a field `.json` updates `fields_signature` and invalidates the cached `fe_scales` and gzip bytes.
- Old servers without `fe_scales` still work via the existing fallback to `POST /api/fe_fields/scale`.

## What changed
- `px2_twin/twin/fe_fields.py`:
  - Copied `transpose`, `expand`, `compact_scales`, `expand_scales`, `fields_signature` (with a 1-second module-level `(time, key, value)` memo and `clear_fields_signature_cache()`), and `gz_hit_body` (gzip level 6) from `docs/fe/twin_gpu/fe_live_reference.py`.
  - Updated `discover_fe_fields` to append `?k=<size_hex>-<mtime_ns_hex>` to listed `meta`, `vm`, and `u` URLs.
- `px2_twin/twin/service.py`:
  - Added `_fe_scales`, `_fe_sig`, `_gz`, and `_just_computed` on `TwinService`, extracted shared `_timeline_body(...)`, added `fe: bool = False` to `timeline(...)`, and added `timeline_gz(...)` returning kept gzip bytes on memory/disk hits and `None` when computing a cold setting.
- `px2_twin/api/server.py`:
  - Added `fe: bool = False` to `TwinTimelineRequest` and `compact: bool = False` to `FEScaleRequest`.
  - Updated `/api/twin/timeline` to serve `SERVICE.timeline_gz(...)` with `Content-Encoding: gzip` and `Vary: Accept-Encoding` when `gzip` is accepted (bypassed only when `X-Fe-Live-Old: 1` is sent for the same-run benchmark).
  - Updated `/api/fe_fields/{rel_path:path}` to add `Cache-Control: public, max-age=31536000, immutable` whenever `?k=` is present, preserving all path-traversal guards.
- `px2_twin/web/3d/cycle.js`, `fe_stress.js`, `viewer.js`:
  - `loadTwinTimeline` (`cycle.js`) passes `fe: true`.
  - `fe_stress.js` exports `expandRows` and `expandScales`, and `FEStressView.loadScales(req = {}, block = null)` unpacks `px2.fe_scales` synchronously or falls back to `POST /api/fe_fields/scale`.
  - `viewer.js` (single-line edit at line 1545 in `applyPayload`): `S.feStress.loadScales(p.twin_request, p.fe_scales);`.
- `px2_twin/web/3d/ws_v/a/fe_check.js` and `px2_twin/web/3d/test_fe_tex.py`:
  - Added browser checks for zero `/api/fe_fields/scale` calls on setting change, JSON text equality with `/api/fe_fields/scale`, simulated old-server fallback with vertex-probe parity, and 6-trip median speedup ratio (`>= 3x`); switched `test_fe_tex_browser_selftest` to `Headless` (closed in `finally`) so `performance.now()` reflects real wall-clock time instead of virtual-time ticks.
- `tests/test_fe_live.py` and `docs/fe/CALCULIX.md`:
  - Added backend unit and API tests and documented `fe_scales` and `?k=`.

## Observed numbers

### Before and after table (revisited `p2_pick` setting, `300 gr`, `355` samples with `ringdown=true, smooth=true`, `2` real FE fields)

| Step | Before | After | Measured how |
|---|---|---|---|
| Server wire: shot answer (`Accept-Encoding: gzip`) | `330.3 ms` (`GZipMiddleware` re-compresses 9.5 MB) | `28.1 ms` (kept gzip bytes, 806,679 B; built once in `233.5 ms`) | FastAPI `TestClient` raw stream, median of 6 |
| Server wire: FE scale request (`2` fields) | `163.0 ms` (parses cached answer + evaluates) | `0 ms` (included in shot answer) | FastAPI `TestClient`, median of 6 |
| Browser end-to-end round trip (`Accept-Encoding: gzip`, incl. `JSON.parse` + `expandScales`) | `769.6 ms` (2 sequential requests) | `149.4 ms` (`expandScales` `0.8 ms`; **5.15x faster**) | Headless Edge (`1600x1000`, SwiftShader), median of 6 |

### Real field set block sizes (`p2_pick`, `2` fields × `355` samples)
- Old `/api/fe_fields/scale` JSON: `126,184` bytes
- Compact `fe_scales` JSON: `17,355` bytes (7.27x smaller plain)
- Compact `fe_scales` gzip-6: `1,633` bytes
- Full shot answer (`effort: true, fe: true`): `9,548,443` bytes plain -> `806,679` bytes kept gzip-6

### Browser self-test (`?build=p2_pick&nodense=1&shadows=0&fecheck=1`, headless Edge SwiftShader)
- Setting change (`300 gr`): `scale_calls_after_setting = 0`, `has_fe_scales = true`, `fields_json_equal = true`
- Simulated old server (`fe_scales` stripped): `fallback_scale_calls = 1`, `fallback_max_diff = 0`, `fallback_ok = true`
- Same-run revisited-setting round trips (median of 6): `new_median_ms = 149.4 ms`, `old_median_ms = 769.6 ms`, `expand_median_ms = 0.8 ms`, `speedup_ratio = 5.15x` (`>= 3.0x`)
- All GPU-1 checks remain passing (`vertex_probe_ok`, `ramp_probe_ok`, `no_upload_ok`, `programs_ok`, `legend_ok`, `screen_pixel_ok`, `guards_ok`, `console_errors = []`).

### Not verified
- **Phone over the network:** real mobile hardware and Wi-Fi/cellular transfer times were not measured in this run (verified locally in headless Edge on the PC).

## Decisions
1. **Decided:** Keep `SERVICE_PATCH` and `ENDPOINT_PATCH` exact, and preserve `"cache": {"status": "computed", ...}` on cold HTTP requests via `TwinService._just_computed` (keyed by thread id).
   - *Alternatives:* Have `timeline_gz` skip computing on a miss, or let cold HTTP requests report `"hit (memory)"` on the second call into `SERVICE.timeline(...)`.
   - *Why:* `test_twin_api.py::test_cache_memory_disk_and_timings` asserts `p["cache"]["status"] == "computed"` on the first HTTP `POST /api/twin/timeline` for a new mass (where `TestClient` sends `Accept-Encoding: gzip` by default), while `run2/specs/FE-LIVE.md` specifies `timeline_gz` returns `None` on the request that computes the answer and `server.py` follows `ENDPOINT_PATCH`. Recording `(key, t0)` per thread when `timeline_gz` computes lets the immediate `timeline(...)` fallback in `twin_timeline` report `"computed"` without changing `TwinService`'s public API.
2. **Decided:** Switch `test_fe_tex_browser_selftest` from `--dump-dom --virtual-time-budget=90000` to `Headless` (`browser_life.py`, closed in `finally`).
   - *Alternatives:* Keep `dump_dom` with virtual time.
   - *Why:* Chromium's `--virtual-time-budget` quantizes `performance.now()` to virtual ticks (`10 ms` per async `fetch`), masking real wall-clock timings (`0 ms` for renders/expands, `10 ms` vs `20 ms` for fetches). Using `Headless` (already used by `test_ws2d.py` and `test_perf.py`) measures real wall-clock `performance.now()` and guarantees browser cleanup in `finally`.
3. **Decided:** Allow `X-Fe-Live-Old: 1` on `POST /api/twin/timeline` to bypass `timeline_gz` (falling through to `SERVICE.timeline` + Starlette `GZipMiddleware`).
   - *Alternatives:* Add a field to `TwinTimelineRequest` or compare `fe: true` against `fe: false` on `timeline_gz`.
   - *Why:* `timeline_gz` caches `(key, effort, fe_sig_or_None)` for `fe: false` as well, so calling `fe: false` without bypassing `timeline_gz` skips `GZipMiddleware` and measures `2.36x` (against an already-optimized timeline) instead of the pre-FE-LIVE path (`GZipMiddleware` + `/api/fe_fields/scale`). A request header keeps `TwinTimelineRequest` and normal responses byte-for-byte unchanged while letting `fe_check.js` benchmark the genuine pre-FE-LIVE code path in the same server process.
4. **Decided:** Pre-warm the default `250 gr` timeline in `test_fe_tex_browser_selftest` and guard `window.PX2V?.ready` at the top of `runFeCheck()`.
   - *Alternatives:* Edit `ws_v/a/a.js` to extend its 60 s boot-wait loop.
   - *Why:* On a cold `PX2_TWIN_CACHE_DIR` merge run under load, solving `ringdown` + `effort_block` + `compute_fe_scales` on the initial `POST /api/twin/timeline` plus loading the 3D scene can exceed `a.js`'s 60 s wait loop (`1200 * 50 ms`), causing `a.js` to call `feCheck()` while `window.PX2V.ready === false` (`TypeError: V.setLook is not a function`). Pre-warming `250 gr` before opening the browser keeps `boot()` well inside 60 s without touching `a.js`, and the `runFeCheck()` guard waits up to 180 s or surfaces `V.error` cleanly.
