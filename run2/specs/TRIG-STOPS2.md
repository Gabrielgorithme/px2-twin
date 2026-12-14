# TRIG-STOPS2: rework the sear stop (design S) for the sear head as it really is

SEAR-7075B (docs/handoffs/SEAR-7075B.md §3) found that TRIG-STOPS' design S sear stop meets the sear on its nose arm,
6.34 mm above the pivot, where the sear head is **only the two 1.75 mm cheeks**: the centre plate ends about 3.2 mm lower
(twin generator; CAD-D2 read `data/cad_snapshots/2026-12-03_CAD-D2_sear.json`, centre plate top z ≈ 12.6), and the nut's
7.0 mm slot is between the cheeks. The TPU sleeve (y −5.25…+2.85) bears on the −y cheek alone: 1.75 mm, not the 8.1 mm
TRIG-STOPS' sleeve law assumed. With w = 1.75 the sleeve strain at the bow's real load (408 N) is 0.61-0.92 against the
0.40 long-life limit, and 0.69-1.12 at 600 N against 0.60 once, steel or aluminium. The sear then swings deeper toward
the spring leg's reach (−48.5°).

The sear stays steel (SEAR-7075B; DESIGN_LOCK: Gabriel mills it from his own plate). Gabriel approved changing the
sear's shape (step and rib), pin D Ø2 → Ø3 and the plate boss for the stops (12-14).

1. **Verify the finding first** on the CAD export and the twin generator: where the sleeve meets the sear, which parts
   are at that height, the real contact width. If SEAR-7075B is wrong, say so with the evidence and stop.
2. **Rework the sear stop** so the impact is spread over enough width or a better place, with options such as:
   contact on both cheeks (a sleeve or a pad spanning the nut slot, if the nut's travel allows), moving the stop to
   meet the sear lower where the centre plate is (all three plates), a wider or longer sleeve, a different elastomer
   part, or a small change to the cheeks' nose. Keep design S's spring-leg seat (the rib) working, and keep the nut
   stop (design F) as it is unless the new sear stop affects it.
3. Re-run TRIG-STOPS' release model and latch rows (R1-R12) with the new stop, at the real load and at 600 N, and the
   TPU sleeve limits (0.40 long life at 408 N, 0.60 once at 600 N) with the 54.3 MPa reel floor; pin and cheek stresses
   (fatigue at 25 000 cycles, DESIGN_LOCK); the spring leg's reach margin.
4. Also note: with the steel sear's own bending counted, TRIG-HOLD's setting sits at 3.97-4.01° of creep (SEAR-7075B);
   say whether your change moves it, and keep bench test 5 as the check.
5. Update the CAD steps in a new section of docs/handoffs/TRIG-STOPS2.md (STOPS-CAD applies them), and the bench
   sheet if a step changes. No CAD edit here.
Hand in docs/handoffs/TRIG-STOPS2.md, plain summary first (what changes on which part, for Gabriel), then ## Decisions.
