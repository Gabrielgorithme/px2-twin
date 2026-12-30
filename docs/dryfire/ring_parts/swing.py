"""PARTS-RING: the Tensioner's arm bobbing up and down after the first pull, on a mesh made fine where that shows, over the 30 dry fires; two ways of holding it, the cable's angle, and the
body's plates below it.

    python <folder>/swing.py lip | grip [back | top] [titanium]      from the repository's root -> swing_lip.json, swing_grip.json, swing_grip_back.json ...

`lip` is how the part is held: screwed down to the riser's front lip. `grip` (block's sides rigid) is how the solve that judged it held it. Same joint and load as tensioner.py. The shapes are
stepped in time together, so the arm can land on the plates 0.24 to 0.30 mm under its middle (measured on the 12-29 assembly) and only push on them, 10 kN/mm each place (assumed).
`pad`: that gap closed to 0.10. Likely damping is 2 %: one piece, a 13 kN clamp and two screws, little that rubs. Left out: the hold-down bracket's weight, the give of the lip and the riser.
Simulated on assumed inputs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(Path.cwd())]
import hist as H  # noqa: E402
import modal as Mo  # noqa: E402
import tensioner as Q  # noqa: E402

LOW, LEDGE, MID = (-219.6, 12.3, 16.4), (-221.4, 10.56, 16.7), (-201.1, 12.2, 18.9)      # LEDGE: a 0.2 mm step the CAD has in the same edge
ZONES = {"rear corner, top (the judged spot)": ((-219.28, 12.73, 22.0), 2.0), "low edge": (LOW, 1.6), "low edge, at the ledge": (LEDGE, 0.8), "middle's front end, low edge": (MID, 2.2), "root, rear": ((-215.29, 21.21, 19.34), 2.0),
         "all round the rear corner": ((-220.3, 13.0, 17.8), 4.0)}
PADS = [(x, y, 17.9) for x in (-217.0, -212.0, -207.0, -202.5) for y in (7.0, 11.0)]
GAP = np.array([0.24, 0.24] + [0.30] * 6)
K_PAD, SY = 1.0e4, 460.0


def cure(gmsh, name):
    """Cures to try on the arm. top: its root 1.5 mm thicker on top. back: the whole rear corner 1.5 mm further back (the handle's front edge has to give 1 mm of room). Outline and edges as the
    part's own; free room read off the 12-29 assembly at rest, moving parts not checked. A round on the sharp low edge itself was wanted too: gmsh could not make it."""
    occ = gmsh.model.occ
    arm = max(gmsh.model.getEntities(3), key=lambda v: occ.getMass(*v))
    up = occ.copy([arm])
    occ.translate(up, *((0, 0, 1.5) if name == "top" else (-1.5, 0, 0)))
    b = occ.addBox(-224.4, 10.2, 21.0, 40.0, 13.8, 6.0) if name == "top" else occ.addBox(-229.0, 9.5, 8.0, 18.0, 14.5, 16.0)
    new, _ = occ.fuse([arm], occ.intersect(up, [(3, b)])[0])
    assert len(new) == 1, new


def fine(change=None):
    """The joint of chamfer.py's cad_light, meshed again."""
    import gmsh
    from docs.dryfire.parts import chamfer as C
    c = C.whole_case("cad_light")
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("General.NumThreads", 1)
    try:
        a = dict(c["geometry"]["args"])
        C.whole_build(gmsh, **a)
        gmsh.model.occ.synchronize()
        if change:
            cure(gmsh, change)
            gmsh.model.occ.synchronize()
        X, T, B = Mo.grab(gmsh, 3.2, [(b["at"], b["r"], 1.6) for b in c["refine"]] + [(LOW, 2.0, 0.35), (LEDGE, 1.0, 0.25)] + ([((-221.1, 12.6, 16.6), 1.8, 0.35), ((-222.9, 10.56, 16.7), 1.0, 0.25)] if change else []) + [(MID, 1.5, 0.5), ((-219.28, 12.73, 22.0), 1.5, 0.6)])
    finally:
        gmsh.finalize()
    # bodies in the order arm, knob, screw, whatever gmsh numbered them
    lo = [X[np.unique(T[B == b])] for b in range(3)]
    order = sorted(range(3), key=lambda b: (np.ptp(lo[b][:, 0]) < 50, -lo[b][:, 2].min()))      # the arm is long; the knob sits high, the screw reaches down
    return dict(nodes=X, tets=T, body=np.argsort(order)[B])


def march(fr, gen, P, zeta, pads=None, gap=None):
    """Mass-one shapes under loads P (runs, t) and one-sided stops: q (t/4, runs, k) and the highest push on one stop (N)."""
    w = 2 * np.pi * fr
    dt = 1e-6
    q, v = np.zeros((len(P), len(fr))), np.zeros((len(P), len(fr)))
    keep, top = np.zeros((P.shape[1] // 4, len(P), len(fr)), np.float32), 0.0
    for t in range(P.shape[1]):
        a = P[:, t, None] * gen - w**2 * q - 2 * zeta * w * v
        if pads is not None:
            f = K_PAD * np.clip(-(q @ pads.T) - gap, 0, None)      # pads: (places, k), upward push
            top = max(top, float(f.max()))
            a = a + f @ pads
        v = v + dt * a
        q = q + dt * v
        if t % 4 == 0:
            keep[t // 4] = q
    return keep, top


def main(hold, change=None, light=False):
    z = fine(change)
    p = Q.part(z, (Q.AL, Q.AL, (114000.0, 0.34, 4.43e-9) if light else Q.ST), hold)
    f, g, h = Q.pull(p)
    fz = np.zeros_like(f)
    fz[3 * g + 2] = 1 / len(g)
    U = np.c_[p.solve(f), p.solve(fz)]                                             # level pull; push up
    fr, phi = p.modes(28)
    k = fr < 42e3
    fr, phi = fr[k], phi[:, k]
    G = phi.T @ np.c_[f, fz]
    nod = np.unique(p.T[p.body == 0])
    at = lambda c: nod[np.argmin(np.linalg.norm(p.X[nod] - c, axis=1))]  # noqa: E731
    ip = [at(c) for c in PADS]
    P = [h_[:, H.COL["cable"]] for h_ in H.runs().values()]
    P = np.array([y[:23800] for y in P])      # first and second pull; two of the 30 runs end there
    knob = 3 * np.unique(p.T[p.body == 1]) + 2
    out = dict(label="simulated on assumed inputs", hold=hold, nodes=p.n, grams=[round(x, 2) for x in p.grams], tied_nodes=p.tied, Hz=[round(float(x)) for x in fr[:6]],
               knob_drop_mm_level_5050=round(float(-U[knob, 0].mean() * 5050), 3), knob_up_down_N_per_mm=round(float(1 / U[knob, 1].mean())), stops=[p.X[i].round(1).tolist() for i in ip], cases={})
    print(json.dumps(out), flush=True)
    S = {}
    for s, (c, r) in ZONES.items():
        i, ss = p.stress(U, c, r)
        sn = p.stress(phi, c, r)[1]
        most = Mo.mises(ss[:, :, 0]) * P.max() + (Mo.mises(np.moveaxis(sn, 1, 2)) * np.abs(G[:, 0]) / (2 * np.pi * fr)**2 * P.max()).sum(1)      # no node can pass this by much: keep the likely ones
        k = np.unique(np.r_[np.argsort(-most)[:50], np.argsort(-Mo.mises(ss[:, :, 0]))[:20], [np.argmax(Mo.mises(sn[:, :, m])) for m in range(3)]])
        S[s] = (i[k], ss[k], sn[k])
    # name: damping, gaps below, stiffness, cable climbing from the knob (deg)
    cases = {"2 %": (0.02, None, 1, 0), "5 %": (0.05, None, 1, 0), "10 %": (0.10, None, 1, 0)}
    if not (change or light):
        cases |= {"2 %, half as stiff": (0.02, None, 0.5, 0), "2 %, cable 0.5 deg down": (0.02, None, 1, -0.5), "2 %, cable 0.5 deg up": (0.02, None, 1, 0.5), "5 %, cable 0.5 deg down": (0.05, None, 1, -0.5),
                  "5 %, cable 0.5 deg up": (0.05, None, 1, 0.5), "2 %, plates as drawn": (0.02, GAP, 1, 0), "5 %, plates as drawn": (0.05, GAP, 1, 0), "2 %, pad": (0.02, GAP - 0.2, 1, 0), "5 %, pad": (0.05, GAP - 0.2, 1, 0)}
    below = phi[[3 * i + 2 for i in ip]]
    for n, (zeta, gap, soft, deg) in cases.items():
        mix = np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
        gen = G @ mix
        q, push = march(fr * soft**0.5, gen, P, zeta, None if gap is None else below, gap)
        w2 = (2 * np.pi * fr)**2 * soft
        a = q - (P[:, ::4].T[:, :, None] * (gen / w2)[None, None]).astype(np.float32)
        o = out["cases"][n] = dict(lowest_mm_at_the_stops=(-(q @ below.T)).max((0, 1)).round(2).tolist(), most_push_on_one_stop_N=round(push), spots={})      # the highest of 30 runs
        for s, (i, sl, sn) in S.items():
            ss = sl @ mix
            v = np.zeros((len(P), 3))
            for r in range(len(P)):
                b = (0.0, 0)
                for idx in np.array_split(np.arange(a.shape[0]), 6):
                    V = Mo.mises(ss[:, None, :] * P[r, ::4][idx][None, :, None] + np.einsum("nsk,tk->nts", sn * soft, a[idx, r]))
                    j = np.unravel_index(V.argmax(), V.shape)
                    if V[j] > b[0]:
                        b = (float(V[j]), int(idx[j[1]]), int(j[0]))
                v[r] = (Mo.mises(ss).max() * P[r].max(), b[0], b[1] * 4e-3)
                where = p.X[i[b[2]]]
            hi = np.percentile(v[:, 1], 90)
            o["spots"][s] = dict(at_once_MPa=round(float(np.percentile(v[:, 0], 90))), swinging_MPa=round(float(hi)), worst_run_MPa=round(float(v[:, 1].max())), u=round(float(hi) / SY, 2), at_ms=round(float(np.median(v[:, 2])), 2), at=where.round(1).tolist())
        print(n, o["lowest_mm_at_the_stops"][::2], push, {s: (x["at_once_MPa"], x["swinging_MPa"], x["u"], x["at_ms"]) for s, x in o["spots"].items()}, flush=True)
    name = f"swing_{hold}" + (f"_{change}" if change else "") + ("_titanium" if light else "")
    (HERE / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main("lip" if "lip" in sys.argv else "grip", next((a for a in sys.argv[1:] if a in ("top", "back")), None), "titanium" in sys.argv)
