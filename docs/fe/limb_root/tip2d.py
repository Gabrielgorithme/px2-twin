"""LIMB-ROOT: 2D plane-stress contact model of the limb tip in the LimbClamp slot (CalculiX, local).

Tip frame: a along the limb's straight tip (the clamp slot axis), from the clamp exit (s = 182, draw_force's free
length), + toward the slot floor; n as the root frame (+n = tension face, the 3.0 mm tension wall).
Geometry (CAD, CAD-B 12-04, as built since): slot 5.10 wide around the 5.0 limb (0.05 per side, modelled
line-to-line: a 0.05 offset turns the limb by at most 0.1 / 17 rad = 0.34 deg in the slot), grip 17.0 to the floor
(blind slot, end wall), exit edges R 1.5 on both walls. Walls in 7075-T6 held on their outer faces (rigid-backed walls:
upper bound on the edge pressure, as STR-08 table P8). Limb from a = -25 (cut, twin section resultants at s = 157)
to its end face on the floor at a = +17.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import root2d as R  # noqa: E402

AL7075 = dict(E=71700.0, nu=0.33)
GRIP = 17.0
CUT = 25.0
GAP = 0.0
RE = 1.5  # exit edge radius


def tip_case(state, mu=0.2, mat="nom", dens=1, E1=None, loads=None):
    loads = loads or json.loads((R.HERE / "loads.json").read_text(encoding="utf-8"))
    st = loads["states"][state]
    E1 = E1 or st["E_MPa"]
    m = R.MATERIALS[mat]
    hf = 0.08 / dens
    a = R.grid1d(-CUT, GRIP, [(-1.0, RE + 1.0, hf), (GRIP - 2.5, GRIP, hf * 1.5)], 1.0 / dens)
    ny = int(16 * dens)
    d = R.Deck()
    L = d.block("LIMB", a, lambda x: np.full_like(x, R.T / 2), lambda x: np.full_like(x, -R.T / 2), ny)
    h = R.T / 2 + GAP

    def wall_face(x):  # inner face height above the limb face, with the exit round
        x = np.asarray(x, float)
        dx = np.clip(RE - x, 0.0, RE)
        return h + (RE - np.sqrt(np.maximum(RE**2 - dx**2, 0.0)))
    # walls start where the round reaches 45 deg (the limb never rotates that much)
    a0 = RE - RE * math.sqrt(0.5) + 1e-4
    aw = R.grid1d(a0, GRIP, [(a0, RE + 1.0, hf * 1.2), (GRIP - 2.5, GRIP, hf * 2)], 0.5 / dens)
    TW = d.block("TWALL", aw, lambda x: np.full_like(x, h + 3.0), wall_face, max(6, int(6 * dens)))
    BW = d.block("BWALL", aw, lambda x: -wall_face(x), lambda x: np.full_like(x, -h - 2.0), max(6, int(6 * dens)))
    ew = np.linspace(-h, h, int(10 * dens) + 1)
    # end wall: a block whose left face (x = GRIP) touches the limb end; built with x and y swapped via a column grid
    EW = d.block("EWALL", np.array([GRIP, GRIP + 1.0, GRIP + 3.0]), lambda x: np.full_like(x, h - 1e-3),
                 lambda x: np.full_like(x, -h + 1e-3), int(10 * dens))
    cut_col = L[0, :]
    ys = np.array([d.nodes[i - 1][1] for i in cut_col])
    # section resultants at s = 157 in the clamp-axis frame (angle of the limb at s = 182)
    th = math.radians(st["tip_exit"]["th_deg"])
    f1 = np.array(st["f_two_limbs_B"]) / 2.0
    Ft, Fn = float(f1 @ [math.cos(th), math.sin(th)]), float(f1 @ [-math.sin(th), math.cos(th)])
    M = st["tip_cut"]["M_Nmm"]
    fn = -R.cut_loads(ys, cut_col, M, Ft, Fn)  # face with outward normal -a: opposite of the root-side traction
    end_mid = int(L[-1, L.shape[1] // 2])
    k_c = 20.0 * min(m["E2"], AL7075["E"])

    def body(off):
        b = [f"*MATERIAL, NAME=LIMBM\n*ELASTIC, TYPE=ENGINEERING CONSTANTS\n{R.matline(m, E1)}",
             f"*MATERIAL, NAME=AL\n*ELASTIC\n{AL7075['E']},{AL7075['nu']}\n"]
        for es, mt in (("LIMB", "LIMBM"), ("TWALL", "AL"), ("BWALL", "AL"), ("EWALL", "AL")):
            b.append(f"*SOLID SECTION, ELSET={es}, MATERIAL={mt}\n{R.B_EFF:.6g}\n")
        nxL = len(d.elems["LIMB"]) // ny
        right = [k for k in range(len(d.elems["LIMB"])) if k // ny == nxL - 1]
        ewleft = [k for k in range(len(d.elems["EWALL"])) if k // int(10 * dens) == 0]
        b.append(R.surface_lines("LBOT", off["LIMB"], d.surf["LIMB"]["bot"], 1))
        b.append(R.surface_lines("LTOP", off["LIMB"], d.surf["LIMB"]["top"], 3))
        b.append(R.surface_lines("LEND", off["LIMB"], right, 2))
        b.append(R.surface_lines("TWF", off["TWALL"], d.surf["TWALL"]["bot"], 1))
        b.append(R.surface_lines("BWF", off["BWALL"], d.surf["BWALL"]["top"], 3))
        b.append(R.surface_lines("EWF", off["EWALL"], ewleft, 4))
        for nm, ss, ms in (("SIT", "LTOP", "TWF"), ("SIB", "LBOT", "BWF"), ("SIE", "LEND", "EWF")):
            b.append(f"*SURFACE INTERACTION, NAME={nm}\n*SURFACE BEHAVIOR, PRESSURE-OVERCLOSURE=LINEAR\n{k_c:.6g}\n")
            if mu > 0:
                b.append(f"*FRICTION\n{mu:.4g},{k_c / 10:.6g}\n")
            b.append(f"*CONTACT PAIR, INTERACTION={nm}, TYPE=SURFACE TO SURFACE\n{ss},{ms}\n")
        fix = set(int(v) for v in TW[:, -1] if v > 0) | set(int(v) for v in BW[:, 0] if v > 0) | \
            set(int(v) for v in EW[-1, :] if v > 0)
        b.append("*NSET, NSET=FIXW\n" + "".join(f"{v},\n" for v in sorted(fix)))
        b.append("*BOUNDARY\nFIXW,1,2\n")
        ne = sum(len(v) for v in d.elems.values())
        b.append(f"*ELEMENT, TYPE=SPRING1, ELSET=ESPA\n{ne + 1},{int(cut_col[len(cut_col)//2])}\n"
                 f"*ELEMENT, TYPE=SPRING1, ELSET=ESPN\n{ne + 2},{int(cut_col[len(cut_col)//2])}\n{ne + 3},{end_mid}\n")
        b.append("*SPRING, ELSET=ESPA\n1\n0.5\n*SPRING, ELSET=ESPN\n2\n0.5\n")
        b.append("*STEP, INC=400\n*STATIC\n0.05,1.0,1e-6,0.1\n")
        b.append("*CLOAD\n" + "".join(f"{int(nid)},1,{fx:.9g}\n{int(nid)},2,{fy:.9g}\n" for nid, (fx, fy) in zip(cut_col, fn)))
        b.append("*NODE FILE\nU\n*EL FILE\nS\n*CONTACT FILE\nCDIS,CSTR\n*NODE PRINT, NSET=FIXW, TOTALS=ONLY\nRF\n*END STEP\n")
        return "".join(b)
    meta = dict(kind="tip", state=state, mu=mu, mat=mat, dens=dens, E1=E1, exit_R=RE, grip=GRIP)
    key = hashlib.sha256(json.dumps([meta, st["tip_cut"], len(d.nodes)], sort_keys=True).encode()).hexdigest()[:12]
    R.WORK.mkdir(parents=True, exist_ok=True)
    inp = R.WORK / f"tip_{state}_{mat}_mu{int(mu*100):02d}_d{dens}_{key}.inp"
    d.write(inp, body)
    return dict(inp=inp, deck=d, L=L, m=m, E1=E1, meta=meta, st=st, fn=fn, Ft=Ft, Fn=Fn, M=M)


def post_tip(c):
    from tools.fe.ccx import read_frd
    inp, d, L = c["inp"], c["deck"], c["L"]
    frd = inp.with_suffix(".frd")
    if not frd.exists():
        R.run_deck(inp)
    r = read_frd(frd, len(d.nodes))
    X = np.array(d.nodes)
    S = r["STRESS"]
    CT = np.nan_to_num(r["CONTACT"][:, 3]) if "CONTACT" in r else np.zeros(len(X))
    m, E1 = c["m"], c["E1"]
    bot, top = L[0::2, 0], L[0::2, -1]
    endc = L[-1, :]
    ab, at = X[bot - 1, 0], X[top - 1, 0]
    eb = R.strain_x(S[bot - 1], m, E1) * 100
    et = R.strain_x(S[top - 1], m, E1) * 100
    pb, pt, pe = CT[bot - 1], CT[top - 1], CT[endc - 1]
    lim_nodes = np.unique(L[L > 0])
    xl, Sl = X[lim_nodes - 1], S[lim_nodes - 1]
    near = (xl[:, 0] > -CUT + 6.0)  # away from the loaded cut (St Venant)
    zone_b, zone_t = ab > -CUT + 6.0, at > -CUT + 6.0
    kt = int(np.argmax(np.abs(Sl[:, 3]) * near))
    ky = int(np.argmax(Sl[:, 1] * near))
    kyc = int(np.argmin(Sl[:, 1] * near))
    ibt = int(np.argmax(np.where(zone_t, np.abs(et), -1)))
    ibb = int(np.argmax(np.where(zone_b, np.abs(eb), -1)))
    on_t, on_b = at[pt > 0.5], ab[pb > 0.5]
    zt, zb = (at >= -3.0) & (at <= GRIP), (ab >= -3.0) & (ab <= GRIP)
    ezone = dict(top_max_pct=float(et[zt].max()), top_at=float(at[zt][int(np.argmax(et[zt]))]),
                 bot_min_pct=float(eb[zb].min()), bot_at=float(ab[zb][int(np.argmin(eb[zb]))]),
                 twin_top_at_exit_pct=float(c["st"]["tip_exit"]["top_pct"]))
    out = dict(
        **c["meta"], Ft_N=c["Ft"], Fn_N=c["Fn"], M_cut_Nmm=c["M"],
        top_peak_pct=float(et[ibt]), top_peak_a=float(at[ibt]), bot_peak_pct=float(eb[ibb]), bot_peak_a=float(ab[ibb]),
        peak_abs_pct=float(max(abs(et[ibt]), abs(eb[ibb]))), exit_zone=ezone,
        twin_exit_top_bot_pct=[c["st"]["tip_exit"]["top_pct"], c["st"]["tip_exit"]["bot_pct"]],
        p_top_max_MPa=float(pt.max()), p_top_at=float(at[int(np.argmax(pt))]),
        p_bot_max_MPa=float(pb.max()), p_bot_at=float(ab[int(np.argmax(pb))]),
        p_max_flat_MPa=float(max(pt.max(), pb.max()) * R.B_EFF / R.B_FLAT),
        contact_top_a=[float(on_t.min()), float(on_t.max())] if on_t.size else None,
        contact_bot_a=[float(on_b.min()), float(on_b.max())] if on_b.size else None,
        end_face_p_max_MPa=float(pe.max()),
        tau_max_MPa=float(Sl[kt, 3]), tau_at=[float(xl[kt, 0]), float(xl[kt, 1])],
        sig_n_max_MPa=float(Sl[ky, 1]), sig_n_max_at=[float(xl[ky, 0]), float(xl[ky, 1])],
        sig_n_min_MPa=float(Sl[kyc, 1]), sig_n_min_at=[float(xl[kyc, 0]), float(xl[kyc, 1])],
        n_nodes=len(d.nodes),
        profile=dict(a_top=[round(float(v), 3) for v in at], eps_top=[round(float(v), 5) for v in et],
                     a_bot=[round(float(v), 3) for v in ab], eps_bot=[round(float(v), 5) for v in eb],
                     p_top=[round(float(v), 3) for v in pt], p_bot=[round(float(v), 3) for v in pb]),
    )
    # beam check away from the clamp: twin strain at s = 167 (a = -15) vs this model
    prof = c["st"]["profile"]
    tw = float(np.interp(167.0, prof["s"], prof["top_pct"]))
    fe = float(np.interp(-15.0, at, et))
    out["beam_check_a-15"] = dict(twin_top_pct=tw, fe_top_pct=fe, diff_pct=float((fe - tw) / tw * 100) if tw else None)
    return out


def solve_tip(state, **kw):
    c = tip_case(state, **kw)
    o = post_tip(c)
    print(f"TIP {o['state']:10s} {o['mat']:5s} mu {o['mu']:.2f} d{o['dens']}: peak {o['peak_abs_pct']:.4f} % "
          f"(top {o['top_peak_pct']:.4f} @ {o['top_peak_a']:.2f}, bot {o['bot_peak_pct']:.4f} @ {o['bot_peak_a']:.2f}; twin exit "
          f"{o['twin_exit_top_bot_pct'][0]:.4f}) p top {o['p_top_max_MPa']:.1f} @ {o['p_top_at']:.2f} bot {o['p_bot_max_MPa']:.1f} @ "
          f"{o['p_bot_at']:.2f} exitzone {o['exit_zone']['top_max_pct']:.4f}/{o['exit_zone']['bot_min_pct']:.4f} end {o['end_face_p_max_MPa']:.1f}; tau {o['tau_max_MPa']:.1f} @ {o['tau_at']}; sn "
          f"{o['sig_n_min_MPa']:.1f}/{o['sig_n_max_MPa']:.1f}; beam {o['beam_check_a-15']['diff_pct']}; n {o['n_nodes']}", flush=True)
    return o


if __name__ == "__main__":
    for s in sys.argv[1:] or ["rear_stop"]:
        solve_tip(s)
