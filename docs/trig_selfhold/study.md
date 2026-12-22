# How a trigger is made to return when it is half pulled, and what applies to PX2

Sources read as search results 2026-12-21, not as full articles; they are workshop pages and catalogues, so they give the
principle, not a number for the angle.

**What real triggers do.**
- Three kinds of engagement: *positive* (pulling the trigger cocks the hammer slightly further, so its load pushes the
  trigger back), *neutral*, *negative* (the load helps the trigger open: unsafe). Factory triggers lean to positive; it
  costs a heavier pull ([thegunworks](https://thegunworks.blogspot.com/2015/11/angles.html),
  [jovianthunderbolt](https://jovianthunderbolt.blogspot.com/2018/01/searhammer-engagement.html)).
- The workshop check is ours (bench tests 2 and 2b): pull part-way, let go, the sear must re-engage by itself
  ([shootingillustrated](https://www.shootingillustrated.com/articles/2015/10/2/1911-advanced-hammer-and-sear-prep)).
- Crossbow patents describe roller sears to cut friction, plus a trigger return spring
  ([US 4,877,008](https://patents.google.com/patent/US4877008)). None found gives a hold angle.
- Full-complement needle rollers: friction coefficient 0.0025-0.0035 at the bearing
  ([Koyo](https://koyo.jtekt.co.jp/en/support/bearing-knowledge/8-4000.html)). On PX2's Ø2 axle inside a Ø7 roller that is
  about 0.001 at the rim. The twin's 0.005 at the rim is the cautious end.

**What sets it on PX2 (closed form, `shapes.py`).** The roller sits between the trigger pivot and the block. The hold is
the angle between the contact normal and the line to the trigger pivot; negative = the string pushes the trigger back.
- Pulling the trigger moves the hold towards opening by k = (R + r)(R - 3.5) / ((r + 3.5) R) degrees per degree
  (R 18.0 mm contact radius, r block face radius): 2.04 at r 6, 2.36 at r 4.
- The latch lets go when the string has beaten the return spring, at a hold of +e (e about 3.5 deg at 331 N).
- So: finger travel to the break = (h + e) / k, and the **hold at half of that travel = (e - h) / 2**, with h the hold at
  the latch. The radius drops out: only more hold at the latch (or a weaker spring) buys self-return.
- More hold alone makes the travel longer. A smaller face radius shortens it again. Doing both keeps the feel.
- Even with no hold left, the trigger's own spring still pushes back; ledger #3 asks the string to do it alone.

**The target (331 N, mu 0.30, rest -0.80 deg, nominal parts, springs at the end that opens most).**

| Term | Deg | Label |
|---|---|---|
| Roller friction the string must beat (0.005 at the rim) | 0.29 | assumed |
| Bench reading, 0.1 deg of rest x 1.0 | 0.10 | assumed reading, simulated slope |
| Part tolerances: worst of 16 draws (pivots ±0.048, block ±0.07, seats ±0.02, nut face ±0.08 mm) | 0.49 | simulated on assumed bands |
| Block leaning in its pocket (0.02 mm over 3 mm) | 0.10 | assumed, hand |
| Model scatter (step, sear deflection, outline) | 0.05 | simulated |
| Spring ends (134.4-143.7 and 40.5-43.1 N mm) | in the row | the row is run at the worst end |

Friction in full, the rest as a root sum of squares: **hold at half travel ≤ -0.8 deg**.

**The new block against it.** Its own tolerance draws scatter a little more (worst 0.59 deg instead of 0.49), so its own target
is -0.9 deg. Nominal hold -1.21 deg; worst draw -0.62; worst draw with the rest 0.1 deg light -0.50 (estimate). All still pushed back.
