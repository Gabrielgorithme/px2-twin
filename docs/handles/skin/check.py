"""New skin against today's, left side: kinks at the joints, waves along the lines, strip, wood left, metal left -> check.json. check.py SET   (meshes of mesh.py; base = today). Simulated geometry."""
import json
import sys
sys.path.insert(0, "docs/handles/rear")
import numpy as np
import trimesh
import shapes as S

L = {}


def part(d, n):
    if (d, n) not in L:
        z = np.load(f"scratch/skin/m/{d if n in NEW else 'base'}/{n}.npz")
        L[d, n] = trimesh.Trimesh(z["X"], z["T"], process=False), z["N"], z["K"]
    return L[d, n]


NEW = ("HandleCheekLeft", "HandleLeft", "HandleBowPiece", "HandleCheekRight", "HandleRight")


def at(d, n, P, down=True):
    """point, unit normal and bend of part n straight along the skin's own direction from P (57 degrees), first hit from outside"""
    m, N, K = part(d, n)
    w = np.array([0, np.cos(np.radians(57)), -np.sin(np.radians(57))])
    q, r, t = m.ray.intersects_location(P + 15 * w, np.tile(-w, (len(P), 1)), multiple_hits=False)
    o = np.full((len(P), 7), np.nan)
    if len(q):
        b = trimesh.triangles.points_to_barycentric(m.triangles[t], q)
        v = (N[m.faces[t]] * b[..., None]).sum(1)
        o[r] = np.c_[q, v / np.linalg.norm(v, axis=1)[:, None], (K[m.faces[t]] * b).sum(1)]
    return o


def turn(a, b):
    return np.degrees(np.arccos(np.clip((a[:, 3:6] * b[:, 3:6]).sum(1), -1, 1)))


W = np.array([0, np.cos(np.radians(57)), -np.sin(np.radians(57))])
Q = np.array([0, np.sin(np.radians(57)), np.cos(np.radians(57))])


def waves(z, x, least=.3):
    """how often the turning of the skin along a line reverses (degrees of slope that come and go again, larger than `least`)"""
    g = ~np.isnan(z)
    z = z[g]
    if len(z) < 8:
        return None
    n, a, up, e = 0, z[0], 0, z[0]
    for v in z:
        if up >= 0 and v > e or up <= 0 and v < e:
            if up == 0 and abs(v - a) > least:
                up = np.sign(v - a)
            e = v if up else e
        elif abs(v - e) > least and up:
            n, up, e = n + 1, -up, v
    return n


