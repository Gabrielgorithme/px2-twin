# SEAR-BEARING: can the sear roller be a stock bearing? (Gabriel 12-14)

His words: "sear roller : I thought it was a bearing, wouldn't it be easier ?"

Today, according to HW-BUY's list: a machined Ø6 roller turning on nine Ø1 needle rollers. The needles are Ø1 x 5.8 stock,
each ground to 4.80, around a 2 x 7 dowel axle (P22, P23). It rolls on the 7075-T6 release block. TRIG-NOBLOCK
established the contact: Ø6 roller on 7075-T6, p0 906 / 841 / 716 MPa at 600 / 517 / 375 N aligned, against shakedown at
1162 MPa.

## Study
1. Find stock miniature bearings that fit the roller's envelope: OD 6, the width the slot allows, and a Ø2 bore or what the
   axle could become. For example 692ZZ / MR62 (2x6x2.5 or x3), 682 (2x5x2.3), MR63 (3x6x2.5), and full-complement or
   needle versions. Give the exact dimensions, the static and dynamic load ratings (C0, C) from the maker's data, and the
   price from Gabriel's sources (Amazon.fr → AliExpress → French → EU).
2. Check each candidate against the real loads:
   - the roller force at latch and at break, with the 600 N latch limit (DESIGN_LOCK);
   - static capacity: 600 N against C0, and dry-fire or shock if the trigger sims give one;
   - the outer ring on the 7075 block: Hertz with the ring's real OD and width, against the same shakedown basis as
     TRIG-NOBLOCK;
   - the trigger's break feel, if the OD or the rolling friction changes (TRIG-HW / TRIG-NOBLOCK models).
   Label every number simulated, hand calculation or assumed.
3. If a bearing works: say what changes in the CAD (the roller part, the axle, the slot width, the plates' holes) and on
   the shopping list. Write the CAD edit as exact steps, but don't apply it to Gabriel's CAD; he decides. If no stock
   bearing carries the load, say so plainly, with the numbers, and give the simplest stock alternative (for example a
   hardened ground dowel or a stock needle as the roller itself, a bigger bearing with a reshaped block, or a plain
   bushing).
4. Recommendation in one paragraph: the easiest and cheapest option that keeps every margin.

Hand in docs/handoffs/SEAR-BEARING.md: a plain summary first, then ## Decisions. Don't change the frozen D2 nut.
