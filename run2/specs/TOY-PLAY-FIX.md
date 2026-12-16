# TOY-PLAY-FIX: Play does nothing on the real twin server (Gabriel 12-16: "clicking 'play' doesn't really do anything … I can't drag the lever")

Diagnosis (coordinator's subagent, 12-16, measured on Gabriel's twin server, port 8791, real GPU):
- The front end loads; `toy/mode.js:56` waits for both packs. `GET /api/twin/toy_pack?part=lever` never answers:
  the lever pack is baked on demand inside the request (`px2_twin/twin/toy_pack.py` ~596-610 → `lever_model.bake_lever`),
  cached only when finished, and a second request starts a second bake. A bake took 827 s in a separate process
  (cocking pack 0.1 s). Each Play click starts another bake; the server then also stops answering cached endpoints
  (`/api/twin/mechanism_geometry` pending for 240 s+, so the left panels say "waiting for the geometry") — inferred
  starvation, not seen directly.
- `viewer.js` ~3476-3479: the Play link does preventDefault() then waits silently, so a click looks like nothing.
- UX: the visible bottom-bar "Play" is the timeline's `#tl-play`; the mode link is only in More > Modes. Its title
  still says "step 2: geometry only".
- Once, right after entering Play (with a cached pack, port 8799), the lever went NaN ("lever NaN° · hand", NaN in
  the section drawings); Reset cleared it; not reproduced.
- Headless tests pass because their fixtures bake/cache the pack beforehand: the real first-use path is untested.

Fix:
1. Bake the lever pack once per build, never twice at once: at server warm-up (like the twin pre-warm) and/or a
   single background bake that answers 202 "warming" (as mechanism_geometry does), with a lock. Find out why the bake
   takes ~14 min and say whether it can be made faster without changing its numbers (same pack bytes or within the
   TOY-LEVER-REF tolerance, shown).
2. mode.js: show "Play: preparing…" at once on click, retry on 202, and a clear error after a timeout; never a silent
   wait. Keep the twin look (DESIGN_LOCK): only the Play strip/message, off by default outside Play.
3. Make the mode easy to find without changing the default page look: e.g. the Play link's title and text say what it
   is ("Play: drag the lever"), stale "step 2: geometry only" fixed. Do not touch `#tl-play`.
4. Find and fix the one-off NaN lever on entering Play (likely an uninitialised angle before the first pack frame); a
   test that enters Play from a cold cache and checks the lever angle is finite.
5. A test of the real first-use path: server with an EMPTY toy cache, click Play, expect the preparing message, then
   toy.on once the bake ends (use a small/fast bake fixture only if the real one can't fit the budget; say so).
No threshold, budget or wait changed in existing tests.
