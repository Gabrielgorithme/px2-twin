"""HOLDER-THREAD: the riser round the rear M4 of the rear limb holder, with real M4 x 0.7 threads instead of a bar glued into the hole.

    python -m docs.dryfire.holder_thread.thread <case> ...          -> thread.json      (cases: CASES below)

Cut-out: the riser within 3 mm of the screw's axis, n +4.0 (joint face) to 1.1 mm under the screw's tip; half of it, cut on the plane of symmetry z = 0.
- Edge of the cut-out (r 3 and the bottom): moves as in the full model (docs/dryfire/holder_cad and holder_ends.json solves), step by step.
- Joint face: the holder's contact pressure of the same solve, with friction 0.1 along the limb while the load is on.
- Screw: the full model's pull, side force and bending moment on the shank 1.5 mm above the joint, as forces.
  Cases ending in _H (the ones that count): only the pull is a force. The shank runs up to the head and the end section gets the full model's travel and turn
  seen from the same riser, so a thread that gives lets go of side force, as the real one does. _H3: the head travels 3 um further, more than the 2 um
  or so the holder really adds once the screws let go (holder_ends.json: 4.6 um when they let go of everything, :free), so it bounds the side force.
- Threads: ISO metric M4 x 0.7, tap drill 3.3; riser 6H mean pitch diameter 3.60, screw 6g 3.478 (mid-tolerance), so they touch on the
  pulled flanks only: real contact with friction. Rings, not a helix; the phase (where the first groove sits under the face) is a case.
  Groove bottom in the riser: a full round of radius rho (0.05 mm assumed: a tap's crest is about P/8 = 0.09 mm wide).
- 7075: yield 460, isotropic hardening; screw elastic. The first five solves (no "one_step" in thread.json) had kinematic hardening and four steps
  instead of four times. The same here: the swing (under 220 MPa peak to peak) is far from yielding back (2 x 460).
- Times: preload, load on, load off, load on. Load off (let_off): the full model's own let-off after a shot, where the slipped joint keeps some
  side force on the screw; without it (let_off False, or a dry fire) back to the preload state, the largest swing there can be.
Frame as docs/dryfire/holder/model.py (x along the limb, y out of the riser edge). Forces printed for the WHOLE screw.
Labels: thread sizes from ISO 965 tolerances, loads simulated, friction, rho and yield curve assumed, results simulated."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from tools.fe import ccx
from tools.fe.case import settings

HERE = Path(__file__).resolve().parent
OUT = HERE / "thread.json"
AX, FACE, RO, CUT, P = -54.5, 4.0, 3.0, 5.5, 0.7
T30 = np.tan(np.pi / 6)
R2N, R2S, BORE, RS_CREST, RHO_S = 1.800, 1.739, 1.65, 1.95, 0.10
AN, AS_ = R2N + P / 4 / T30, R2S + P / 4 / T30                      # radii where the flanks would meet
SHIFT = (AN - AS_) * T30 + 0.0003                                   # screw pulled up until its flanks touch (0.3 um overlap closes the contact)
K = 3.0e5
HEAD = 7.4                                                            # just under the screw's head (seat at 7.5: the 6 mm holder)
FULL = {"dry": ("HS_3bdba43dc5c034f8", "HC_dry_stock_h7_60LR20"), "shot": ("HS_47b4e2665f4451c6", "HC_shot_stock_100LR30")}


def groove_tool(gmsh, y, rho, rin):
    """One riser groove (void) in the r-y plane, open towards the axis."""
    g = gmsh.model.occ
    rc = AN - 2 * rho
    h = (AN - rin) * T30
    p = [g.addPoint(rin, y - h, 0), g.addPoint(rc + rho / 2, y - rho * np.cos(np.pi / 6), 0), g.addPoint(rc + rho, y, 0),
         g.addPoint(rc + rho / 2, y + rho * np.cos(np.pi / 6), 0), g.addPoint(rin, y + h, 0)]
    c = g.addPoint(rc, y, 0)
    ln = [g.addLine(p[0], p[1]), g.addCircleArc(p[1], c, p[2]), g.addCircleArc(p[2], c, p[3]), g.addLine(p[3], p[4]), g.addLine(p[4], p[0])]
    return (2, g.addPlaneSurface([g.addCurveLoop(ln)]))


def screw_gap(gmsh, y, r_out):
    """The gap between two screw teeth, centred on y, open outwards, round bottom."""
    g = gmsh.model.occ
    ap, rho = R2S - P / 4 / T30, RHO_S
    rc, h = ap + 2 * rho, (r_out - ap) * T30
    p = [g.addPoint(r_out, y - h, 0), g.addPoint(rc - rho / 2, y - rho * np.cos(np.pi / 6), 0), g.addPoint(rc - rho, y, 0),
         g.addPoint(rc - rho / 2, y + rho * np.cos(np.pi / 6), 0), g.addPoint(r_out, y + h, 0)]
    c = g.addPoint(rc, y, 0)
    ln = [g.addLine(p[0], p[1]), g.addCircleArc(p[1], c, p[2]), g.addCircleArc(p[2], c, p[3]), g.addLine(p[3], p[4]), g.addLine(p[4], p[0])]
    return (2, g.addPlaneSurface([g.addCurveLoop(ln)]))


def section(q):
    """2-D meshes (8-node quads, 6-node triangles) of riser (0) and screw (1). Returns nodes (r, y), elements, body, groove centres."""
    import gmsh
    first, rho, csk, fine, tip = q["first"], q["rho"], q["csk"], q["fine"], q["tip"]
    ys = [first - P * k for k in range(12) if first - P * k > tip - 0.5]
    bot = tip - 1.1
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    try:
        g = gmsh.model.occ
        ris = [(2, g.addRectangle(BORE, bot, 0, RO - BORE, FACE - bot))]
        rin = BORE - 0.03
        tools = [groove_tool(gmsh, y, rho, rin) for y in ys]
        if csk:                                                       # 90 deg countersink of radius csk at the face
            a = [g.addPoint(rin, FACE - (csk - rin), 0), g.addPoint(csk + 0.1, FACE + 0.1, 0), g.addPoint(rin, FACE + 0.1, 0)]
            tools.append((2, g.addPlaneSurface([g.addCurveLoop([g.addLine(a[0], a[1]), g.addLine(a[1], a[2]), g.addLine(a[2], a[0])])])))
        ris, _ = g.cut(ris, tools)
        ris = sorted(ris, key=lambda v: -g.getMass(*v))
        g.remove(ris[1:], recursive=True)                             # a loose sliver between a groove and the countersink
        ris = ris[:1]
        top = FACE + 0.7
        scr = [(2, g.addRectangle(0.4, tip, 0, RS_CREST - 0.4, top - tip)), (2, g.addRectangle(0.4, top, 0, 1.75 - 0.4, (HEAD if q["head"] else CUT) - top))]
        scr, _ = g.fuse(scr[:1], scr[1:])
        teeth = [y + SHIFT for y in ys]
        gaps = [teeth[0] + P * (k + 0.5) for k in range(-12, 3) if tip - 0.3 < teeth[0] + P * (k + 0.5) < top - 0.1]
        cut = [screw_gap(gmsh, y, RS_CREST + 0.03) for y in gaps]
        ch = [g.addPoint(1.50, tip - 0.01, 0), g.addPoint(2.05, tip - 0.01, 0), g.addPoint(2.05, tip + 0.54, 0)]
        cut.append((2, g.addPlaneSurface([g.addCurveLoop([g.addLine(ch[0], ch[1]), g.addLine(ch[1], ch[2]), g.addLine(ch[2], ch[0])])])))   # the screw's end chamfer
        scr, _ = g.cut(scr, cut)
        scr = sorted(scr, key=lambda v: -g.getMass(*v))
        g.remove(scr[1:], recursive=True)
        g.synchronize()
        f = gmsh.model.mesh.field
        ids = []

        def ball(r, y, h, grow=0.35, flat=0.0):
            i = f.add("MathEval")
            f.setString(i, "F", f"{h}+{grow}*Max(0,Sqrt((x-({r}))^2+(y-({y}))^2)-{flat})")
            ids.append(i)
        for k, y in enumerate(ys):
            h = fine if k < q["near"] else max(fine, q["far"])
            ball(AN - 2 * rho, y, h, 0.30, 1.3 * rho)
            ball(1.8, y + 0.2, q["flank"], 0.3, 0.15)
            if k == 0 and q["edge"]:                                  # the screw's crest corner on the first flank
                ball(RS_CREST, y + (AN - RS_CREST) * T30, q["edge"], 0.3, 0.05)
        f.setNumbers(f.add("Min", 99), "FieldsList", ids)
        f.setAsBackgroundMesh(99)
        for o, v in (("Mesh.MeshSizeExtendFromBoundary", 0), ("Mesh.MeshSizeFromPoints", 0), ("Mesh.MeshSizeFromCurvature", 0), ("Mesh.MeshSizeMax", 0.35), ("Mesh.MeshSizeMin", 0.004),
                     ("Mesh.Algorithm", 8), ("Mesh.RecombineAll", 1), ("Mesh.RecombinationAlgorithm", 1), ("Mesh.ElementOrder", 2), ("Mesh.SecondOrderIncomplete", 1)):
            gmsh.option.setNumber(o, v)
        gmsh.model.mesh.generate(2)
        tags, xyz, _ = gmsh.model.mesh.getNodes()
        pos = {t: i for i, t in enumerate(tags)}
        X = xyz.reshape(-1, 3)[:, :2]
        el, body = [], []
        for b, s in ((0, ris[0]), (1, scr[0])):
            for et, _, nd in zip(*gmsh.model.mesh.getElements(2, s[1])):
                n = {16: 8, 9: 6}[et]
                for row in np.array([pos[t] for t in nd]).reshape(-1, n):
                    c = n // 2
                    a = X[row[:c]]
                    area = 0.5 * np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])
                    if area < 0:                                      # all anticlockwise in (r, y)
                        row = np.r_[row[0], row[1:c][::-1], row[c:][::-1]]
                    el.append(row)
                    body.append(b)
        use = np.unique(np.concatenate(el))
        new = -np.ones(len(X), int)
        new[use] = np.arange(len(use))
        return X[use], [new[e] for e in el], np.array(body), ys
    finally:
        gmsh.finalize()


def sweep(X2, el, body, n_sec):
    """Half turn of n_sec equal sectors. Returns 3-D nodes, elements (CalculiX order), body, node -> 2-D node, node -> angle, corner flags."""
    corner = np.zeros(len(X2), bool)
    for e in el:
        corner[e[:len(e) // 2]] = True
    idx, XYZ, src, ang = {}, [], [], []
    for j in range(2 * n_sec + 1):
        th = np.pi * j / (2 * n_sec)
        for i in range(len(X2)) if j % 2 == 0 else np.nonzero(corner)[0]:
            idx[j, i] = len(XYZ)
            r, y = X2[i]
            XYZ.append((AX + r * np.cos(th), y, r * np.sin(th)))
            src.append(i)
            ang.append(th)
    E, B, S2 = [], [], []
    for j in range(n_sec):
        a, m, b = 2 * j, 2 * j + 1, 2 * j + 2
        for k, e in enumerate(el):
            c = len(e) // 2
            E.append([idx[a, i] for i in e[:c]] + [idx[b, i] for i in e[:c]] + [idx[a, i] for i in e[c:]] + [idx[b, i] for i in e[c:]] + [idx[m, i] for i in e[:c]])
            B.append(body[k])
            S2.append((j, k))
    X = np.array(XYZ)
    e = E[0]
    c = len(e) * 2 // 5 // 2
    v = np.linalg.det([X[e[1]] - X[e[0]], X[e[c - 1]] - X[e[0]], X[e[c]] - X[e[0]]])
    if v < 0:                                                         # turn every element over (bottom <-> top)
        for q in range(len(E)):
            e, c = E[q], len(E[q]) * 2 // 5 // 2
            E[q] = e[c:2 * c] + e[:c] + e[3 * c:4 * c] + e[2 * c:3 * c] + e[4 * c:]
    return X, E, np.array(B), np.array(src), np.array(ang), S2, v < 0


def full_model(load, preload):
    """The full solve that drives this one: (folder, input file, mesh, rows of its result)."""
    if preload is None:
        d, name = FULL[load]
        src = json.loads((M.ROOT / "docs/dryfire/holder_cad/results.json").read_text(encoding="utf-8"))
        row = next(v for v in src.values() if v["folder"] == d)
    else:
        src = json.loads((HERE / "holder_ends.json").read_text(encoding="utf-8"))
        key = next(k for k in src if k.startswith(f"{load}:{preload}:"))
        row = src[key]
        d, name = row["folder"], "HT_" + key.replace(":", "_")
    return (*M.saved(d, name), row)


def full_steps(d, inp, n):
    """The full solve's steps, kept as one npz beside it (several cases read the same solve at once)."""
    p = d / "steps_ht.npz"
    if not p.exists():
        fr = frd_steps(inp.with_suffix(".frd"), n)
        t = d / f"steps_ht_{os.getpid()}.npz"
        np.savez_compressed(t, disp=np.array([s["DISP"] for s in fr]), contact=np.array([s["CONTACT"] for s in fr]))
        os.replace(t, p)
    z = np.load(p)
    return [dict(DISP=a, CONTACT=b) for a, b in zip(z["disp"], z["contact"])]


