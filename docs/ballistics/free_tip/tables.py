"""Fill README.md's tables (between its <!--NAME--> marks) from runs.json and parts.md: python -m docs.ballistics.free_tip.tables"""

from __future__ import annotations

import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = dict(case="E37", gr=190.0, ea=222.5)
META = {"case", "gr", "ea", "kind", "n"}
RESULT = {"v", "KE", "t_exit", "res_mJ", "peaks", "t_Ts", "t_clamp", "s_at_Ts", "E_start_J", "snap", "info", "secs"}
SAY = {"zeta": "string damping zeta", "zeta_wave": "wave damping", "split_ea": "same EA on string and cable", "bearing_mu": "bearing friction",
       "limb_eta": "limb loss factor", "start": "released from the nock, not the nut", "tip": "tip assembly mass x"}


def main() -> None:
    db = list(json.loads((HERE / "runs.json").read_text(encoding="utf-8")).values())

    def get(**k):
        want = BASE | k
        return next((r for r in db if all(r.get(a) == b for a, b in want.items()) and set(r) - RESULT <= META | set(k)), None)

    def cells(p):
        return " | ".join(f"{p[a]:.0f}" for a in ("Tp", "Ts", "pin", "clamp"))

    conv = ["| Pieces per cord | Tp | Ts | Axle | Limb tips | Energy error, mJ |", "|---|---|---|---|---|---|"]
    for n in (1, 4, 6, 8, 12, 16, 24):
        r = get(kind="free", n=n)
        conv.append(f"| {n} | {cells(r['peaks'])} | {r['res_mJ']:.2f} |")
    r = get(kind="free", n=32, dt=0.06)
    if r:
        conv.append(f"| 32 | {cells(r['peaks'])} | {r['res_mJ']:.2f} |")

    ld = ["| Limb E | EA, kN | Bolt, gr | Tp | Ts | Axle | Limb tips | Ts today's model | Ts ratio | Axle ratio |", "|" + "---|" * 10]
    for e in ("E37", "E35"):
        for ea in (222.5, 170.0, 209.0, 250.0):
            for g in (190.0, 250.0, 400.0):
                a, b = (get(case=e, ea=ea, gr=g, kind=k, **({"n": 16} if k == "free" else {})) for k in ("free", "lumped"))
                if a and b:
                    p, q = a["peaks"], b["peaks"]
                    ld.append(f"| {e[1:]} | {ea:g} | {g:.0f} | {cells(p)} | {q['Ts']:.0f} | {p['Ts'] / q['Ts']:.2f} | {p['pin'] / q['pin']:.2f} |")

    se = ["| Change | Tp | Ts | Axle | Limb tips |", "|---|---|---|---|---|", f"| none | {cells(get(kind='free', n=16)['peaks'])} |"]
    for r in db:
        x = {k: v for k, v in r.items() if k in SAY}
        if r["kind"] == "free" and r["n"] == 16 and x and r["case"] == "E37" and r["gr"] == 190.0:
            name = ", ".join(SAY[k] + ("" if k in ("start", "split_ea") else f" {v:g}") for k, v in x.items())
            se.append(f"| {name}{'' if r['ea'] == 222.5 else f', EA {r['ea']:g}'} | {cells(r['peaks'])} |")

    t = (HERE / "README.md").read_text(encoding="utf-8")
    parts = (HERE / "parts.md").read_text(encoding="utf-8").split("\n\n", 1)[1].strip()
    for k, v in (("CONV", "\n".join(conv)), ("LOADS", "\n".join(ld)), ("SENS", "\n".join(se)), ("PARTS", parts)):
        block = f"<!--{k}-->\n{v}\n<!--/{k}-->"
        t = t.replace(f"@{k}@", block)
        t = re.sub(rf"<!--{k}-->.*?<!--/{k}-->", lambda _: block, t, flags=re.S)
    (HERE / "README.md").write_text(t, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
