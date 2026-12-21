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

from px2_twin.core.allowables import SY_7075_MPA  # noqa: E402
from tools import fe  # noqa: E402

# Decision 14 (session 6): the 12-12 shape, cut from PX2_2026-12-12_b.STEP (docs/fe/fe_move/geom1212.py), with the R1.5
# outline corner the old part STEP (12-04 17:48, before the SLDPRT's 20:25 save) lacks. Its results go in their own
# checkpoint; move3_ckpt.json keeps sessions 1-5's keys on the old STEP (docs/fe/inputs/SliderBody_OutPlateV2_frameB.step).
# LIMB-TWIN (12-18, coordinator: re-solve FE-MOVE3 on the 12-17 parts): the 12-17 shape (docs/fe/fe_move/geom1217.py,
# rear bush hole and stop boss changed), same supports, loads, mesh and material; move3_1212_ckpt.json keeps the 12-12 keys.
CKPT = HERE / "move3_1217_ckpt.json"
STEP = "docs/fe/inputs/fe_move3/SliderBody_OutPlateV2_1217.step"
PART = "SliderBody_OutPlateV2#1"
MIRROR = "MirrorSliderBody_OutPlateV2#1"
ALLOWABLE = SY_7075_MPA  # OutPlateV2 is 7075-T6 (PLATE-FIX)
KEY_ALLOWABLE = 276.0  # inside the case dicts of the cached solves only (part of their key)
MU = 0.2
SHARE = 0.5          # FE-COCK SLOT_SHARE: per outer plate 0.5 of N1 / N2 (= all of one side's pin normal), a bound
Y_MID = 11.5         # plate y 10.5 .. 12.5 (frame B)
H_GLOBAL = 1.25
H_SPOT = 0.5

# FE-COCK E40 rear stop (fe_cock_results.json loads.rear_stop_E40), force ON the body plate
PIVOT = (-229.887, 6.0)
PIN_HOLES = {"trigger": (-215.887, 6.0), "sear": (-195.46, 9.58), "nut": (-185.99, 16.0)}
BODY_HOLES_1212 = [((-216.0, 13.22), 1.0, 0.06), ((-207.98, 11.99), 1.0, 0.06), ((-200.06, 14.43), 1.0, 0.06),
                   ((-191.01, 20.21), 1.0, 0.06), ((10.28, 18.0), 1.6, 0.08), ((9.52, 0.98), 1.6, 0.08)]
# LIMB-TWIN 12-18: in the 12-17 plate STOPS-CAD made three of the rear body holes Ø3 and moved two (CAD reads 12-14 ->
# 12-17, frame B: (-208.0, 12.0) R1 -> R1.5; (-200.05, 14.44) R1 -> (-202.5, 14.18) R1.5; (-191.0, 20.2) R1 ->
# (-192.0, 22.4) R1.5); (-216.0, 13.22) R1 and the front screw holes are unchanged. Same support: the holes held xyz.
BODY_HOLES = [((-216.0, 13.22), 1.0, 0.06), ((-208.0, 12.0), 1.5, 0.06), ((-202.5, 14.18), 1.5, 0.06),
              ((-192.0, 22.4), 1.5, 0.06), ((10.28, 18.0), 1.6, 0.08), ((9.52, 0.98), 1.6, 0.08)]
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
        allowable=KEY_ALLOWABLE,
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



