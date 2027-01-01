"""CAD-RESYNC-HANDLE: the folding handle's display rule: down at rest, folded forward while the cocking arm swings.

No simulation poses the handle: he folds it by hand before he cocks. In the twin the arm's own angle drives it, so the timeline and Play fold it with no new
control: down at rest, in the shot and whenever the arm is home, folded before the arm comes near. Marked "display rule" (assumed).

    python px2_twin/web/3d/checks/handle_fold.py --mesh px2_2027-01-01_rear                      # writes twin/fold_rule_<mesh>.json
    python px2_twin/web/3d/checks/handle_fold.py --mesh px2_2027-01-01_rear --check              # exit 1 if the committed file is stale
    python px2_twin/web/3d/checks/handle_fold.py --mesh ... --clear scratch/handle_payload.json --out <json>   # least gaps along the cycle

Motion: his CAD's four-bar, solved in frame B from the places SolidWorks read (data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json). The two long links turn
about the bow piece's rear pin, the short link about its front pin, the grip hangs on their far pins. The key sits home at both ends and is pulled 5.4 mm in
between; the lever's crank pin moves it. Both end places are compared with the CAD's Down and Folded. Frame B, mm, deg; + turns +x toward +z.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
WEB = REPO / "px2_twin/web/3d"
PLACES = REPO / "data/cad_exports/2026-12-28_CAD-RESYNC-HANDLE/places.json"
GROUPS = {  # what turns together: CAD components
    "Handle grip": ["HandleBoneLeft-1", "HandleBoneRight-1", "HandleWoodLeft-1", "HandleWoodMiddle-1", "HandleWoodRight-1", "HandleSpacer-1", "HandleSpacer-2", "HandleSpacer-3", "HandleSpring-1", "HandleSpring-2",
                    "6x20 Dowel M4 Tapped-1", "M4x6 FlangeButton-1", "M5x20 LowHead-1", "M5x20 LowHead-2", "M5x20 LowHead-3", "HandleSeal-1"],
    "Handle long links": ["HandleLinkLong-1", "HandleLinkLong-2", "HandlePinLong-1", "HandlePinLong-2", *(f"M2.5x3 SetScrew-{i}" for i in (1, 2, 3, 4)), "M2.5x4 SetScrew-1", "M2.5x4 SetScrew-2"],
    "Handle short link": ["HandleLinkShort-1", "HandlePinShort-1", "HandlePinShort-2", "M3x3 SetScrew-2", "M3x3 SetScrew-5", "M3x4 SetScrew-1"],
    "Handle key": ["HandleKey-1"],
    "Handle lever": ["HandleLever-1", "4x16 Dowel-1"],
}
RIDES = {"HandleSeal-1": "HandleBoneLeft-1"}   # drawn after that read: the soft strip is pegged into the grip halves and keeps their place (CAD-RESYNC-REAR)
PULL = 5.4            # mm the key is pulled between the two locked ends (HANDLE-CAD-ASM, CAD equation)
START, END = 12.0, 62.0   # deg the arm has left its rest: the fold runs between these two (assumed, a display choice; --clear shows the gaps it leaves)
KEY_SHARE = 0.08      # share of the fold in which the key slides out, and in again (assumed)
STEP = 0.5            # deg of arm between table rows
MARGIN = 2.0          # mm the arm must keep from the handle (as the swivel handle's rule)


def mat(t):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = np.array(t[:9]).reshape(3, 3).T, np.array(t[9:12]) * 1e3
    return m


def turn(T):
    """turn (deg, + = +x toward +z) of a planar move, and where it takes a point"""
    return math.degrees(math.atan2(T[2, 0], T[0, 0]))


rot = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])  # noqa: E731
smooth = lambda s: s * s * (3 - 2 * s)  # noqa: E731


class Fold:
    def __init__(self):
        P = json.loads(PLACES.read_text(encoding="utf-8"))
        self.load, self.H = {k: mat(v) for k, v in P["load_B"]["places"].items()}, mat(P["handles_in_load_B"])
        self.D, self.F = ({k: mat(v) for k, v in P[n]["places"].items()} for n in ("Down", "Folded"))
        for c, on in RIDES.items():
            for q in (self.load, self.D, self.F):
                q[c] = q[on]
        c = lambda n: self.load[n][[0, 2], 3]  # noqa: E731
        self.A0, self.A, self.B0, self.B = c("HandlePinShort-1"), c("HandlePinShort-2"), c("HandlePinLong-1"), c("HandlePinLong-2")
        self.pivot, self.crank = c("6x20 Dowel M4 Tapped-1"), c("4x16 Dowel-1")
        self.slide = self.load["HandleKey-1"][[0, 2], 0]
        self.bend_end = self.cad_end("HandleBoneLeft-1")[0] - self.cad_end("HandleLinkLong-1")[0]

    def cad_end(self, comp):
        """the CAD's move of a part from Down to Folded, in frame B"""
        T = self.H @ self.F[comp] @ np.linalg.inv(self.D[comp]) @ np.linalg.inv(self.H)
        return turn(T), T

    def places(self, bend):
        """the grip bent by this against the long links (the CAD's Fold_A): the two places pin A can have, and the vector B0 to A with the links at Down"""
        w = self.B - self.B0 + rot(math.radians(bend)) @ (self.A - self.B)
        d, r1, r2 = np.linalg.norm(self.A0 - self.B0), np.linalg.norm(w), np.linalg.norm(self.A - self.A0)
        a = (d * d + r1 * r1 - r2 * r2) / (2 * d)
        e = (self.A0 - self.B0) / d
        h = math.sqrt(max(r1 * r1 - a * a, 0.0))
        return [self.B0 + a * e + s * h * np.array([-e[1], e[0]]) for s in (1, -1)], w

    def path(self, n=1600):
        """the whole fold in n equal steps of that bend: long, short, grip turns (deg, from Down) and how far pin B has moved"""
        A, step, was, rows = self.A.copy(), np.zeros(2), np.zeros(2), []
        ang = lambda v, w: math.degrees(math.atan2(v[0] * w[1] - v[1] * w[0], v @ w))  # noqa: E731  from v to w
        for bend in np.linspace(0, self.bend_end, n + 1):
            two, w = self.places(bend)
            q = min(two, key=lambda q: np.linalg.norm(q - A - step))       # straight on: keeps the branch where the two meet
            A, step = q, (q - A if rows else step)
            now = np.array([ang(w, A - self.B0), ang(self.A - self.A0, A - self.A0)])
            now = was + (now - was + 180) % 360 - 180
            was = now
            B = self.B0 + rot(math.radians(now[0])) @ (self.B - self.B0)
            rows.append((*now, now[0] + bend, *(B - self.B)))
        return np.array(rows)

    def lever(self, pull):
        """the lever's turn when its crank pin has carried the key this far"""
        r = self.crank - self.pivot
        u, w = r @ self.slide, np.array([-self.slide[1], self.slide[0]])
        v = r @ w
        R = math.hypot(u, v)
        return math.degrees(math.atan2(-math.sqrt(R * R - (u + pull) ** 2) if v < 0 else math.sqrt(R * R - (u + pull) ** 2), u + pull) - math.atan2(v, u))

    def table(self, rest):
        path = self.path()
        t = np.linspace(0.0, 1.0, len(path))                          # the bend sets the pace: it only goes one way (the grip's own turn swings back a little at the end)
        out = {g: [] for g in GROUPS}
        for a in np.arange(0.0, END - START + 1e-9, STEP):
            s = a / (END - START)
            f = smooth(min(max((s - KEY_SHARE) / (1 - 2 * KEY_SHARE), 0.0), 1.0))
            pull = PULL * min(1.0, s / KEY_SHARE, (1 - s) / KEY_SHARE)
            g, sh, th, bx, bz = (float(np.interp(f * t[-1], t, path[:, k])) for k in range(5))
            R = rot(math.radians(th))
            at = lambda p: self.B + [bx, bz] + R @ (p - self.B) - p  # noqa: E731  where the grip takes a point, less the point
            lev = round(rest - START - a, 3)
            row = lambda deg, d=(0.0, 0.0): {"lever_deg": lev, "turn_deg": round(deg, 4), "dx_mm": round(float(d[0]), 4), "dz_mm": round(float(d[1]), 4)}  # noqa: E731
            out["Handle grip"].append(row(th, at(self.B)))
            out["Handle long links"].append(row(g))
            out["Handle short link"].append(row(sh))
            out["Handle key"].append(row(th, at(self.B) + R @ self.slide * pull))
            out["Handle lever"].append(row(th + self.lever(pull), at(self.pivot)))
        return out, path

    def pivots(self):
        return {"Handle grip": self.B, "Handle long links": self.B0, "Handle short link": self.A0, "Handle key": self.B, "Handle lever": self.pivot}


