"""STRING-PATH-REAL: the drawn string / cable against the CAD parts at three places, on the two timeline answers
(raw, and the smooth + ring-down one the viewer asks for), and against where a round cord of its real diameter lies.

Distances are from the cord's centreline to the CAD surface (mm, + outside, - inside; mesh px2_2026-12-21), so a cord
that touches reads its own radius. Three lines per place: the answer's shape as served; what the 3D viewer draws from
it (animate.js knobThroat / knobEye / camWrap, ported); the real line (tangent to the CAD seat at the cord's offset).

    python -m docs.string_path_real.measure      -> docs/string_path_real/results.json, places.png
"""
import json
import math
from pathlib import Path

import numpy as np
import trimesh

from px2_twin.api.server import knob_eye
from px2_twin.twin.service import SERVICE
from px2_twin.twin.string_spec import string_spec
from importlib import import_module

SC = import_module("px2_twin.web.3d.checks.string_clearance")  # "3d" is not an identifier
REPO, OUT = Path(__file__).resolve().parents[2], Path(__file__).resolve().parent
MESH, BUILD = "px2_2026-12-21", "p2_sized"
R_DISC = 10.621  # cable disc: groove bottom R9.5 + bare cable offset 1.121 (docs/established/STR-MODEL.md)
FIXED = (-10.8933, 1.5283)  # where the cable leaves the disc for the H1 boss, cam frame (shot_dynamics/past_brace.py)
SPEC = {r["id"]: r for r in json.loads((REPO / "data/string_spec.json").read_text(encoding="utf-8"))["runs"]}
R_SERVED = 1.336  # served primary, centreline offset at the hook and nut
R_EYE = SPEC["cable"]["centreline_offset_mm"]["CableKnob groove, floor R6, z 18-22 (4.0 wide)"]
R_BARE = SPEC["cable"]["d_bare_mm"] / 2


class Parts:
    def __init__(self):
        self.sc = trimesh.load(REPO / f"data/meshes/{MESH}/px2.glb", force="scene")
        self.pm = json.loads((REPO / f"px2_twin/web/3d/twin/partmap_{MESH}.json").read_text(encoding="utf-8"))
        self.of = {n: (pid, np.linalg.inv(SC.pose_matrix(p["cad_pose"]))) for pid, p in self.pm["parts"].items()
                   if p.get("animated") for n in p["nodes"]}
        self.m, self.box = {}, {}

    def tri(self, n):
        if n not in self.m:
            T, g = self.sc.graph[n]
            m = self.sc.geometry[g].copy()
            m.apply_transform(T)
            self.m[n] = SC.closed_mesh(m)[0]
            self.box[n] = (self.m[n].min(1), self.m[n].max(1))
        return self.m[n]

    def dist(self, n, pts, poses, step=0.2):
        """(smallest signed distance, the point in B) of a polyline to part n posed as the viewer poses it."""
        X = SC.densify(np.asarray(pts, float), step)
        Y = X
        if n in self.of:
            pid, ci = self.of[n]
            M = np.linalg.inv(SC.pose_matrix(poses[pid]) @ ci)
            Y = (np.c_[X, np.ones(len(X))] @ M.T)[:, :3]
        t = self.tri(n)
        lo, hi = t.min((0, 1)) - 3, t.max((0, 1)) + 3
        k = np.all((Y >= lo) & (Y <= hi), axis=1)
        if not k.any():
            return 99.0, None
        d = np.full(int(k.sum()), 4.0)
        for j, y in enumerate(Y[k]):
            near = np.all((self.box[n][0] <= y + 3) & (self.box[n][1] >= y - 3), axis=1)
            if near.any():
                d[j] = min(4.0, SC._closest_on_triangles(y, t[near, 0], t[near, 1], t[near, 2]).min())
        # which side: once per run of points between two near-touches (the sign cannot change without crossing the surface)
        j0 = 0
        for j in range(1, len(d) + 1):
            if j == len(d) or d[j - 1] < step or d[j] < step:
                m = j0 + int(np.argmax(d[j0:j]))
                if abs(SC.winding(t, Y[k][m])) > 0.5:
                    d[j0:j] *= -1
                j0 = j
        j = int(np.argmin(d))
        return float(d[j]), X[k][j].round(3).tolist()