def rigid(X, u):
    """Best-fit travel along x, y and turn about z of a half model (nothing out of its plane of symmetry)."""
    c = X.mean(0) * [1, 1, 0]
    A = np.zeros((2 * len(X), 3))
    A[0::2, 0] = 1
    A[1::2, 1] = 1
    A[0::2, 2], A[1::2, 2] = -(X[:, 1] - c[1]), X[:, 0] - c[0]
    q = np.linalg.lstsq(A, u[:, :2].ravel(), rcond=None)[0]
    return np.array([q[0], q[1], 0.0]), np.array([0.0, 0.0, q[2]]), c


def interp(mesh, U, X):
    """Quadratic interpolation of the full model's riser displacement at points X."""
    T = mesh.tets[mesh.body == 1]
    c = mesh.nodes[T[:, :4]].mean(1)
    near = np.linalg.norm(c - np.array([AX, 1.2, 1.5]), axis=1) < 7
    T = T[near]
    A = mesh.nodes[T[:, :4]]
    inv = np.linalg.inv(np.concatenate([A, np.ones((len(A), 4, 1))], 2).transpose(0, 2, 1))
    out, worst = np.zeros((len(X), 3)), 0.0
    for i, x in enumerate(X):
        L = inv @ np.r_[x, 1.0]
        k = int(np.argmax(L.min(1)))
        worst = min(worst, L[k].min())
        q = L[k]
        N = np.r_[q * (2 * q - 1), [4 * q[a] * q[b] for a, b in M.EDGES]]
        out[i] = N @ U[T[k]]
    print("  interpolation: farthest outside an element (share of its size)", round(float(worst), 3), flush=True)
    return out