# ------------------------------------------------------------------------------------------- slow-slide truth frames
FRAMES = [38, 83, 107]                  # FE-MOVE / FE-MOVE2's step-6 samples (p2_pick, 250 gr, EA 300, n 241)
# tools/fe pass C ball of the station study (at pass A's peak, r 1.5, h 0.25): the truth mesh copies it, as FE-MOVE2
# copied its groove ball, so both fields sample the rear slot flank on the same discretisation
PEAK_BALL = dict(at=[-184.86069353453536, 11.92223470081839, 9.04195487165711], r=1.5, h=0.25)
Y0, Y1 = 10.5, 12.5
# The STEP plate's slot walls sit 1.2 um below nominal (mesh nodes: 14.8988039, 19.0988039, 2.89880386, 9.09880386).
# Sliders built at the nominal 14.90 / 2.90 / 9.10 started with a 1.2 um open gap (above CalculiX's default ~1 um
# contact-generation distance for the linear law: 0 contact elements, sliders free in z, frame 83 diverged) or a 1.2 um
# overclosure (x 70000 N/mm^3 = 84 MPa preload against a 55 N pin load: frame 107 chattered and timed out). Session 3:
# the sliders now sit on the STEP's real walls, zero gap.
# Session 6: the 12-12 STEP's walls sit at nominal (2.8999999, 9.0999999, 14.8999999, 19.0999999 by OCC; the old STEP
# read -0.00119614), so the sliders keep sitting on the real walls with the new offset.
DZ_STEP = -0.0000001


def truth_case(tag: str, xF: float, n1: float, xR: float, n2: float, ux_slide: float = -0.05,
               extra_refine: tuple = ()) -> tuple[dict, float]:
    """FE-MOVE's step-6 slow slide on the outer plate: plate (station supports and mesh) + front slider (4.10 x 3.0,
    bore r 1.5) on the front slot's lower wall z 14.9 + rear slider (6.10 x 3.0, bore r 2.5) on the rear slot's
    lower wall z 2.9 (N2 >= 0) or upper wall z 9.1 (N2 < 0), both iglidur W300 in the plate's thickness y 10.5..12.5,
    mu 0.2, driven along x at their bore's horizontal diameter (pitch free), y held on a mid band, pin force 0.5 N1 /
    0.5 N2 (share 0.5) as bearing loads."""
    import study as S
    zf_bot, h_f, flat_f, bore_rf = 14.90 + DZ_STEP, 4.10, 3.00, 1.50
    zf_c = zf_bot + h_f / 2.0
    h_r, flat_r, bore_rr = 6.10, 3.00, 2.50
    if n2 >= 0.0:
        zr_bot = 2.90 + DZ_STEP
        zr_con = zr_bot
        slave_r = {"box": [[xR - 2.1, 10.0, zr_bot - 0.05], [xR + 2.1, 13.0, zr_bot + 0.25]], "normal": [0, 0, -1.0], "tol": 0.05, "body": 2}
        master_r = {"box": [[xR - 4.5, 10.0, zr_bot - 0.05], [xR + 4.5, 13.0, zr_bot + 0.05]], "normal": [0, 0, 1.0], "tol": 0.05, "body": 0}
    else:
        zr_top = 9.10 + DZ_STEP
        zr_bot = zr_top - h_r
        zr_con = zr_top
        slave_r = {"box": [[xR - 2.1, 10.0, zr_top - 0.25], [xR + 2.1, 13.0, zr_top + 0.05]], "normal": [0, 0, 1.0], "tol": 0.05, "body": 2}
        master_r = {"box": [[xR - 4.5, 10.0, zr_top - 0.05], [xR + 4.5, 13.0, zr_top + 0.05]], "normal": [0, 0, -1.0], "tol": 0.05, "body": 0}
    zr_c = zr_bot + h_r / 2.0
    bore_f = {"cyl": [[xF, 0.0, zf_c], [0.0, 1.0, 0.0], bore_rf], "tol": 0.03, "body": 1}
    bore_r = {"cyl": [[xR, 0.0, zr_c], [0.0, 1.0, 0.0], bore_rr], "tol": 0.03, "body": 2}
    bore_f_ymid = {**bore_f, "box": [[xF - 5.0, 11.1, zf_c - 5.0], [xF + 5.0, 11.9, zf_c + 5.0]], "tol": 0.05, "centroid": True}
    bore_r_ymid = {**bore_r, "box": [[xR - 5.0, 11.1, zr_c - 5.0], [xR + 5.0, 11.9, zr_c + 5.0]], "tol": 0.05, "centroid": True}

    def diam_pts(xc, zc, r, body):
        return [fe.point([xc + sx * r, y, zc], body=body) for sx in (-1.0, 1.0) for y in (10.8, 11.5, 12.2)]

    holes = [fe.cyl([cx, 0, cz], [0, 1, 0], r, tol=t, body=0) for (cx, cz), r, t in BODY_HOLES]
    case = dict(
        name=f"femove3_ss_{tag}",
        geometry={"py": "docs.fe.fe_move.move3_geom:plate_and_sliders",
                  "args": {"step": STEP, "sliders": [
                      dict(xc=xF, z0=zf_bot, h_across=h_f, flat=flat_f, bore_r=bore_rf, y0=Y0, y1=Y1),
                      dict(xc=xR, z0=zr_bot, h_across=h_r, flat=flat_r, bore_r=bore_rr, y0=Y0, y1=Y1)]}},
        material=["6061-T6", S.IGLIDUR_W300, S.IGLIDUR_W300],
        allowable=[KEY_ALLOWABLE, 60.0, 60.0],
        h=H_GLOBAL,
        refine=refine_balls() + [PEAK_BALL,
                                 dict(at=[xF, Y_MID, zf_bot], r=2.5, h=0.5), dict(at=[xR, Y_MID, zr_con], r=2.5, h=0.5),
                                 dict(at=[xF, Y_MID, zf_c], r=4.0, h=0.7), dict(at=[xR, Y_MID, zr_c], r=5.0, h=0.7)]
               + list(extra_refine),
        first_inc=1.0,
        converge=False,
        fix=[fe.fix(holes, "xyz", label="plate_holes"),
             fe.fix(bore_f_ymid, "y", value=0.0, label="front_ymid"),
             fe.fix(diam_pts(xF, zf_c, bore_rf, 1), "x", value=ux_slide, label="front_slide_x"),
             fe.fix(bore_r_ymid, "y", value=0.0, label="rear_ymid"),
             fe.fix(diam_pts(xR, zr_c, bore_rr, 2), "x", value=ux_slide, label="rear_slide_x")],
        loads=[fe.bearing(bore_f, [0.0, 0.0, -SHARE * n1]), fe.bearing(bore_r, [0.0, 0.0, -SHARE * n2])],
        contacts=[fe.contact({"box": [[xF - 2.1, 10.0, zf_bot - 0.05], [xF + 2.1, 13.0, zf_bot + 0.25]], "normal": [0, 0, -1.0], "tol": 0.05, "body": 1},
                             {"box": [[xF - 4.5, 10.0, zf_bot - 0.05], [xF + 4.5, 13.0, zf_bot + 0.05]], "normal": [0, 0, 1.0], "tol": 0.05, "body": 0},
                             mu=MU),
                  fe.contact(slave_r, master_r, mu=MU)],
        peak_in={"box": [[-270.0, 10.0, -11.0], [15.0, 13.0, 23.5]], "body": 0},
    )
    return case, zr_con


