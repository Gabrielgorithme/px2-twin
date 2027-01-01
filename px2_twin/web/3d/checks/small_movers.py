"""SMALL-MOVERS: display rules of the small parts no simulation poses: the bolt-hold arm (with its set screw and spring),
the trigger plunger and trigger spring, and the sear spring's legs.

Every rule is "the part touches what it rests on, and never enters it", worked out on the CAD mesh of the set, as a
table on a pose the simulations give. No force or angle is invented; none of it is a simulation ("display rule").

  bolt_hold        arm + set screw turn about the arm's pivot by the smallest lift that clears the carriage (table on the
                   rear-pin x) and the loaded bolt (table on the drawn bolt's rear-face x); the larger of the two.
  bolt_hold_spring one leg stays in the bracket, the other turns with the arm, the coil twists between them.
  trigger_plunger  slides along its channel in the trigger so that its tip stays on the fixed stop bolt (table on the
                   trigger's turn from its CAD pose).
  trigger_spring   from the channel floor to the plunger: its length follows the plunger's slide.
  sear_spring      leg S1 lies against the underside of the sear's lobe (table on the sear's turn from its CAD pose), leg
                   S2 against pin C (fixed turn: the CAD draws both legs a little inside what they rest on).

    python px2_twin/web/3d/checks/small_movers.py --mesh px2_2027-01-01_trim          # writes twin/movers_rule_<mesh>.json
    python px2_twin/web/3d/checks/small_movers.py --mesh px2_2027-01-01_trim --check  # exit 1 if the committed file is stale

Angles are positive about axis_B = -Y (the cycle contract's, seen as counter-clockwise with x right and z up).
Overlap = the deepest point of either outline inside the other, on x-z sections of the drawn meshes (mm).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parents[4]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from tools.twin_partmap import MESH_DIR, Mesh  # noqa: E402

OUT = REPO / "px2_twin" / "web" / "3d" / "twin"
GAP = 0.005            # mm left between touching parts, so the drawn surfaces do not fight (a drawing choice)
ARM, SCREW, HOLD_SPRING = "BoltHoldArm#1", "M2x4 SetScrew#1", "BoltHoldSpring#1"
PLUNGER, TRIG_SPRING, STOP_BOLT = "TriggerPlunger#1", "TriggerSpring#1", "SafetyStopBolt#1"
SEAR, SEAR_SPRING = "Sear#1", "SearSpring#1"
MOVED = (ARM, HOLD_SPRING, PLUNGER, TRIG_SPRING, SEAR_SPRING)


def moved(nodes) -> tuple[str, ...]:
    """The small parts of one mesh set: the arm's set screw too, on the sets drawn before it left the CAD (12-29)."""
    return (*MOVED, SCREW) if SCREW in nodes else MOVED


CARRIAGE_X = (-183.6, -150.0)      # rear-pin x where the carriage is upright and near the arm (rear stop -183.52)
TRIGGER_TURN = (-26.0, 8.0)        # deg from the CAD pose: the cycle uses -19.9 to 1
SEAR_TURN = (-6.0, 52.0)           # deg from the CAD pose: the cycle uses -5.4 to 34.2
BOLT_LINE = (26.1073, 0.003043)    # the drawn bolt's axis height z = a + b x (docs/cad/BOLT-G_design.md section 1, BOLT-NOCK's correction)
AXIS = [0.0, -1.0, 0.0]


# ------------------------------------------------------------------------------------------------ geometry
class Geo:
    def __init__(self, mesh_id: str):
        self.id = mesh_id
        self.mesh = Mesh(MESH_DIR / mesh_id)
        self.nodes = [p["node"] for p in self.mesh.manifest["parts"]]
        self.map = json.loads((OUT / f"partmap_{mesh_id}.json").read_text(encoding="utf-8"))
        self._sec: dict = {}

    def bounds(self, n):
        return self.mesh.mesh(n).bounds

    def section(self, node: str, y: float):
        """Filled x-z outline of a part at height y (even-odd over its loops)."""
        k = (node, round(y, 4))
        if k not in self._sec:
            b = self.bounds(node)
            g = Polygon()
            if b[0][1] < y < b[1][1]:
                for lp in self.mesh.section_loops(node, 1, y):
                    if len(lp) > 3:
                        g = g.symmetric_difference(Polygon(lp).buffer(0))
            self._sec[k] = g
        return self._sec[k]

    def layers(self, a: str, b: str, step: float = 0.5):
        """y heights in the range both parts share (0.02 mm in from each end, so an end face is not cut in its plane)."""
        ba, bb = self.bounds(a), self.bounds(b)
        lo, hi = max(ba[0][1], bb[0][1]) + 0.02, min(ba[1][1], bb[1][1]) - 0.02
        return [] if hi <= lo else np.linspace(lo, hi, max(2, int(math.ceil((hi - lo) / step)) + 1)).tolist()


