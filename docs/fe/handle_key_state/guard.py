"""HANDLE-KEY-STATE: does a handle solve stand in a real state? Used by docs/fe/handle_key_seat/seat.py (so by handle_rear/halves.py and CAD-RESYNC-REAR/handle_solve.py too) and by steps.py.
Why: on 2027-01-01 CalculiX called the first load step converged with the key still 2.5 mm out of place (its limit is 1 % of the largest move, and the key had flown 641 mm before any contact closed); the next step
settled on the wrong side of the lip's front edge and read u 6.3. docs/handoffs/HANDLE-KEY-STATE.md."""
import numpy as np

SINK = 0.01                                                        # mm. Good solves sink 0.0025 to 0.003 at 200 000 MPa/mm, the wrong ones 0.049 and 0.053
FRONT = -303.8                                                     # x of the lip's pressed middle, as drawn: -303.94 to -303.97 in good solves; the R0.4 front edge starts at -303.2; the wrong ones -303.73
KEY, HALF, LIP = 2, 0, 6                                           # body numbers of seat.py


def turn(X, U):
    """a body's turn about +y, degrees (least squares over its nodes)"""
    c = X.mean(0)
    r = X - c
    M = np.zeros((3 * len(X), 6))
    for a in range(3):
        M[a::3, a] = 1
    M[0::3, 4], M[0::3, 5], M[1::3, 3], M[1::3, 5], M[2::3, 3], M[2::3, 4] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
    return float(np.degrees(np.linalg.lstsq(M, np.asarray(U).ravel(), rcond=None)[0][4]))


def check(X, T, B, U, copen, cpress, how="down"):
    """X as drawn, T elements, B body of each, U moves, copen and cpress of the contacts. `wrong_state`: the reasons, empty when the solve may be used"""
    who = np.full(len(X), -1)
    for b in np.unique(B):
        who[np.unique(T[B == b])] = b
    on = np.isfinite(copen) & (copen < 0)
    sink = float(-copen[on].min()) if on.any() else 0.0
    o = {"sinks_mm": round(sink, 4)}
    why = [] if on.any() else ["nothing touches"]
    if sink > SINK:
        why.append(f"contact sinks {sink:.3f} mm, over {SINK}")
    if how == "down":
        p, k = on & (who == LIP), on & (who == KEY)
        key, half = (turn(X[i], U[i]) for i in (np.unique(T[B == b]) for b in (KEY, HALF)))
        o |= {"key_turn_deg": round(key, 3), "grip_turn_deg": round(half, 3), "key_tips_deg": round(key - half, 3), "lip_MPa": round(float(cpress[p].max())) if p.any() else 0,
              "lip_at": np.average(X[p], axis=0, weights=cpress[p]).round(2).tolist() if p.any() else None, "slots_MPa": round(float(cpress[k].max())) if k.any() else 0}
        if not p.any():
            why.append("the key is not on the lip")
        elif o["lip_at"][0] > FRONT:
            why.append("the lip is pressed on its front edge")
        if key < half:
            why.append("the key tips the wrong way")
    return o | {"wrong_state": why}