# frame 83's far-field miss sits 0.6 mm below the sharp inner corner of the outline at (-3.3, 0) (session 4): the same
# truth frame with that corner refined, h 0.25 in a 2.5 mm ball through the thickness (a second density at the spot)
CORNER_BALL = dict(at=[-3.31, Y_MID, -0.0], r=2.5, h=0.25)


def truth_corner(idx: int = 83):
    samps = timeline()
    s, xF, n1, xR, n2 = frame_rows(samps, idx)
    c, _ = truth_case(f"s{idx}_corner", xF, n1, xR, n2, extra_refine=(CORNER_BALL,))
    print(f"frame {idx} corner-refined -> {c['name']}", flush=True)
    r = fe.checkpoint_solve(CKPT, f"truth_{idx}_corner", c, where="winder", timeout_s=7200.0, quiet=True)
    print(f"  {r.get('status')} key {r.get('key')} nodes {r.get('n_nodes')} peak {r.get('peak_vm')}", flush=True)


def frame_rows(samps: list, idx: int):
    s = samps[idx]
    xR = float(s["poses"]["carriage"]["origin_B"][0])
    return s, xR + 20.0, float(s["scalars"]["carriage_N1_N"]["value"]), xR, float(s["scalars"]["carriage_N2_N"]["value"])


