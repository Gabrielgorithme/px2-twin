"""TOY-SAFE: the cross-bolt safety for Play, the trigger pack's ``safety`` block.

On Safe the bolt's full diameter stands in TriggerLeft's pocket and the pocket's wall stops the trigger: a stop, nothing
more (THE_SCHEME's clamp). What the block holds, all in the pack's trigger angle (0 = the build's rest = the pose the CAD
is drawn in; docs/safe_new counts from the frame zero, 0.80 deg further on):

- ``stop_deg``, the engagement window and the bands: SAFE-REAL's (docs/safe_new/safe_real.json, cut from the saved part's
  STEP). SAFE-REAL ran more than one pocket shape; the one the twin draws is found here by cutting the twin's own
  TriggerLeft and SafetyBolt meshes the same way, so a CAD resync with SAFE-REAL's new pocket switches by itself. A shape
  SAFE-REAL did not run gives no stop at all (``available`` false and why), never a guess.
- ``slide_mm``: the distance between the bolt's two detent grooves (Fire and Safe), read off its mesh.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SAFE_REAL = REPO / "docs" / "safe_new" / "safe_real.json"
BOLT, TRIGGER = "SafetyBolt#1", "TriggerLeft#1"
PIVOT_XZ = (-215.88673, 6.0)       # trigger pivot in frame B (data/cad_sync/reference.json, TriggerLeft's transform)
CUT_Y = 4.1                        # SAFE-REAL's cut: inside the engaged length, y 2.75 to 5.25
SHAPES = ("today", "pick")         # his CAD of 12-22 and SAFE-REAL's round pocket (run2/specs/SAFE-POCKET-CAD.md)
MATCH_DEG = 0.2                    # the mesh's facets move the two ends by 0.04 and 0.13 deg; the shapes' stops are 0.58 apart


def _mesh(scene, node: str):
    T, name = scene.graph[node]
    m = scene.geometry[name].copy()
    m.apply_transform(T)
    m.merge_vertices()
    return m


def bolt_geometry(m) -> dict[str, Any]:
    """Axis (x, z), diameter and the pitch of the two V-grooves near the +y end, from the bolt's mesh."""
    v = np.asarray(m.vertices)
    axis = 0.5 * (v[:, [0, 2]].min(axis=0) + v[:, [0, 2]].max(axis=0))
    r = np.hypot(v[:, 0] - axis[0], v[:, 2] - axis[1])
    end = float(v[:, 1].max())
    near = (v[:, 1] > end - 8.0) & (v[:, 1] < end - 1.0)
    root = float(r[near].min())
    ys = np.sort(v[near & (r < root + 0.02)][:, 1])
    cut = np.flatnonzero(np.diff(ys) > 1.0)                 # the vertices of one groove root lie close together
    if len(cut) != 1:
        raise ValueError(f"{BOLT}: {len(cut) + 1} detent grooves found, 2 expected")
    lo, hi = ys[: cut[0] + 1], ys[cut[0] + 1:]
    mid = lambda a: 0.5 * float(a[0] + a[-1])
    return {"axis_xz_B": [float(a) for a in axis], "diameter_mm": 2 * float(r.max()), "slide_mm": mid(hi) - mid(lo)}


def free_window(trigger, axis_xz, radius: float) -> tuple[float, float] | None:
    """Trigger angles from the drawn pose between which a bolt of this radius fits in the pocket: (closed end, stop).
    SAFE-REAL's ``free()`` on a mesh cut: the bolt turned back about the pivot instead of the trigger forward."""
    import shapely
    from shapely.ops import polygonize, unary_union

    s = trigger.section(plane_origin=[0, CUT_Y, 0], plane_normal=[0, 1, 0])
    mat = unary_union(list(polygonize(unary_union([shapely.LineString(d[:, [0, 2]]) for d in s.discrete]))))
    dx, dz = axis_xz[0] - PIVOT_XZ[0], axis_xz[1] - PIVOT_XZ[1]

    def gap(deg):
        w = np.radians(deg)
        c, n = np.cos(w), np.sin(w)
        return shapely.distance(mat, shapely.points(PIVOT_XZ[0] + c * dx - n * dz, PIVOT_XZ[1] + n * dx + c * dz)) - radius

    A = np.arange(-5.0, 4.5, 0.05)
    G = gap(A)
    k = int(np.argmax(G))
    if G[k] <= 0:
        return None

    def edge(step):
        i = k
        while G[i] > 0:
            i += step
        inside, out = float(A[i - step]), float(A[i])
        for _ in range(25):
            m = 0.5 * (inside + out)
            inside, out = (m, out) if gap(m) > 0 else (inside, m)
        return inside

    return edge(-1), edge(1)