def face_loads(X, faces, trac):
    """Consistent nodal forces of a traction (function of points -> force per mm2) on 8- or 6-node faces."""
    F = np.zeros((len(X), 3))
    g = np.sqrt(0.6) * np.array([-1, 0, 1])
    w = np.array([5, 8, 5]) / 9
    for f in faces:
        P3 = X[f]
        for a, wa in zip(g, w):
            for b, wb in zip(g, w):
                if len(f) == 8:
                    xi, et = np.array([-1, 1, 1, -1]), np.array([-1, -1, 1, 1])
                    N4 = 0.25 * (1 + a * xi) * (1 + b * et) * (a * xi + b * et - 1)
                    N = np.r_[N4, 0.5 * (1 - a * a) * (1 - b), 0.5 * (1 + a) * (1 - b * b), 0.5 * (1 - a * a) * (1 + b), 0.5 * (1 - a) * (1 - b * b)]
                    da = np.r_[0.25 * xi * (1 + b * et) * (2 * a * xi + b * et), -a * (1 - b), 0.5 * (1 - b * b), -a * (1 + b), -0.5 * (1 - b * b)]
                    db = np.r_[0.25 * et * (1 + a * xi) * (a * xi + 2 * b * et), -0.5 * (1 - a * a), -b * (1 + a), 0.5 * (1 - a * a), -b * (1 - a)]
                    J = np.linalg.norm(np.cross(da @ P3, db @ P3)) * wa * wb
                    F[f] += np.outer(N, trac(N @ P3)) * J
    return F