def timeline() -> list:
    import study as S
    sys.path.insert(0, str(HERE))
    return S._default_timeline()["samples"]


def truth(frames=None):
    """Winder, one frame after the other, checkpointed (a cached frame is never relaunched)."""
    sys.path.insert(0, str(HERE))
    samps = timeline()
    for idx in frames or FRAMES:
        s, xF, n1, xR, n2 = frame_rows(samps, idx)
        c, _ = truth_case(f"s{idx}", xF, n1, xR, n2)
        print(f"frame {idx}: xF {xF:.2f} N1 {n1:.2f} xR {xR:.2f} N2 {n2:.2f} -> {c['name']}", flush=True)
        r = fe.checkpoint_solve(CKPT, f"truth_{idx}", c, where="winder", timeout_s=7200.0, quiet=True)
        print(f"  {r.get('status')} key {r.get('key')} nodes {r.get('n_nodes')} peak {r.get('peak_vm')}", flush=True)



# ----------------------------------------------------------------- the cycle peak in CalculiX, and the stiffness share
def out_flank(x0: float, z: float, nz: float) -> dict:
    return {"box": [[x0 - 1.5, 10.0, z - 0.7], [x0 + 1.5, 13.0, z + 0.7]], "normal": [0, 0, nz], "tol": 0.02,
            "centroid": True}


def peak_case(tag: str, xF: float, n1: float, xR: float, n2: float, piv_xz=None, peak_box=None) -> dict:
    """The station model loaded by one sample's pins as flat 3 mm patches (share 0.5, mu 0.2) and its pivot force,
    tools/fe convergence passes at the peak inside peak_box (two densities at the peak)."""
    c = station_case()
    c["name"] = f"femove3_peak_{tag}"
    a2 = abs(n2)
    zr, nz = (2.9, 1.0) if n2 >= 0 else (9.1, -1.0)
    c["refine"] = c["refine"] + [dict(at=[xF, Y_MID, 14.9], r=2.5, h=0.5), dict(at=[xR, Y_MID, zr], r=2.5, h=0.5)]
    c["loads"] = [fe.force(out_flank(xF, 14.9, 1.0), [-MU * SHARE * n1, 0.0, -SHARE * n1]),
                  fe.force(out_flank(xR, zr, nz), [-MU * SHARE * a2, 0.0, -nz * SHARE * a2])]
    if piv_xz is not None:
        c["loads"].append(fe.bearing(bore_sel(PIVOT), [piv_xz[0], 0.0, piv_xz[1]]))
    if peak_box is not None:
        c["peak_in"] = {"box": peak_box, "body": 0}
    return c


def stiff_cases(xF: float) -> tuple[dict, dict]:
    """100 N down on the front slot's lower wall at xF (flat 3 mm patch): on the outer plate (station model) and on the
    mid plate (FE-MOVE2's station model b7aa265e: tied to OutPlateV2 at the front screws, rear holes held), no
    convergence passes. The share follows from the two pin-point deflections (parallel springs on one rigid pin)."""
    import importlib
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(REPO / "docs" / "fe" / "crosscheck"))
    M2 = importlib.import_module("move2")
    MB = importlib.import_module("mid_br")
    co = station_case()
    co["name"] = f"femove3_stiff_out_x{abs(xF):.1f}".replace(".", "p")
    co["refine"] = co["refine"] + [dict(at=[xF, Y_MID, 14.9], r=2.5, h=0.5)]
    co["loads"] = [fe.force(out_flank(xF, 14.9, 1.0), [0.0, 0.0, -100.0])]
    co["converge"] = False
    cm = M2.station_case()
    cm["name"] = f"femove3_stiff_mid_x{abs(xF):.1f}".replace(".", "p")
    cm["refine"] = cm["refine"] + [dict(at=[xF, 5.5, 14.9], r=2.5, h=0.5)]
    cm["loads"] = [fe.force(dict(MB.flank(xF, "front_low"), body=0), [0.0, 0.0, -100.0])]
    cm["converge"] = False
    return co, cm


