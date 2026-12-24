"""HANDLE-DESIGN-1: checks on the finished shapes. Writes check.json. Needs shape.py's model/option1.glb.

  python docs/handles/fold/option1/check.py [quick]      quick: slip zone kept from the last full run
3D overlaps of the real meshes (locked, opening, every 5 deg of the swing), bow and arm clearances, hand room, grip size against
today's, wall thickness, wedge and spare depth, the release under a sliding hand, and the slip zone with the catalogue's engine
(C:/PX2work/scratch/handle_catalogue/check/halflock/engine.py, not in the repository).
"""
import json
import math
import sys

import manifold3d
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import hook as H
import outline as O
import shape as S
from hook import I, P, Q

TOL = 0.5            # mm3, facets of round parts that touch
out = {"labels": "geometry simulated on the drawn solids against CAD export " + I.MESH_SET + "; friction and forces assumed; hand sums where named"}
G = trimesh.load(S.OUT / "option1.glb")
SP = S.spec()
B = {}
for n in SP:
    T_, g_ = G.graph[n]
    B[n] = trimesh.Trimesh(np.asarray(G.geometry[g_].vertices, float), np.asarray(G.geometry[g_].faces))
    B[n].merge_vertices(digits_vertex=5)


MF = {n: manifold3d.Manifold(manifold3d.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32))) for n, m in B.items()}
assert all(m.status() == manifold3d.Error.NoError and m.volume() > 0 for n, m in MF.items() if n != "lock mark"), [n for n, m in MF.items() if m.volume() <= 0]


def rot(c, deg):
    """Turn about y through (x, z), counter-clockwise in the side view (x forward, z up)."""
    return trimesh.transformations.rotation_matrix(-math.radians(deg), [0, 1, 0], [c[0], 0, c[1]])


def posed(n, fold, s):
    """fold in deg; s = 0 home .. 1 fully released."""
    m = MF[n]
    g, _, _, _, rel = SP[n]
    if rel and s:
        d = rel["deg"] * s
        if rel["turn"][0] == float(H.PIV[0]):                      # the pad lever follows the tail pin
            d = -H.follow(H.spin(H.disc(H.TAIL, 3), H.OPEN * s, Q))
        m = m.transform(rot(rel["turn"], d)[:3])
    if g != "fixed" and fold:
        m = m.transform(rot(P, -fold)[:3])
    return m


FITS = [{"M4x18", "half"}, {"M6x20", "bracket"}, {"lock mark", ""}, {"spring", "bar pin"}, {"spring", "spring leg"}]      # threads, painted mark, sprung parts


def skip(a, b):
    return "lock mark" in (a, b) or any(all(any(q.startswith(k) for q in (a, b)) for k in f) for f in FITS) or {a, b} == {"spring leg", "tooth plate"}


def clash(fold, s, moving_only):
    M = {n: posed(n, fold, s) for n in SP}
    X = {n: m.bounding_box() for n, m in M.items()}
    bad, L = {}, list(M)
    for i, a in enumerate(L):
        for b in L[i + 1:]:
            if skip(a, b) or any(X[a][k] > X[b][k + 3] - .01 or X[b][k] > X[a][k + 3] - .01 for k in range(3)):
                continue
            if moving_only and SP[a][0] == SP[b][0] and SP[a][4] == SP[b][4]:
                continue
            v = abs(float((M[a] ^ M[b]).volume()))
            if v > TOL:
                bad[f"{a} / {b}"] = round(v, 2)
    return bad


worst = lambda rows: {k: max(r.get(k, 0) for r in rows) for k in sorted(set().union(*rows))} if rows else {}
# ---- overlaps
out["overlap_mm3_over_0.5"] = {
    "locked down, all pairs": clash(0, 0, False), "locked folded": clash(I.FOLD, 0, True),
    "opening in ten steps, down and folded": worst([clash(f, s, True) for f in (0, I.FOLD) for s in np.linspace(.1, 1, 10)]),
    "swinging every 5 deg, released": worst([clash(f, 1, True) for f in np.arange(5, I.FOLD, 5)])}
print(json.dumps(out["overlap_mm3_over_0.5"], indent=1), flush=True)

# ---- the solid bracket still has the whole drawn disc (a cut that took its front lobe off went unseen once, 12-24)
sec = B["bracket"].section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0]).to_2D()
xz = lambda c: [(sec[1] @ np.array([a, b, 0, 1]))[[0, 2]] for a, b in c]
flat = unary_union([Polygon(xz(q.exterior.coords)) for q in sec[0].polygons_full])
out["disc_missing_from_the_solid_mm2"] = round(H.disc_outline().difference(flat.buffer(.03)).area, 2)
assert out["disc_missing_from_the_solid_mm2"] < .2, out["disc_missing_from_the_solid_mm2"]

