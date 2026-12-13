"""FE-MOVE3: moving loads on the two outer plates (SliderBody_OutPlateV2 and its mirror), as FE-MOVE2 did on the mid plates.

Station model = FE-COCK's OutPlateV2 rear-stop model (docs/fe/cocking/fe_cock.py solve_outplate): the plate alone
(docs/fe/inputs/SliderBody_OutPlateV2_frameB.step, 6061-T6, identical in the 12-12 CAD: CAD-SYNC2 accepted the pair as
unchanged), held at its four rear body holes and the two front screw holes (xyz). Its reference load is FE-COCK's E40
rear-stop load (lever pivot bearing 313.9 N, slot flank patches at share 0.5 of N1 / N2, mu 0.2), so the in-house
station solve is checked against CalculiX on the same mesh and the rear-stop field against FE-COCK's 137.9 MPa.

Mesh: global h H_GLOBAL (the plate is 2 mm thick, FE-COCK's h 2.5 left one element through it), h H_SPOT balls at both
slots' rear ends, at the rear-stop flanks and at the fixed pin bores (lever pivot, trigger, sear, nut), tools/fe
convergence passes at the peak (two densities at the peak).

    python docs/fe/fe_move/move3.py station      # Winder solve of the station study (checkpointed, never relaunched)
    python docs/fe/fe_move/move3.py meshcount    # local gmsh only: node count of the station mesh
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO))

from tools import fe  # noqa: E402

CKPT = HERE / "move3_ckpt.json"
STEP = "docs/fe/inputs/SliderBody_OutPlateV2_frameB.step"
PART = "SliderBody_OutPlateV2#1"
MIRROR = "MirrorSliderBody_OutPlateV2#1"
ALLOWABLE = 276.0
MU = 0.2
SHARE = 0.5          # FE-COCK SLOT_SHARE: per outer plate 0.5 of N1 / N2 (= all of one side's pin normal), a bound
Y_MID = 11.5         # plate y 10.5 .. 12.5 (frame B)
H_GLOBAL = 1.25
H_SPOT = 0.5

# FE-COCK E40 rear stop (fe_cock_results.json loads.rear_stop_E40), force ON the body plate
PIVOT = (-229.887, 6.0)
PIN_HOLES = {"trigger": (-215.887, 6.0), "sear": (-195.46, 9.58), "nut": (-185.99, 16.0)}
BODY_HOLES = [((-216.0, 13.22), 1.0, 0.06), ((-207.98, 11.99), 1.0, 0.06), ((-200.06, 14.43), 1.0, 0.06),
              ((-191.01, 20.21), 1.0, 0.06), ((10.28, 18.0), 1.6, 0.08), ((9.52, 0.98), 1.6, 0.08)]
# slot walls (measured on 33468b247a7614d1's mesh): front slot z 14.9 (lower) .. 19.1 (upper), x -165.3 .. -14.8;
# rear slot z 2.9 (lower) .. 9.1 (upper), x -184.8 .. -17.1
SLOT_ENDS = [(-165.3, 14.9), (-165.3, 19.1), (-184.8, 2.9), (-184.8, 9.1)]
REAR_STOP_FLANKS = [(-163.52, 14.9), (-183.52, 9.1)]


def fe_cock_loads() -> dict:
    d = json.loads((REPO / "docs" / "fe" / "cocking" / "fe_cock_results.json").read_text(encoding="utf-8"))
    return d["loads"]["rear_stop_E40"]


def body_holes() -> list[dict]:
    return [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=t) for (cx, cz), r, t in BODY_HOLES]


def bore_sel(xz: tuple[float, float], r: float = 1.5) -> dict:
    return fe.cyl([xz[0], 0, xz[1]], [0, 1, 0], r, tol=0.06)


def refine_balls(h_spot: float = H_SPOT) -> list[dict]:
    balls = [dict(at=[PIVOT[0], Y_MID, PIVOT[1]], r=5.0, h=0.45)]
    balls += [dict(at=[x, Y_MID, z], r=3.0, h=h_spot) for x, z in PIN_HOLES.values()]
    balls += [dict(at=[x, Y_MID, z], r=3.0, h=h_spot) for x, z in SLOT_ENDS]
    balls += [dict(at=[x, Y_MID, z], r=4.0, h=h_spot) for x, z in REAR_STOP_FLANKS]
    return balls


def station_case(h: float = H_GLOBAL, h_spot: float = H_SPOT) -> dict:
    rs = fe_cock_loads()
    rp = [-0.5 * v for v in rs["R_piv_vec_N"]]
    f_front = [-MU * SHARE * rs["N1_N"], 0.0, -SHARE * rs["N1_N"]]
    f_rear = [-MU * SHARE * abs(rs["N2_N"]), 0.0, SHARE * abs(rs["N2_N"])]
    front_flank = {"box": [[-165.02, 10.0, 14.5], [-162.02, 13.0, 15.3]], "normal": [0, 0, 1], "tol": 0.05, "centroid": True}
    rear_flank = {"box": [[-185.02, 10.0, 8.7], [-182.02, 13.0, 9.5]], "normal": [0, 0, -1], "tol": 0.05, "centroid": True}
    return dict(
        name=f"femove3_outplate_h{h:g}_s{h_spot:g}".replace(".", "p"),
        geometry={"step": STEP},
        material="6061-T6",
        allowable=ALLOWABLE,
        h=h,
        h_peak=0.25,
        refine=refine_balls(h_spot),
        fix=[fe.fix(body_holes())],
        loads=[fe.bearing(bore_sel(PIVOT), [rp[0], 0.0, rp[1]]),
               fe.force(front_flank, f_front),
               fe.force(rear_flank, f_rear)],
    )


def meshcount(h: float = H_GLOBAL) -> None:
    from tools.fe.case import normalise
    from tools.fe.mesh import build_mesh
    c = normalise(station_case(h))
    m, hh = build_mesh(c, c["h"], c["refine"])
    print(f"h {h}: {len(m.nodes)} nodes, {len(m.tets)} tets", flush=True)


def station(where: str = "winder"):
    c = station_case()
    r = fe.checkpoint_solve(CKPT, "station", c, where=where, timeout_s=7200.0)
    print(r.summary if hasattr(r, "summary") else r, flush=True)
    return r


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "station"
    if cmd == "meshcount":
        meshcount(float(sys.argv[2]) if len(sys.argv) > 2 else H_GLOBAL)
    elif cmd == "station":
        station()
    else:
        raise SystemExit(f"unknown command {cmd}")
