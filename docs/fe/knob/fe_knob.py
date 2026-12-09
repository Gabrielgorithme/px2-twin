"""FE-KNOB: CalculiX on Winder for the cable anchors and the parts named with them.

Studies (all linear elastic C3D10, frame B, mm / N / MPa; numbers simulated, supports assumed):
1. knob_brace / knob_rear: CableKnob alone (twin profile, docs/fe/knob/knob_geom.py), cable Ts as a cord bearing
   (cosine law) on the groove along the real cable direction (TENS-ROOT2 leg (b): brace for the shot and dry fire,
   rear stop for latched); the M6 head as a rigid bonded seat on the countersink cone (bearing patch, decision 2),
   the knob underside held in z on the Tensioner ear (preloaded joint). Each at a coarse and a fine mesh.
2. m6_brace: the M6x16 countersunk screw alone, Ts pressed on its head cone (cord bearing), shank held in the
   Tensioner ear (z 12.9 .. 17.9).
3. bush_yank: EccentricBush#1 (twin GLB), the safety-stop bolt's load on the bore (cosine bearing), outer
   cylinder held radially in the OutPlateV2 hole.
4. extclamp_shot: ExtLimbClamp#1 (twin GLB), the 6X25 axle pin pressed into its half bore with the force FE-BOW's
   3-body assembly gives (1844.5 N at clamp_N 1985 N), held at its two M3 countersunk screw seats.

Usage: python docs/fe/knob/fe_knob.py [knob|m6|bush|ext|all]
"""
from __future__ import annotations

import gc
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402

HERE = Path(__file__).resolve().parent
import os  # noqa: E402

# FE_KNOB_WHERE=local: the small studies run on msi when Winder's shared queue is long (decision 7 in the handoff);
# their own checkpoint and results files, so two runners never write the same file.
WHERE = os.environ.get("FE_KNOB_WHERE", "winder")
CKPT = HERE / ("ckpt.json" if WHERE == "winder" else "ckpt_local.json")
OUT = HERE / ("fe_knob_results.json" if WHERE == "winder" else "fe_knob_results_local.json")

# Twin knob axis (px2_2026-12-04 CableKnob#1 box centre) and the cable directions of Gabriel's knob (b)
# (TENS-ROOT2 / docs/fe/crosscheck/fe_bow.py DB: unit vectors from the knob toward the cam, frame B xy).
KX, KY = -188.18677, 27.67687
DIRS = {"brace": (0.7533, 0.6577), "rear": (0.9213, 0.3889)}
F_REF = 1000.0  # N, reference load of every linear knob / screw solve (fields scale on Ts_N)

# Ts per case (N), from the sims (fe_bow.py TENS_LOADS: TENS-ROOT2 leg (b), p2_pick twin, BAL-04, DRY-PAST)
TS = {
    "latched_E35_p2pick": (493.5, "rear", "latched", "p2_pick twin, E35, latched (FE-BOW TENS_LOADS)"),
    "latched_E40_b": (753.32, "rear", "latched", "TENS-ROOT2 leg (b), E40, latched / rear stop"),
    "shot154_E35_p2pick": (1321.8, "brace", "shot_peak", "p2_pick twin shot_dynamics 154 gr, E35, run max"),
    "shot154_E40_b": (1708.44, "brace", "shot_peak", "TENS-ROOT2 leg (b), E40, 154 gr shot peak"),
    "dry_EA300_drypast_b": (3443.0, "brace", "dry_fire", "DRY-PAST EA 300 kN, knob (b), past brace (established)"),
    "dry_EA1200_bal04": (3689.5, "brace", "dry_fire", "BAL-04 EA 1200 kN, E35 (AS-SIZE hand rows' load)"),
    "dry_EA1200_drypast_b": (7284.0, "brace", "dry_fire", "DRY-PAST past-brace EA 1200 kN, knob (b)"),
}

# EccentricBush: TRIG-HW s2 table: 150 N yank at the trigger groove puts 667 N on the safety-stop bolt; 45 N pull
# (the pull cap) 200 N. The bolt sits in two bushes: half each (assumed).
BUSH_C = (-222.896, 9.0, 6.5)  # twin EccentricBush#1 box centre (x, y, z); axis along y
BUSH_F = 667.0 / 2.0
EXT_F = [28.94, 1844.09, 26.64]  # N on the ExtLimbClamp half bore: FE-BOW 7d844d7b306c3121 body-2 contact pressure x area
# summed over the bore faces (into the material), at clamp_N 1985 N (154 gr E40 (c) shot peak)
EXT_CLAMP_N = 1985.0


