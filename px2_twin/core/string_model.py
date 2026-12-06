"""STR-MODEL: the sized strings (STR-SIZE, data/string_spec.json) in the twin's physics.

Finding (STR-MODEL section 2): the twin never put the string on a contact surface. Every sim places the string's
CENTRELINE, but for a Ø3.0 cord: the cam pitch curves are the groove outlines, where a Ø3 cord's centre lies
(CAD-11 ``groove_section.cord_centre``: 1.5 above the R1.49 groove bottom); the nock kink was (1.25, r 1.5) and the
carriage seat x the handoff's Ø3 seat. STR-SEAT already moved the sliders and nut seats to the served cord. This module
moves the rest to the sized cords, each by its own offset from string_spec.json ``runs[].centreline_offset_mm``:

- cam primary track (R33, flat, R6, straight, R8 hub): served end, offset 1.336 -> the pitch curve moves 1.5 - 1.336 =
  0.164 mm into the groove (``primary_delta_mm``);
- cam R11 cable disc: bare body, offset 1.121 -> 0.379 mm deeper, R11 -> R10.621 (``cable_delta_mm``);
- nock: the tang's rear end is a full round R1.25 about y 0 (docs/ballistics/bolt.md section 2), so the served centre
  wraps an arc of r 1.25 + 1.336 = 2.586 about y 0: kink (0, 2.586) in draw_force's kink model (``nock_kink``);
- carriage hook notch: the cord bears on the notch's forward straight (leans back 10.18 deg, CAD-11); a cord of
  centreline offset o sits (1.5 - o) cos 10.18 deg further forward than the Ø3 cord: carriage.hx + 0.161
  (``carriage_hx_shift_mm``). The 0.029 mm in z is negligible and not applied;
- eye loops (R4.0 primary post, H1 cable boss, CableKnob): no change in the twin. Each eye is a fixed length of cord
  round its post and the line of action passes through the post centre; the offsets change only the build lengths
  (STR-SIZE section 4) and the CAD.

Mass per length (``linear_density``): the shot model takes one uniform density per run. Primary: the served and bare
zones of one half (centre 50 mm served, 76.7 bare, 139 served end to the throat; string_spec ``build``) weighted by the
square of a speed that falls linearly from the nock to the throat, the kinetic-energy-equivalent uniform density
(4.42 g/m; length-weighted 4.79). Cable: the bare body, 3.11 g/m (the knob eye is still, the H1 eye turns with the
cam close to its axle). EA: the build definition carries string_spec ``twin.EA_kN`` and its range.

All values `assumed` (STR-SIZE's derived diameters and masses); nothing measured. Frame B, mm.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[2]
STRING_SPEC = REPO / "data" / "string_spec.json"

PRIMARY_TRACK_KEY = "cam primary track (R8 hub, R6, R33, R10), groove 3.0 x 1.5"
CABLE_DISC_KEY = "cam R11 cable disc, groove 3.0 x 1.5"
NOCK_KEY = "bolt nock tang rear round R1.25"
HOOK_KEY = "carriage hook notch R1.5 (sharp plate edge at |y| 10)"
NOCK_ROUND_R = 1.25  # bolt.md section 2: tang 2.5 thick, rear end a full round R1.25 in plan, centred on y 0
NOTCH_LEAN_DEG = 10.18  # CAD-11 hooks.what_the_string_touches: the forward straight leans back 10.18 deg from z_C
TWIN_CORD_OFFSET = 1.5  # Ø3 cord on the groove outline: the offset the CAD pitch curves and kinks were drawn for
PROVENANCE = "assumed (STR-SIZE derived diameters, masses and EA; data/string_spec.json)"


def _run(spec: dict[str, Any], kind: str) -> dict[str, Any]:
    for r in spec["runs"]:
        if r["id"] == kind:
            return r
    raise ValueError(f"data/string_spec.json has no {kind} run")


@lru_cache(maxsize=4)
def model(spec_path: str = str(STRING_SPEC)) -> dict[str, Any]:
    """Every twin input the sized strings set, with its source."""
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    p, c = _run(spec, "primary"), _run(spec, "cable")
    off_p = float(p["centreline_offset_mm"][PRIMARY_TRACK_KEY])
    off_c = float(c["centreline_offset_mm"][CABLE_DISC_KEY])
    off_n = float(p["centreline_offset_mm"][NOCK_KEY])
    off_h = float(p["centreline_offset_mm"][HOOK_KEY])
    # primary: KE-weighted uniform density over one half, centre -> throat
    b = p["build"]
    half = float(b["half_centre_to_throat_mm"])
    centre = next(s for s in b["servings"] if s["what"] == "centre")["length_mm"] / 2.0
    end = next(s for s in b["servings"] if s["what"].startswith("end"))["length_mm"]
    mu_s, mu_b = float(p["mass_g_per_m"]["served_centre"]), float(p["mass_g_per_m"]["bare"])
    n = 4000
    num = den = num_l = 0.0
    for i in range(n):
        s = (i + 0.5) / n * half
        mu = mu_s if (s <= centre or s >= half - end) else mu_b
        w = (1.0 - s / half) ** 2
        num += w * mu
        den += w
        num_l += mu
    mu_p = num / den
    return {
        "primary_offset_mm": off_p,
        "cable_offset_mm": off_c,
        "primary_delta_mm": TWIN_CORD_OFFSET - off_p,
        "cable_delta_mm": TWIN_CORD_OFFSET - off_c,
        "nock_kink": (0.0, NOCK_ROUND_R + off_n),
        "carriage_hx_shift_mm": (TWIN_CORD_OFFSET - off_h) * math.cos(math.radians(NOTCH_LEAN_DEG)),
        "linear_density_g_per_m": {"primary": mu_p, "primary_length_weighted": num_l / n,
                                   "cable": float(c["mass_g_per_m"]["bare"])},
        "ea_kN": float(spec["twin"]["EA_kN"]),
        "ea_range_kN": [float(v) for v in spec["twin"]["EA_range_kN"]],
        "provenance": PROVENANCE,
        "source": "data/string_spec.json (STR-SIZE); px2_twin/core/string_model.py (STR-MODEL)",
    }


def _offset_chain(segs: list[dict], delta: float) -> list[dict]:
    """The chain of tangent arcs and lines (string_opt.cam_variants segment dicts, the cord outside every arc) moved
    ``delta`` mm towards the arcs' centres: concentric arcs r - delta, each line shifted with the end of the arc
    before it (or the start of the arc after it). Tangency is kept exactly."""
    out = [dict(s) for s in segs]
    for s in out:
        if s["type"] == "arc":
            s["r"] = s["r"] - delta
            if s["r"] <= 0:
                raise ValueError("offset larger than an arc radius")

    def shift_at(arc: dict, a_deg: float) -> tuple[float, float]:
        a = math.radians(a_deg)
        return (-delta * math.cos(a), -delta * math.sin(a))

    for i, s in enumerate(out):
        if s["type"] != "line":
            continue
        if i > 0 and out[i - 1]["type"] == "arc":
            dx, dy = shift_at(out[i - 1], out[i - 1]["a1"])
        elif i + 1 < len(out) and out[i + 1]["type"] == "arc":
            dx, dy = shift_at(out[i + 1], out[i + 1]["a0"])
        else:
            raise ValueError("a line with no arc next to it")
        s["p0"] = (s["p0"][0] + dx, s["p0"][1] + dy)
        s["p1"] = (s["p1"][0] + dx, s["p1"][1] + dy)
    return out


def cam_d_polylines(step: float, spec_path: str = str(STRING_SPEC)):
    """STR-14 cam D's tracks (string_opt.build_pick.cam_polylines_d) on the sized cords' centrelines."""
    from px2_twin.sims.string_opt import cam_variants as cv
    from px2_twin.sims.string_opt.build_pick import CAM_D

    m = model(spec_path)
    prim = _offset_chain(cv.primary_segments(CAM_D["s_p"]), m["primary_delta_mm"])
    cab = _offset_chain(cv.spec_cable(CAM_D), m["cable_delta_mm"])
    return cv.polylines(prim, cab, step)


def mass_overrides(spec_path: str = str(STRING_SPEC)) -> dict[str, dict]:
    """shot_energy.masses overrides for the two runs' uniform densities."""
    m = model(spec_path)
    ld = m["linear_density_g_per_m"]
    src = ("STR-MODEL (px2_twin/core/string_model.py) from data/string_spec.json: ")
    return {
        "string_primary_linear_density": {
            "value": round(ld["primary"], 4), "provenance": "assumed",
            "source": src + (f"10 strands Dynaflight 97, served centre / ends 5.821 g/m, bare 2.221 g/m; uniform density "
                             f"of equal kinetic energy over one half (speed linear from the nock to the throat) "
                             f"{ld['primary']:.3f} g/m (length-weighted {ld['primary_length_weighted']:.3f})")},
        "string_secondary_linear_density": {
            "value": ld["cable"], "provenance": "assumed",
            "source": src + "14 strands Dynaflight 97, bare body 3.110 g/m (served eyes: knob still, H1 near the axle)"},
    }


