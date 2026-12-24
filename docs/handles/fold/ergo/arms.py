"""HANDLE-ERGO: a static model of both arms while the bow is cocked in the air (plain numpy, under 200 MB).

Frame B for the bow (x forward, y left, z up). Person: x forward, y left, z up, origin midway between the shoulders.
Right hand holds the handle, left hand works the lever; the bow is symmetric about y = 0, so the other way round is the
mirror image and gives the same numbers (only the left / right strength differs, see ERGO.md).

For one posture everything he could adjust is searched for him: where he holds the bow, its pitch and yaw inside the
posture's band, both elbows, how the hand sits round the grip, and at every lever angle how much the lever hand pulls
towards the holding hand (never over 120 N in all). So a result is the BEST he can do with that handle, not the average.

Reported as "share": each load or angle divided by its own published limit. The worst share is what decides; every one
of them is kept in the output, none is weighted.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAD = math.pi / 180

# ---- the bow (HANDLE-CONCEPT's interface.py, copied values; test_against_concept() compares them)
PIVOT = np.array([-334.0, 0.0, -16.0])
RAKE, FOLD0, REACH, DEPTH, HAND_U0, HAND_BREADTH = 18.0, 150.0, 76.0, 42.0, 13.0, 96.0
ARM_PIVOT, GRIP_RADIUS = np.array([-229.8867, 0.0, 6.0]), 216.77
WEIGHT = 1.99 * 9.81                      # N, CAD mass (assumed densities)
COM_DOWN = np.array([-228.1, 0.0, 2.3])   # CAD 2026-12-07, whole bow in its Load configuration, today's handles
BRACE = np.array([-350.0, 0.0, -5.0])     # middle of the base plate where a hip or belly can push
LOOP = np.array([-368.0, 0.0, -14.0])     # middle of today's TopHandle cross bar (bbox and side view of the CAD mesh)
HAND_CAP = 120.0
ALPHA = np.array([35., 55., 72., 86., 98., 110., 125., 139.7])
# boxes that hold the bow's parts, x, |y|, z (part boxes of the CAD mesh px2_2026-12-22): limbs, middle, cams and strings
BOXES = np.array([[[-345, -60], [55, 89], [-13, 60]], [[-345, -10], [0, 24], [-28, 36]], [[-83, -30], [56, 118], [-15, 60]]], float)
ARM_R = 40.0                              # half thickness of a forearm (assumed)

# ---- people. ANSUR II 2012, 4082 men, percentiles computed from the public file (mm)
SIZE = {"small": dict(biac=384, ua=307, fa=244, palm=107, chest=211, k=0.56),
        "median": dict(biac=415, ua=335, fa=267, palm=116, chest=253, k=1.0),
        "large": dict(biac=447, ua=365, fa=295, palm=127, chest=298, k=1.4)}
# k: strength against the median man (assumed; 0.56 = 4.5 / 8 N m, the 5th percentile man of ERGO_SOURCES C1)
# ---- largest torques of a median man, N m (sources in ERGO.md)
MAX = dict(rad=8.0, uln=7.5, flex=12.2, ext=7.1, pron=13.5, sup=16.2, elb_flex=75.1, elb_ext=52.8, sho=58.1)
SHARE_OK = 0.5                            # half of the maximum: 3 s of effort once a minute (Potvin, quoted)
ANG = dict(rad=15.0, uln=25.0, flex=45.0, ext=50.0, pron=60.0, sup=60.0, elev=60.0)   # DGUV red limits; turn assumed
GREEN = dict(rad=10.0, uln=10.0, flex=20.0, ext=25.0)
NEUTRAL = 70.0                            # grip against forearm, little-finger side (65 +- 7 measured, 70 usual)


def stroke(alpha=ALPHA):
    s = np.array(json.loads((HERE / "stroke.json").read_text(encoding="utf-8"))["stroke_alpha_deg_hand_N"])
    return np.interp(alpha, s[:, 0], s[:, 1])


def dot(a, b):
    return np.sum(a * b, axis=-1)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)


def roty(p, deg):
    """Turn (x, z) of p about y, clockwise with the front on the right (the folding direction)."""
    c, s = math.cos(deg * RAD), math.sin(deg * RAD)
    return np.array([c * p[0] + s * p[2], p[1], -s * p[0] + c * p[2]])


def handle(fold=FOLD0, rake=RAKE, pin=(0.0, 0.0), lean=0.0, tilt=0.0, slide=0.0):
    """Folded grip: centre of the hand and direction neck -> free end, frame B.
    pin: shift of the folding pin (x, z) with the grip down staying where it is; lean: extra backward turn of the folded
    grip about its own middle (more = like more fold, without lifting the hand); tilt: folded grip leaning sideways
    (free end to the left); slide: hand moved towards the free end."""
    a = rake * RAD
    ax, nrm = np.array([-math.sin(a), 0, -math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
    web = np.array([-214.2 - REACH + 5.0 * math.tan(a), 0, -30.0])
    c = web + ax * (HAND_U0 + HAND_BREADTH / 2 + slide) + nrm * DEPTH / 2
    P = PIVOT + np.array([pin[0], 0, pin[1]])
    G, g = P + roty(c - P, fold), roty(ax, fold + lean)
    if tilt:
        c, s = math.cos(tilt * RAD), math.sin(tilt * RAD)
        r = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
        G, g = P + r @ (G - P), r @ g
    return G, g


def com(G):
    """Balance point with the folded handle: today's 343 g of handles out, about 100 g at the pin and 200 g in the hand in."""
    out = np.array([-306.0, 0, -36.0])    # mass-weighted centre of what goes away (CAD 2026-12-07)
    return (1990 * COM_DOWN - 343 * out + 100 * np.array([-335.0, 0, 0]) + 200 * G) / (1990 - 343 + 300)