def turn(g, deg, o):
    return affinity.rotate(g, deg, origin=(o[0], o[-1]))


def depth(a, b) -> float:
    """Deepest point of either outline inside the other (mm), 0 when they are apart."""
    if a.is_empty or b.is_empty or not a.intersects(b):
        return 0.0
    out = 0.0
    for p, q in ((a, b), (b, a)):
        pts = shapely.points(shapely.get_coordinates(shapely.segmentize(p.boundary, 0.1)))
        ins = pts[shapely.contains(q, pts)]
        if len(ins):
            out = max(out, float(shapely.distance(ins, q.boundary).max()))
    return out


def circle(poly):
    v = np.asarray(max(getattr(poly, "geoms", [poly]), key=lambda g: g.area).exterior.coords)[:-1]
    c = v.mean(0) if len(v) < 3 else np.linalg.lstsq(np.c_[2 * v, np.ones(len(v))], (v ** 2).sum(1), rcond=None)[0][:2]
    return c, float(np.linalg.norm(v - c, axis=1).max())


def thin(x, y, tol):
    """The fewest table rows that give the full table back within tol (Douglas-Peucker in y)."""
    keep = {0, len(x) - 1}
    todo = [(0, len(x) - 1)]
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        e = np.abs(np.interp(x[i:j + 1], [x[i], x[j]], [y[i], y[j]]) - y[i:j + 1])
        k = int(e.argmax())
        if e[k] > tol:
            keep.add(i + k)
            todo += [(i, i + k), (i + k, j)]
    ix = sorted(keep)
    return [round(float(x[i]), 3) for i in ix], [round(float(y[i]), 4) for i in ix]


# ------------------------------------------------------------------------------------------------ the rules
def bolt_outline(xr: float):
    """Side view of the drawn bolt, without its vanes (ahead of the arm), rear face at xr, on its rest line."""
    c = json.loads((REPO / "px2_twin/sims/bolt/bolts_v1.json").read_text(encoding="utf-8"))
    tang, r = c["tang"], c["shaft"]["od_mm"] / 2
    z = BOLT_LINE[0] + BOLT_LINE[1] * xr
    g = unary_union([box(0, -tang["height_mm"] / 2, tang["length_mm"], tang["height_mm"] / 2), box(tang["length_mm"], -r, 120.0, r)])
    return affinity.translate(affinity.rotate(g, math.degrees(math.atan(BOLT_LINE[1])), origin=(0, 0)), xr, z)


def smallest_lift(arm, obstacles, pivot, hi=12.0):
    obs = unary_union(obstacles)

    def clear(t):
        return turn(arm, t, pivot).distance(obs) >= GAP
    if obs.is_empty or clear(0.0):
        return 0.0
    t = 0.0
    while not clear(t):
        t += 0.1
        if t > hi:
            raise ValueError("the arm cannot be lifted clear")
    a, b = t - 0.1, t
    for _ in range(12):
        m = (a + b) / 2
        a, b = (a, m) if clear(m) else (m, b)
    return b


