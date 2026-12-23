# TWINCODE: which bugs will Gabriel hit next in the twin

Read by eye on 12-22. **Nothing here was run**: every finding is a trace through the code. Paths are under `px2_twin/web/3d/` unless given. None has to be settled before cutting: they are page bugs, no design number changes.

## 1. Verdict
The next bugs are most likely around going into and out of Play: an answer or a playback started just before Play still acts on the page after Play is on. The second group is downloads asked only once: one failure at page load, or one short file after the page goes to light drawing, stays until a reload. The recent fixes themselves read sound.

## 2. Findings, worst first

**1. A bolt answer that arrives after Play has opened takes the 3D parts away from Play.**
- Clicks: open Shot, move the bolt weight (or EA, or dry fire), and while it says "computing" click Play. Pull the lever once the strip is there.
- Trace: `enterPlayOnce` (viewer.js:1719) does not look at `S.shot.pending`. The answer runs `applyPayload` (viewer.js:1952-1970), then `Animator.usePayload` (animate.js:591-592), which replaces the live payload set by `useLive` (animate.js:633). Play still asks for sample 0 (viewer.js:1603), and `pose()` / `shape()` now read sample 0 of the timeline: rest.
- Seen: the numbers and the gauge follow the hand, the 3D bow stands at rest. Reset does not help (only mode.js:698 calls `useLive`). After leaving, `endLive` (animate.js:644) puts the old bolt's motion back under the new bolt's numbers, until the next setting change.
- Sure: high on the path; the time window depends on how slow the server is. Tried to disprove: the 2D windows do handle this case (workstation.js:527, TOY-2D handoff item 12); the 3D parts have no such guard.
- Fix: while Play is on, put the new payload in the stored timeline, or wait for the pending answer at entry. Check: a test that delays that answer.

**2. One failed request at page load switches a whole feature off until reload, with little or no message.**
- Clicks: reload the page while the server is restarting or overloaded, so that one of these requests fails.
- FE colours: `loadCatalog` returns null on any error (fe_stress.js:773-785) and is called once (viewer.js:377). The "FE stress" button then lights up but the parts keep effort colours (va_look.js `setColour`, viewer.js:1068-1070). The Inspect drawer gives a wrong reason: "no FE fields discovered".
- 2D sections: five requests in one `Promise.all` (workstation.js:578); `getJSON` repeats only a 202 (65-73). One failure ends the boot (637), and the sections keep saying "waiting for the geometry" for good.
- String on the cams: `loadWrapGeometry` (viewer.js:1924-1949) keeps its error in `S.wrapError`, which only a debug call reads. The next bolt or EA change asks again.
- Sure: high on the code, unknown how often it happens. Searched for a second caller or a retry: none.
- Fix: the same few retries the FE field files have, then a plain message.

**3. Riser and rear limb holder colours stay at their baked load after one short or failed file.**
- Clicks: FE stress on, open Play on a busy PC, move the lever until light drawing turns itself on (frames over 20 ms for 2 s, mode.js:1396-1402). The files are then asked again as byte ranges.
- Trace: `_attachBasis` stops at `if (!b) return;` (fe_stress.js:1238). A short file gives null (1219). The part is already kept (1094), so nothing asks again. The mid and outer plates get 6 retries for exactly this fault (1148-1162: 19561 of 59364 bytes received, measured 12-22).
- Seen: these parts show scale 1, "basis tensors not loaded, shown at its baked load" (1580) until a reload.
- Sure: high that there is no retry; medium that the short answer also hits these files. **Lead for the queued TOY-FE-SHOT**: same parts, same `not_scalable`, same scale 1. Cause not shown.
- Fix: the same retry as `_attachMoving`.

**4. Automatic light drawing stays on after leaving Play, and no visible control turns it off.**
- Clicks: open Play on a busy PC, frames over 20 ms for 2 s, click Timeline.
- Trace: `setLite` calls `setLiteRender(true)` (viewer.js:1627). `leave()` (mode.js:1506-1543) never calls it with false. The chip that would undo it is hidden (toy.css:36).
- Seen: blurrier picture on a high-density screen, coarser FE colours. At the light level MidPlateV2's peak reads 23.0 % low (simulated, `docs/established/DMESH-LITE-PEAK.md`); the page marks it "≈".
- Also: hiding the tab does not clear the 2 s counter (1419), so one slow frame before and one after can turn it on.
- Sure: high. Only mode.js calls `setLiteRender`; neither the lock nor the TOY-PERF handoff says it should stay.
- Fix: `setLiteRender(false)` in `leave()`, clear `slowSince` when hidden.

**5. Trying several bolt weights in Play makes the last one wait behind all the others.**
- Clicks: cock with the lever, Load, then change the weight several times (or hold an arrow key on the slider: one grain per step), then pull the trigger.
- Trace: each change calls `selectBolt`, `loadBolt`, `ShotPlay.want` (mode.js:1644-1669), which never cancels the earlier request. The server bakes one at a time (`px2_twin/twin/toy_shot_pack.py`:925), also shared with its background grid (977). Off the 10-grain grid a bake takes 10-50 s on an idle PC (comment, mode.js:176). The shot gives up after 60 s (shot_play.js:29).
- Seen: my estimate, 4 new weights = 40-200 s, so "not fired, still computing". The timeline's slider keeps only the latest (shot.js:76-84).
- Sure: high on the path. Fix: wait about half a second after the last change, and keep one request plus the latest.

**6. Playback started while Play is preparing keeps running under Play.**
- Clicks: click Play, then the timeline's Play button while "Play: preparing…" shows.
- Trace: playback is paused once, before the tables load (viewer.js:1720-1721). The buttons stay until mode.js:403-404. After that `setU` runs every frame, and its hook (mode.js:1120-1124) forces Play to redraw every part.
- Seen: slow Play (which can trigger finding 4), and no button to stop it except leaving.
- Sure: high on the double work. Fix: pause again when Play is ready.

**7. Small: pressing R while the mouse holds the lever.** The reset clears `held` (core.js:60) but `doReset` (mode.js:1544) does not end the drag, so the lever ignores the hand (core.js:259) until the button is released. Sure: high. Fix: `grab.cancel()` and `tgrab.cancel()` in `doReset`.

## 3. Looked at and found sound
- A shot waiting for its data: failed, late and asked-again paths all end the wait; the lever is freed and the trigger re-arms.
- A hidden tab's time is not counted in the shot; FE loading goes on by timer.
- FE field and moving-load files are retried 6 times; the colour worker falls back to the page.
- Timeline bolt changes: only the latest runs, errors are shown. A build change reloads the page.
- Memory: shot data is kept per weight tried (about 2 MB for a dry fire, comment mode.js:2092): slow growth only.

## 4. Could not judge
- How often each timing window is hit, real frame rate, a real phone or browser: nothing was run.
- A graphics-card reset: the page has no handler for it; I could not trace what follows.
- Not read line by line: the tables in `toy/fe_live.js`, the drawing code in `ws/`, `twin/service.py`.