def lever(alpha):
    a = np.asarray(alpha) * RAD
    z = np.zeros_like(a)
    p = ARM_PIVOT + GRIP_RADIUS * np.stack([np.cos(a), z, -np.sin(a)], -1)
    return p, np.stack([-np.sin(a), z, -np.cos(a)], -1), np.stack([-np.cos(a), z, np.sin(a)], -1)   # hand, pull, inward


def arm(side, S, p, g, sw, sz, psi=None, extra=0.0, ref=None):
    """Arm holding a bar at p with the thumb towards g. side -1 right, +1 left. sw: elbow swing outwards (rad).
    psi: hand turned round the bar (None: wrist neither flexed nor extended, plus `extra`)."""
    L1, L2, dw = sz["ua"], sz["fa"], 0.62 * sz["palm"]
    g = np.broadcast_to(g, np.broadcast_shapes(g.shape, p.shape)) if psi is None else g
    c70, s70 = math.cos(NEUTRAL * RAD), math.sin(NEUTRAL * RAD)

    def limb(m):
        w = p - m * dw
        d = w - S
        D = np.linalg.norm(d, axis=-1)
        over = np.maximum(D - 0.985 * (L1 + L2), 0) + np.maximum(abs(L1 - L2) + 60 - D, 0)
        Dc = np.clip(D, abs(L1 - L2) + 60, 0.985 * (L1 + L2))
        dh = d / np.maximum(D, 1)[..., None]
        a = (L1 ** 2 - L2 ** 2 + Dc ** 2) / (2 * Dc)
        h = np.sqrt(np.maximum(L1 ** 2 - a ** 2, 1))
        down = np.zeros_like(dh)
        down[..., 2] = -1
        v1 = unit(down - dot(down, dh)[..., None] * dh)
        v2 = np.cross(dh, v1) * side * -1
        v2 = np.where((v2[..., 1:2] * side) < 0, -v2, v2)
        e = S + a[..., None] * dh + h[..., None] * (np.cos(sw)[..., None] * v1 + np.sin(sw)[..., None] * v2)
        return w, e, unit(w - e), over

    if psi is None:
        f = unit(p - S)
        for _ in range(4):
            q = unit(f - dot(f, g)[..., None] * g)
            if np.any(extra):
                b = np.cross(g, q)
                q = np.cos(extra)[..., None] * q + np.sin(extra)[..., None] * b
            w, e, f, over = limb(c70 * g + s70 * q)
        m = c70 * g + s70 * q
    else:
        q1 = unit(ref - dot(ref, g)[..., None] * g)
        m = c70 * g + s70 * (np.cos(psi)[..., None] * q1 + np.sin(psi)[..., None] * np.cross(g, q1))
        w, e, f, over = limb(m)
    u = unit(e - S)
    gp = unit(g - dot(g, m)[..., None] * m)
    pn = np.cross(gp, m) * -side
    zr = unit(-(u - dot(u, f)[..., None] * f))
    yr = np.cross(zr, f) * -side
    fm = dot(f, m)
    gf = gp - dot(gp, f)[..., None] * f
    return dict(w=w, e=e, f=f, u=u, m=m, gp=gp, pn=pn, zr=zr, over=over, S=S, side=side,
                rad=np.arctan2(-dot(f, gp), fm) / RAD, ext=np.arctan2(dot(f, pn), fm) / RAD,
                pron=np.arctan2(dot(gf, yr), dot(gf, zr)) / RAD,
                elbow=180 - np.arccos(np.clip(dot(u, f), -1, 1)) / RAD, elev=np.arccos(np.clip(-u[..., 2], -1, 1)) / RAD)