def bolt_hold(G: Geo) -> list[dict]:
    y = 0.0
    # pivot: the round part the arm turns on (dowel, M2 screw since 12-22, M3x10 since 12-29), read at the arm's mid-height
    boss = min((n for n in G.nodes if n.startswith(("2x10 Dowel", "M2x10", "M3x10"))),
               key=lambda n: np.hypot(*(G.bounds(n).mean(0)[[0, 2]] - (-206.0, 35.5))))
    pivot = [round(float(v), 3) for v in circle(G.section(boss, -1.0))[0]]
    if math.hypot(pivot[0] + 206.0, pivot[1] - 35.5) > 0.1:
        raise ValueError(f"bolt-hold pivot not found: {boss} at {pivot}")
    arm = {q: G.section(ARM, q) for q in (-1.4, y, 1.3)}
    cp = G.map["parts"]["carriage"]
    c0, a0 = cp["cad_pose"]["origin_B"], cp["cad_pose"]["angle_deg"]
    car = {q: unary_union([G.section(n, q) for n in cp["nodes"]]) for q in arm}
    car = {q: affinity.translate(turn(g, -a0, c0), -c0[0], 0.0) for q, g in car.items()}   # upright, rear pin at x 0
    xs = np.arange(CARRIAGE_X[0], CARRIAGE_X[1] + 1e-9, 0.05)
    lift = [max(smallest_lift(arm[q], [affinity.translate(car[q], x, 0.0)], pivot) for q in arm) for x in xs]
    if lift[-1] != 0.0 or lift[0] != 0.0:
        raise ValueError(f"the arm is not down at the ends of the carriage's range: {lift[0]}, {lift[-1]}")
    tx, ty = thin(xs, np.array(lift), 0.02)
    bx = np.arange(-186.0, -140.0 + 1e-9, 0.05)
    bl = [smallest_lift(arm[y], [bolt_outline(x)], pivot) for x in bx]
    ux, uy = thin(bx, np.array(bl), 0.01)
    if bl[-1] != 0.0:
        raise ValueError("the bolt never leaves the arm")
    legs = coil_legs(G, HOLD_SPRING, pivot, 3.3)
    text = ("the bolt-hold arm turns about its pivot by the smallest lift that clears the carriage and the loaded bolt; "
            "its spring presses it down on them, else it rests on its stop")
    piv = {"origin_B": [pivot[0], 0.0, pivot[1]], "axis_B": AXIS, "node": boss}
    # the fixed leg is the one in the bracket (y below the coil), the moving one lies on the arm
    fixed, mov = sorted(legs, key=lambda g: g["y"][0])
    return [
        {"part": "bolt_hold", "kind": "turn", "nodes": [n for n in (ARM, SCREW) if n in moved(G.nodes)], "pivot": piv, "rule": text,
         "tables": [{"driver": "carriage_x", "x": tx, "y": ty}, {"driver": "bolt_x", "x": ux, "y": uy}]},
        {"part": "bolt_hold_spring", "kind": "twist", "nodes": [HOLD_SPRING], "pivot": piv,
         "ends": [{"y": fixed["y"][1], "deg": 0.0}, {"y": mov["y"][0], "follows": "bolt_hold"}],
         "rule": "one leg stays in the bracket, the other turns with the bolt-hold arm, the coil twists between them"}]


def coil_legs(G: Geo, node: str, axis, r_out: float) -> list[dict]:
    """The two legs of a torsion spring: the vertices farther than r_out from the coil axis, split by their direction."""
    v = np.asarray(G.mesh.mesh(node).vertices)
    d = v[:, [0, 2]] - axis
    far = np.hypot(*d.T) > r_out
    # two groups in y with the coil between them
    ys = np.sort(np.unique(v[far][:, 1].round(3)))
    a = np.degrees(np.arctan2(d[far][:, 1], d[far][:, 0]))
    ref = np.array([math.cos(math.radians(a[0])), math.sin(math.radians(a[0]))])
    g = (d[far] @ ref) / np.hypot(*d[far].T) > math.cos(math.radians(45))
    if g.all() or not len(ys):
        raise ValueError(f"{node}: two legs not found")
    out = []
    for s in (g, ~g):
        w = v[far][s]
        out.append({"y": [round(float(w[:, 1].min()), 3), round(float(w[:, 1].max()), 3)],
                    "to": (w[:, [0, 2]].mean(0) - axis).tolist()})
    return out


def end_plane(G: Geo, node: str, sign: float):
    """The flat round end of a pin along z (sign +1 top, -1 bottom): its centre and outward normal in x-z, radius."""
    m = G.mesh.mesh(node).copy()
    m.merge_vertices()
    f = max((i for i in range(len(m.facets)) if sign * m.facets_normal[i][2] > 0.9), key=lambda i: m.facets_area[i])
    v = m.triangles[m.facets[f]].reshape(-1, 3)
    n = np.asarray(m.facets_normal[f])[[0, 2]]
    return v[:, [0, 2]].min(0) / 2 + v[:, [0, 2]].max(0) / 2, n / np.linalg.norm(n), float(np.ptp(v[:, 1]) / 2)