def quad(e, i, c, top):
    """Side face of a swept element over 2-D edge i (corners i, i+1): its 8 nodes in ring order."""
    j = (i + 1) % c
    return [e[i], e[j], e[c + j], e[c + i], e[2 * c + i], e[4 * c + j], e[3 * c + i], e[4 * c + i]]


def write(q, path):
    X2, el2, body2, ys = section(q)
    X, E, B, src, ang, S2, flipped = sweep(X2, el2, body2, q["sectors"])
    d, inp, mesh, row = full_model(q["load"], q["preload"])
    fr = full_steps(d, inp, len(mesh.nodes))
    cf = R.contact_forces(inp.with_suffix(".dat").read_text(errors="replace"))
    r2, y2 = X2[src, 0], X2[src, 1]
    used = {b: np.unique(np.concatenate([e for e, v in zip(E, B) if v == b])) for b in (0, 1)}
    edge = np.array([n for n in used[0] if r2[n] > RO - 1e-5 or y2[n] < q["tip"] - 1.1 + 1e-5])
    sym = np.array([n for n in range(len(X)) if abs(X[n, 2]) < 1e-6])
    n_step = 3 if q["let_off"] and q["load"] == "shot" and len(fr) > 2 else 2
    U = [interp(mesh, fr[k]["DISP"], X[edge]) for k in range(n_step)]
    head_mv = []
    for k, u in enumerate(U):                                         # the cut-out's rigid travel is taken out (small strain: stresses the same), else the free
        t, w, c0 = rigid(X[edge], u)                                  # screw is left behind in the first iteration and the contact diverges
        print("  travel taken out, step", k, "mm", t.round(4), "turn (rad)", w.round(6), flush=True)
        U[k] = u - t - np.cross(w, X[edge] - c0)
        if q["head"]:                                                 # travel and turn of the full model's shank under its head, seen from the same riser
            near = np.unique(mesh.tets[mesh.body == 5])
            near = near[(np.abs(mesh.nodes[near, 1] - HEAD) < 0.3) & (np.hypot(mesh.nodes[near, 0] - AX, mesh.nodes[near, 2]) < 1.8)]
            th, wh, ch = rigid(mesh.nodes[near], fr[k]["DISP"][near])
            at = np.array([AX, HEAD, 0.0])
            mv = th + np.cross(wh, at - ch) - t - np.cross(w, at - c0)
            head_mv.append((mv[0] - (q["slip"] * 1e-3 if k == 1 else 0.0), wh[2] - w[2]))
            print("  screw head against the riser, step", k, "um", round(1e3 * head_mv[-1][0], 2), "mrad", round(1e3 * head_mv[-1][1], 3), flush=True)
    # joint face: pressure of the full model, holder side of the contact
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    hold = np.unique(mesh.tets[mesh.body == 0])
    rr = np.hypot(mesh.nodes[:, 0] - AX, mesh.nodes[:, 2])
    pr = []
    for k in range(n_step):
        c = fr[k]["CONTACT"][:, 3]
        n = hold[np.isfinite(c[hold]) & (np.abs(mesh.nodes[hold, 1] - FACE) < 0.02) & (rr[hold] < 5)]
        n = n[(c[n] > 0) | (rr[n] < 3.3)]
        n = n[c[n] > 0]
        XY = mesh.nodes[n][:, [0, 2]]
        lin, nea = LinearNDInterpolator(XY, c[n]), NearestNDInterpolator(XY, c[n])
        pr.append(lambda x, lin=lin, nea=nea: max(0.0, float(v) if np.isfinite(v := lin(x[0], x[2])) else float(nea(x[0], x[2]))))
    r_in = max(2.15, q["csk"] or 0)
    top_f, end_f, flank = [], [], {b: {k: [] for k in range(len(ys))} for b in (0, 1)}
    for q3, (e, b, (_, k2)) in enumerate(zip(E, B, S2)):
        c = len(e) * 2 // 5 // 2
        for i in range(c):
            a, z = X2[src[e[i]]], X2[src[e[(i + 1) % c]]]
            if b == 0 and min(a[1], z[1]) > FACE - 1e-5:
                top_f.append(quad(e, i, c, None))
            elif b == 1 and min(a[1], z[1]) > (HEAD if q["head"] else CUT) - 1e-5:
                end_f.append(quad(e, i, c, None))
            else:
                ap = AN if b == 0 else AS_
                for k, y in enumerate(ys):
                    yy = y if b == 0 else y + SHIFT
                    if all(abs(v[1] - yy - (ap - v[0]) * T30) < 1e-5 for v in (a, z)):
                        flank[b][k].append((q3 + 1, i))
    pairs = [k for k in range(len(ys)) if flank[0][k] and flank[1][k]]
    F = []
    loads = []
    for k in range(n_step):
        head, wall = cf[k + 1, 4], cf.get((k + 1, 5), np.zeros(6))   # rear screw's pairs: holder_share's order (joint, lip, front 2, rear 2, pin)
        t = 2 * (head - wall)
        V, N = t[0], t[1]
        m4 = t[5] - (AX * N - FACE * V)
        m = m4 - (FACE - CUT) * V
        loads.append(dict(shear_N=V, tension_N=N, moment_at_cut_Nmm=m, check=row["steps"][R.NAMES[k]]["screws"]["rear"]))
        mu = 0.1 if k == 1 else 0.0
        f = face_loads(X, top_f, lambda x, p=pr[k], mu=mu: np.array([-mu, -1.0, 0]) * (p(x) if np.hypot(x[0] - AX, x[2]) > r_in else 0.0))
        area = np.pi * (1.75**2 - 0.4**2)
        ine = np.pi / 4 * (1.75**4 - 0.4**4)
        if q["head"]:                                                 # the head's travel and turn are imposed below: only the pull is a force
            V = m = 0.0
        f += face_loads(X, end_f, lambda x: np.array([V / area, N / area + m * (x[0] - AX) / ine, 0.0]))
        tot = 2 * f[used[1]].sum(0)
        assert abs(tot[1] - N) < 0.01 * abs(N) and abs(tot[0] - V) < 0.01 * abs(N), (tot, V, N)
        loads[-1]["joint_pressure_N"] = -2 * f[used[0]].sum(0)[1]
        F.append(f)
    if q["pull_only"]:
        raise NotImplementedError
    L = ["*HEADING", f"HOLDER-THREAD {q}", "*NODE, NSET=NALL"] + [f"{i + 1},{x:.9g},{y:.9g},{z:.9g}" for i, (x, y, z) in enumerate(X)]
    for b in (0, 1):
        for n, ty in ((20, "C3D20R"), (15, "C3D15")):
            rows = [(i, e) for i, (e, v) in enumerate(zip(E, B)) if v == b and len(e) == n]
            if rows:
                L.append(f"*ELEMENT, TYPE={ty}, ELSET=B{b}")
                for i, e in rows:
                    t = [str(i + 1)] + [str(v + 1) for v in e]
                    L += [",".join(t[:11]) + ",", ",".join(t[11:])]
    if n_step:
        pl = "".join(f"{s},{e}\n" for s, e in M.AL7075["plastic"]).strip()
        L += ["*MATERIAL, NAME=M0", "*ELASTIC", "71700,0.33", "*PLASTIC" + ("" if q["iso"] else ", HARDENING=KINEMATIC"), pl, "*SOLID SECTION, ELSET=B0, MATERIAL=M0",
              "*MATERIAL, NAME=M1", "*ELASTIC", "210000,0.3", "*SOLID SECTION, ELSET=B1, MATERIAL=M1"]
    for j, k in enumerate(pairs):
        for s, b in (("CS", 0), ("CM", 1)):
            L.append(f"*SURFACE, NAME={s}{j}, TYPE=ELEMENT")
            for e, i in flank[b][k]:
                L.append(f"{e},S{i + 3}")                          # side faces: hex S3-S6, wedge S3-S5, over corner i, i+1 (same numbers after turning over)
        L += [f"*SURFACE INTERACTION, NAME=SI{j}", "*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR", f"{K:g}", *(["*FRICTION", f"{q['mu']},{K / 10:g}"] if q["mu"] else []),
              f"*CONTACT PAIR, INTERACTION=SI{j}, TYPE=SURFACE TO SURFACE", f"CS{j},CM{j}"]
    held = set(edge.tolist())
    L += ["*NSET, NSET=NSYM"] + [str(n + 1) for n in sym if n not in held] + ["*NSET, NSET=NEDGE"] + [str(n + 1) for n in edge] + ["*BOUNDARY", "NSYM,3,3"]
    nz = np.nonzero(sum(np.abs(f) for f in F) > 0)
    if q["head"]:                                                     # the end section stays flat: u_y = u_y(ref) + turn * (x - x_ref); u_x and the turn are given
        top = np.array([n for n in used[1] if y2[n] > HEAD - 1e-6])
        ref, rot = int(top[np.argmax(X[top, 0])]), len(X) + 1
        eq = []
        for n in top:
            if n != ref:
                eq += ["*EQUATION", "3", f"{n + 1},2,1,{ref + 1},2,-1,{rot},1,{-(X[n, 0] - X[ref, 0]):.9g}"]
        i = L.index("*NODE, NSET=NALL")
        L.insert(i, f"*NODE, NSET=NROT\n{rot},0,20,0")
        L += ["*NSET, NSET=NHEAD"] + [str(n + 1) for n in top] + [str(rot)] + eq
    seq = (0, 1, n_step - 1 if n_step == 3 else 0, 1)
    # one step, time 0 to 4, every load and every held node with its own time curve: at a new *STEP CalculiX lays its contact points out again,
    # and the disturbance often did not settle
    amp, bc, cl = [], [], []
    curve = lambda name, v: [f"*AMPLITUDE, NAME={name}", ",".join(f"{t},{x:.9g}" for t, x in zip((0, 1, 2, 3), (0.0, *v[:3]))), f"4,{v[3]:.9g}"]  # noqa: E731
    for i, n in enumerate(edge):
        for j in range(3):
            if j == 2 and abs(X[n, 2]) < 1e-6:
                bc.append(f"*BOUNDARY\n{n + 1},3,3,0")
                continue
            amp += curve(f"U{n + 1}_{j + 1}", [U[k][i, j] for k in seq])
            bc.append(f"*BOUNDARY, AMPLITUDE=U{n + 1}_{j + 1}\n{n + 1},{j + 1},{j + 1},1")
    if q["head"]:
        amp += curve("HX", [head_mv[k][0] for k in seq]) + curve("HR", [head_mv[k][1] for k in seq])
        bc += ["*BOUNDARY, AMPLITUDE=HX"] + [f"{n + 1},1,1,1" for n in top] + ["*BOUNDARY, AMPLITUDE=HR", f"{rot},1,1,1"]
    for n, j in zip(*nz):
        amp += curve(f"F{n + 1}_{j + 1}", [F[k][n, j] for k in seq])
        cl.append(f"*CLOAD, AMPLITUDE=F{n + 1}_{j + 1}\n{n + 1},{j + 1},1")
    L += amp + ["*TIME POINTS, NAME=TP", "1,2,3,4", "*STEP, INC=1000", "*STATIC, SOLVER=PARDISO", f"{q['inc']},4.0,1e-6,0.5"] + bc + cl
    L += ["*NODE FILE, TIME POINTS=TP", "U", "*EL FILE, TIME POINTS=TP", "S,PEEQ"]
    if q["head"]:
        L += ["*NODE PRINT, NSET=NHEAD, TIME POINTS=TP", "RF"]
    for j in range(len(pairs)):
        L += [f"*CONTACT PRINT, SLAVE=CS{j}, MASTER=CM{j}, TIME POINTS=TP", "CF"]
    L.append("*END STEP")
    text = "\n".join(L) + "\n"
    info = dict(X=X, r=r2, y=y2, ang=ang, X2=X2, src=src, riser=used[0], ys=np.array(ys), pairs=np.array(pairs))
    return text, info, loads, [np.array(e) for e, b in zip(el2, body2) if b == 0]