def safety_block(mesh_set: str) -> dict[str, Any]:
    import trimesh

    sr = json.loads(SAFE_REAL.read_text(encoding="utf-8"))
    sc = trimesh.load(REPO / "data" / "meshes" / mesh_set / "px2.glb", force="scene")
    bolt = bolt_geometry(_mesh(sc, BOLT))
    # the drawn bolt is a sleeve of 4.00 (SAFE-REAL's nominal); its facets lie inside the circle, so not the mesh's own
    win = free_window(_mesh(sc, TRIGGER), bolt["axis_xz_B"], 0.5 * round(bolt["diameter_mm"], 1))
    zero = round(sr["check"]["free_from_step_deg"][1] - sr["variants"]["today"]["stop_abs_deg"], 2)  # drawn pose -> frame zero
    out = {"mesh_set": mesh_set, "bolt_node": BOLT, "slide_mm": round(bolt["slide_mm"], 3), "slide_axis_B": [0, -1, 0],
           "slide_basis": "distance between the bolt's two detent grooves, from its CAD mesh",
           "mesh_window_deg": None if win is None else [round(a, 3) for a in win], "frame_zero_deg": zero}
    shape = next((k for k in SHAPES if win is not None
                  and abs(sr["variants"][k]["stop_abs_deg"] + zero - win[1]) <= MATCH_DEG
                  and abs(sr["variants"][k]["safe_engages"]["window_abs_deg"][0] + zero - win[0]) <= MATCH_DEG), None)
    if shape is None:
        return {**out, "available": False,
                "why": "the safety pocket the twin draws is not one SAFE-REAL computed: no stop angle for it"}
    v = sr["variants"][shape]
    late = v["stop_abs_SAFE-NEW_stack_deg"] - v["stop_abs_deg"]
    r = lambda a: round(a, 2)
    return {**out, "available": True, "shape": shape,
            "stop_deg": r(v["stop_abs_deg"] + zero),
            "window_deg": [r(a + zero) for a in v["safe_engages"]["window_abs_deg"]],
            "band_deg": [r(v["stop_abs_deg"] + zero - late), r(v["stop_abs_deg"] + zero + late)],
            "own_worst_deg": r(v["stop_abs_own_features_worst_deg"] + zero),
            "margin_408N_deg": {"nominal": v["408N"]["nominal"], "hole_and_pocket_late": v["408N"]["SAFE-NEW_stack_nominal_break"],
                                "everything_worst": v["408N"]["everything_worst"]},
            "position_band_mm": v["position_band_mm"],
            "provenance": "simulated",
            "basis": ("SAFE-REAL (docs/safe_new/safe_real.json, shape '%s'): the pocket cut from the CAD against the bolt at its "
                      "CAD place; geometry only. Bands assumed. Release for the margins simulated in 2D at 408 N" % shape),
            "note": "the bolt's own push (detent, friction) has no model"}


def check_below_break(block: dict[str, Any], break_deg: float) -> dict[str, Any]:
    """A Safe stop at or past the build's own break would let the trigger fire: refused, not clamped."""
    if block.get("available") and not (0.0 < block["stop_deg"] < break_deg and math.isfinite(break_deg)):
        return {**block, "available": False, "why": f"Safe would stop the trigger at {block['stop_deg']} deg, not before the "
                                                    f"release at {break_deg:.2f} deg"}
    return block
