# SEAR-7075C: can the sear be made of 7075-T6? Numbers check of Gemini Carbon's top 3 + Gabriel's thin-sleeve route (Gabriel 12-16)

Gabriel 12-16, his words: "Yes. Main priority is: being able to make it out of 7075 aluminum." (to turning the thin-sleeve
study into a numbers check of Gemini's top 3 plus his thin-sleeve route). Earlier: "once the part is drawn, I'll take a
look and see if I can make it geometrically stronger so I can use 7075 or steel I can machine"; "I don't think the
elastomer has to be that huge, I was thinking a thin sleeve, which would make the lobe less invasive".

## Inputs (read)
- docs/sear_ideas/GEMINI_CARBON_IDEAS_2026-12-16.md (Gemini 4 Carbon, big-picture pass; its numbers are ESTIMATES, check
  every one you use). Its root cause: the latch load now closes in the cheeks (~185 MPa, u 0.28); what forces 4140 is the
  post-shot open-stop impact (0.27-0.47 J from the frozen nut) caught in < 0.8 mm on a ~6 mm arm by the 14.2 mm² tooth
  (861 MPa at 600 N); the sleeve beside the lobe forced the lobe step (0.12 mm lock-pin wall).
- SEAR-CHK, SEAR-BUSH, STOPS-CAD, TRIG-STOPS, TRIG-STOPS2 handoffs; DESIGN_LOCK (nut frozen, 600 N hard check, 25k
  cycles at 408 N, 7075-T6 allowables as the design lock states them; hobby rules).

## Goal
For each route, does an ALL-7075-T6 sear (hardened stock pins/dowels/rollers allowed where the design already has
them) pass every check: 600 N hard check, 25k cycles at 408 N, the 15 N pull floor and creep (TRIG rules), fretting at
pressed pins, wear at the stop, the spring-leg seat margin, clearances >= 0.20 mm over the whole swing. If not all-7075,
the lightest change that gets there (e.g. hybrid 7075 core + steel cheeks) as a fallback, clearly second.

## Routes (in Gemini's ranking, plus Gabriel's)
1. Inverted stop: TPU block (+ thin cap) in the sear's centre, hitting a bare Ø3 dowel; no sleeve, no lobe step.
2. Refinement suite: full-buttress tooth (fill the R1.1 undercut), lock pin moved (SEAR-CHK option A), TPU cap
   <= ~70-75 MPa, centre plate geometry as needed — in 7075.
3. Trigger-pocket stop: the sear's Ø7 roller caught by a TPU arc concentric with the trigger pivot (11 mm arm); check
   no trigger torque/finger slap, the trigger neck (2.94 mm section) FE.
4. Gabriel's thin sleeve: 0.6-1.0 mm TPU skin on the stop pin with the cushioning moved into TPU grommets in the frame
   plates (Gemini concept 3), or any other thin-sleeve arrangement that passes.
For each: geometry sketch (2D), clearance sweep, stop energy and I_sear, TPU strain (<= 0.40 at 408 N, <= 0.60 at
600 N) over the accepted reels, stop force, converged FE (CalculiX, on Winder via the runner) of the 7075 sear at
408 N / 25k and 600 N, pins and dowels, and what else it loads (Tensioner, trigger, plates).

## Rules
No CAD edit, no SolidWorks: 2D/paper/FE only. Nut frozen. No limit changed. Label simulated / hand / estimate.
Report, don't decide: Gabriel redesigns the sear himself from this.
## Handoff
docs/handoffs/SEAR-7075C.md: plain answer first ("7075 works with route X, margins …" or "no route gets 7075 below …,
the closest is …"), a one-page comparison table, pictures of each route's sear outline vs today's, then details.

## Start from the two 12-14 studies (added 12-16 22:45: this task was first queued under the id SEAR-7075, which already existed)
- docs/handoffs/SEAR-7075.md (12-14) and docs/handoffs/SEAR-7075B.md (12-14, 5 000-shot life) already said "the sear
  stays steel" for today's shape. Reuse their FE and check scripts (sear7075_fe.json, docs/sear_7075b/) instead of
  redoing them, and do not overwrite their files: write everything under docs/sear_7075c/ and docs/handoffs/SEAR-7075C.md.
- For each route, say how it fixes each row those studies failed on, by name:
  1. cheek strength at 600 N against the guaranteed-minimum 7075 values (3-6 % over between nose dowel and pivot, and at
     the pivot hole);
  2. trigger creep with the aluminium sear's extra bending (4.02-4.14° against 4.0°) without the lightest pull dropping
     under 15 N;
  3. the roller-fork hole-edge fatigue (11 % over; SEAR-BUSH has since removed the centre-plate fork: re-check what is
     left);
  4. the stop hitting a single 1.75 mm cheek.
- Then SEAR-CHK's new rows (lock-pin wall 0.12 mm and its option A, the tooth at 600 N on the stiffest TPU reel).