def _d3(kind):
    d = np.array([*DIRS[kind], 0.0])
    return d / np.linalg.norm(d)


def spot_points(kind: str) -> dict:
    """Where the hand rows look, frame B: groove contact centre (the cable wraps the far side, -d) and the loaded
    side of the countersink seat (-d, mid cone)."""
    d = _d3(kind)
    c = np.array([KX, KY, 0.0])
    return {"groove": (c - 6.0 * d + [0, 0, 20.0]).tolist(), "countersink": (c - 4.5 * d + [0, 0, 20.2]).tolist()}


def knob_case(kind: str, h: float, h_peak: float | None = None, converge: bool = True, h_spot: float | None = None) -> dict:
    d = _d3(kind)
    ax = [[KX, KY, 0.0], [0.0, 0.0, 1.0]]
    # groove torus r = 7.5 - sqrt(1.5^2 - (z - 20)^2), z 18.5 .. 21.5: thin z slices with tight radius bands (the
    # selector tol also widens the box, so it stays small: the top and bottom faces never take cable load)
    zg = np.linspace(18.5, 21.5, 11)
    rg = lambda z: 7.5 - np.sqrt(max(2.25 - (z - 20.0) ** 2, 0.0))  # noqa: E731
    groove = []
    for z0, z1 in zip(zg[:-1], zg[1:]):
        rr = [rg(z) for z in np.linspace(z0, z1, 7)]
        groove.append({"cyl": [ax[0], ax[1], 0.5 * (min(rr) + max(rr))], "tol": 0.5 * (max(rr) - min(rr)) + 0.03,
                       "box": [[KX - 8, KY - 8, z0], [KX + 8, KY + 8, z1]], "centroid": True})
    # countersink r = z - 15.7 (z 18.9 .. 22.0): thin z slices, each with its own radius band, so the seat never
    # reaches the groove (r >= 6.0 only below z 21.5, where the cone has r <= 5.8)
    zs = np.linspace(18.9, 22.0, 11)
    cone = [{"cyl": [ax[0], ax[1], 0.5 * (z0 + z1) - 15.7], "tol": 0.5 * (z1 - z0) + 0.03,
             "box": [[KX - 8, KY - 8, z0 - 0.01], [KX + 8, KY + 8, min(z1 + 0.01, 21.99)]]}
            for z0, z1 in zip(zs[:-1], zs[1:])]
    spots = spot_points(kind)
    refine = ([{"at": spots[k], "r": 1.6, "h": h_spot} for k in ("groove", "countersink")] if h_spot else [])
    bottom = {"plane": ["z", 18.0], "tol": 0.01}
    tag = f"{h:g}".replace(".", "p") + (f"_s{h_spot:g}".replace(".", "p") if h_spot else "")
    return dict(
        name=f"knob_{kind}_h{tag}", refine=refine,
        geometry={"py": "docs.fe.knob.knob_geom:knob_and_screw", "args": {"cx": KX, "cy": KY, "screw": False},
                  "cache_tag": "knob_v1"},
        material="6061-T6", allowable=276.0, h=h, h_peak=h_peak, converge=converge,
        fix=[fe.fix(cone, "xyz"), fe.fix(bottom, "z")],
        loads=[fe.bearing(groove, (F_REF * d).tolist())],
    )


def m6_case(h: float = 0.5, h_peak: float | None = 0.1) -> dict:
    d = _d3("brace")
    ax = [[KX, KY, 0.0], [0.0, 0.0, 1.0]]
    cone = {"cyl": [ax[0], ax[1], 4.5], "tol": 1.45, "box": [[KX - 8, KY - 8, 18.75], [KX + 8, KY + 8, 21.6]],
            "centroid": True}
    ear = {"cyl": [ax[0], ax[1], 3.0], "tol": 0.03, "box": [[KX - 4, KY - 4, 12.9], [KX + 4, KY + 4, 17.9]]}
    return dict(
        name="m6_brace",
        geometry={"py": "docs.fe.knob.knob_geom:screw_only", "args": {"cx": KX, "cy": KY}, "cache_tag": "m6_v2"},
        material="steel", allowable=940.0, h=h, h_peak=h_peak, converge=True,
        refine=[{"at": [KX, KY, 18.3], "r": 3.2, "h": 0.3}], curvature=0,
        fix=[fe.fix(ear, "xyz")],
        loads=[fe.bearing(cone, (F_REF * d).tolist())],
        peak_in={"box": [[KX - 4, KY - 4, 18.1], [KX + 4, KY + 4, 22.5]]},
    )