BASE = dict(iso=True, one_step=True, let_off=False, inc=0.2, near=3, far=0.05, flank=0.07, load="dry", preload=None, first=3.55, rho=0.05, csk=None, fine=0.03, tip=-0.5, sectors=10, mu=0.15, pull_only=False, head=False, slip=0.0, edge=None)
CASES = {"dry": {}, "dry_fine": {"fine": 0.018, "sectors": 14}, "dry_low": {"first": 3.2}, "dry_thin": {"first": 3.8}, "dry_csk": {"csk": 2.2, "first": 3.35}, "dry_csk_low": {"csk": 2.2, "first": 3.0}}
for _n, _q in list(CASES.items()):
    for _p in ("3500", "4300", "2800", "2600", "1500"):
        CASES[_n + _p] = {**_q, "preload": _p}                        # full-model solves at that screw preload (holder_ends.json)
CASES.update({k + "_L": {**v, "near": 2, "far": 0.10, "flank": 0.12, "sectors": 6} for k, v in list(CASES.items())}     # light mesh: 18 k nodes instead of 46 k
             | {k + "_F": {**v, "near": 1, "fine": 0.018, "far": 0.10, "flank": 0.12, "sectors": 8, "inc": 0.15} for k, v in list(CASES.items()) if "fine" not in k})   # first groove finer
