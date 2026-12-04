"""TWIN-UI2: the iglidur sliders' oblong outlines and the as-built slots, cut from the CAD mesh, for the workstation's
carriage section (ws/mech.js). Writes px2_twin/web/3d/twin/slider_outlines_<mesh>.json.

    python -m px2_twin.web.3d.checks.slider_outlines --mesh px2_2026-12-04

Each slider is cut at the middle of its oblong layer (plane y = const, frame B) in the CAD Load pose. Its outline is
given in the slider's own frame: origin = the bore centre (the pin axis), u = along the slot in the direction of
forward travel (+x B in the straight slots), v = u turned +90 deg (z up in the straight slots). In a slot the oblong
cannot turn, so the page places it on the pin with u along the slot. The CAD oblong is not centred on its pin (CAD-C:
arc centres 0.5 mm behind and 2.5 mm ahead of the rear pin), which a rectangle or circle on the pin would hide.
The slots are cut from the plates the same way (rear slot of the mid and outer plates: width, z, rear extremity).
Geometry only, from the CAD mesh: provenance "from CAD (mesh section)".
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]

# slider per pin, in the mid plate (the layer that takes the rear stop, CAD-C), and the plate that guides it
SLIDERS = {
    "front_pin": {"node": "2x1 Oblong Slider#1", "y_cut": 5.0},
    "rear_pin": {"node": "4.3x0 Oblong Slider#1", "y_cut": 5.0},
}
PLATES = {"mid": "SliderBody_MidPlateV2#1", "out": "SliderBody_OutPlateV2#1"}


def _section(sc, node, y):
    T, g = sc.graph[node]
    m = sc.geometry[g].copy()
    m.apply_transform(T)
    sec = m.section(plane_origin=[0.0, y, 0.0], plane_normal=[0.0, 1.0, 0.0])
    return [np.asarray(l)[:, [0, 2]] for l in sec.discrete]


def _area(L):
    x, z = L[:, 0], L[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(z, 1)) - np.dot(z, np.roll(x, 1)))


def _travel_dir(centre_xz, slots_geo):
    """Forward travel direction of the slot at a point (CAD Load pose): +x in the straight slots; on the stow curve
    (an arc about centre_B_xz, entered from its top going forward) the clockwise tangent."""
    sc = (slots_geo or {}).get("stow_curve")
    if sc:
        c = np.asarray(sc["centre_B_xz"], float)
        r_in, r_out = sc["wall_radii_mm"]
        d = centre_xz - c
        rr = float(np.hypot(*d))
        if r_in - 0.5 <= rr <= r_out + 0.5 and d[0] > -1.0:
            th = math.atan2(d[1], d[0])
            return np.array([math.sin(th), -math.cos(th)]), "stow curve tangent (clockwise from its top)"
    return np.array([1.0, 0.0]), "straight slot (+x B)"


def main(argv=None) -> int:
    import trimesh

    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh", default="px2_2026-12-04")
    a = ap.parse_args(argv)
    sc = trimesh.load(REPO / "data" / "meshes" / a.mesh / "px2.glb", force="scene")
    mech_slots = None
    snap = REPO / "data" / "cad_snapshots"
    for f in sorted(snap.glob("*.json")):  # the stow curve of the mid plate, from the latest snapshot that has one
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        slots = d.get("slots_all_plates") or d.get("slots")
        sl = slots.get("plates", {}).get("SliderBody_MidPlateV2-1") if isinstance(slots, dict) else None
        if sl and sl.get("stow_curve"):
            mech_slots = sl
    out = {"mesh": a.mesh, "tool": "px2_twin/web/3d/checks/slider_outlines.py", "provenance": "from CAD (mesh section)",
           "frame": "slider frame: origin = bore centre (pin axis), u = along the slot in the direction of forward travel, v = u turned +90 deg (z up in the straight slots); mm",
           "sliders": {}, "slots": {}}
    for pin, s in SLIDERS.items():
        loops = _section(sc, s["node"], s["y_cut"])
        outer = max(loops, key=_area)
        inner = min(loops, key=_area)
        c = inner.mean(axis=0)
        u, how = _travel_dir(c, mech_slots)
        v = np.array([-u[1], u[0]])
        X = outer - c
        uv = np.c_[X @ u, X @ v]
        # thin to about 0.15 mm between points, keep the loop closed and counter-clockwise
        keep = [uv[0]]
        for p in uv[1:]:
            if np.hypot(*(p - keep[-1])) >= 0.15:
                keep.append(p)
        uv = np.asarray(keep)
        if np.sum(uv[:-1, 0] * uv[1:, 1] - uv[1:, 0] * uv[:-1, 1]) < 0:
            uv = uv[::-1]
        bore = float(np.mean(np.hypot(*(inner - c).T)) * 2)
        out["sliders"][pin] = {
            "node": s["node"], "cut_y_B": s["y_cut"], "bore_d_mm": round(bore, 3),
            "ahead_mm": round(float(uv[:, 0].max()), 3), "behind_mm": round(float(-uv[:, 0].min()), 3),
            "length_mm": round(float(np.ptp(uv[:, 0])), 3), "across_flats_mm": round(float(np.ptp(uv[:, 1])), 3),
            "orientation_in_cad": how, "centre_in_cad_B_xz": [round(float(c[0]), 3), round(float(c[1]), 3)],
            "outline_uv": [[round(float(p[0]), 3), round(float(p[1]), 3)] for p in uv],
        }
    for key, node in PLATES.items():
        T, g = sc.graph[node]
        m = sc.geometry[g].copy()
        m.apply_transform(T)
        y0, y1 = m.bounds[0][1], m.bounds[1][1]
        for L in _section(sc, node, (y0 + y1) / 2):
            if L[:, 1].min() > 2.0 and L[:, 1].max() < 10.5 and np.ptp(L[:, 0]) > 20:  # the rear slot (z about 6)
                out["slots"][f"rear_{key}"] = {"node": node, "width_mm": round(float(np.ptp(L[:, 1])), 3), "z_B": round(float((L[:, 1].min() + L[:, 1].max()) / 2), 3),
                                               "rear_extremity_x_B": round(float(L[:, 0].min()), 3), "front_extremity_x_B": round(float(L[:, 0].max()), 3)}
    path = REPO / "px2_twin" / "web" / "3d" / "twin" / f"slider_outlines_{a.mesh}.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    for pin, s in out["sliders"].items():
        print(pin, s["node"], "bore", s["bore_d_mm"], "L", s["length_mm"], "W", s["across_flats_mm"], "ahead", s["ahead_mm"], "behind", s["behind_mm"], s["orientation_in_cad"], len(s["outline_uv"]), "pts")
    print(json.dumps(out["slots"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
