"""SEAR-CAD: the one set of design-point constants every re-solved script reads (Part A1).

SEAR-7075D's hook.py:38-42/:72/:81, stop_dyn.py:33/:123 and pivot3d.py:41 held v -0.52 (axle B(-201.8449, 0.6459)),
rest -0.8053 deg, latch 2.8 deg, close 4.8 deg. The design (SEAR-7075D's latch twin, Gabriel 12-17 in principle):
  v = -1.00 mm along the latched force line from B2 (docs/sear_bush/bush_twin.py D_LINE, B2 axle B(-202.3461, 0.7846));
  trigger rest -1.55 deg; sear latch 5.49 deg (twin angle at v -1.00 with the lobe trim c 5.49, SEAR-7075D close_ear);
  close stop 7.71 deg (trigger pad 0.30, close_ear.json; the 0.40 filed pad of A5 is judged against this).
Frame B (x, z) mm; twin angle signs: sear + closing, trigger + pull.
Labels: assumed (design inputs), positions hand (vector sum).
"""
import numpy as np

PS = (-195.43266, 9.59015)          # sear pivot
PT = (-215.89, 6.0)                 # trigger pivot
B2 = np.array([-202.3461, 0.7846])  # B2 axle (moved +0.5 from B(-201.8642, 0.6512), docs/sear_bearing/od7_geom.json)
D_LINE = np.array([-202.3461 + 201.8642, 0.7846 - 0.6512]) / 0.5
D_LINE = D_LINE / np.linalg.norm(D_LINE)
V = -1.00
AXLE = tuple(float(c) for c in (B2 + V * D_LINE))
V_OLD = -0.52
AXLE_OLD = (-201.8449, 0.6459)
TH_REST = -1.55
TH_REST_OLD = -0.8053
A_LATCH = 5.49
A_LATCH_OLD = 2.8
A_CLOSE = 7.71
A_CLOSE_OLD = 4.8
TH_OVER = 19.871
A_OPEN_REST, A_CONTACT, A_LEG = -31.07, -34.0, -48.5
STACK = 0.276        # Wide linear stack between trigger and sear (outline 0.05+0.05, two pivots 2x(0.04+0.04), play 2x0.008)

if __name__ == "__main__":
    print("axle v-1.00", [round(c, 4) for c in AXLE], "shift from old", round(float(np.hypot(AXLE[0] - AXLE_OLD[0], AXLE[1] - AXLE_OLD[1])), 4))
