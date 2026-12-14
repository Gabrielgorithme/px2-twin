# TRIG-STOPS: size the nut and sear open stops for the release impact (open since TRIG-HW, 12-03)

TRIG-HW §7 (docs/handoffs/TRIG-HW.md) left this open: at release the nut reaches its open stop with about 0.09-0.21 J
(assumed), and a hard Ø2 stop pin "would see about 1.6 kN and 4.2 GPa in bending: it would not survive". It asked for a
dynamic release model before the first full-draw shot. Nothing has closed it since. The 12-14 trigger hardware review
(docs/reviews/TRIGGER_HW_REVIEW_2026-12-14.md, idea 2) flagged it as the one safety matter: a snapped hardened pin loose
in the latch. The coordinator queued it under Gabriel's rule "scientifically honest".

1. **Dynamic release model:** rigid-body nut + sear + string, with stop compliance, at the real latched loads (331-408 N
   from the current shot model) and at 600 N. Label every input (simulated, measured, assumed). Get the impact energy and
   the peak stop force for each stop, against a stop stiffness sweep.
2. **Stop designs he can make** (DESIGN_LOCK hobby rules: stock parts, garage work at most, he prints TPU and cuts POM,
   no hard anodising): compare at least three, for example an elastomer or POM sleeve on a stock pin, a moved stop
   where the lever arm or the space is better (the sear rides the nut rim unchanged from 25 to 60°, so the stop angle
   has room), a sprung stop, or a stop on a larger part. For each: peak force and stress, fatigue over a stated shot
   count, what happens if the soft part wears or is left out, and the static stop angles TRIG-HW set (they must still
   hold, or the latch rows are re-checked).
3. **Recommend one**, with the CAD change written as steps (hole positions, sizes, parts). Don't edit his CAD: he sees
   the result first.
4. If the bench sheet's stepped first shots (100 N upward, inspecting both stop pins) need changing, say how.
Don't loosen any limit. Hand in docs/handoffs/TRIG-STOPS.md, plain summary first, then ## Decisions. Heavy scripts
under 3 GB.
