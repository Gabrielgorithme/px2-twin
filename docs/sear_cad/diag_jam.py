"""Release jam on draws 96 / 154 (v -0.52 / rest -0.95, d517 mu0.30): is the twin's stuck pose a friction lock that a
real part would also have, or an artefact of the twin's relaxation?  Re-runs one draw, and at the stuck pose (the
twin's release() call):
  1. contact geometry: for the nut-sear and sear-trigger pairs, the contact point, normal, lever and push angle about
     the driven body's pivot (the twin's lock test: push angle <= atan(mu) -> the body is not turned), found by probing
     small opening rotations from the stuck pose;
  2. an honest Coulomb check of the nut -> sear drive: friction acts against the actual slip at the contact (one edge
     of the cone, not the worst one), torque of that force about the sear pivot;
  3. experiments from the same pose (pose restored before each): (a) lower nut-sear friction in the lock test
     (mu 0.25 / 0.20 / 0.15 / 0.10), (b) a 1 deg kick of the sear open, (c) the trigger held at 17.3 / 15 / 12 deg
     instead of where the sear pushed it, (d) 4000 more relax iterations;
  4. the trigger contact point in the trigger's own outline frame (vertex index, local coords) for the CAD mapping.
Usage: python docs/sear_cad/diag_jam.py <mc> [design] [rest] [load]  -> scratch/s5/diag_jam_<mc>_<design>.json
Labels: twin simulated (2D, quasi-static); the Coulomb check is hand on simulated geometry.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "docs" / "sear_cad", ROOT / "docs" / "sear_bush", ROOT / "docs" / "trig_hold",
          ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    sys.path.insert(0, str(p))
DEG = math.pi / 180


def pose_of(s):
    return {"nut": s.nut.deg, "sear": s.searB.deg, "trig": s.trigB.deg, "sx": s.sx, "sy": s.sy, "holder": s.holder,
            "held": s.held, "latched": s.latched}


def set_pose(s, p):
    s.nut.set(p["nut"]); s.searB.set(p["sear"]); s.trigB.set(p["trig"])
    s.sx, s.sy, s.holder, s.held, s.latched = p["sx"], p["sy"], p["holder"], p["held"], p["latched"]
    s.blocked.clear()
    for b in (s.nut, s.searB, s.trigB):
        b.cache.clear()


def contact(S, s, A, B):
    """deepest contact of A into B / B into A after the probe; normal points so that it pushes B (world)."""
    ct = S._deepest(A, B)
    if not ct:
        return None
    rx, ry = ct["x"] - B.px, ct["y"] - B.py
    lever = (-1.0 if ct["inB"] else 1.0) * (rx * ct["ny"] - ry * ct["nx"])
    r = math.hypot(rx, ry)
    return {"x": ct["x"], "y": ct["y"], "nx": ct["nx"], "ny": ct["ny"], "inB": ct["inB"], "depth": ct["depth"],
            "lever_mm": lever, "r_mm": r, "push_deg": math.degrees(math.asin(min(1.0, abs(lever) / (r or 1.0))))}


def probe(S, s, p0, body, d):
    """turn one body by d deg from the stuck pose (no constraints) and report what it now overlaps."""
    set_pose(s, p0)
    B = {"nut": s.nut, "sear": s.searB, "trig": s.trigB}[body]
    B.set(B.deg + d)
    out = {}
    for a, b in (("nut", "sear"), ("sear", "trig"), ("nut", "trig")):
        A_, B_ = {"nut": s.nut, "sear": s.searB, "trig": s.trigB}[a], {"nut": s.nut, "sear": s.searB, "trig": s.trigB}[b]
        out[f"{a}->{b}"] = contact(S, s, A_, B_)
    set_pose(s, p0)
    return out


def main():
    mc = sys.argv[1]
    dname = sys.argv[2] if len(sys.argv) > 2 else "l2cad_v-0.52_c2.8_s-14.0"
    rest = float(sys.argv[3]) if len(sys.argv) > 3 else -0.95
    import latch_cad  # noqa: F401
    from px2_twin.sims.latch_contact import sim as S
    log = {}
    orig_release = S._LatchSim.release

    def released(s):
        return bool(s.sx <= s.braceX + 0.3)

    def relax_until(s, n=60, it=40):
        for _ in range(n):
            if released(s):
                break
            s.relax(it)
        return {"released": released(s), **{k: (round(v, 3) if isinstance(v, float) else str(v))
                                             for k, v in pose_of(s).items()}}

    def release(self):
        if log.get("done"):
            return orig_release(self)
        log["done"] = True
        s = self
        p0 = pose_of(s)
        log["stuck_pose"] = {k: (round(v, 4) if isinstance(v, float) else str(v)) for k, v in p0.items()}
        log["pivots_sim"] = {n: [b.px, b.py] for n, b in (("nut", s.nut), ("sear", s.searB), ("trig", s.trigB))}
        log["minPush_deg"] = s.minPush
        log["minPush_st_deg"] = s.minPush_st
        log["limits"] = {n: list(s.limits_of(b)) for n, b in (("nut", s.nut), ("sear", s.searB), ("trig", s.trigB))}
        log["released_at_stuck"] = released(s)
        # 1. probes: the nut opening (+), the sear opening (open sign), the trigger forward (+) and back (-)
        osg = s._sear_open_sign()
        log["sear_open_sign"] = osg
        log["probe"] = {"nut+0.3": probe(S, s, p0, "nut", 0.3), "sear_open0.3": probe(S, s, p0, "sear", 0.3 * osg),
                        "trig+0.3": probe(S, s, p0, "trig", 0.3), "trig-0.3": probe(S, s, p0, "trig", -0.3)}
        # 2. Coulomb nut -> sear with the slip direction: contact found by turning the nut open 0.3 deg
        ct = log["probe"]["nut+0.3"]["nut->sear"]
        if ct:
            n = (ct["nx"], ct["ny"])
            if not ct["inB"]:
                pass
            # make the normal point from the nut into the sear (it pushes the sear): the sear's material lies on
            # the side the nut moves into; use the nut's motion at the contact to pick the sign
            rnx, rny = ct["x"] - s.nut.px, ct["y"] - s.nut.py
            vn = (-rny, rnx)  # nut velocity at the point for +1 rad (nut opening +)
            if vn[0] * n[0] + vn[1] * n[1] < 0:
                n = (-n[0], -n[1])
            rsx, rsy = ct["x"] - s.searB.px, ct["y"] - s.searB.py
            # sear velocity at the point for an opening rotation of w_s rad: w_s * osg * (-rsy, rsx);
            # contact kept closed: (v_nut - v_sear) . n = 0 -> w_s
            vs1 = (-rsy * osg, rsx * osg)
            den = vs1[0] * n[0] + vs1[1] * n[1]
            ws = (vn[0] * n[0] + vn[1] * n[1]) / den if abs(den) > 1e-12 else float("nan")
            slip = (vn[0] - ws * vs1[0], vn[1] - ws * vs1[1])  # nut relative to sear
            t = (-n[1], n[0])
            st = slip[0] * t[0] + slip[1] * t[1]
            res = {"n_nut_to_sear": n, "sear_open_rate_per_nut_rad": ws, "slip_along_t_mm_per_rad": st}
            for mu in (0.30, 0.20, 0.10, 0.05):
                # force on the sear: N n + friction along the nut's slip direction (friction on the sear is dragged
                # with the nut: +sign(st) t)
                sg = 1.0 if st > 0 else -1.0
                f = (n[0] + mu * sg * t[0], n[1] + mu * sg * t[1])
                tq = rsx * f[1] - rsy * f[0]  # about the sear pivot, per newton of normal force
                tq_n = rsx * n[1] - rsy * n[0]
                res[f"mu{mu:.2f}"] = {"torque_open_per_N_mm": tq * osg, "torque_open_normal_only": tq_n * osg,
                                      "cone_half_deg": math.degrees(math.atan(mu))}
            res["radial_to_normal_deg"] = math.degrees(math.acos(min(1.0, abs(rsx * n[0] + rsy * n[1]) / math.hypot(rsx, rsy))))
            log["coulomb_nut_sear"] = res
        # 4. trigger contact in the trigger's local frame
        ct = log["probe"]["sear_open0.3"]["sear->trig"] or log["probe"]["trig+0.3"]["sear->trig"]
        if ct:
            T = s.trigB
            wx, wy = ct["x"] - T.px, ct["y"] - T.py
            lx, ly = wx * T.c + wy * T.s, -wx * T.s + wy * T.c
            pts = T.g.pts
            import numpy as np
            d = np.hypot(pts[:, 0] - lx, pts[:, 1] - ly)
            k = int(np.argmin(d))
            log["trig_contact_local"] = {"local": [lx, ly], "nearest_pt": [float(pts[k, 0]), float(pts[k, 1])],
                                         "nearest_idx": k, "n_pts": int(len(pts)), "dist": float(d[k])}
            S2 = s.searB
            wx, wy = ct["x"] - S2.px, ct["y"] - S2.py
            log["sear_contact_local"] = [wx * S2.c + wy * S2.s, -wx * S2.s + wy * S2.c]
        # 3. experiments, each from the stuck pose
        ex = {}
        mp0, mps0 = s.minPush, s.minPush_st
        for mu in (0.25, 0.20, 0.15, 0.10):
            set_pose(s, p0)
            s.minPush = math.degrees(math.atan(mu))
            ex[f"lock_mu{mu:.2f}"] = relax_until(s)
            s.minPush = mp0
        set_pose(s, p0)
        s.searB.set(p0["sear"] + 1.0 * osg)
        ex["kick_sear_open_1deg"] = relax_until(s)
        set_pose(s, p0)
        s.nut.set(p0["nut"] + 1.0)
        ex["kick_nut_open_1deg"] = relax_until(s)
        for td in (17.3, 15.0, 12.0):
            set_pose(s, p0)
            s.trigB.set(td)
            s.trig_pull_override_deg = td
            r = relax_until(s)
            s.trig_pull_override_deg = None
            ex[f"trigger_held_{td}"] = r
        set_pose(s, p0)
        ex["relax_4000_more"] = relax_until(s, 100, 40)
        set_pose(s, p0)
        s.minPush, s.minPush_st = mp0, mps0
        log["experiments"] = ex
        return orig_release(self)

    S._LatchSim.release = release
    # trace: the twin's lock test on the nut -> sear push after the break (try_turn(nut) -> free(lever, r)): push angle
    # = asin(lever / r) against atan(mu); the smallest one over the release swing is the release margin
    orig_tt, orig_free = S._LatchSim.try_turn, S._LatchSim.free
    log["trace"] = []

    def try_turn(self, B, d, depth=0.0):
        prev = getattr(self, "_tt_nut", False)
        self._tt_nut = (B is self.nut) and d > 0 and self.fired and self.trig_pull_override_deg is None             and not log.get("done")
        try:
            return orig_tt(self, B, d, depth)
        finally:
            self._tt_nut = prev

    def free(self, lever, rx, ry, min_push=None):
        if getattr(self, "_tt_nut", False) and min_push is None and len(log["trace"]) < 50000:
            pa = math.degrees(math.asin(min(1.0, abs(lever) / (math.hypot(rx, ry) or 1.0))))
            log["trace"].append([round(self.nut.deg, 3), round(self.searB.deg, 3), round(self.trigB.deg, 3),
                                 round(pa, 3), round(lever, 3)])
        return orig_free(self, lever, rx, ry, min_push)
    S._LatchSim.try_turn = try_turn
    S._LatchSim.free = free
    B = latch_cad.patch("wide")
    B.RAW = ROOT / "audit_out" / "sear_cad" / "diag"
    n = int(mc[1:])
    load = sys.argv[4] if len(sys.argv) > 4 else "d517_mu030"
    t = [t for t in B.tasks_for(f"fmc:{dname}:{rest}:{n}-{n + 1}:{load}")][0]
    log["task"] = list(t)
    row = B._job(t)
    log.update({k: row.get(k) for k in ("captured", "released", "break_deg", "pull_N")})
    tr = log["trace"]
    if tr:
        k = min(range(len(tr)), key=lambda i: tr[i][3])
        log["release_margin"] = {"n_contacts": len(tr), "min_push_deg": tr[k][3], "at_nut_sear_trig": tr[k][:3],
                                 "lock_deg_mu030": math.degrees(math.atan(0.30)),
                                 "margin_deg": round(tr[k][3] - math.degrees(math.atan(0.30)), 3)}
    out = ROOT / "scratch" / "s5" / f"diag_jam_{mc}_{dname}.json"
    out.write_text(json.dumps(log, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in log.items() if k != "trace"}, default=str)[:6000])


if __name__ == "__main__":
    main()
