"""TOY-TAB: carriage statics in the three friction senses (pulling, returning, frictionless).

``carriage_statics.sim._solve_point`` solves the rigid carriage on its slots with Coulomb friction acting against
REARWARD motion only (the cocking pull). Play mode also needs the lever coming back (the string pushes the carriage
forward, friction now acts rearward) and the frictionless value (the stored-energy part of the hand torque, and the
virtual-work cross-check). ``solve_point_sense`` is the same 3x3 statics with the friction coefficient multiplied by
``sense``: +1 pulling (bit-identical to ``_solve_point``, asserted in test_return_stroke.py), -1 returning, 0
frictionless. The normal-force sign iteration (N1, N2 change flank along the stroke) is kept as it is.

It also returns the SIGNED lever torque about the pivot (``tau_Nmm``) and the signed hand force at the grip
(``hand_signed_N`` = tau / grip radius), positive in the sense of the pulling hand. ``_solve_point`` reports |tau|;
the signed value tells a self-locking return (friction larger than the string's push) from a normal one.
Nothing in the carriage_statics sim reads this module: no sim output changes.
"""

from __future__ import annotations

import math

import numpy as np

from px2_twin.core.schema import DesignSpec
from px2_twin.sims.carriage_statics.sim import _lever_joint

SENSES = {"pull": 1.0, "return": -1.0, "frictionless": 0.0}


def solve_point_sense(design: DesignSpec, xR: float, F: float, sense: float) -> dict:
    """Carriage and lever at rear-pin x xR with string force F (N, forward on the seat), friction sense ``sense``.

    Same equations, unknowns (C midarm compression, N1 front-pin and N2 rear-pin normal forces) and sign iteration
    as ``carriage_statics.sim._solve_point``; mu is replaced by ``sense * mu``."""
    cg = design.carriage
    ps = design.plates_sliders
    lv = design.lever

    R = np.array([xR, cg.zR], dtype=float)
    Fp = np.array([xR + cg.dx, cg.zF], dtype=float)
    Q = np.array([xR + cg.qx, cg.zR + cg.qz], dtype=float)
    P = np.array(lv.pivot_B, dtype=float)

    J, _, _ = _lever_joint(P, lv.crank_radius_mm, lv.midarm_length_mm, Q)
    u = (Q - J) / np.linalg.norm(Q - J)

    C = 0.0
    N1 = 0.0
    N2 = 0.0
    conv = False
    s1 = 1.0
    s2 = 1.0

    if F > 0.01:
        mu = ps.mu * float(sense)
        hw = ps.slot_width_mm / 2.0
        cr = lambda p, f: (p[0] - R[0]) * f[1] - (p[1] - R[1]) * f[0]
        rhs = np.array([-F, 0.0, -cr(np.array([xR + cg.hx, cg.zs]), (F, 0.0))], dtype=float)
        for _ in range(20):
            c1 = np.array([Fp[0], Fp[1] - s1 * hw])
            c2 = np.array([R[0], R[1] - s2 * hw])
            A = np.array(
                [
                    [-u[0], mu * s1, mu * s2],
                    [-u[1], 1.0, 1.0],
                    [cr(Q, (-u[0], -u[1])), cr(c1, (mu * s1, 1.0)), cr(c2, (mu * s2, 1.0))],
                ],
                dtype=float,
            )
            det = float(np.linalg.det(A))
            if abs(det) < 1e-12:
                break
            C, N1, N2 = np.linalg.solve(A, rhs)
            n1 = math.copysign(1.0, N1) if N1 != 0.0 else 1.0
            n2 = math.copysign(1.0, N2) if N2 != 0.0 else 1.0
            if n1 == s1 and n2 == s2:
                conv = True
                break
            s1, s2 = n1, n2
    else:
        conv = True

    tau_raw = (J[0] - P[0]) * (C * u[1]) - (J[1] - P[1]) * (C * u[0])
    tau = abs(tau_raw)
    hand = tau / lv.grip_radius_mm
    # sign convention: the pulling sense's torque is positive (sign of the frictionless torque, which has the sign
    # of C for this branch); a returning solve with C < 0 (self-locking) comes out negative
    sgn_ref = _pull_sign(J, P, u)
    tau_signed = float(tau_raw * sgn_ref)
    lever_ang = abs(math.degrees(math.atan2(J[1] - P[1], J[0] - P[0])))
    jam = (not conv) or C < -1e-6 or max(abs(N1), abs(N2)) > 40.0 * max(F, 1.0)
    return dict(C=float(C), N1=float(N1), N2=float(N2), hand=float(hand), tau_Nmm=tau_signed,
                hand_signed_N=tau_signed / lv.grip_radius_mm, J=(float(J[0]), float(J[1])),
                lever_deg=float(lever_ang), u=(float(u[0]), float(u[1])), converged=bool(conv), jam=bool(jam),
                sense=float(sense))


def _pull_sign(J: np.ndarray, P: np.ndarray, u: np.ndarray) -> float:
    """Sign that makes the torque of a POSITIVE midarm compression positive (C > 0 is the pulling state)."""
    t = (J[0] - P[0]) * u[1] - (J[1] - P[1]) * u[0]
    return 1.0 if t >= 0.0 else -1.0