def torques(A, H, T, ex=lambda q: q):
    """Muscle torques (N m) when the hand pushes the object with force H and turns it with T (N mm, about the wrist)."""
    v = {k: ex(A[k]) for k in ("w", "e", "f", "m", "gp", "pn", "zr")}
    s = -A["side"]
    te = np.cross(v["w"] - v["e"], H) + T
    up = np.zeros(3)
    up[2] = 1.0
    fw, uw = 17.0, 21.0                                    # N, forearm with hand, upper arm (assumed, 78 kg man)
    cf = v["e"] + 0.5 * (v["w"] - v["e"])
    te = te + np.cross(cf - v["e"], up * fw)
    ts = np.cross(v["w"] - A["S"], H) + T + np.cross(cf - A["S"], up * fw) + np.cross(0.45 * (v["e"] - A["S"]), up * uw)
    return dict(rad=dot(T, np.cross(v["m"], v["gp"])) / 1e3, ext=-dot(T, np.cross(v["m"], v["pn"])) / 1e3,
                pron=-dot(T, v["f"]) * s / 1e3, elbow=dot(te, np.cross(v["f"], v["zr"])) / 1e3,
                shoulder=np.linalg.norm(ts, axis=-1) / 1e3)


def shares(t, k):
    pm = lambda x, a, b: np.maximum(x / a, -x / b) / (SHARE_OK * k)
    return dict(wrist_side=pm(t["rad"], MAX["rad"], MAX["uln"]), wrist_flex=pm(t["ext"], MAX["ext"], MAX["flex"]),
                turn=pm(t["pron"], MAX["pron"], MAX["sup"]), elbow=pm(t["elbow"], MAX["elb_flex"], MAX["elb_ext"]),
                shoulder=t["shoulder"] / (SHARE_OK * k * MAX["sho"]))


def angles(A):
    pm = lambda x, a, b: np.maximum(x / a, -x / b)
    return dict(bend_side=pm(A["rad"], ANG["rad"], ANG["uln"]), bend_flex=pm(A["ext"], ANG["ext"], ANG["flex"]),
                bend_turn=pm(A["pron"], ANG["pron"], ANG["sup"]), arm_lift=A["elev"] / ANG["elev"])