def worst(rows):
    return min(rows, key=lambda r: r["d"]) if rows else None


def knob(P, ans):
    """Cable at the CableKnob: the served two-point leg, and the viewer's eye + leg (animate.js knobThroat, knobEye)."""
    e = knob_eye()
    out = {}
    for sd, i in (("left", 1), ("right", 2)):
        b = P.tri(f"CableKnob#{i}")
        K = (b.min((0, 1)) + b.max((0, 1))) / 2
        rows, seen = {}, set()
        for s in ans["samples"]:
            sh = s["shapes"].get(f"cable_secondary_{sd}")
            if not sh:
                continue
            a, T = np.array(sh["points_B"][0], float), np.array(sh["points_B"][-1], float)
            if (key := tuple(T.round(1))) in seen:
                continue
            seen.add(key)
            u = (T[:2] - K[:2]) / np.linalg.norm(T[:2] - K[:2])
            F = np.r_[K[:2] + e["throat_mm"] * u, e["z_mm"]]
            be, a0 = math.acos(e["r_mm"] / e["throat_mm"]), math.atan2(u[1], u[0])
            an = a0 + be + (2 * math.pi - 2 * be) * np.linspace(0, 1, 90)
            eye = np.vstack([F, np.c_[K[0] + e["r_mm"] * np.cos(an), K[1] + e["r_mm"] * np.sin(an), np.full(90, F[2])], F])
            for nm, line in (("served", [a, T]), ("drawn_eye", eye), ("drawn_leg", [F, T])):
                for part in (f"M6x16 Countersunk#{i}", f"CableKnob#{i}"):
                    d, at = P.dist(part, line, s["poses"])
                    rows.setdefault(f"{nm}|{part[:-2]}", []).append(dict(d=round(d, 3), at=at, u=s["u"], phase=s["phase"]))
            L3 = np.linalg.norm(T - F)
            rows.setdefault("len", []).append(dict(d=float(L3 - np.linalg.norm((T - F)[:2]))))
        z = [r["d"] for r in rows.pop("len")]
        out[sd] = {k: worst(v) for k, v in rows.items()}
        out[sd]["slope_length_mm"] = [round(min(z), 4), round(max(z), 4)]
        out[sd]["knob_centre_B"] = K.round(4).tolist()
        out[sd]["served_start_to_knob_centre_mm"] = round(float(np.linalg.norm(a[:2] - K[:2])), 3)
    out["eye"] = {k: e[k] for k in ("r_mm", "throat_mm", "z_mm")}
    return out


def plen(p):
    return float(np.linalg.norm(np.diff(np.asarray(p, float), axis=0), axis=1).sum())


def teeth(P, ans):
    """String on the left slider tooth (the right one is its mirror) and the nut, per segment."""
    seg = {}
    for i, s in enumerate(ans["samples"]):
        sh = s["shapes"].get("string_primary_left")
        if not sh or "carriage" not in s["poses"] or s.get("string_holder") not in ("carriage", "nut"):
            continue
        q = np.asarray(sh["points_B"], float)
        q = q[q[:, 0] < q[0, 0] + 8] if len(q) > 3 else q
        q = np.vstack([q, sh["points_B"][-1]])
        r = dict(i=i, u=s["u"], holder=s["string_holder"], x=round(float(q[0][0]), 3),
                 set=(s["scalars"].get("string_contact_set") or {}).get("value"), len=plen(sh["points_B"]))
        near = SC.densify(q, 0.1)
        near = near[near[:, 1] < 12]
        r["plate"], r["at"] = P.dist("PlateSliderV3#1", near, s["poses"])
        r["nut"] = P.dist("NutV2#1", near, s["poses"])[0] if "nut" in s["poses"] else 99.0
        r["d"] = r["plate"]
        seg.setdefault(s["segment"], []).append(r)
    return seg


EVERY = 10  # poses on the cam: every one after the shot, every tenth elsewhere


