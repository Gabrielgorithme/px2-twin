"""HOLDER-THREAD: HOLDER-CAD's holder, riser, pin and screws solved again at other screw preloads (the two ends the torque leaves).

    python -m docs.dryfire.holder_thread.holder_ends <load>:<preload N>:<hw>R<rim> ...      -> holder_ends.json
load dry | shot (the shot is also let off again, 2 % left on); hw, rim as in docs/dryfire/holder_cad/run.py. Pin stock_h7 (real H7/m6 fit).
<load>:<preload>:<hw>R<rim>:free -> no friction under the screw heads: the screws carry no side force at all, the pin and the joint take everything. The limit
case of a real thread. :mu50 -> friction 0.050 there, which lets a screw at 3 kN carry 150 N at most: about what the real thread takes. A real thread gives and lets go most of the side force the glued thread took (thread.json, *_H cases).
Only the shank shrink changes: ALPHA 0.004 gave 3100 N at the rear screw in holder_cad/results.json (not the nominal 3500), so it is scaled on that.
Loads simulated; friction 0.1, preload and yield curves assumed; results simulated."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from docs.dryfire.holder import model as M
from docs.dryfire.holder import run as R
from docs.dryfire.holder_cad import run as C
from docs.dryfire.holder_share import model as S
from docs.dryfire.holder_share import run as SR

HERE = Path(__file__).resolve().parent
OUT = HERE / "holder_ends.json"


def main():
    sha = hashlib.sha256(C.STEP.read_bytes()).hexdigest()[:12]
    pin = "stock_h7"
    S.use = lambda kind, pin=pin: C.use(kind, pin)
    for a in sys.argv[1:]:
        load, N, size, *soft = a.split(":")
        hw, _, rim = size.partition("R")
        lc = M.FT.holder_load(R.LOADS[load])
        c, sg = S.case("m8l", (0.0,), 0.1, lc["axial_N"], lc["rear_N"], int(hw.rstrip("L")) / 100, "HT_" + a.replace(":", "_"), light=hw.endswith("L"), rim=int(rim) / 100)
        if soft:
            for i in (2, 4):                                          # head on holder: front, rear (the others: joint, lip, the two shanks in their holes, pin)
                assert c["contacts"][i]["slave"]["plane"][0] == "y", c["contacts"][i]
                c["contacts"][i]["mu"] = 0.0 if soft == ["free"] else int(soft[0][2:]) / 1000
        c["geometry"] = {"py": "docs.dryfire.holder_cad.run:build", "args": {"gaps": list(sg), "pin": pin, "sha": sha}}
        d, inp, mesh = M.solve(c, 0.1, M.ALPHA * float(N) / 3100, mats=[M.AL6061, M.AL7075] + [M.STEEL] * 7,
                               balls=[dict(at=[M.SCREWS["rear"] - M.R_HOLE, M.SEATS["rear"], 0.1], r=0.2, h=int(rim) / 100)], steps=(1.0,) if load == "dry" else (1.0, 0.02))
        r = SR.read(d, inp, mesh, "m8l", sg, (0.0,))
        r["holder_step"] = sha
        out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        out[a] = r
        OUT.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")) + "\n", encoding="utf-8", newline="\n")
        for st, f in r["steps"].items():
            print("DONE", a, d.name, st, {n: (round(v["shear_N"]), round(v["tension_N"]), round(v["bend_Nmm"]), round(v["u_129"], 2)) for n, v in f["screws"].items()},
                  [(v["at"], round(v["MPa"]), round(v["strain_pct"], 3)) for v in f["holder_scan"][:5]], [(v["at"], round(v["MPa"])) for v in f["riser_scan"][:4]], flush=True)


if __name__ == "__main__":
    main()