# ---- bow, arm, hand (side views; the bow as solid sections)
S2 = O.polygon()
near = I.body(17).intersection(Point(P).buffer(130))
gaps = {int(a): round(float(H.turned(S2, a).distance(near)), 2) for a in np.arange(0, I.FOLD + .1, 5)}
br = unary_union([S.base_side(24.0), S.web2(), H.disc_outline()])
sw = I.sweep()
out["handle_to_bow_mm_by_fold"] = gaps
out["fixed_bracket_to_arm_sweep_mm"] = round(br.distance(sw), 1)
out["folded_handle_to_arm_sweep_mm"] = round(H.turned(S2).distance(sw), 1)
out["bracket_side_view_inside_the_bow_mm2"] = round(br.intersection(I.body(17)).area, 2)
us = [u for u in np.arange(0, 60, .25) if S2.intersects(LineString([I.g(u, -26), I.g(u, -6)]))]
u0 = max(us)
size = {}
for u in range(28, 113, 6):
    c = S2.intersection(LineString([I.g(u, -40), I.g(u, 70)]))
    v = sorted((np.array(q) - I.W0) @ I.NRM for q in c.coords)
    d = v[-1] - v[0]
    r = S.EDGE["grip"]
    size[u] = (round(float(d), 1), round(2 * (2 * O.HALF + d) - (8 - 2 * math.pi) * r, 1))
out["grip"] = {"width_mm": 2 * O.HALF, "today_width_mm": 47.1, "depth_mm": [min(q[0] for q in size.values()), max(q[0] for q in size.values())],
               "girth_mm": [min(q[1] for q in size.values()), max(q[1] for q in size.values())], "today_girth_mm": [148, 168],
               "by_mm_down_the_grip": {k: v for k, v in size.items()}, "hand_starts_at_u": u0, "length_for_the_hand_mm": round(float(((np.array(S2.exterior.coords) - I.W0) @ I.AX).max()) - u0, 1),
               "folded_hand_to_bow_mm": round(I.fold(I.hand_zone()).distance(I.body(46)), 1)}
cutline = lambda u: S2.intersection(LineString([I.g(u, -40), I.g(u, 70)]))
fr = [max((np.array(q) - I.W0) @ I.NRM for g in getattr(cutline(u), "geoms", [cutline(u)]) for q in g.coords) for u in np.arange(12, 60)]
out["hand_stop_when_folded"] = {"front_flare_mm": round(max(fr) - min(fr), 1), "rear_step_mm": round(float(-(np.array([-344.0, O.Z_NECK]) - I.W0) @ I.NRM), 1),
                                "pad_to_the_hand_mm": round(u0 - max(float((np.array(q) - I.W0) @ I.AX) for q in H.pad().exterior.coords), 1)}

# ---- lock: spare depth, wedge, error
tp, fx = H.tooth_plate(), unary_union([H.disc_outline(), S.web2()])
L = float(np.linalg.norm(H.T - Q))
ch = H.cheek()
narrow = tp.difference(H.tooth().buffer(.02).difference(H.tooth().buffer(-.25)))        # a tooth worn 0.25 a side: what stops it then?
for pos, f in (("down", 0.0), ("folded", I.FOLD)):
    deep = 0.0
    for a in np.arange(0, 9, .02):
        if H.turned(H.spin(narrow, -a, Q), f).intersection(fx).area + H.turned(H.spin(ch, -a, Q), f).intersection(Point(P).buffer(4)).area > .02:
            break
        deep = a
    out[f"spare_depth_{pos}_mm"] = round(min(math.radians(deep) * L, math.radians(H.DEEP) * L), 2)
e = 0.1 / (2 * math.tan(math.radians(H.BETA)))
out["lock_error"] = {"wedge_deg_each_side": H.BETA, "depth_change_for_0.1_mm_of_width_mm": round(e, 2), "tooth_may_be_too_narrow_by_mm": round(0.1 * min(out["spare_depth_down_mm"], out["spare_depth_folded_mm"]) / e, 2),
                     "engaged_depth_mm": round(H.RIM - H.TIP, 1), "locking_radius_mm": H.RC, "play_at_grip_end_mm_for_0.01_0.02_loose_pins": [round(2 * .01 * k * H.REND / H.RC * .5 * 2, 2) for k in (1, 2)]}

