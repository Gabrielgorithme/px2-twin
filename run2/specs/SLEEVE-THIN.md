# SLEEVE-THIN: could a thin TPU sear sleeve work, and how much less would the lobe step cut? (Gabriel 12-16)

Gabriel 12-16: "I don't think the elastomer has to be that huge, I was thinking a thin sleeve, which would make the lobe
less invasive."

## Where it stands (read, don't redo)
- STOPS-CAD (12-15): eccentric TPU sear sleeve OD 6.5 on the Ø3 dowel (bore 2.9, 0.4 off-centre, 8.35 long), 2.15 mm of
  rubber facing the sear; the sear lands on it with the R3.30 hollow of its tooth; the lobe step's arcs are sized from
  the sleeve (R4.951351 = |sleeve centre| − 3.45).
- TRIG-STOPS2 (12-15): 1.75 mm of rubber was crushed through at 408 N; with 2.15 mm the sleeve strain is 0.358 vs 0.40
  (long life) at 408 N and 0.463 vs 0.60 at 600 N, on the softest accepted reel (54.3 MPa); the sear stops at −39.3°
  (spring-leg seat margin 9.2°).
- SEAR-CHK (12-16, in rework for bookkeeping): the lobe step leaves 0.120 mm to the Ø1.5 lock-pin hole (fails);
  the tooth fails at 600 N on the 143.5 MPa reel (861 MPa), passes up to a ~75-78 MPa reel cap; fatigue 0.88 at
  408 N / 25k in the specified steel; 7075 / C45 / S355 fail.
So: a soft, thick sleeve protects the tooth; a thin sleeve crushes. Gabriel's idea trades those. Find out by how much.

## Job (paper + FE on Winder via the runner if needed; no SolidWorks, no CAD edit)
1. Sweep the rubber thickness facing the sear (e.g. 0.75 → 2.15 mm; OD and eccentricity accordingly) and the reel
   (54.3 → 143.5 MPa), with the same sleeve law TRIG-STOPS2 used. For each: sleeve strain vs 0.40 / 0.60, the sear's
   stop angle and spring-leg margin, the stop force into the tooth and the lock pin, the tooth stress (scale SEAR-CHK's
   converged FE), and the lobe step it needs (how much less it cuts; wall to the lock-pin hole).
2. Say whether any thin sleeve passes everything, and if not what else would make it pass (longer/wider contact,
   a second sleeve, a stop placed elsewhere, a different stop material), each with numbers. Ideas only: no part changed.
3. One picture: the sear profile with today's lobe step vs the thin-sleeve step, same scale.
## Rules
No limit changed. Label simulated / hand / assumed. This feeds Gabriel's own sear redesign: report, don't decide.
## Handoff
docs/handoffs/SLEEVE-THIN.md: plain answer first (yes / no / only if …, with the numbers), then the sweep table.
