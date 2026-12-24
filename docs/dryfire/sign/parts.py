"""DRYFIRE-SIGN: every loaded part in one dry fire, on the shapes in his CAD (12-23), old load against new.

Columns: old (cable 3481 N) | corrected (3585) | stiff end of the cord's spread (EA 340 kN, 3760) | limb tip and cam free
(about 4900 N in the cable). No solve here except the elastic-plastic ones of cam_ep.json and clamp_ep.json, quoted apart:
u = recorded stress x load ratio / limit. That is exact for a linear solve at fixed cord directions; for contact spots it is an
estimate. The knob lip is split into its screw-clamp part (constant) and its cable part, both from the linear solve.
  python -m docs.dryfire.sign.parts   -> parts.json, parts.md
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
load = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731

E37 = load("docs/dryfire/ea_load/ea_load.json")["today"]["E37"]["rows"]
OLD = dict(Tp=1712.2, Ts=3481.1, pin=4534.5, clamp=3752.9)
NEW, TOP = (E37[k]["dt 0.25 us"]["peak"] for k in ("272 x factor", "272 x factor high"))
FREE = dict(Tp=2227.0, Ts=4899.0, pin=4716.0, clamp=4120.0)       # free_tip runs in sign.json: the largest of each over the string divisions; not at one instant
COL = {"old": OLD, "new": NEW, "top": TOP, "free": FREE}
# the saved cam and CAM-TRACKS' cam have their own, slightly lower loads (sign.json, cams); the top and free columns by the same ratio
CAMS = {"d13": dict(old=(1705.6, 3434.2), new=(1762.0, 3541.0), free=(2268.0, 4865.0)), "t5": dict(old=(1705.0, 3420.7), new=(1762.0, 3525.0), free=(2268.0, 4863.0))}
for c in CAMS.values():
    c["top"] = tuple(v * TOP[k] / NEW[k] for v, k in zip(c["new"], ("Tp", "Ts")))
SY = 460.0


def knob(law, ts):
    c = load("docs/dryfire/gains/knob.json")["L2 d0.4 rh5.88"]["cases"]
    a, b = (c[f"dry 3481 | {law} | preload {p} kN"]["MPa"] for p in ("4.167", "5.833"))
    k = (b - a) / (5.833 - 4.167)
    return k * 5.833 + (b - k * 5.833) * ts / 3481.1


# part, spot, stress MPa (or N) at the old load, load, limit, how the number was got
LIN, CON = "linear solve, scaled", "contact solve, scaled: estimate"
ROWS = [
    ("Cam, saved (d13)", "string post neck", 463.1, ("d13", 0), SY, LIN),
    ("Cam, saved (d13)", "round by the cable groove", 414.3, ("d13", 1), SY, LIN),
    ("Cam, CAM-TRACKS (t5)", "hub foot", 416.2, ("t5", 1), SY, LIN),
    ("Cam, CAM-TRACKS (t5)", "string post neck", 413.9, ("t5", 0), SY, LIN),
    ("Cam, CAM-TRACKS (t5)", "foot by the cable boss", 400.4, ("t5", 1), SY, LIN),
    ("Cable knob", "lip, rope wrap", lambda L: knob("eye", L["Ts"]), "Ts", SY, "linear solve, clamp part constant"),
    ("Cable knob", "lip, cos law (upper band)", lambda L: knob("eye_cos", L["Ts"]), "Ts", SY, "linear solve, clamp part constant; not converged"),
    ("Limb clamp", "wall by the limb slot", 437.0, "pin", SY, CON),
    ("Limb clamp", "slot face over the bore", 504.0, "pin", SY, CON + "; see clamp_ep.json"),
    ("Tensioner", "knob slot edge", 407.0, "Ts", SY, CON),
    ("Tensioner", "rear corner", 366.0, "Ts", SY, LIN),
    ("Rear limb holder", "inner corner", 218.0, "clamp", 276.0, LIN),
    ("Riser", "window end", 344.0, "clamp", SY, LIN),
    ("Cam axle", "bending, ASP23", 1696.2, "pin", 3150.0, CON),
    ("Knob screw, 12.9", "bends through (1 / factor)", None, "Ts", 1.0, "hand, assumed"),
    ("Tensioner screws, M4", "shear", 0.471, "Ts", 1.0, "hand, assumed"),
    ("Cable", "at the knob eye, on 4777 N", 3481.1, "Ts", 4777.0, "assumed strength (STR-SIZE)"),
    ("Cable", "on 7200 N", 3481.1, "Ts", 7200.0, "assumed strength"),
    ("String", "at the cam post, on 3091 N", 1712.2, "Tp", 3091.0, "assumed strength (STR-SIZE)"),
]


def main():
    from docs.dryfire.rejudge.rejudge import collapse
    out = []
    for part, spot, s, drv, lim, how in ROWS:
        u = {}
        for c, L in COL.items():
            if part.startswith("Knob screw"):
                u[c] = 1 / collapse(6250.0, L["Ts"], 1100.0)
            elif callable(s):
                u[c] = s(L) / lim
            elif isinstance(drv, tuple):
                u[c] = s * CAMS[drv[0]][c][drv[1]] / CAMS[drv[0]]["old"][drv[1]] / lim
            else:
                u[c] = s * L[drv] / OLD[drv] / lim
        out.append(dict(part=part, spot=spot, limit=lim, how=how, u={c: round(v, 2) for c, v in u.items()}))
    ep = {k: load(f"docs/dryfire/sign/{k}.json") for k in ("cam_ep", "clamp_ep") if (HERE / f"{k}.json").exists()}
    (HERE / "parts.json").write_text(json.dumps(dict(note=__doc__, loads_N=COL, own_cam_loads_N=CAMS, rows=out), indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["Written by `parts.py`. u in one dry fire; over 1 = yields (cords: breaks). Simulated on assumed inputs.", "",
          "| Part | Spot | Old 3481 N | **New 3585 N** | Stiff cord 3760 N | Free tip 4900 N | How |", "|---|---|---|---|---|---|---|"]
    md += [f"| {r['part']} | {r['spot']} | {r['u']['old']:.2f} | **{r['u']['new']:.2f}** | {r['u']['top']:.2f} | {r['u']['free']:.2f} | {r['how']} |" for r in out]
    (HERE / "parts.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(md)); print({k: list(v) for k, v in ep.items()})


if __name__ == "__main__":
    main()