def plunger_slide(tip, d, r, stop, R, pivot, deg):
    """Slide along d (trigger frame) that puts the flat tip (centre tip, radius r) on the stop bolt, trigger turned by deg."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    q = np.array([[c, s], [-s, c]]) @ (np.asarray(stop) - pivot) + pivot     # the bolt seen from the trigger
    w = q - tip
    along, off = float(w @ d), abs(float(w[0] * d[1] - w[1] * d[0]))
    if off - r >= R:
        raise ValueError("the plunger misses the stop bolt")
    return along - math.sqrt(R * R - max(0.0, off - r) ** 2) - GAP


def trigger_rules(G: Geo) -> list[dict]:
    pivot = np.array(G.map["parts"]["trigger"]["cad_pose"]["origin_B"])[[0, 2]]
    tip, d, r = end_plane(G, PLUNGER, 1.0)
    # the thickest round of the bolt under the plunger (the 12-14 bolt has a groove at y 0)
    stop, R = max((circle(G.section(STOP_BOLT, y)) for y in np.linspace(-0.9 * r, 0.9 * r, 9)), key=lambda c: c[1])
    back, _, _ = end_plane(G, PLUNGER, -1.0)
    v = np.asarray(G.mesh.mesh(TRIG_SPRING).vertices)[:, [0, 2]]
    foot = tip + d * float(((v - tip) @ d).min())      # the channel floor, on the plunger's axis
    L = float((back - foot) @ d)                       # the spring reaches the plunger's back end
    own = float(((v - foot) @ d).max())
    xs = np.arange(TRIGGER_TURN[0], TRIGGER_TURN[1] + 1e-9, 0.1)
    sl = np.array([plunger_slide(tip, d, r, stop, R, pivot, a) for a in xs])
    tx, ty = thin(xs, sl, 0.004)
    axis = {"origin_B": [round(float(foot[0]), 4), 0.0, round(float(foot[1]), 4)], "dir_B": [round(float(d[0]), 6), 0.0, round(float(d[1]), 6)]}
    return [
        {"part": "trigger_plunger", "kind": "slide", "nodes": [PLUNGER], "rides": "trigger", "axis": axis,
         "tables": [{"driver": "trigger_turn", "x": tx, "y": ty}],
         "rule": "the plunger slides in the trigger's channel so that its tip stays on the fixed stop bolt (its spring presses it there)"},
        {"part": "trigger_spring", "kind": "stretch", "nodes": [TRIG_SPRING], "rides": "trigger", "axis": axis,
         "length_mm": round(L, 4), "drawn_length_mm": round(own, 4), "follows": "trigger_plunger",
         "rule": "the spring fills the channel from its floor to the plunger: its drawn length follows the plunger's slide"}]


def press(leg, axis, target, sense, start, step=0.1, near=6.0):
    """Turn of a leg about the coil axis, pressed in ``sense`` until it touches the target, from ``start`` (deg).

    Pinched (no clear turn within ``near``): the turn with the least overlap. Nothing met within ``near``: the leg has
    slipped off what it rested on (the short leg of the 12-14 export) and stays at ``start``."""
    def clear(t):
        return turn(leg, t, axis).distance(target) >= GAP
    t = start
    while not clear(t):                       # back off, out of the target
        t -= sense * step
        if abs(t - start) > near:
            w = np.arange(start - near, start + near, 0.05)
            return float(w[int(np.argmin([depth(turn(leg, q, axis), target) for q in w]))])
    while clear(t + sense * step):            # then forward until it touches
        t += sense * step
        if abs(t - start) > near:
            return start
    a, b = t, t + sense * step
    for _ in range(12):
        m = (a + b) / 2
        a, b = (m, b) if clear(m) else (a, m)
    return a


def sear_rule(G: Geo) -> list[dict]:
    m = G.section(SEAR_SPRING, float(G.bounds(SEAR_SPRING).mean(0)[1]))
    axis, r_out = circle(m)
    legs = coil_legs(G, SEAR_SPRING, axis, r_out + 0.3)
    s1, s2 = sorted(legs, key=lambda g: -g["to"][0])       # S1 forward (to the sear), S2 rearward (to pin C)
    away = Point(axis).buffer(r_out + 0.05, 64)
    y1, y2 = np.mean(s1["y"]), np.mean(s2["y"])
    leg1, leg2 = G.section(SEAR_SPRING, y1).difference(away), G.section(SEAR_SPRING, y2).difference(away)
    piv = np.array(G.map["parts"]["sear"]["cad_pose"]["origin_B"])[[0, 2]]
    sear = G.section(SEAR, y1)
    # pin C: the fixed 2 mm pin the rearward leg reaches under
    far = np.asarray(axis) + np.asarray(s2["to"])
    pinc = min((n for n in G.nodes if n.startswith("StopPin2x24")), key=lambda n: np.hypot(*(G.bounds(n).mean(0)[[0, 2]] - far)))
    t2 = press(leg2, axis, G.section(pinc, y2), -1.0, 0.0, near=20.0)
    xs = np.arange(0.0, SEAR_TURN[1] + 1e-9, 0.25)
    th, t = {}, 0.0
    for a in xs:
        t = th[round(float(a), 2)] = press(leg1, axis, turn(sear, a, piv), 1.0, t)
    t = th[0.0]
    for a in np.arange(-0.25, SEAR_TURN[0] - 1e-9, -0.25):
        t = th[round(float(a), 2)] = press(leg1, axis, turn(sear, a, piv), 1.0, t)
    k = np.array(sorted(th))
    tx, ty = thin(k, np.array([th[i] for i in k]), 0.02)
    return [{"part": "sear_spring", "kind": "twist", "nodes": [SEAR_SPRING],
             "pivot": {"origin_B": [round(float(axis[0]), 4), 0.0, round(float(axis[1]), 4)], "axis_B": AXIS},
             "ends": [{"y": s2["y"][1], "deg": round(t2, 3), "rests_on": pinc}, {"y": s1["y"][0], "driver": "sear_turn", "x": tx, "y_deg": ty}],
             "rule": "the forward leg lies against the underside of the sear's lobe and follows it, the rear leg lies against pin C, the coil twists between them"}]


def build(mesh_id: str) -> dict:
    G = Geo(mesh_id)
    miss = [n for n in (*MOVED, STOP_BOLT, SEAR) if n not in G.nodes]
    if miss:
        raise ValueError(f"{mesh_id}: parts not in the mesh: {miss}")
    return {"format": "px2-movers-rule", "version": 1, "mesh": mesh_id, "tool": "px2_twin/web/3d/checks/small_movers.py",
            "parts_json_sha256": G.map["mesh"]["parts_json_sha256"],
            "provenance": "display rule (not a simulation): contact geometry on the CAD mesh, driven by poses the simulations give",
            "drivers": {"carriage_x": "x of the drawn carriage's rear pin (mm)", "bolt_x": "x of the drawn bolt's rear face (mm), none without a bolt",
                        "trigger_turn": "turn of the drawn trigger from its CAD pose (deg)", "sear_turn": "turn of the drawn sear from its CAD pose (deg)"},
            "rules": bolt_hold(G) + trigger_rules(G) + sear_rule(G)}


# ------------------------------------------------------------------------------------------------ the check
# Pairs that are assembled into each other, not neighbours: a screw in its thread, a coil on its own pin, a wire in its hole.
ASSEMBLED = {ARM: ("M2x4 SetScrew", "2x10 Dowel", "M2x10", "M3x10", "BoltHoldSpring", "DIN6799"), SCREW: ("BoltHoldArm",),
             HOLD_SPRING: ("BoltHold", "2x10 Dowel", "M2x10", "M3x10"), PLUNGER: (), TRIG_SPRING: (), SEAR_SPRING: ()}


def _xz(M) -> list[float]:
    """Row-major 4x4 matrix (motion in the x-z plane) -> shapely's 2-D affine."""
    M = np.asarray(M, float).reshape(4, 4)
    return [M[0, 0], M[0, 2], M[2, 0], M[2, 2], M[0, 3], M[2, 3]]