def bush_case(h: float = 0.25, F: float = BUSH_F, name: str = "bush_yank") -> dict:
    cx, cy, cz = BUSH_C
    axis = [0.0, 1.0, 0.0]
    # bore: Ø4.000 offset 0.200 along the bush radial (TRIG-HW); found on the twin mesh by bush_bore() below
    bx, bz = BUSH_BORE
    bore = {"cyl": [[bx, cy, bz], axis, 2.0], "tol": 0.05, "centroid": True}
    outer = {"cyl": [[cx, cy, cz], axis, 3.25], "tol": 0.05}
    return dict(
        name=name + "_v2",
        geometry={"part": "EccentricBush#1"},
        material="7075-T6", allowable=503.0, h=h, converge=True,
        # outer Ø6.5 held in the OutPlateV2 hole (all dofs, a rigid plate: decision 5). A radial-only seat with
        # single-node stabilizers leaked 6.2 % of the load into one node (first run, bush_yank 4d93918220069adf)
        fix=[fe.fix(outer, "xyz")],
        loads=[fe.bearing(bore, [0.0, 0.0, F])],
    )


def ext_case(h: float = 0.5) -> dict:
    import sys as _s
    _s.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))
    import bow_geom as BG
    pin_B = BG.clamp_to_B([BG.PIN_LOC[0], BG.PIN_LOC[1], 0.0]).tolist()
    zax = BG.clamp_vec_B([0.0, 0.0, 1.0]).tolist()
    bore = {"cyl": [pin_B, zax, BG.PIN_LOC[2]], "tol": 0.06, "centroid": True}
    seats = []
    for x in (3.493, 16.507):
        cn = np.array([[x + a, y, -13.0 + b] for a in (-3.4, 3.4) for y in (-13.6, -11.75) for b in (-3.4, 3.4)])
        cb = np.asarray(BG.clamp_to_B(cn))
        seats.append({"cyl": [BG.clamp_to_B([x, -10.5, -13.0]).tolist(), BG.clamp_vec_B([0, 1, 0]).tolist(), EXT_SEAT_R[0]],
                      "tol": 0.78, "box": [cb.min(0).tolist(), cb.max(0).tolist()]})
    return dict(
        name="extclamp_shot",
        geometry={"part": "ExtLimbClamp#1"},
        material="7075-T6", allowable=503.0, h=h, converge=True,
        fix=[fe.fix(seats, "xyz")],
        loads=[fe.bearing(bore, EXT_F)],
    )


BUSH_BORE = (-223.096, 6.514)  # twin EccentricBush#1 bore centre (x, z), R 2.000 (offset 0.2 to the rear)
EXT_SEAT_R = [2.4]  # M3 countersink cone seats R 1.55 .. 3.2 (selector band 2.4 +- 0.78)


def solve(case: dict, post=None):
    r = fe.checkpoint_solve(CKPT, case["name"], case, where=WHERE, post_fn=post)
    gc.collect()
    return r


def _save(key: str, val) -> None:
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"task": "FE-KNOB", "solves": {}}
    d["solves"][key] = val
    OUT.write_text(json.dumps(d, indent=1), encoding="utf-8", newline="\n")


def summary(r) -> dict:
    ra = r.get("reaction_audit") or {}
    return dict(key=r["key"], name=r["name"], peak_vm=round(float(r["peak_vm"]), 2),
                peak_at=[round(float(v), 3) for v in r["peak_at"]], converged=r.get("converged"),
                change_pct=r.get("change_pct"), peaks_by_pass=r.get("peaks_by_pass"),
                n_nodes=r.get("n_nodes"), h_at_peak=r.get("h_at_peak"),
                eq_err_pct=ra.get("equilibrium_error_pct"), applied_N=ra.get("applied_mag_N"),
                per_fix={k: v.get("pct_of_applied") for k, v in (ra.get("per_fix") or {}).items()},
                warnings=r.get("warnings") or [], linear=r.get("linear"))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    print("defined; run via run_knob.py")
