# SEAR-7075B: can the sear be 7075-T6 after all? (re-check at the 5 000-shot life)

SEAR-7075 (docs/handoffs/SEAR-7075.md) kept the sear plates in steel on three points: fatigue at 10^5 cycles (F3 311
vs 303 MPa, F5 409), the pull floor (14.8 vs 15 N), and S9' (486 vs 503 MPa, 3 % short). Since then:
- design life 5 000 shots, metal fatigue judged at 25 000 cycles (DESIGN_LOCK, Gabriel 12-14);
- hold rule R6 one-sided, more hold preferred within pull 15-45 N and creep 2-4° (TRIG-HOLD sets the rest);
- TRIG-STOPS design S changes the sear's lobe (step, 2.0 mm rib), pin D Ø3, and the sear stop is a TPU sleeve.
Gabriel mills the sear himself; 7075 would spare him milling hardened steel.

Re-run SEAR-7075's checks with today's inputs, same models and sources (say which):
1. Fatigue at 25 000 cycles (F3, F5 and any other cycle-counted row), with the S-N source and scatter stated.
2. The pull floor and creep at TRIG-HOLD's rest setting (docs/handoffs/TRIG-HOLD.md), across its Monte Carlo.
3. S9' and every static row: at 600 N, against 7075-T6's guaranteed minimum (not typical). A static row that fails
   stays a fail: don't move the limit; say what small geometry change would pass it, if any.
4. With design S's geometry: the rib under the spring leg, the lobe against the TPU sleeve at the release impact
   (TRIG-STOPS' loads), the latch face, the bushing/roller seat, wear of the latch face over 25 000 cycles.
5. Sear compliance's effect on B2 creep (3.984 → 4.053° in steel; 7075 is ~2.7x more compliant).
Verdict: 7075 or steel, row by row, plain. No CAD. Hand in docs/handoffs/SEAR-7075B.md, plain summary first.