class Drawn:
    """Overlap of the small parts with their neighbours, from the matrices and spring vertices the page draws."""

    def __init__(self, G: Geo):
        self.G, self.part = G, {n: k for k, p in G.map["parts"].items() for n in p["nodes"]}
        self.skip = {n for g in ("string", "limbs") for n in _names(G.map[g])} | {n for n in G.nodes if "Bolt_B" in n or "Fletch" in n}
        self.pairs = {}
        for a in moved(G.nodes):
            ba = G.bounds(a) + np.array([[-9.0, 0, -9.0], [9.0, 0, 9.0]])      # room for the part's own swing
            self.pairs[a] = [(b, y) for b in G.nodes if b != a and b not in self.skip and not b.startswith(ASSEMBLED[a] or ("\0",))
                             and (b in self.part or bool((G.bounds(b)[0] < ba[1]).all() and (G.bounds(b)[1] > ba[0]).all()))
                             for y in G.layers(a, b, 0.7)]
        self._tw: dict = {}

    def matrix(self, n, mats):
        return mats.get(n, mats.get(self.part.get(n)))

    def twisted(self, n, y, v):
        k = (n, y, v.tobytes())
        if k not in self._tw:
            m = self.G.mesh.mesh(n)
            s = type(m)(vertices=v, faces=m.faces, process=False).section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
            g = Polygon()
            for lp in s.discrete if s is not None else []:
                if len(lp) > 3:
                    g = g.symmetric_difference(Polygon(np.asarray(lp)[:, [0, 2]]).buffer(0))
            self._tw[k] = g
        return self._tw[k]

    def at(self, mats: dict, verts: dict, bolt_x=None) -> dict:
        """{(moved node, neighbour): overlap mm} at one drawn pose. mats: node or part id -> row-major matrix."""
        out, got = {}, {}

        def outline(n, y):
            if (n, y) not in got:
                M = self.matrix(n, mats)
                g = self.twisted(n, y, verts[n]) if n in verts else self.G.section(n, y)
                got[n, y] = g if M is None or n in verts else affinity.affine_transform(g, _xz(M))
            return got[n, y]

        def box_of(n):
            if n not in got:
                (x0, _, z0), (x1, _, z1) = self.G.bounds(n) if n not in verts else (verts[n].min(0), verts[n].max(0))
                c, M = np.array([[x0, z0], [x0, z1], [x1, z0], [x1, z1]]), self.matrix(n, mats)
                if M is not None and n not in verts:
                    m = _xz(M)
                    c = c @ np.array([[m[0], m[2]], [m[1], m[3]]]) + m[4:]
                got[n] = (*c.min(0), *c.max(0))
            return got[n]

        for a, nb in self.pairs.items():
            A = box_of(a)
            for b, y in nb:
                B = box_of(b)
                if A[0] > B[2] or B[0] > A[2] or A[1] > B[3] or B[1] > A[3]:
                    continue
                d = depth(outline(a, y), outline(b, y))
                if d > out.get((a, b), 0.0):
                    out[(a, b)] = d
        if bolt_x is not None:
            d = depth(outline(ARM, 0.0), bolt_outline(bolt_x))
            if d:
                out[(ARM, "bolt")] = d
        return out