CASES.update({k + "_A": {**v, "let_off": True} for k, v in list(CASES.items())})        # shots only: load off as the full model lets it off
CASES.update({k + "_0": {**v, "mu": 0.0} for k, v in list(CASES.items())})             # no friction on the flanks: the screw rocks in its thread
CASES.update({k + "_10": {**v, "mu": 0.10} for k, v in list(CASES.items()) if v.get("mu") is None})      # low end of BOW-PAPER's 0.10-0.14 for wet threadlocker
CASES.update({k + "_x10": {**v, "tip": -2.5} for k, v in list(CASES.items())})             # M4 x 10 instead of M4 x 8
CASES.update({k + "_H": {**v, "head": True} for k, v in list(CASES.items())} | {k + "_H3": {**v, "head": True, "slip": 3.0} for k, v in list(CASES.items())})   # side load by the head's travel, not a force; H3: 3 um more
CASES.update({k + "_E": {**v, "edge": 0.015} for k, v in list(CASES.items()) if k.endswith("_H") and "_F" in k})     # crest corner finer too
CASES.update({k + "_R35": {**v, "rho": 0.035, "fine": 0.012} for k, v in list(CASES.items()) if k.endswith("_H") and "_F" in k})      # a sharper tap
CASES.update({k.replace("dry", "shot"): {**v, "load": "shot"} for k, v in list(CASES.items())})


