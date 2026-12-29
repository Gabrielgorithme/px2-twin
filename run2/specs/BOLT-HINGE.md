# BOLT-HINGE: does the bolt hold arm's little hinge screw survive a dry fire?

## Why
The bolt hold arm (spring arm that presses the bolt down) turns on an M2 screw in its bracket. EAR-AND-NECK (12-28) estimates by hand that an 8.8 screw bends at about 118 N, while the dry fire load used for the bracket is 280 N (the string's push on the arm, worst of 30 runs). With all of it at the arm's real place the spring hole's rim would read 466 MPa (u 2.42). Whether 280 N ever reaches the hinge was never shown. His limit is one dry fire with no yield.

## Inputs to use, not re-derive
- `docs/handoffs/EAR-AND-NECK.md`, `docs/handoffs/FEWER-SCREWS.md`, `docs/handoffs/SMALL-PARTS.md` (the arm's stop screw in the bracket), `docs/fe/fewer_screws/ear.py`, and the dry fire runs behind the 280 N (say where the number comes from: which contact, how long, which direction)

## Files
- Change: `docs/fe/bolt_hinge/`, `docs/cad/FEWER-SCREWS/bracket_edit.py` if the bracket's hole changes, `docs/cad/BOLT-HINGE/`, `docs/handoffs/`
- Must not change: any CAD file, NutV2

## Steps
1. Free body of the arm in a dry fire: string's push, stop screw, spring, hinge. How much goes into the hinge, how much into the stop? Force against time if it is an impact. Hand calculation first; FE only if it decides something.
2. If the hinge sees more than it can take at 0.85: the cheapest cure in this order: the stop takes the load before the hinge does; a 2 or 3 mm steel pin instead of the threaded M2 (Gabriel likes pins, 12-27); 12.9 only if a stock source exists. Same bracket, no added set-up, the bolt's hold-down force unchanged (`BoltHold` numbers in the lock).
3. The spring hole's rim with the real load.

## Done when
One line: the hinge holds, or the change that makes it hold, with numbers, the buy list line and one picture in plain words.

## Size and budget
- Size: 2 agent-hours. Test budget: 5 min. Memory class: light. needs_sw: none. Audit tier hint: light

## Out of scope; stop and park if
A new shape of the arm, or a change of the bolt's hold-down.