out = {"label": "simulated geometry, mm and degrees"}
for d, name in (("base", "today"), (sys.argv[1], "new")):
    r = out[name] = {}
    # joints: rays onto the skin along its own direction; where the outermost part changes from a to b, the two skins are compared
    def joint(a, b, lines, far, back):                               # back: samples away from the seam on each side, clear of its edges
        T, st, where, K = [], [], [], []
        for p in lines:
            u, v = at(d, a, p), at(d, b, p)
            hu, hv = (np.nan_to_num(k[:, :3] @ W, nan=-99) for k in (u, v))
            i = np.nonzero((hu[:-far] > hv[:-far]) & (hv[far:] > hu[far:]) & (hu[:-far] > -90) & (hv[far:] > -90))[0]
            i = i[abs(hu[i] - hv[i + far]) < 1.5] if len(i) else i
            if len(i):
                i, j = i[-1] - back, i[-1] + far + back
                if i < 0 or j >= len(p) or np.isnan(u[i, 0]) or np.isnan(v[j, 0]):
                    continue
                if i >= back and j + back < len(p) and not np.isnan(u[i - back, 0]) and not np.isnan(v[j + back, 0]):
                    e, g = (j - i) / 2 / back, [u[i, 3:6], v[j, 3:6]]          # both skins carried on to the seam's middle
                    g = [g[0] + e * (g[0] - u[i - back, 3:6]), g[1] + e * (g[1] - v[j + back, 3:6])]
                    K.append(np.degrees(np.linalg.norm(np.cross(*[k / np.linalg.norm(k) for k in g]))))
                T.append(turn(u[i:i + 1], v[j:j + 1])[0]); st.append(((v[j, :3] - u[i, :3]) @ (u[i, 3:6] + v[j, 3:6]) / 2)); where.append(u[i, :3])
        T, st = np.array(T), np.array(st)
        return {"stations": len(T), "kink at the seam, deg: most, mean, middle value": [round(float(k), 2) for k in (np.max(K), np.mean(K), np.median(K))], "turn from one side to the other, deg: most, mean": [round(float(T.max()), 2), round(float(T.mean()), 2)], "step mm: most, mean": [round(float(abs(st).max()), 3), round(float(abs(st).mean()), 3)], "most turn at": where[int(T.argmax())].round(1).tolist()} if len(T) else {"stations": 0}
    along = lambda X_: [np.c_[np.full(801, x), np.outer(np.linspace(8, 24, 801), Q)[:, 1:]] for x in X_]
    over = lambda q_: [np.c_[np.linspace(-326, -308, 901), np.outer(np.full(901, q), Q)[:, 1:]] for q in q_]
    r["handle metal to upper wood"] = joint("HandleLeft", "HandleCheekLeft", along(np.arange(-311, -285, 1)), 1, 8)
    r["bow piece to upper wood"] = joint("HandleBowPiece", "HandleCheekLeft", over(np.arange(17, 23.1, .5)), 30, 12)
    r["bow piece to handle metal"] = joint("HandleBowPiece", "HandleLeft", over(np.arange(10, 16.6, .5)), 30, 12)
    # waves along lines of equal height across the strip: slope along x of the skin
    x, k = np.linspace(-312, -268, 221), {}
    for q in (10, 11, 12, 13, 14, 15, 16, 17, 18):
        p = np.c_[x, np.outer(np.full(221, q), Q)[:, 1:]]
        u, v = at(d, "HandleCheekLeft", p), at(d, "HandleLeft", p)
        s = np.where(np.isnan(u[:, :1]) | (u[:, 2:3] > 7), v, u)
        s[(s[:, 5] > -.3) | np.isnan(s[:, 0])] = np.nan
        s[np.r_[False, abs(np.diff(s[:, 1])) > .6]] = np.nan
        ang = np.degrees(np.arctan2(-s[:, 3], s[:, 3:6] @ W))
        g = ang[~np.isnan(ang)]
        k[q] = [waves(ang, x), round(float(np.ptp(g)), 1) if len(g) else None]
    r["along the handle, at heights across: reversals of slope, range deg"] = k
    # wood left: straight through along y on a 0.25 grid
    for n, lo, hi in (("HandleCheekLeft", 12, 30), ("HandleLeft", 9, 30)):
        m = part(d, n)[0]
        gx, gz = np.meshgrid(np.arange(-324, -262, .5) + .013, np.arange(-3, 16, .25) + .013, indexing="ij")
        o = np.c_[gx.ravel(), np.full(gx.size, 32.0), gz.ravel()]
        q, rr, _ = m.ray.intersects_location(o, np.tile([0, -1.0, 0], (len(o), 1)), multiple_hits=True)
        t = np.full(len(o), np.nan)
        order = np.lexsort((-q[:, 1], rr)); q, rr = q[order], rr[order]
        first = np.r_[True, rr[1:] != rr[:-1]]
        i = np.nonzero(first)[0]; i = i[(i + 1 < len(rr))]; i = i[rr[i + 1] == rr[i]]
        t[rr[i]] = q[i, 1] - q[i + 1, 1]
        y2 = np.full(len(o), np.nan); y2[rr[i]] = q[i + 1, 1]; y1 = t + y2
        L[d, n, "t"] = t, gx.ravel(), gz.ravel()
        if n == "HandleCheekLeft":                                   # cover over hollows: back wall that is neither of the two flat seats (17.1 and 20.0) nor the free rear
            h = (y2 > 17.3) & (abs(y2 - 20) > .1) & (t > .05)
            r["wood, back wall in y: share on the seats"] = round(float(1 - h.sum() / (~np.isnan(t)).sum()), 3)
            if h.any():
                k = np.where(h, t, 99).argmin()
                r["wood left over hollows: least, at x, z, 5 %"] = [round(float(t[k]), 2), round(float(gx.ravel()[k]), 1), round(float(gz.ravel()[k]), 1), round(float(np.percentile(t[h], 5)), 2)]
            e = gz.ravel()
            r["wood by height z: least, mean thickness"] = {str(z0): [round(float(np.nanmin(t[(e >= z0) & (e < z0 + 2)])), 2), round(float(np.nanmean(t[(e >= z0) & (e < z0 + 2)])), 2)] for z0 in range(-2, 16, 2)}
# wood over the metal's corner behind it (half width 20.0, height 5.7), straight to the skin
for d, name in (("base", "today"), (sys.argv[1], "new")):
    m = part(d, "HandleCheekLeft")[0]
    f = m.face_normals
    skin = m.submesh([np.nonzero((f[:, 1] > .2) & (m.triangles_center[:, 1] > 17.2))[0]], append=True)
    x = np.arange(-312.5, -268, .5)
    gap = lambda y, z: trimesh.proximity.closest_point(skin, np.c_[x, np.full(len(x), y), np.full(len(x), z)])[1]
    t = gap(20.0, 5.7)
    if name == "new":                                                # the new corner is rounded R2.7 up to x -299
        t = np.where(x > -299, t, np.min([gap(17.3 + 2.7 * np.sin(a), 8.4 - 2.7 * np.cos(a)) for a in np.radians(np.linspace(0, 90, 10))], axis=0))
    out[name]["wood over the metal corner: least, at x"] = [round(float(t.min()), 2), float(x[t.argmin()])]
for n in ("HandleCheekLeft", "HandleLeft"):
    a, gx, gz = L["base", n, "t"]
    c = L[sys.argv[1], n, "t"][0]
    g = ~np.isnan(a) & ~np.isnan(c)
    e = np.where(g, c - a, 0)
    i, j = e.argmin(), np.where(g & (e < -.2), c, 99).argmin()
    out[n + ": straight through along the width, first wall"] = {"spots both have": int(g.sum()), "only today": int((~np.isnan(a) & np.isnan(c)).sum()), "only new": int((np.isnan(a) & ~np.isnan(c)).sum()), "thinnest today, 1 % and 5 % of spots": np.nanpercentile(a, [1, 5]).round(2).tolist(), "thinnest new, 1 % and 5 %": np.nanpercentile(c, [1, 5]).round(2).tolist(),
        "most lost": [round(float(e[i]), 2), "at x, z", round(float(gx[i]), 1), round(float(gz[i]), 1), "today, new", round(float(a[i]), 2), round(float(c[i]), 2)],
        "thinnest where over 0.2 was lost": [round(float(c[j]), 2), "today", round(float(a[j]), 2), "at x, z", round(float(gx[j]), 1), round(float(gz[j]), 1)]}
json.dump(out, open("docs/handles/skin/check.json", "w", encoding="utf-8", newline="\n"), indent=1)
print(json.dumps(out, indent=0))