def solve(name):
    q = {**BASE, **CASES[name]}
    text, info, loads, el2 = write(q, None)
    d = settings()["cache"] / f"HT_{hashlib.sha256(text.encode()).hexdigest()[:16]}"
    d.mkdir(exist_ok=True)
    inp = d / f"HTH_{name}.inp"
    print(name, d.name, len(info["X"]), "nodes;", len(info["X2"]), "in the section; loads", [{k: round(v) for k, v in x.items() if k != "check"} for x in loads],
          "check", [round(x["check"]["tension_N"]) for x in loads], flush=True)
    if not inp.with_suffix(".frd").exists():
        inp.write_text(text, encoding="ascii", newline="\n")
        try:
            s = ccx.run_ccx(inp, "winder", 5400, hint=dict(n_nodes=len(info["X"]), nonlinear=True))
        except ccx.FEError as e:                                        # stopped while letting go: the preload and the peak are whole times and still count
            s = dict(stopped=str(e).split(";")[0])
        (d / "done.json").write_text(json.dumps(s), encoding="utf-8", newline="\n")
    if not (d / "done.json").exists():
        (d / "done.json").write_text(json.dumps(dict(stopped="no convergence")), encoding="utf-8", newline="\n")
    np.savez_compressed(d / "info.npz", **info, el2=np.array([np.r_[e, [-1] * (8 - len(e))] for e in el2]))
    return q, d, inp, info, loads, el2


if __name__ == "__main__":
    from docs.dryfire.holder_thread import read as RD
    for a in sys.argv[1:]:
        RD.record(a, *solve(a))