def peak_and_stiff(i_peak: int = 94, where: str = "winder"):
    sys.path.insert(0, str(HERE))
    import move3_cycle as MC
    samps = timeline()
    s, xF, n1, xR, n2 = frame_rows(samps, i_peak)
    F, _ = MC.pivot_force(s)
    c = peak_case(f"s{i_peak}", xF, n1, xR, n2, piv_xz=(0.5 * F).tolist(),
                  peak_box=[[-172.0, 10.0, 11.0], [-158.0, 13.0, 23.0]])
    print(f"peak case {c['name']}: xF {xF:.2f} N1 {n1:.2f} xR {xR:.2f} N2 {n2:.2f} pivot {(0.5 * F).round(2)}", flush=True)
    r = fe.checkpoint_solve(CKPT, f"peak_{i_peak}", c, where=where, timeout_s=7200.0, quiet=True)
    print(f"  {r.get('status')} key {r.get('key')} peak {r.get('peak_vm')} at {r.get('peak_at')} conv {r.get('change_pct')}",
          flush=True)
    for cc in stiff_cases(xF):
        r = fe.checkpoint_solve(CKPT, cc["name"], cc, where=where, timeout_s=7200.0, quiet=True)
        print(f"  {cc['name']}: {r.get('status')} key {r.get('key')} max disp {r.get('max_disp')}", flush=True)



def jobs() -> dict:
    """Every Winder case of this task by checkpoint slot (for finish)."""
    sys.path.insert(0, str(HERE))
    import move3_cycle as MC
    samps = timeline()
    out = {"station": station_case()}
    for idx in FRAMES:
        s, xF, n1, xR, n2 = frame_rows(samps, idx)
        out[f"truth_{idx}"] = truth_case(f"s{idx}", xF, n1, xR, n2)[0]
    s, xF, n1, xR, n2 = frame_rows(samps, 94)
    F, _ = MC.pivot_force(s)
    out["peak_94"] = peak_case("s94", xF, n1, xR, n2, piv_xz=(0.5 * F).tolist(),
                               peak_box=[[-172.0, 10.0, 11.0], [-158.0, 13.0, 23.0]])
    for cc in stiff_cases(xF):
        out[cc["name"]] = cc
    return out


def finish(slot: str):
    """Read back a solve Winder finished after its client stopped waiting: FE-MOVE2's move2.finish_from_frd (mesh read
    from the solved .inp, every tools/fe check unchanged, nothing sent to Winder), then record the checkpoint slot."""
    sys.path.insert(0, str(HERE))
    import move2 as M2
    js = jobs()
    M2._jobs = lambda which: list(js.items())
    M2.finish_from_frd(slot)
    r = fe.checkpoint_solve(CKPT, slot, js[slot], where="winder", quiet=True)   # cached now: records the slot only
    print(slot, r.get("key"), r.get("status"), r.get("peak_vm"), flush=True)


def stiff(i_peak: int = 94):
    samps = timeline()
    s, xF, n1, xR, n2 = frame_rows(samps, i_peak)
    for cc in stiff_cases(xF):
        r = fe.checkpoint_solve(CKPT, cc["name"], cc, where="winder", timeout_s=7200.0, quiet=True)
        print(f"  {cc['name']}: {r.get('status')} key {r.get('key')} max disp {r.get('max_disp')}", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "station"
    if cmd == "meshcount":
        meshcount(float(sys.argv[2]) if len(sys.argv) > 2 else H_GLOBAL)
    elif cmd == "station":
        station()
    elif cmd == "peak":
        peak_and_stiff(int(sys.argv[2]) if len(sys.argv) > 2 else 94, sys.argv[3] if len(sys.argv) > 3 else "winder")
    elif cmd == "stiff":
        stiff()
    elif cmd == "finish":
        finish(sys.argv[2])
    elif cmd == "truth_corner":
        truth_corner(int(sys.argv[2]) if len(sys.argv) > 2 else 83)
    elif cmd == "truth":
        truth([int(a) for a in sys.argv[2:]] or None)
    else:
        raise SystemExit(f"unknown command {cmd}")