def move(pivot, r):
    """4x4 of one table row (dict or 3 numbers)"""
    d, dx, dz = (r["turn_deg"], r["dx_mm"], r["dz_mm"]) if isinstance(r, dict) else r
    T, R = np.eye(4), rot(math.radians(d))
    T[np.ix_([0, 2], [0, 2])] = R
    T[[0, 2], 3] = np.array(pivot) + [dx, dz] - R @ np.array(pivot)
    return T


def at(body, lever_deg):
    q = sorted(body["table"], key=lambda t: t["lever_deg"])
    x = [t["lever_deg"] for t in q]
    p = body["pivot"]["origin_B"]
    return move((p[0], p[2]), [float(np.interp(lever_deg, x, [t[k] for t in q])) for k in ("turn_deg", "dx_mm", "dz_mm")])


def rule(mesh):
    pm = json.loads((WEB / "twin" / f"partmap_{mesh}.json").read_text(encoding="utf-8"))
    parts = json.loads((WEB / "meshes" / mesh / "parts.json").read_text(encoding="utf-8"))["parts"]
    node = {p["cad_component"]: p["node"] for p in parts if p.get("cad_component")}
    rest = pm["parts"]["lever"]["cad_pose"]["angle_deg"]
    fold = Fold()
    T, path = fold.table(rest)
    ends, bodies = {}, []
    for g, comps in GROUPS.items():
        p = fold.pivots()[g]
        last = move(p, T[g][-1])
        off = 0.0
        for c in comps:                                               # the last row against his CAD, Folded: each part's own origin and a point 50 mm out
            for q in ([0, 0, 0, 1], [50, 0, 0, 1], [0, 0, 50, 1]):
                b = fold.load[c] @ q
                off = max(off, float(np.linalg.norm((last @ b - fold.cad_end(c)[1] @ b)[:3])))
        assert off < 0.05, (g, off)
        ends[g] = round(off, 4)
        bodies.append({"part": g, "nodes": [node[c] for c in comps], "pivot": {"origin_B": [round(float(p[0]), 4), 0.0, round(float(p[1]), 4)], "axis_B": [0.0, -1.0, 0.0]}, "table": T[g]})
    say = (f"no simulation poses the handle; it folds while the cocking arm leaves its rest by {START:g} to {END:g} deg (assumed) and comes down the same way, "
           "along his CAD's own hinge links")
    return {"format": "px2-fold-rule", "version": 1, "tool": "px2_twin/web/3d/checks/handle_fold.py", "mesh": mesh, "frame": "B", "units": "mm, deg",
            "provenance": "display rule (not a simulation): links and end places measured (CAD), when it folds assumed",
            "places_sha256": __import__("hashlib").sha256(PLACES.read_bytes()).hexdigest(), "driver_part": "lever",
            "driver": "poses.lever.angle_deg (the payload's lever pose, the same channel that moves the arm)", "rule": say,
            "down_from_lever_deg": round(rest - START, 3), "folded_below_lever_deg": round(rest - END, 3), "key_pull_mm": PULL,
            "off_the_cad_folded_mm": ends, "bodies": bodies}


