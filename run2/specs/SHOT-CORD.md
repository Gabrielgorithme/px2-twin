# SHOT-CORD: which cord stiffness counts in a normal shot, and do the fatigue rows hold with it

## Why
The normal shot is sized at 1376 N in the cable, with a cord of EA 222.5 kN. The dry fire uses his real cord at its stiffest, 313 kN. The auditor of DRYFIRE-SETTLE ran a 190 gr shot with 313 kN: cable 1436, string 805, axle 1872, limb end 1679 N, against 1376 / 627 / 1764 / 1488 N in the design table. The string is 28 % higher. These loads repeat every shot, so they decide fatigue life.

## Steps
1. From the sources the project already has (BAL-04, STRING-DATA, DRYFIRE-REJUDGE, the Dynaflight 97 data): which stiffness is right for a shot, at its speed and load level, with a band. The same cord can't have two values without a reason: say the reason or use one value.
2. The shot at that value and its band with SETTLE's model (`docs/dryfire/settle/model.py`) and the twin's, 190 gr and the other bolts he can choose. Does the present model with free cam or the tied one describe the shot better? Say what a slow-motion or paper-tab check on the finished bow would show.
   - Not from SHOT-SEAM's EA 75 kN rows (clamp 1076 N at 154 gr, 875 N at 250 gr): its auditor found those peaks at beta -9.05 and -7.27 mm, outside the stretch table, which ends at -6 mm. Inside the table the maxima are 790 and 750 N. Run a soft cord on the solved past-brace poses, as the dry fire does, or call its peak extrapolated. Check the same for every cord you use: is the peak inside the table?
   - The normal shot at 41.5 to 41.7 m/s (250 gr, refined shot model of 12-22/23) against 40.7 in the twin and 40.3 in the bolt table: say which one the project should quote, and why they differ.
3. Every fatigue row that follows (cam string post, string, axle, limb clamp, knob, nut, trigger parts): old against new u, cam margin at least 1.3, target u 0.85. Solve again only what passes 0.8 by scaling.
4. A table for CAD-RESYNC-LAST: which typed loads change, where, from what to what. Change none here.

## Done when
One shot load set with its band and reason, the fatigue table old against new, and a plain paragraph for Gabriel.

## Size and budget
- Size: 2.5 agent-hours. Test budget: 10 min. Memory class: light, unless a part is solved again. needs_sw: none. Audit tier hint: full

## Out of scope; stop and park if
The twin's displayed loads, his CAD, any limit; new strings.