# ---- postures (assumed): bounds of x, y, z of the hand (mm), yaw, nose-down pitch, roll (deg)
POST = {
    "level": dict(b=[(150, 520), (-260, 60), (-480, -60), (-45, 45), (-10, 15), (-15, 15)]),
    "nose down": dict(b=[(150, 520), (-260, 60), (-480, -60), (-45, 45), (15, 50), (-15, 15)]),
    "nose up": dict(b=[(150, 520), (-260, 60), (-480, -60), (-45, 45), (-50, -10), (-15, 15)]),
    "hip, pushed against the body": dict(b=[(-40, 260), (-340, -200), (-600, -330), (-30, 45), (-20, 40), (-15, 15)], brace=True),
    "on its side": dict(b=[(150, 520), (-260, 60), (-480, -60), (-60, 60), (-25, 30), (75, 105)]),
}
RFRAC = np.array([-0.3, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0])


def in_boxes(q):
    """How deep (mm) a forearm's skin is inside the bow's boxes, for points q in frame B (deepest point)."""
    p = np.stack([q[..., 0], np.abs(q[..., 1]), q[..., 2]], -1)[..., None, :]
    d = np.maximum(np.maximum(BOXES[:, :, 0] - p, p - BOXES[:, :, 1]), 0)
    return np.maximum(ARM_R - np.linalg.norm(d, axis=-1), 0).max(-1)


def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch), np.cos(roll), np.sin(roll)
    o, z = np.ones_like(yaw), np.zeros_like(yaw)
    mk = lambda *r: np.stack([np.stack(q, -1) for q in r], -2)
    return mk((cy, -sy, z), (sy, cy, z), (z, z, o)) @ mk((cp, z, sp), (z, o, z), (-sp, z, cp)) @ mk((o, z, z), (z, cr, -sr), (z, sr, cr))