def cam(P, ans):
    """Cable on the cam: the served end point against the tangent of the real cable on its disc at this cam pose."""
    rows = []
    for i, s in enumerate(ans["samples"]):
        if s["segment"] != "after_shot" and i % EVERY:
            continue
        for sd, sg, part in (("left", 1, "LeftCam#1"), ("right", -1, "MirrorLeftCam#1")):
            sh, p = s["shapes"].get(f"cable_secondary_{sd}"), s["poses"].get(f"cam_{sd}")
            if not sh or not p:
                continue
            a, T = np.array(sh["points_B"][0], float), np.array(sh["points_B"][-1], float)
            C = np.array(p["origin_B"][:2], float)
            v = a[:2] - C
            D = np.linalg.norm(v)
            cand = [math.atan2(v[1], v[0]) + k * math.acos(R_DISC / D) for k in (1, -1)]
            pts = [C + R_DISC * np.array([math.cos(c), math.sin(c)]) for c in cand]
            Tt = min(pts, key=lambda c: np.linalg.norm(c - T[:2]))
            w = T[:2] - a[:2]
            arm = abs(w[0] * (C - a[:2])[1] - w[1] * (C - a[:2])[0]) / np.linalg.norm(w)
            wt = Tt - a[:2]
            ang = math.degrees(math.atan2(w[0] * wt[1] - w[1] * wt[0], w @ wt))
            f = math.atan2(sg * FIXED[1], FIXED[0]) + math.radians(p["angle_deg"])
            left = R_DISC * ((sg * (f - math.atan2(*(Tt - C)[::-1])) + math.pi) % (2 * math.pi) - math.pi)
            r = dict(i=i, seg=s["segment"], side=sd, basis=sh["basis"], end_off_mm=round(float(np.linalg.norm(T[:2] - Tt)), 3),
                     dir_err_deg=round(abs(ang), 3), arm_mm=round(float(arm), 3), phi=round(p["angle_deg"], 2), signed_wrap_mm=round(left, 2),
                     leg_err_mm=round(float(np.linalg.norm(w) - np.linalg.norm(wt)), 3))
            r["served_d"], r["at"] = P.dist(part, [a, T], s["poses"])
            r["real_d"], r["real_at"] = P.dist(part, [a, [*Tt, a[2]]], s["poses"])
            rows.append(r)
    return rows


def main():
    P = Parts()
    SERVICE.warm(BUILD)
    res = {"mesh": MESH, "build": BUILD, "label": "simulated poses, CAD mesh geometry", "drawn_d_mm": {k: v["d_mm"] for k, v in string_spec()["runs"].items()},
           "real_radius_mm": {"string_served": R_SERVED, "cable_eye_at_knob": R_EYE, "cable_bare": R_BARE}}
    ans = {"raw": json.loads(SERVICE.timeline(BUILD, n=241)), "viewer": json.loads(SERVICE.timeline(BUILD, n=241, ringdown=True, smooth=True))}
    for nm, a in ans.items():
        r = res[nm] = {"key": a["cache"]["key"], "samples": len(a["samples"]), "knob": knob(P, a)}
        print(nm, "knob done", flush=True)
        t = teeth(P, a)
        r["teeth"] = {k: {"n": len(v), "plate_min": worst(v), "nut_min": round(min(q["nut"] for q in v), 3)} for k, v in t.items()}
        r["teeth_pull_away"] = t.get("pull_away")
        print(nm, "teeth done", flush=True)
        c = cam(P, a)
        r["cam"] = {}
        for sg in dict.fromkeys(q["seg"] for q in c):
            v = [q for q in c if q["seg"] == sg]
            r["cam"][sg] = {"served_min": min(v, key=lambda q: q["served_d"]), "real_min": min(v, key=lambda q: q["real_d"]),
                            "end_off_max_mm": max(q["end_off_mm"] for q in v), "dir_err_max_deg": max(q["dir_err_deg"] for q in v),
                            "arm_mm": [min(q["arm_mm"] for q in v), max(q["arm_mm"] for q in v)],
                            "leg_err_mm": [min(q["leg_err_mm"] for q in v), max(q["leg_err_mm"] for q in v)],
                            "wrap_mm": [min(q["signed_wrap_mm"] for q in v), max(q["signed_wrap_mm"] for q in v)]}
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    return res


if __name__ == "__main__":
    main()
