# TWIN-SPEED: the twin loads fast on the phone and FE colours cost close to the materials view (coordinator 12-17)

Tier 1, no SolidWorks. Code only: no physics, no limit and no perf bound changes.

## What was measured (12-17, loopback on this PC and from Winder over Tailscale, GTX 1060)
1. **Phone loads are slow.** Cold phone load 283 s to ready: px2.glb 223 s, FE textures +35 s, link about 160 KB/s.
   `px2_twin/api/server.py:43` adds `GZipMiddleware` (level 9, no exclusions), so every binary is re-compressed on
   every request: px2.glb 18-47 s gzipped against 2.8 s raw on loopback; a 10.6 MB FE texture 73 s against 4.7 s.
2. **`/api/fe_fields` is rebuilt on every call** (`server.py` ~477-482): 10-30 s under load, 0.3 s alone.
3. **Remote-PC lag is the FE stress colours.** Materials view 264k triangles, 9-11 ms/frame; FE lite 389k triangles,
   21 ms, 2.1 MB uploaded per sample; FE full 779k triangles, 68 ms (about 12 fps). Why FE mode doubles or triples the
   triangles and re-uploads per step is not known; `px2_twin/web/3d/fe_limb_root.js` ~303 / ~377 is a suspect, not
   confirmed.

## What to do
1. **Compression:** exclude binary content types from on-the-fly gzip (application/octet-stream, model/gltf-binary,
   images, and the middleware's default exclusions), lower the level to about 5 for JSON, and serve px2.glb and the
   other large static binaries pre-compressed once (gzip bytes cached in memory or on disk, keyed on the file's mtime
   and size, with correct `Content-Encoding`, `Content-Length`, `Vary: Accept-Encoding` and caching headers; raw bytes
   to a client that does not accept gzip).
2. **`/api/fe_fields`:** cache the response keyed by `_fe_files_signature()` (and the query parameters) and serve the
   stored (gzip) bytes; a changed FE file must change the answer (test it).
3. **FE colours:** find the cause of the extra triangles and of the per-step upload, with numbers, and cut it so FE
   colours cost close to the materials view. The existing perf checks (`ratio_fe_on_vs_off` ≤ 1.15,
   `fe_uploads_per_step_vs_off`, and every other bound in `px2_twin/web/3d/test_perf.py`) must pass with their bounds
   unchanged. Never loosen a bound. Browser or timing tests that fail while the PC is busy are rerun once alone.

## Rules
- The twin's look is locked (DESIGN_LOCK, 12-09): same colours, same meshes on screen, same FE fields and scales.
  Any visual change can only be an option that is off by default.
- Nothing the server answers changes in content: same JSON, same binaries, only how they are encoded and cached.
- Tier 1: leave `established` / `superseded` empty in the result block.

## Handoff
docs/handoffs/TWIN-SPEED.md: plain summary first, then a measured before/after table: load times cold and warm
(loopback, and the phone or Winder link if reachable), frame ms and triangles for materials / FE lite / FE full,
uploads per sample. Then the cause found for point 3, and ## Decisions.