def clear(R, payload, out):
    """least gap of the handle to every other drawn part along the cycle (surface points about 1 mm apart) and with the handle kept down"""
    import trimesh
    from scipy.spatial import cKDTree

    pm = json.loads((WEB / "twin" / f"partmap_{R['mesh']}.json").read_text(encoding="utf-8"))["parts"]
    sc = trimesh.load(REPO / "data/meshes" / R["mesh"] / "px2.glb", force="scene", process=False)
    pts = lambda n: (lambda m: np.vstack([m.vertices, trimesh.sample.sample_surface(m, int(min(60000, max(500, m.area / 0.5))), seed=1)[0]]))(sc.geometry[sc.graph[n][1]])  # noqa: E731
    S = json.loads(Path(payload).read_text(encoding="utf-8"))["samples"]
    mine = {n for b in R["bodies"] for n in b["nodes"]}
    own = {p["node"] for p in json.loads((WEB / "meshes" / R["mesh"] / "parts.json").read_text(encoding="utf-8"))["parts"] if p.get("cad_component")} - mine
    H = {b["part"]: np.vstack([pts(n) for n in b["nodes"]]) for b in R["bodies"]}
    ap = lambda T, q: q @ T[:3, :3].T + T[:3, 3]  # noqa: E731

    def pose(p):
        a = math.radians(p["angle_deg"] * -p["axis_B"][1])
        T = np.eye(4)
        T[np.ix_([0, 2], [0, 2])], T[:3, 3] = rot(a), p["origin_B"]
        return T

    def least(tree, q):
        """least distance of the points q to the tree, and which pair: a few points first, then only what can beat them (far queries are slow)"""
        up = float(tree.query(q[::max(1, len(q) // 800)])[0].min()) + 1e-6
        d, k = tree.query(q, distance_upper_bound=up)
        j = int(d.argmin())
        return float(d[j]), int(k[j])

    lv = np.array([s["poses"]["lever"]["angle_deg"] for s in S])
    grid = np.unique(np.round(np.concatenate([np.arange(lv.min(), lv.max(), 2.0), [lv.max()]]), 3))
    rows, res = [], {"label": "simulated, geometry (twin mesh set, surface points)", "lever_range_deg": [float(lv.min()), float(lv.max())]}
    moving = {}
    for g in ("lever", "midarm", "carriage"):
        moving[g] = (cKDTree(np.vstack([pts(n) for n in pm[g]["nodes"]])), pose(pm[g]["cad_pose"]))
    skip = mine | own | {n for q in pm.values() if isinstance(q, dict) for n in q.get("nodes", [])}
    fixed = [n for n in sc.graph.nodes_geometry if n not in skip and not any(k in n for k in ("String", "Cable", "_ext"))]
    where = np.repeat(np.arange(len(fixed)), [len(pts(n)) for n in fixed])
    tree = cKDTree(np.vstack([pts(n) for n in fixed]))
    for a in grid:
        i = int(np.argmin(np.abs(lv - a)))
        hp = {k: ap(at(b, a), H[k]) for k, b in ((b["part"], b) for b in R["bodies"])}
        allh, down = np.vstack(list(hp.values())), np.vstack(list(H.values()))
        r = {"lever_deg": float(a)}
        for g, (q, cad) in moving.items():
            p = S[i]["poses"][g] if g != "lever" else {**S[i]["poses"]["lever"], "angle_deg": float(a)}
            back = cad @ np.linalg.inv(pose(p))                        # the handle seen from the moving part, whose points stay put
            r[g] = round(least(q, ap(back, allh))[0], 2)
            r[g + "_handle_kept_down"] = round(least(q, ap(back, down))[0], 2)
        d, k = least(tree, hp["Handle grip"])
        r["fixed_parts_to_grip"], r["nearest_fixed"] = round(d, 2), fixed[where[k]]
        rows.append(r)
        print(r, flush=True)
    res["least_mm"] = {g: min((r[g], r["lever_deg"]) for r in rows) for g in moving}
    res["least_mm_handle_kept_down"] = {g: min((r[g + "_handle_kept_down"], r["lever_deg"]) for r in rows) for g in moving}
    res["own_frame_nodes"] = sorted(own)
    res["rows"] = rows
    if out:
        Path(out).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", default="px2_2027-01-01_rear")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--clear")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    f = WEB / "twin" / f"fold_rule_{a.mesh}.json"
    text = json.dumps(rule(a.mesh), separators=(",", ":")) + "\n"
    if a.check:
        same = f.exists() and f.read_text(encoding="utf-8") == text
        print("up to date" if same else f"stale: {f}")
        return 0 if same else 1
    if a.clear:
        clear(json.loads(text), a.clear, a.out)
        return 0
    f.write_text(text, encoding="utf-8", newline="\n")
    R = json.loads(text)
    print(f, len(text), {k: R[k] for k in ("down_from_lever_deg", "folded_below_lever_deg", "off_the_cad_folded_mm")})
    print({b["part"]: b["table"][-1] for b in R["bodies"]})
    return 0


if __name__ == "__main__":
    sys.exit(main())