# ---- release when a hand slides along the folded grip towards the hinge (105 N, friction 0.3), and the other way
def opens(d, F, mu):
    """Moment on the pad lever, N mm, positive = opens, for a force F along d on the pad with friction only (the pad is 1.6 mm proud)."""
    r = H.PAD - H.PIV
    f = np.asarray(d) * F
    m = r[0] * f[1] - r[1] * f[0]                       # + counter-clockwise; the lever opens clockwise
    return -m
arm = float(np.linalg.norm(H.TAIL - H.PIV))
out["release"] = {"pad_travel_mm": round(2 * float(np.linalg.norm(H.PAD - H.PIV)) * math.sin(math.radians(-H.LEVER_TURN) / 2), 1),
                  "105N_towards_the_hinge_Nmm_on_the_lever": round(opens(-I.AX, 105, 1), 0), "105N_away_Nmm": round(opens(I.AX, 105, 1), 0), "positive_means": "opens",
                  "worst_of_directions_within_30_deg_of_the_hinge_Nmm": round(max(opens(H.rotp(-I.AX, a, (0, 0)), 105, 1) for a in range(-30, 31, 5)), 0)}

# ---- wall thickness of the halves (rays from the surface inwards)
rng = np.random.default_rng(1)
for n in ("half left", "half right"):
    m = B[n]
    p, fi = trimesh.sample.sample_surface(m, 5000, seed=2)
    nrm = m.face_normals[fi]
    o = p - nrm * 1e-3
    hit = [(k, m.ray.intersects_location(o[k:k + 250], -nrm[k:k + 250], multiple_hits=False)) for k in range(0, len(o), 250)]
    loc, ray = np.vstack([h[0] for _, h in hit]), np.concatenate([h[1] + k for k, h in hit])
    t = np.linalg.norm(loc - o[ray], axis=1)
    k = np.argsort(t)
    j = k[: max(1, int(len(k) * .002))]
    out[f"wall_{n.replace(' ', '_')}_mm"] = {"thinnest_0.2_pct": round(float(t[j].max()), 2), "at": p[ray[k[0]]].round(1).tolist(), "share_under_2_mm_pct": round(100 * float((t < 2).mean()), 2)}
    q = [(p[ray[i]].round(0).tolist(), round(float(t[i]), 2)) for i in k[:60:5]]
    print(n, q)

# ---- slip zone
if "quick" not in sys.argv:
    import contextlib
    import io
    import os
    cwd = os.getcwd()
    sys.path.insert(0, "C:/PX2work/scratch/handle_catalogue/check/halflock")
    import engine as E
    dg = math.degrees(1 / 138.4)
    vm = math.radians(H.OPEN)
    Mv, Gd = E.pivot(Q, 1, 3.0)
    ends = {}
    for name, end, sg in (("folded", I.FOLD, -1), ("down", 0.0, 1)):
        ends[name] = E.Lock([(E.brk(tp, .2), E.brk(fx, .2))], lambda x, end=end, sg=sg: E.Ro(-(end + sg * x * dg), P), Mv, vm, lambda v: 230 + 100 * v / vm, Gd, b=9.3)
        ends[name].near = np.array(H.T)
    os.chdir(S.W)
    r = E.run("option1", ends)
    os.chdir(cwd)
    out["slip_zone_mm_short_of_home"] = {k: {"zone": v["sum"]["C"], "lets_go_from_Nm": v["sum"]["C_from_Nm"], "by_friction": {m: v["sum"][f"band{m}"] for m in (.08, .15, .3)},
                                              "spring_brings_it_home_Nm_at_0.08_0.15_0.3": [v["sum"][f"close{m}"] for m in (.08, .15, .3)]} for k, v in r.items()}
else:                      # the zone depends on hook.py and the rib only: keep the last full run's
    old = H.HERE / "check.json"
    if old.exists() and "slip_zone_mm_short_of_home" in (o_ := json.loads(old.read_text(encoding="utf-8"))):
        out["slip_zone_mm_short_of_home"] = o_["slip_zone_mm_short_of_home"]
info = json.loads((S.OUT / "parts.json").read_text(encoding="utf-8"))
out["mass_g"] = {"new_parts": round(sum(v["mass_g"] for v in info.values())), "goes_away": 343}
(H.HERE / "check.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({k: v for k, v in out.items() if not k.startswith("overlap")}, indent=1, default=float))
