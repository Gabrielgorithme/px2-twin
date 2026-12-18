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
              "held": str(getattr(self, "held", None)), "latched": str(getattr(self, "latched", None))}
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
    B = latch_cad.patch("wide")
    B.RAW = ROOT / "audit_out" / "sear_cad" / "diag"
    n = int(mc[1:])
    t = [t for t in B.tasks_for(f"fmc:{dname}:{rest}:{n}-{n + 1}:d517_mu030")][0]
    log["task"] = list(t)
    row = B._job(t)
    log.update({k: row.get(k) for k in ("captured", "released", "break_deg", "pull_N", "max_interf_mm", "interf_what")})
    out = ROOT / "scratch" / "s5" / f"diag_release_{mc}_{dname}.json"
    out.write_text(json.dumps(log, indent=1, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(log, default=str)[:2000])


if __name__ == "__main__":
    main()
