"""BOW-JUMP: the bow's own pose while the carriage hooks hand the string to the nut (the cocking pack's ``handover_bow``).

Until 2026-12-23 Play and the timeline drew the bow, while teeth and nut share the string, at the draw of the hooks table
where the string tension is the hand-over's. Tension fixes the force, not the pose: a string bent over two supports takes
up length the hooks state does not, so the drawn bow drifted off its own state and jumped onto the latched one when the
teeth let go.

Here the state is solved, by the hand-over model itself (core.string_handover: draw_force with the string shortened by its
detour over the nut) on the seat the hooks table is solved with, so the table starts on the hooks table and ends on the
latched state without any blending. Poses and shapes only: the forces and strains shown stay the hooks table's and
STR-HAND's hand-over table's. A build whose two tables differ by more than ``FORCE_MEET`` at the rear stop or at the nut's
touch gets no table (``joined`` false, with the reason) and is drawn as before.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

FORCE_MEET = 0.01   # the hooks table and the hand-over table may differ by this in force (the task's park limit)
H_MM = 0.3          # node spacing on rear-pin x (the T-grid check at the midpoints decides whether it is fine enough)
ON_MM = 1e-4        # the first node, this far into the shared phase: AT the landing the model returns the nut-only state
N_ARC = 6           # steps of each seat arc in the string's polyline
N_STRING = 2 * (N_ARC + 1) + 2


def _string_xy(hp: dict[str, Any], x_hold: float, ky: float, kr: float) -> list[float]:
    """The half string of string_handover.half_path with a fixed number of points: centre run, nut arc, teeth arc, cam.
    Off the teeth (seat arc radius kr about y ky) their points lie on the straight leg, where it would touch them."""
    from px2_twin.core.string_handover import _pt

    def arc(t: dict[str, Any]) -> list[tuple[float, float]]:
        a, b = t["phi_in"], t["phi_out"]
        return [_pt(t["c"], a + (b - a) * k / N_ARC) for k in range(N_ARC + 1)]

    P = hp["points"][-1]
    pts = [(x_hold, 0.0), *arc(hp["touched"][0])]
    if len(hp["touched"]) == 2:
        pts += arc(hp["touched"][1])
    else:
        e, y_teeth = pts[-1], ky + kr * math.cos(hp["touched"][0]["phi_out"])
        f = min(1.0, max(0.0, (y_teeth - e[1]) / (P[1] - e[1])))
        pts += [(e[0] + (P[0] - e[0]) * f, e[1] + (P[1] - e[1]) * f)] * (N_ARC + 1)
    return [v for p in (*pts, P) for v in p]


def _columns(src: str) -> dict[str, dict[str, Any]]:
    from px2_twin.twin.toy_pack import _bow_columns

    b = ("string_handover's state (draw_force, the string shortened by its detour over the nut) on the hooks table's seat, "
         "while teeth and nut share the string")
    own = _bow_columns(src)
    keep = ("cam_phi_deg", "limb_tip_deg", "axle_x_mm", "axle_y_mm", "limb_left_xy", "primary_tangent_xy",
            "secondary_tangent_xy", "cable_secondary_left_xy")
    cols = {k: {**own[k], "basis": b} for k in keep}
    cols["string_primary_left_xy"] = {**own["string_primary_left_xy"], "shape": [N_STRING, 2],
                                      "basis": b + "; centre run on the nut, nut arc, teeth arc, leg to the cam tangent point"}
    return cols


def handover_bow(name: str, pack: dict[str, Any]) -> dict[str, Any]:
    """{joined, off_by, why, table}: ``pack`` is the build's cocking pack (its hooks table and seat)."""
    from px2_twin.core import string_handover as SH
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.string_seat import seat
    from px2_twin.twin import toy_pack as TP
    from px2_twin.twin.build import _v, cam_polylines, load_definition, run_build

    defn, res = load_definition(name), run_build(name)
    design = res.design
    ho = (res.sims.get("latch_contact") or {}).get("handover")
    if not ho:
        return {"joined": False, "off_by": None, "why": "the build has no hand-over table", "table": None}
    hx = float(ho["hx"])
    tr = {k: float(v) - hx for k, v in ho["transitions"].items()}
    hk = pack["tables"]["hooks"]
    xs_h = np.array(hk["x"]["values"])
    f_hooks = np.array(hk["columns"]["string_force_N"]["values"])
    off = max(abs(float(np.interp(x, xs_h, f_hooks)) / SH.at(ho, x + hx)["F_carriage_N"] - 1.0)
              for x in (float(design.carriage.rear_stop_x_B), tr["nut_touch_x_B"]))
    if off > FORCE_MEET:
        return {"joined": False, "off_by": off, "table": None,
                "why": f"this build's hooks table and hand-over table differ by {100 * off:.1f} % in force (limit "
                       f"{100 * FORCE_MEET:g} %): they are not the same bow state, so no pose joins them"}

    ky, kr = float(pack["manifest"]["seat"]["kink_y_B"]), float(pack["manifest"]["seat"]["kink_r_mm"])
    hm = SH.HandoverModel(design, load_snapshot(_v(defn, "cad_snapshot")), cam_polylines(defn, design),
                          float(_v(defn, "length_kink_y")), carriage="teeth", latched_x_B=float(ho["latched_x_B"]),
                          nut_over_deg=float(ho["nut_over_deg"]))
    r_edge = kr - hm.car.offset_mm
    hm.car = seat("sliders", edge_y_B=ky + r_edge, edge_r_mm=r_edge)
    post = tuple(float(v) for v in design.limbs_strings.secondary_post_B)
    got: dict[str, Any] = {}
    forces = hm._forces

    def keep(p, hp, *a, **k):  # the solved draw_force state and string path behind the pose
        got.update(p=p, hp=hp)
        return forces(p, hp, *a, **k)

    hm._forces = keep

    def rows(xs) -> list[dict[str, Any]]:
        out = []
        for x in xs:
            pose = hm.pose(float(x))
            d = got["p"].model_dump()
            pt, st = d["primary_tangent_xy"], d["secondary_tangent_xy"]
            out.append({"cam_phi_deg": d["phi_deg"], "limb_tip_deg": d["tip_deg"], "axle_x_mm": d["axle_xy"][0],
                        "axle_y_mm": d["axle_xy"][1], "limb_left_xy": [v for q in d["limb_xy"] for v in q],
                        "primary_tangent_xy": list(pt), "secondary_tangent_xy": list(st),
                        "cable_secondary_left_xy": [*post, *st],
                        "string_primary_left_xy": _string_xy(got["hp"], pose.centre_x_B, ky, kr),
                        "force": pose.F_carriage_N + pose.F_nut_N})
        return out

    # the table ends where the teeth leave the cord on this seat; from there the state is the latched one and stands still
    # (clamped), so no cell straddles that corner
    a, b = tr["nut_on_sear_x_B"] + ON_MM, min(tr["teeth_release_x_B"], hm.transitions()["teeth_release_x_B"] - hx)
    xs = np.linspace(a, b, int(math.ceil((b - a) / H_MM)) + 1)
    mid = 0.5 * (xs[:-1] + xs[1:])
    nodes, checks = rows(xs), rows(mid)
    sv = res.summary["build"]["sim_versions"]
    src = f"draw_force {sv['draw_force']} through string_handover {ho['version']}"
    tab = TP.make_table("rear_pin_x_B", xs, _columns(src), nodes, mid, checks,
                        f"{src} solved at the {len(mid)} midpoints")
    held = [SH.at({**ho, "poses": [p for p in ho["poses"] if p["phase"] != "nut" or p["carriage_x_B"] - hx
                                            > tr["teeth_release_x_B"] - 1e-9]},
                  float(x) + hx) for x in xs]
    off_all = max(abs(r["force"] / (h["F_carriage_N"] + h["F_nut_N"]) - 1.0) for r, h in zip(nodes, held))
    return {"joined": True, "off_by": max(off, off_all), "table": tab,
            "why": "one state on both sides of the hand-over: solved on the hooks table's seat"}
