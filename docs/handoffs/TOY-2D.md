# TOY-2D: Play mode, the 2D views follow your hand

## In plain words

In Play, the 2D windows of the workstation now follow what you do with the mouse, the same as the 3D view:

- The trigger section, the carriage, the pin (or top) view, the cam and the linkage drawings move with the lever,
  the latch, the trigger and the shot, frame by frame. They draw exactly the poses the 3D view shows (checked at ten
  states, see the table).
- The draw-force, hand-force and limb-strain plots keep the sims' curve and add a live dot where you are now, with a
  thin trail of the path since the last Reset. Let go of the lever and the hand dot drops to zero while the bow follows
  its curve; in the shot the limb-strain dot runs at the nock's draw as the shot sim says, off the slow-pull curve.
- The string tension and bolt speed plots fill in live while the shot plays (the shot sim's own run for the bolt you
  fired, drawn up to where the slow-motion clock is).
- The latch plot turns into "latch forces against the trigger angle" in Play: the latch sim's curves for the cocked
  bow as background, your finger force as a live dot and trail, the trigger pull limit and the break marked.
- The read-out list and the colour legend's "max" line show the live values. Nothing in the windows keeps showing a
  timeline value while Play is on; things that have no live value say so ("—", or a short grey note on the plot).
- Leaving Play gives the timeline's windows back exactly as before; with Play off nothing changes.

Status: done; the checks are in the tables below and in `px2_twin/web/3d/test_toy_2d.py` (report `audit_out/toy_2d_report.json`).

## What is drawn from where (Play only)

| Window | In Play it shows | Source (label) |
|---|---|---|
| trigger section, carriage, pins / top, cam, linkage | the live sample's poses, shapes and scalars; part fill = Play's live effort block | live sample (toy models and packs: simulated / reduced model, as each field says); effort: TOY-LOADS live block |
| draw force vs draw | sims' curve (timeline answer) + live dot (string_force_N at draw_mm) + trail | live sample; during the shot no dot: the shot sim records no per-instant force on the nock (the timeline says the same) |
| hand force vs draw | sims' curve + live dot (hand_force_N: the hand spring's force, 0 on a released lever) + trail | toy lever model (simulated, reduced model) |
| limb strain vs draw | sims' curve + live dot + trail; in the shot x = the nock's draw s_mm, y = limb strain on beta | cocking pack / shot pack (simulated) |
| iglidur pressure vs draw | grey note: not in the toy pack, no live value | — |
| tension, bolt speed vs time | axes only until a shot; then the shot pack's records up to the replay clock, the live point at the end | toy pack part=shot (BAL-03 + ringdown, simulated) |
| latch contacts | x = trigger angle; nut-sear and sear-trigger force (pulling) and finger force pulling / letting back at the build's latched force; live finger dot + trail; trigger pull limit line; "held from" and "break" marks | toy pack part=trigger (latch_contact statics, simulated); finger: toy trigger model (reduced model) |
| read-outs | the live sample's values, "—" where it has none; the first row says "live" and who holds the string | live sample |
| contour legend | effort: max of Play's live block ("(Play, now)"); FE colours on: the legend is hidden (its peak, load and status belong to a timeline sample) | TOY-LOADS live block |
| strip lanes (timeline) | the timeline's curves, no cursor | — |
| layout b tiles | live values (phase tile says "Play") | live sample |

## Decisions