def _names(o) -> list[str]:
    if isinstance(o, dict):
        return [n for v in o.values() for n in _names(v)]
    if isinstance(o, list):
        return [n for v in o for n in _names(v)]
    return [o] if isinstance(o, str) else []


def out_path(mesh_id: str) -> Path:
    return OUT / f"movers_rule_{mesh_id}.json"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    from tools.twin_partmap import diff  # noqa: PLC0415

    r = build(a.mesh)
    if a.check:
        d = diff(json.loads(out_path(a.mesh).read_text(encoding="utf-8")), r, tol=5e-3)
        print("\n".join(d) or "up to date")
        sys.exit(1 if d else 0)
    out_path(a.mesh).write_text(json.dumps(r, separators=(",", ":")).replace('{"part"', '\n{"part"') + "\n", encoding="utf-8", newline="\n")
    for q in r["rules"]:
        t = [*q.get("tables", []), *q.get("ends", [])]
        print(q["part"], q.get("pivot", q.get("axis")), [(len(x.get("x", [])), min(x.get("y_deg", x.get("y") if isinstance(x.get("y"), list) else [x.get("deg")]) or [0]),
              max(x.get("y_deg", x.get("y") if isinstance(x.get("y"), list) else [x.get("deg")]) or [0])) if "x" in x else x for x in t])


if __name__ == "__main__":
    main()
