# The bow hangs with a bolt on: what can be done

**Chosen: order A (approved by Gabriel 12-24, the coordinator's recommendation).** It is in `docs/trigger_hw/bench_sheet.md` section 6. Not tried yet.

State: trigger pulled, string still back on the nut, bolt on, lever home. Frame B, mm. Nothing here has been tried.

## What the positions say
| Fact | Value | Label |
|---|---|---|
| Lever meets the bolt | at 10.5° (250 gr), 11.5° (154 and 190 as drawn), 12.0° (400); the twin uses 10.4° for all. Home is 7.0°, the rear stop 139.7° | CAD geometry, nominal |
| What meets it | the carriage's middle spacer, from below, under the front of the shaft or the point | CAD geometry |
| String now / the bolt's front end | x -183 / -3 to 12 (400 to 250 gr) | twin / drawn bolts |
| String's farthest forward, a shot with a 250 gr bolt | x -27 | simulated |
| String's farthest forward, no bolt (dry fire) | x +114, about 100 past the body's front | simulated |
| Clearance of the tang in the nut's claws | 0.25 each side | assumed design sizes |
| Push of the hold arm on the bolt | 1.5 N, so about 1 N to slide the bolt | simulated / hand estimate, friction assumed |

- **The lever cannot come back.** The spacer comes up under the shaft. The bolt is light (10 to 26 g) and held by 1.5 N, so in
  the real bow the carriage would most likely push its front up off the rail, and its nock off the string, with the bow
  loaded (reasoning, not simulated).
- **Bolt off by hand:**
  - *Sideways:* the plates stand beside it, and the tang pushes on the nut's claws. No.
  - *Upwards:* the hold arm is over the tail, and the fingers are in the string's path. No.
  - *Forwards:* the only free way out. It touches neither nut nor string. But the hand is in front of a loaded bolt, and once the
    nock has left the string a release is a dry fire that whips the string 100 past the front.
- **A dry fire can break the bow.** It pulls about 5050 N in each cable (simulated on assumed inputs, band 4620-5350; DRYFIRE-SETTLE,
  `docs/established/DRYFIRE-SETTLE.md`): the cams, the Tensioner and the cable knob would bend for good, and the cable may break.
- **If it goes while the bolt is still seated**, it is a normal shot. That is the harmless outcome, if it points at the backstop.

## The orders
**A. Leave the bolt on and let it be a shot (chosen).**
1. Keep it pointed at the backstop, normal grip, finger off the trigger. Do not touch the lever or the bolt. Wait 30 seconds.
2. Pull the trigger again, fully, and hold it. It may do nothing: the nut is held by friction, not by the trigger.
3. Still hanging: rest the bow on a padded support, still pointed at the backstop, nobody beside or in front. From behind, look that the bolt's
   nock is still on the string; if it is not, stop. Pull the trigger back with a cord and hold it, keep head and hands behind the body,
   and tap the rear of the body with a soft mallet.
4. It goes as a normal shot. Then clean, grease, and test 11 before the next one.

What can go wrong: it goes when not expected (harmless while it points at the backstop); the tap shifts the bow (so support it
first); the bolt has slid forward off the string (then it is a dry fire, which can break the bow and throw pieces: look from behind before tapping,
never reach in); it never goes
(then stop and think, B is the last resort). Step 3 is the one exception to "don't knock anything"; that rule
keeps applying whenever hands are near the string.

**B. Bolt out forwards with a long tool, then today's order.** Long pliers on the front end, pull straight forward 200, then lever
back, string on the carriage, let down. What can go wrong: a release at the start shoots the bolt past the hand; later it is
a dry fire with the string reaching 100 past the front, where the tool is. That dry fire would bend the cams, the Tensioner and the
cable knob, and the cable may break (simulated, about 5050 N in the cable), with a hand and a face close by. In A the bolt stays on the
string, so a release is a normal shot; in B every release after the first few mm is a dry fire. Only as a last resort, with the arm out to
the side beyond the limbs' reach.

**C. The order before 12-24 (lever first, then the bolt).** Not possible with a bolt on. **With no bolt on it stays right**: the lever goes all
the way back and nothing is in its way.

## The other orders, checked the same way
| Where | Order | Verdict |
|---|---|---|
| Bench sheet §6, letting down | "no bolt, hold the lever, ..." | right |
| Bench sheet §4 test 11, slow release | no bolt, lever held | right; a hang there is the no-bolt case |
| Bench sheet §4 test 9 | bolt on whenever the trigger is touched | right; a hang there is the bolt-on case |
| Bench sheet §7, card | bolt off, cock, check, "only then a bolt" | right but incomplete: the bolt only fits with the lever home (10.4° or less) |
| Bench sheet, unloading a cocked bow with a bolt on | no order written | gap: the hand is in the same places. Shooting it into the backstop avoids it |
| Play's "?" note, letting down | "pull the lever to the rear stop again" | now says "with no bolt on" |
| Play and timeline, loading | bolt on from about 28° | fixed: from 10.4° |
