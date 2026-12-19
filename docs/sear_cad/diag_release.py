"""Diagnose released=False at v -0.52 / -0.95, d517 mu0.30 (draws 96, 154): where does the string stop after the
break, and does more relaxation release it (a relax-budget artefact) or is it held (a real hang-up)?
Usage: python docs/sear_cad/diag_release.py <mc> [design] [rest]   -> scratch/s5/diag_release_<mc>_<design>.json
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "docs" / "sear_cad", ROOT / "docs" / "sear_bush", ROOT / "docs" / "trig_hold",
          ROOT / "docs" / "trig_stops2", ROOT / "docs" / "trig_stops", ROOT / "docs" / "trigger_hw"):
    sys.path.insert(0, str(p))


def main():
    mc = sys.argv[1]
    dname = sys.argv[2] if len(sys.argv) > 2 else "l2cad_v-0.52_c2.8_s-14.0"
    rest = float(sys.argv[3]) if len(sys.argv) > 3 else -0.95
    import latch_cad  # noqa: F401  (sets bush_twin's RAW / comp as the batch does)
    from px2_twin.sims.latch_contact import sim as S
    log = {"release_calls": []}
    orig_release = S._LatchSim.release

    def release(self):
        st = {"sx": float(self.sx), "sy": float(self.sy), "braceX": float(self.braceX), "holder": str(self.holder),
              "held": str(getattr(self, "held", None)), "latched": str(getattr(self, "latched", None)),
              "nut_deg": float(self.nut.deg), "sear_deg": float(self.searB.deg) if self.searB else None,
              "trig_deg": float(self.trigB.deg) if self.trigB else None, "pull": float(getattr(self, "pull", 0.0))}
        # which bodies touch the sear and the nut at the stuck pose (world polygons, shapely distances, mm)
        from shapely.geometry import Polygon as _P
        import math as _m

        def world(b, ring):
            c, s_ = _m.cos(b.deg * _m.pi / 180), _m.sin(b.deg * _m.pi / 180)
            return _P([(b.px + c * x - s_ * y, b.py + s_ * x + c * y) for x, y in ring]).buffer(0)
        bodies = {k: v for k, v in vars(self).items() if isinstance(v, S._Body)}
        polys = {}
        for k, b in bodies.items():
            for i, ring in enumerate(b.g.rings):
                polys[f"{k}[{i}]"] = world(b, ring)
            for o, (g, _r) in b.alt.items():
                for i, ring in enumerate(g.rings):
                    polys[f"{k}~{o}[{i}]"] = world(b, ring)
        near = {}
        for a in polys:
            for b_ in polys:
                if a < b_ and a.split("[")[0].split("~")[0] != b_.split("[")[0].split("~")[0]:
                    d = polys[a].distance(polys[b_])
                    if d < 0.05:
                        from shapely.ops import nearest_points
                        ov = polys[a].intersection(polys[b_])
                        pt = ov.centroid if not ov.is_empty else nearest_points(polys[a], polys[b_])[0]
                        near[f"{a}|{b_}"] = {"d": round(d, 4), "overlap_mm2": round(ov.area, 4),
                                             "at_sim_frame": [round(pt.x, 3), round(pt.y, 3)]}
        st["bodies"] = list(bodies)
        st["near_pairs_lt_0.05mm"] = near
        # extra relaxation: does the string reach the brace with more iterations?
        extra = []
        for k in range(40):
            self.relax(40)
            extra.append(round(float(self.sx), 3))
            if self.sx <= self.braceX + 0.3:
                break
        st["extra_relax_sx"] = extra
        st["released_with_extra"] = bool(self.sx <= self.braceX + 0.3)
        log["release_calls"].append(st)
        return orig_release(self)

    S._LatchSim.release = release
    orig_snap = S._LatchSim._snapshot_frame
    log["fire"] = []

    def snap(self, phase, *a, **k):
        if phase in ("fire", "trigger_pull") and len(log["fire"]) < 400:
            log["fire"].append([phase, round(float(self.sx), 3), round(float(self.nut.deg), 3),
                                round(float(self.searB.deg), 3) if self.searB else None,
                                round(float(self.trigB.deg), 3) if self.trigB else None, str(self.holder)])
        return orig_snap(self, phase, *a, **k)
    S._LatchSim._snapshot_frame = snap
    B = latch_cad.patch("wide")
    B.RAW = ROOT / "audit_out" / "sear_cad" / "diag"
    n = int(mc[1:])
    t = [t for t in B.tasks_for(f"fmc:{dname}:{rest}:{n}-{n + 1}:d517_mu030")][0]
    log["task"] = list(t)
    row = B._job(t)
    log.update({k: row.get(k) for k in ("captured", "released", "break_deg", "pull_N", "max_interf_mm", "interf_what")})
    out = ROOT / "scratch" / "s5" / f"diag_release_{mc}_{dname}.json"
    log["fire_first_last"] = log["fire"][:3] + log["fire"][-8:]
    out.write_text(json.dumps(log, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in log.items() if k != "fire"}, default=str)[:3000])


if __name__ == "__main__":
    main()
