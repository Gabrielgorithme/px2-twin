# SEAR-CHK: check the sear as STOPS-CAD drew it (lock-pin wall at the lobe step, the drawn tooth)

Study only: no part, limit or test changes. Any part change goes to Gabriel through the coordinator, with the numbers.

## Why (coordinator 12-15)
A rebuild of STOPS-CAD's sear (branch run2/STOPS-CAD 465a3957; pictures in `C:/PX2work/scratch/sear_view/`, scripts in
`src/`) found two things nobody has checked:
1. The lobe step's R3.45 arc passes about 0.22 mm from the Ø1.5 lock-pin hole in the centre plate and the -y cheek
   (the +y cheek keeps 1.53). The lock pin carries about 812 N (TRIG-CHK2). TRIG-STOPS checked the step's distance to
   the head (0.79), not to this hole. Measured on a mesh rebuild, not in the CAD.
2. TRIG-STOPS2's tooth numbers (427 MPa at 408 N, 25k cycles; 581 MPa once at 600 N) came from a 2D cut-line estimate
   on its own tooth (23.3 mm², 1.81 mm on the governing cut). The tooth drawn in the CAD is 14.2 mm², 1.77 mm on that
   cut, 1.31-1.46 mm along the hollow. STOPS-CAD ran no FE.

## Do
1. Measure in the CAD (SolidWorks, read-only measurement; do not save Gabriel's files) the minimum wall between the
   lobe step and the lock-pin hole on each of the three plates, and the drawn tooth's governing sections. Old vs the
   rebuild's numbers.
2. Check the lock-pin wall at 408 N (latched) and 600 N (hard limit), and fatigue at 25,000 cycles, with the loads of
   TRIG-CHK2 / TRIG-STOPS2 and the sear's material as assumed today (4140 Q&T, Sy 655): bearing / tear-out / net
   section, and FE of the plate if the hand check is near a limit. Same for the drawn tooth (FE on the real drawn
   shape, stop-sleeve loads 691 / 911 N on the softest accepted TPU, up to 1421 N on the stiffest).
3. Every number labelled simulated / hand estimate / measured; no limit changed. If anything fails or is marginal,
   stop and write the options (e.g. moving the lock pin, a smaller step radius) for Gabriel with numbers; do not
   change the CAD.
4. Note for Gabriel's own idea (GABRIEL_BACKLOG "Sear material"): give the same results re-scaled to 7075-T6 and to a
   machinable steel (e.g. C45 / S355 as delivered) as a table, labelled as scaling, not a simulation.

## Coordinator note 12-16 06:55
SEAR-BUSH (stock DIN 179 bush in the roller fork, slot widened if needed, applied to the CAD) started before this
task. Check the sear as it stands in the CAD and on main when you start, including any SEAR-BUSH change to the roller
fork (its 0.9 mm walls and the 0.99 mm lug ring are on the list of thin walls); say which version you checked.