def evaluate(X, G, g, sz, post, thumb_lever, detail=False, rfrac=RFRAC, off=None, alpha=ALPHA, limit=HAND_CAP, scale=1.0, lever_free=False, hold_free=False):
    """X (N, 8): hand x, y, z, yaw, pitch, roll, elbow swing, hand round the grip. Worst share for each row."""
    N, brace = len(X), post.get("brace")
    R = rot(X[:, 3] * RAD, X[:, 4] * RAD, X[:, 5] * RAD)
    G0, C0 = X[:, :3], com(G)
    world = lambda q: np.einsum("nij,...j->n...i", R, np.asarray(q, float) - G)
    ys = sz["biac"] / 2 - 35
    SR, SL = np.array([0, -ys, -30.0]), np.array([0, ys, -30.0])
    gw, fx = R @ g, R[:, :, 0]
    # "round the grip" is counted from the bow's forward direction, or from its up direction when the grip itself points forward
    H = arm(-1, SR, G0, gw, X[:, 6], sz, psi=X[:, 7], ref=R[:, :, 2] if abs(g[0]) > 0.98 else fx)
    pB, tB, nB = lever(alpha)
    h = stroke(alpha) * scale
    A = len(alpha)
    pw = world(pB) + G0[:, None]
    tw, nw = np.einsum("nij,aj->nai", R, tB), np.einsum("nij,aj->nai", R, nB)
    rmax = np.sqrt(np.maximum(limit ** 2 - h ** 2, 0))
    if off is not None:                    # he always pulls `off` degrees off square, instead of the best he can find
        rmax, rfrac = np.minimum(h * math.tan(off * RAD), rmax), np.array([1.0])
    rf = rfrac
    br = np.array([0.0, 30.0, 60.0]) if brace else np.array([0.0])
    fr = np.repeat(rf, len(br))
    bb = np.tile(br, len(rf))
    F = (h[None, :, None] * tw)[:, :, None] + (rmax[:, None] * fr[None])[None, :, :, None] * nw[:, :, None]       # N A R 3
    W = np.array([0, 0, -WEIGHT])
    Bv = bb[None, None, :, None] * fx[:, None, None]
    cw, bw = world(C0) + G0, world(BRACE) + G0
    e2 = lambda q: q[:, None, None]
    T = -(np.cross(pw[:, :, None] - e2(H["w"]), F) + np.cross(cw - H["w"], W)[:, None, None] + np.cross(e2(bw - H["w"]), Bv))
    Hf = -(F + W + Bv)
    th = torques(H, Hf, T, e2)
    sh = shares(th, sz["k"])
    hold = np.max(np.stack(list(sh.values())), 0)
    # lever hand: elbow swing x hand roll
    SW, EX = [q.ravel() for q in np.meshgrid(np.array([-20, 10, 40, 70, 100.]) * RAD, np.array([-30, 0, 30.]) * RAD)]
    gl = (R[:, :, 1] * thumb_lever)[:, None, None]
    L = arm(1, SL, pw[:, :, None], gl, SW[None, None] * np.ones((N, A, 1)), sz, extra=EX[None, None] * np.ones((N, A, 1)))
    ex = lambda q: q[:, :, None]                                                                                    # N A R K
    Fk = F[:, :, :, None]
    tl = torques(L, Fk, np.cross(pw[:, :, None, None] - ex(L["w"]), Fk), ex)
    sl = shares(tl, sz["k"])
    al = angles(L)
    toB = lambda q: np.einsum("nji,n...j->n...i", R, q - G0.reshape((N,) + (1,) * (q.ndim - 2) + (3,))) + G
    hit = np.max(np.stack([in_boxes(toB(L["w"] + t * (L["e"] - L["w"]))) for t in (0.1, 0.4, 0.7, 1.0)]), 0)
    torso = sz["chest"] / 2
    front = lambda q, room: np.where(np.abs(q[..., 1]) < 165, np.maximum(torso + room - q[..., 0], 0), 0)
    lev = np.maximum(np.max(np.stack(list(sl.values())), 0), np.max(np.stack(list(al.values())), 0)[:, :, None])
    lpen = L["over"] + hit + front(L["e"], -40) + front(L["w"], 30)
    lev = lev + 0.02 * ex(lpen)
    kbest = lev.argmin(-1)
    levb = np.take_along_axis(lev, kbest[..., None], -1)[..., 0]
    levb = levb * 0 if lever_free else levb          # lever_free: judge the holding arm alone
    hold = hold * 0 if hold_free else hold            # hold_free: judge the lever arm alone
    tot = np.maximum(hold, levb)
    pick = (tot + 0.05 * (hold + levb) + 0.1 * np.abs(fr) * rmax[:, None] / limit).argmin(-1)
    J = np.take_along_axis(tot, pick[..., None], -1)[..., 0]
    ah = angles(H)
    J1 = J.max(1) if hold_free else np.maximum(J.max(1), np.max(np.stack(list(ah.values())), 0))
    # the bow and arms stay out of the body
    hh = np.max(np.stack([in_boxes(toB(H["w"] + t * (H["e"] - H["w"]))) for t in (0.1, 0.4, 0.7, 1.0)]), 0)
    pen = hh + front(H["w"], 30) + front(G0, 60) + (0 if brace else front(bw, 40)) + front(H["e"], -40) + H["over"]
    cost = J1 + 0.02 * pen + 0.03 * J.mean(1)
    if not detail:
        return cost
    i, a = 0, np.arange(A)
    r = pick[i]
    kb = kbest[i, a, r]
    lim = lambda q: q[i, a, r]
    out = {"worst_share": float(J1[i]), "penalty_mm": round(float(np.max(pen[i])), 1),
           "lever_penalty_mm": round(float(lpen[i, a, kb].max()), 1),
           "pose": dict(zip(("x", "y", "z", "yaw", "nose_down", "roll", "elbow_swing_rad", "round_grip_rad"), X[i].round(2).tolist())),
           "hold_angles": {q: round(float(H[q][i]), 1) for q in ("rad", "ext", "pron", "elbow", "elev")},
           "hold_share": {q: round(float(lim(v).max()), 2) for q, v in sh.items()},
           "hold_angle_share": {q: round(float(v[i]), 2) for q, v in ah.items()},
           "lever_share": {q: round(float(v[i, a, r, kb].max()), 2) for q, v in sl.items()},
           "lever_angle_share": {q: round(float(v[i, a, kb].max()), 2) for q, v in al.items()},
           "hold_torque_peak": {q: round(float(lim(v)[np.abs(lim(v)).argmax()]), 1) for q, v in th.items()},
           "lever_hand_N": round(float(np.linalg.norm(F[i, a, r], axis=-1).max()), 0),
           "along_grip_N": round(float(np.abs(dot(Hf[i, a, r], gw[i])).max()), 0),
           "along_grip_signed": [round(float(v), 0) for v in dot(Hf[i, a, r], gw[i])],
           "across_grip_N": round(float(np.linalg.norm(Hf[i, a, r] - dot(Hf[i, a, r], gw[i])[:, None] * gw[i], axis=-1).max()), 0),
           "push_with_forearm": round(float(np.max(dot(Hf[i, a, r], H["f"][i]))), 0),
           "brace_N": float(bb[r].max()),
           "off_square_deg": [round(float(v), 0) for v in np.arctan2(rmax * fr[r], h) / RAD],
           "wrist_side_Nm": [round(float(v), 1) for v in lim(th["rad"])],
           "wrist_flex_Nm": [round(float(v), 1) for v in lim(th["ext"])],
           "lock_unfold_Nm": [round(float(v), 1) for v in
                              -np.cross((pB - PIVOT), (h[:, None] * tB + (rmax * fr[r])[:, None] * nB))[:, 1] * -1 / 1e3]}
    out["geom"] = {q: v.round(1).tolist() for q, v in dict(
        hold_shoulder=SR, hold_elbow=H["e"][i], hold_wrist=H["w"][i], hand=G0[i], lever_shoulder=SL,
        lever_elbow=L["e"][i, a, kb], lever_wrist=L["w"][i, a, kb], lever_hand=pw[i], R=R[i].ravel()).items()}
    return out


