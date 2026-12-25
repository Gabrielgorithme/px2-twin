"""BOLT-GUIDE-WALL-CAD, step 1: does the dry fire's string get over the guide's front cradle with the wall 0.2 mm higher?

    python docs/cad/BOLT-GUIDE-WALL-CAD/string_pass.py scratch/dry.json [scratch/new_mesh.npz]     (about 5 min, < 1 GB)

dry.json is the twin's own dry fire (p2_sized, EA 222.5 kN, to the settle test, shapes included; `payload()` writes it).
The twin has no contact, so this adds one, one way: the string's forward motion and tension come from the twin, its
up-and-down motion is a flexible string (wave equation over the half span, ends at the cams' height, twin tension) that
the guide's two walls push up. Each crossing of the cradle is run alone. The guide is the CAD export's side outline (`guide_real`), the new one the same with
`guide_real.raised` 0.2, or the exported new shape when given. The string is a cylinder across y.
Not modelled: friction and the push back on the forward motion, bending stiffness, flattening of the cord, wear.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))
from px2_twin.sims.bolt import guide_real as gr  # noqa: E402
from px2_twin.sims.bolt.design import STRING_Z_CAD_SKETCH  # noqa: E402
from px2_twin.twin.string_spec import string_spec  # noqa: E402

R = string_spec()["runs"]["string_primary"]["d_mm"] / 2
DX = 0.01
X = np.arange(-26.0, -8.0, DX)
Y_WALL = (2.7, 3.4)  # the walls' tops, half width


def payload(path: Path) -> None:
    from fastapi.testclient import TestClient

    from px2_twin.api.server import app
    from px2_twin.twin import service as svc

    svc.SERVICE.warm("p2_sized")
    r = TestClient(app).post("/api/twin/timeline", json={"build": "p2_sized", "ea_kN": 222.5, "ringdown": True, "n": None,
                                                         "include_shapes": True, "dry_fire": True})
    r.raise_for_status()
    path.write_text(r.text, encoding="utf-8")


def motion(path: Path) -> dict[str, np.ndarray]:
    P = json.loads(path.read_text(encoding="utf-8"))

    def val(s, k):
        q = s["scalars"].get(k)
        return float((q.get("value") if isinstance(q, dict) else q) or 0.0)

    S = [s for s in P["samples"] if s["phase"] in ("launch", "after_shot")]
    end = np.array([s["shapes"]["string_primary_left"]["points_B"][-1] for s in S], float)
    out = {"t": np.array([val(s, "time_s") for s in S]), "x": np.array([val(s, "string_x_B") for s in S]),
           "T": np.maximum(np.array([val(s, "Tp_N") for s in S]), 0.0), "L": np.hypot(end[:, 1], 0), "z_cam": end[:, 2],
           "z_nock": np.array([s["shapes"]["string_primary_left"]["points_B"][0][2] for s in S], float)}
    keep = np.r_[True, np.diff(out["t"]) > 0]
    return {k: v[keep] for k, v in out.items()}


def centre_height(top: np.ndarray) -> np.ndarray:
    """Height of the string's centre when it rests on the profile (z over X), nan where it can't touch it."""
    off = np.arange(-R, R + 1e-9, DX)
    pad = len(off)
    p = np.r_[np.full(pad, -99.0), top, np.full(pad, -99.0)]
    c = np.full(len(X), -99.0)
    for i, o in enumerate(off):
        j = int(round(o / DX))
        c = np.maximum(c, p[pad + j:pad + j + len(X)] + math.sqrt(max(R * R - o * o, 0.0)))
    return c


def crossings(m: dict) -> list[tuple[float, float, bool]]:
    """(start, end, forward) of every full crossing of the cradle, x -26.5 to -10."""
    t, x, out, start = m["t"], m["x"], [], None
    for i in range(1, len(t)):
        for lim, fwd in ((-26.5, True), (-10.0, False)):
            if (x[i - 1] <= lim < x[i]) if fwd else (x[i - 1] >= lim > x[i]):
                start = (t[i - 1], fwd)
        if start and ((x[i] >= -10.0) if start[1] else (x[i] <= -26.5)):
            out.append((float(start[0]), float(t[i]), start[1]))
            start = None
    return out


def ride(m: dict, c: np.ndarray, win: tuple[float, float, bool], z0: float, mu: float, tens: float = 1.0) -> dict:
    """One crossing, from a string at rest vertically at height z0 at the guide (mu kg/m). Each crossing stands alone: between two
    of them the string goes slack and its height is not known, which is why z0 is varied."""
    ny, half = 270, float(np.median(m["L"]))
    dy = half / ny
    y = (np.arange(ny) + 0.5) * dy
    on = (y >= Y_WALL[0]) & (y <= Y_WALL[1])
    rest = z0 + (float(m["z_cam"][-1]) - z0) * y / half  # straight string, from the guide to the cam
    slope = np.degrees(np.arctan(np.gradient(c, DX)))
    u, v = np.zeros(ny), np.zeros(ny)
    t, t_end, fwd = win
    hist, first, steep = [], None, 0.0
    while t < t_end:
        T = tens * float(np.interp(t, m["t"], m["T"]))
        cw = math.sqrt(max(T, 1.0) / mu) * 1e3  # mm/s
        dt = min(0.4 * dy / cw, 5e-7)
        lap = np.empty(ny)
        lap[1:-1] = u[2:] - 2 * u[1:-1] + u[:-2]
        lap[0], lap[-1] = u[1] - u[0], u[-2] - 3 * u[-1]  # symmetry at y = 0; cam end held
        v += T / mu * 1e6 * lap / dy ** 2 * dt
        u += v * dt
        t += dt
        x = float(np.interp(t, m["t"], m["x"]))
        F = 0.0
        if X[0] <= x <= X[-1]:
            i = int((x - X[0]) / DX)
            pen = c[i] - (rest[on] + u[on])
            hit = pen > 0
            if hit.any():
                k = np.flatnonzero(on)[hit]
                xv = float(np.interp(t + 1e-7, m["t"], m["x"]) - np.interp(t - 1e-7, m["t"], m["x"])) / 2e-7
                rise = float(slope[i]) * (1 if fwd else -1)  # seen in the string's direction
                vs = abs(xv) * math.tan(math.radians(rise))
                dv = np.maximum(vs - v[k], 0.0)
                F = 2 * float((mu * dy * 1e-3 * dv * 1e-3).sum()) / dt  # both walls, N
                u[k] += pen[hit]
                v[k] = np.maximum(v[k], vs)
                steep = max(steep, rise)
                if first is None:
                    first = {"x_touch": x, "speed_mps": abs(xv) * 1e-3, "T_N": T}
        hist.append((t, F, dt, u[on].max()))
    q = np.array(hist)
    J = np.r_[0.0, np.cumsum(q[:, 1] * q[:, 2])]
    tt = np.r_[q[0, 0] - q[0, 2], q[:, 0]]
    return {"t_ms": win[0] * 1e3, "forward": fwd, **(first or {}), "steepest_deg": steep, "highest_lift_mm": float(q[:, 3].max()),
            "peak_F_10us_N": float(np.max(np.interp(tt + 1e-5, tt, J) - J) / 1e-5), "impulse_mNs": float(J[-1] * 1e3)}


def main() -> None:
    src = Path(sys.argv[1])
    if not src.exists():
        payload(src)
    m = motion(src)
    G = gr.load(gr.WALL_178_SET)
    old = np.maximum(gr._upper(G.outline, X), 20.0)
    if len(sys.argv) > 2:
        new, basis = np.load(sys.argv[2])["top"], "exported new shape"
    else:
        w = gr.raised(G, 0.2, X)
        new, basis = np.where(w > 0.45, np.maximum(old, G.floor(X) + w), old), "guide_real.raised(0.2)"
    prof = {"old": centre_height(old), "new": centre_height(new)}
    print("crest", old.max(), new.max(), "string r", R, "z", m["z_nock"][-1], STRING_Z_CAD_SKETCH, basis)
    z = float(m["z_nock"][-1])
    # what a string meets at any arrival height: steepest climb of its centre, per direction, and where the shapes differ
    d = (np.abs(new - old) > 0.01) & (old > G.floor(X) + 0.2)  # not the end face: two meshes of one steep round
    diff = {"x": [float(X[d][0]), float(X[d][-1])], "lowest_changed_metal_above_trough_mm": float((old - G.floor(X))[d].min()),
            "steepest_changed_top_deg": float(np.degrees(np.arctan(np.abs(np.gradient(new, DX)[d][2:-2]))).max())}
    out = {"label": "simulated: twin dry fire, one-way string-on-guide contact model; assumed string mass", "new_shape": basis,
           "string_d_mm": 2 * R, "string_z_drawn": z, "where_the_shapes_differ": diff, "cases": []}
    print(diff)
    wins = crossings(m)
    print("full crossings", [(round(a * 1e3, 1), "fwd" if f else "back") for a, _, f in wins])
    for tag, z0, mu, tens, ws in (
            ("base, every crossing", z, 5.8, 1.0, wins), ("light string 4.0 g/m", z, 4.0, 1.0, wins[:2]),
            ("heavy string 6.9 g/m", z, 6.9, 1.0, wins[:2]), ("tension x 1.5", z, 5.8, 1.5, wins[:2]),
            ("string plane height 25.389", STRING_Z_CAD_SKETCH, 5.8, 1.0, wins[:2]),
            ("arrives 0.5 mm lower", z - 0.5, 5.8, 1.0, wins[:2]), ("arrives 1.0 mm lower", z - 1.0, 5.8, 1.0, wins[:2])):
        for w in ws:
            row = {"case": tag, **{k: ride(m, c, w, z0, mu * 1e-3, tens) for k, c in prof.items()}}
            row["rise_mm"] = {k: float(c.max()) - z0 for k, c in prof.items()}
            out["cases"].append(row)
            o, n = row["old"], row["new"]
            print(f"{tag:28s} {o['t_ms']:6.1f} {'fwd ' if w[2] else 'back'} v {o.get('speed_mps', 0):5.1f} T {o.get('T_N', 0):4.0f} | rise "
                  f"{row['rise_mm']['old']:.2f} {row['rise_mm']['new']:.2f} | F {o['peak_F_10us_N']:.0f} {n['peak_F_10us_N']:.0f} N | impulse "
                  f"{o['impulse_mNs']:.2f} {n['impulse_mNs']:.2f} | steepest {o['steepest_deg']:.1f} {n['steepest_deg']:.1f} | lift "
                  f"{o['highest_lift_mm']:.2f} {n['highest_lift_mm']:.2f}", flush=True)
    (HERE / "string_pass.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