1. **One hook, not a second state machine.** viewer.js gets `S.hooks.live`, run after every Play frame `applyLive`
   draws (payload = Play's one-sample payload) and once with `null` when Play ends (from `endLive`, just before
   Play's leave sets the timeline's u again, which runs the timeline's frame hooks). Alternatives: polling
   `PX2V.toy` from the workstation (a second clock, frames missed) or calling the windows from toy/mode.js (the toy
   would know the page's windows). The hook keeps the direction the workstation already has (the viewer tells the
   windows; the windows only draw).
2. **The Play side is a new file loaded on demand** (`ws/play2d.js`, by `import()` on the first live frame): the
   default page and Play-off pages request nothing new; workstation.js only gains the hook and two guards
   (`cursorAll` does nothing while Play is on, so a stray timeline frame-hook run, e.g. an effort toggle, cannot
   write timeline values; the strip does not scrub the timeline in Play).
3. **Sections get no new code path:** they are handed the live sample with `i = null` (the cam/top views' "nearest
   cam pose" hold is index-based and is not used: the live sample always has the cams). Their fill is Play's live
   effort block (TOY-LOADS), never the timeline's; with the effort colours off in the 3D view Play evaluates no block
   and the parts are the no-value grey (honest: no number is shown that Play did not compute).
4. **Pose check reads both sides independently:** `Section2D.begin()` records the poses each draw places parts with
   (`drawn`, plus a draw counter); the test reads the 3D side from the Animator's placement matrix M times the part's
   CAD pose and recovers origin and angle about the pose axis. Parts the 3D view does not move (static in the part
   map) are listed as skipped, not compared.
5. **The shot's draw-force dot is withheld.** The shot sim does not record the string force on the nock per instant
   (cycle_adapters lists it as missing, per shot only). Deriving it here (2 Tp sin of the leg angle) would be a new
   number from the windows; the plot shows a short grey note instead and the trail of the cocking stays.
6. **The shot's draw axis is the nock's draw s_mm** (shot pack: "nock draw from brace"), the same quantity as the
   draw plots' draw_mm (draw_force's nock draw from brace); the limb strain in the shot is the shot pack's bow table at
   beta. That is where the dot leaves the slow-pull curve.
7. **Tension and speed fill from the pack's own records,** not from the frames drawn: the trail is the shot sim's
   samples with t <= the replay clock plus the live point, so a slow or fast frame rate does not change the curve.
   Before any shot in Play the axes stay (the timeline's curves are the timeline's bolt, which may not be Play's).
8. **The latch plot changes axis in Play** (trigger angle instead of the timeline's u); its timeline settings are
   saved and restored on leave. "Hold limit": the trigger pull limit line (latch_trigger_pull check, the timeline's
   own limit line) plus the break angle and the start of the friction-held band as marks.
9. **Trails reset with Play's Reset / Half draw / Cocked / Ready** (toy/mode.js `doReset` bumps
   `live.payload.resetGen`, one line); a finished shot does not clear them, so the shot's path stays visible until
   the next reset. A trail keeps at most 4000 points (then every second point is dropped: display only).
10. **No per-frame DOM rebuild:** the read-outs are built once on entering Play and then only their text nodes are
    rewritten when the text changes; the plots' base layers are drawn once on entering (and once per new shot run
    for the time plots), every frame redraws only the cursor canvases.
11. **Layout b** reads its tiles from the live sample in Play (same mapping as the read-outs, `PX2WS.liveValue`);
    layout c only stops following the timeline phase in Play (it shows no values of its own).
12. **Play's windows survive the timeline's own refreshes.** A twin answer arriving during Play (choosing a bolt asks
    one), or the workstation finishing its boot after Play started, refills the timeline's plots; the latch and shot
    plots then get Play's axes back at once (`Play2D.replot`) and the live state is drawn again, instead of waiting
    for the next moving frame. Found by the test (the latch plot was back on the timeline's axis after a bolt change).
13. **Effort colours follow Play's block when it is written.** TOY-LOADS writes the live block at Play's 10 Hz read-out
    tick, after the frame is drawn; the viewer now runs the live hook again when the block changes, so the sections'
    fills and the contour max equal the block the 3D view shows (they lagged one frame before; found by the test).

## Assumed

Nothing new. Every value drawn is a field of Play's live sample, of TOY-LOADS' live block or of a toy pack record.

## Measured in the test (headless, p2_sized, layout a; `audit_out/toy_2d_report.json`)

| Check | Result |
|---|---|
| Section poses vs 3D view, 11 states (rest, lever at 40 / 87 / 126 deg, half draw held, free flight, cocked, trigger at 2 deg, after a stray timeline frame-hook run, shot at 1.2 ms and 4 ms) | 16-17 part poses per state over 6 views (pins view off screen in layout a); worst 3.7e-14 mm, 0 deg (limit 0.01 mm, 0.01 deg). Skipped: the trigger section's carriage when it is outside that view on both sides (the section's PERF-W2D redraw skip: same picture) |
| Snap-back (lever let go at half draw) | hand dot 0 N at 67.5 mm draw; the sims' pull curve there 37.8 N (simulated, reduced model vs carriage_statics) |
| Shot, limb strain at the nock's draw | 0.7287 % at s = 138.6 mm vs 0.7315 % on the slow-pull curve; 0.5632 % at 115.1 mm vs 0.5672 % (simulated, shot_dynamics replayed vs draw_force) |
| Tension / speed fill | 22 then 73 shot-pack records drawn, equal to the pack's records up to the replay clock (1.2 ms, 4 ms) |
| Latch plot | x = trigger angle 0-3.84 deg; trigger pull limit 45 N; "held from" 2.98 deg, "break" 3.55 deg (toy pack part=trigger) |
| 40 Play frames (lever pulled and let go) | 0 elements added, 0 plot base redraws, 315 cursor redraws, 166 section redraws |
| Read-outs, contour max, layout b tiles | equal to the live sample / live block at every state; after leaving Play the timeline's read-outs, latch plot and strip cursors are back |

Tests run: see the result block of the session.