def search(G, g, size="median", posture="level", seed=0, start=None, gens=70, n=40, bounds=None, **kw):
    """Differential evolution over the posture; both ways of taking the lever's bar are tried."""
    sz, post = SIZE[size], POST[posture]
    b = np.array((bounds or post["b"]) + [(-0.6, 2.0), (-3.1, 3.1) if abs(g[0]) > 0.98 else (-1.6, 1.6)], float)
    best = None
    for thumb in (1, -1):
        rng = np.random.default_rng(seed)
        X = b[:, 0] + rng.random((n, len(b))) * (b[:, 1] - b[:, 0])
        if start is not None:
            for j, s in enumerate(start):
                X[j] = np.clip(s, b[:, 0], b[:, 1])
        c = evaluate(X, G, g, sz, post, thumb, **kw)
        for _ in range(gens):
            i = rng.integers(0, n, (3, n))
            V = X + 0.6 * (X[c.argmin()] - X) * rng.random((n, 1)) + 0.65 * (X[i[0]] - X[i[1]])
            V = np.where(rng.random(V.shape) < 0.85, V, X)
            V = np.where((V < b[:, 0]) | (V > b[:, 1]), b[:, 0] + rng.random(V.shape) * (b[:, 1] - b[:, 0]), V)
            q = evaluate(V, G, g, sz, post, thumb, **kw)
            X, c = np.where((q < c)[:, None], V, X), np.minimum(q, c)
        k = c.argmin()
        if best is None or c[k] < best[0]:
            best = (float(c[k]), X[k].copy(), thumb)
    out = evaluate(best[1][None], G, g, sz, post, best[2], detail=True, **kw)
    out.update(cost=best[0], x=best[1].tolist(), thumb_lever=best[2])
    return out