def length_corrections(design: Any, cad: Any, polys_ref, polys_sized, length_kink_y: float) -> dict[str, float]:
    """Corrections to delta_Lp / delta_Ls (mm) that make the twin's sized strings the lengths STR-SIZE gives to build.

    draw_force measures each string length at the CAD Load pose (full draw) on the tracks it is given, then adds
    delta_Lp / delta_Ls. STR-SIZE's build lengths keep the reference build's BRACE pose instead: each cord is the Ø3
    string shortened by its own track correction at brace (string_spec ``build``: primary -0.79 per half, cable -0.26),
    because a string is built and measured at brace tension. On the deeper tracks the two conventions differ by the
    offset times the change of wrap angle between brace and full draw (cable: 0.379 mm x 1.55 rad = 0.59 mm). This
    function solves the reference (Ø3) build's brace once, measures both track sets there and at the Load pose, and
    returns the delta corrections that put the sized strings at the brace-matched length."""
    import numpy as np

    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.draw_force.sim import _primary_wrap, _secondary_wrap

    ref, _ = DRAW_SIM.solve_at_string_x(design, cad, [], length_kink_y=length_kink_y, cam_polylines=polys_ref)
    b = ref.brace
    axle_b, phi_b = np.asarray(b.axle_xy, float), float(b.phi_deg)
    post = np.asarray(design.limbs_strings.secondary_post_B, float)
    load_axle = np.asarray(cad.load_pose.axle_B, float)
    load_phi = float(cad.load_pose.phi_deg)
    load_pin_x = cad.load_pose.pin_x_B if cad.load_pose.pin_x_B is not None else -182.143
    post0 = np.asarray(cad.secondary_post_B, float)
    r = float(cad.hook_pin_r_mm)
    out = {}
    for tag, ((p1, s1, t1), (p2, s2, t2)) in (("ref", polys_ref), ("sized", polys_sized)):
        out[tag] = {
            "p_brace": _primary_wrap(p1, s1, t1, length_kink_y, r, axle_b, phi_b, None)["L"],
            "p_load": _primary_wrap(p1, s1, t1, length_kink_y, r, load_axle, load_phi, load_pin_x)["L"],
            "s_brace": _secondary_wrap(p2, s2, t2, post, axle_b, phi_b)["L"],
            "s_load": _secondary_wrap(p2, s2, t2, post0, load_axle, load_phi)["L"],
        }
    R, S = out["ref"], out["sized"]
    return {
        "track_correction_brace_primary_mm": S["p_brace"] - R["p_brace"],
        "track_correction_brace_cable_mm": S["s_brace"] - R["s_brace"],
        "track_correction_load_primary_mm": S["p_load"] - R["p_load"],
        "track_correction_load_cable_mm": S["s_load"] - R["s_load"],
        "delta_Lp_correction_mm": (S["p_brace"] - R["p_brace"]) - (S["p_load"] - R["p_load"]),
        "delta_Ls_correction_mm": (S["s_brace"] - R["s_brace"]) - (S["s_load"] - R["s_load"]),
        "ref_brace_axle_B": [float(v) for v in axle_b], "ref_brace_phi_deg": phi_b,
    }
