"""DRYFIRE-COUNT step 6 and 7: the answer table (answer.json, answer.md) and the phone picture, from life.json and others.json.

    python -m docs.dryfire.count.answer
crack low / likely / high: low = high-corner load, worst curve, pessimistic sign, scatter 5.8 taken off; likely = likely load, middle curve
(cam: von Mises taken as tension); high = likely load (cam: the direction that is really pulled, middle curve; others: best curve, cut at 100 000).
replace: the same life with the scatter taken off (a precaution, before a crack is likely)."""
from __future__ import annotations

import json

from docs.dryfire.count.life import HERE, load

CAP = 100_000


def r(x):
    x = min(float(x), CAP)
    return 0 if x < 1 else int(float(f"{x:.2g}")) if x >= 10 else round(x, 1)


def rows() -> list[dict]:
    L, O = load("life.json"), load("others.json")
    likely, high = "dry fire, likely", "dry fire, high corner"
    neck = [v for k, v in L["cam"].items() if "neck" in k or "string peak" in k]
    foot = [v for k, v in L["cam"].items() if "foot" in k]
    w = lambda S, k, q: min(s[k][q] for s in S)  # noqa: E731
    out = []

    def add(part, mark, rep, crack, label, plain, first=None):
        out.append(dict(part=part, first_mark=mark, replace=[r(x) for x in rep], crack=[r(x) for x in crack], label=label, plain=plain))

    for nm, S in (("Cam, string post neck", neck), ("Cam, feet by the cable groove", foot)):
        add(nm, "1st", (w(S, high + " | signed", "worst_curve_safe"), w(S, likely + " | signed", "worst_curve_safe"), w(S, likely + " | plane", "worst_curve_safe")),
            (w(S, high + " | signed", "worst_curve_safe"), w(S, likely + " | signed", "middle"), w(S, likely + " | plane", "middle")),
            "simulated, sourced curves", "Cams" if S is neck else None)
    P = L["parts"]
    for nm, keys, mark, plain in (("Limb clamps (slot face, cap's bore mouth; dent by the axle)", [k for k in P if k.startswith("Limb clamp")], "1st", "Limb clamps"),
                                  ("Cable mount and knob, new shape w13", [k for k in P if "w13" in k], "none expected", "Cable mount, new shape"),
                                  ("Riser", ["Riser, window end"], "none expected", "Riser"), ("Rear limb holders", ["Rear limb holder (6061), inner corner"], "unknown (joint slips)", "Rear limb holders (joint unsure)")):
        g = lambda run, q: min(P[k][run][q] for k in keys)  # noqa: E731,B023
        add(nm, mark, (g(high, "worst_curve_safe"), g(likely, "worst_curve_safe"), g(likely, "worst_curve")), (g(high, "worst_curve_safe"), g(likely, "middle"), g(likely, "best_curve")),
            "UNCERTAIN: glued model (u 0.83); the real joint slips, about 2100 N of friction (assumed) against 3920 N. HOLDER-SLIP settles it" if "joint" in plain
            else "estimate from existing solves, sourced curves", plain)
    out.append(dict(part="Rear limb holders' three M4", first_mark="unknown (joint slips)", replace=[None] * 3, crack=[None] * 3,
                    label="UNCERTAIN: the glued model puts no load on their shanks, so no count can be read from it. HOLDER-SLIP settles it", plain=None))
    a = O["axle"]
    add("Cam axles, ASP23", "none expected", [a[k]["dry_fires"] / 5 for k in ("low", "likely", "high")], (a["low"]["dry_fires"], a["likely"]["dry_fires"], 5 * a["high"]["dry_fires"]),
        "estimate, a sister steel's curve", "Cam axles")
    s = O["screws"]
    m8, m4 = (v["dry_fires"] for v in s.values())
    add("Shoulder screw M8 12.9 (w13)", "none expected", (m8 / 25, m8 / 5, m8), (m8 / 5, m8, 5 * m8), "estimate, VDI 2230", None)
    add("Cable mount screws M4", "none expected", (m4 / 25, m4 / 5, m4), (m4 / 5, m4, 5 * m4), "estimate, VDI 2230, stress assumed", "Cable mount screws")
    add("Limbs", "none expected", (1e3, 1e4, CAP), (1e4, CAP, CAP), "assumed: 0.147 % reversed strain (BAL-04, older load) of 0.78 %, 10 % less strength per tenfold cycles; not solved here", "Limbs (a guess)")
    c = O["cable"]
    k = "dry fires to a break, by real strength N"
    q = lambda run, S: O["cable"][run][k][S]  # noqa: E731
    out.append(dict(part="Cable", first_mark="unknown", replace=[1, 1, 1], crack=[0, r(q("likely 5050 N", "5940")), r(q("low 4740 N, EA 272", "7200"))],
                    by_strength_N={x: {n: r(c[n][k][x]) for n in ("low 4740 N, EA 272", "likely 5050 N", "high 5350 N")} for x in c["likely 5050 N"][k]},
                    label="strength assumed; rope curve measured on another rope. Not one number: read by_strength_N", plain="Cable (strength unknown)"))
    st = O["string"]
    out.append(dict(part="String", first_mark="unknown", replace=[1, 1, 1], crack=[0, r(st["likely 5050 N"][k]["4000"]), r(st["likely 5050 N, first swing only"][k]["4660"])],
                    by_strength_N={x: {n: r(st[n][k][x]) for n in st if n != "normal shot"} for x in st["likely 5050 N"][k]}, label="as the cable; highest pull 3130 N, nine in ten dry fires stay under 3100 N (docs/dryfire/swing)", plain="String (strength unknown)"))
    out.append(dict(part="Cam needle bearings", first_mark="1st", replace=[1, 5, 20], crack=[None] * 3, label=f"assumed; {O['bearing']['load_over_static_rating']} x its static rating, dent about {O['bearing']['dent_um_one_fire']} um; no data on cracking",
                    plain="Cam bearings, rough running (a guess)"))
    return out


def picture(R: list[dict]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    B = [x for x in R if x["plain"]]
    span = lambda x: x["replace"] if x["crack"][0] is None else x["crack"]  # noqa: E731
    B.sort(key=lambda x: (x["part"] != "Cable", x["part"] != "String", span(x)[1], span(x)[0]), reverse=True)
    fig, ax = plt.subplots(figsize=(8, 9.4), dpi=150, facecolor="white")
    for i, x in enumerate(B):
        lo, mid, hi = (max(v, 0.6) for v in span(x))
        guess = "unknown" in x["plain"] or "guess" in x["plain"] or "unsure" in x["plain"]
        ax.barh(i, hi - lo, left=lo, height=0.4, color="#f1b27a" if guess else "#8fb3d9", hatch="//" if guess else None, edgecolor="white", linewidth=0)
        if "unknown" not in x["plain"]:
            ax.plot([mid], [i], "o", ms=11, color="#1d232b")
        ax.text(0.6, i + 0.27, x["plain"], fontsize=15, color="#1d232b", va="bottom")
    ax.set_xscale("log")
    ax.set_xlim(0.55, 130_000)
    ax.set_ylim(-0.6, len(B) - 0.2)
    ax.set_yticks([])
    ax.set_xticks([1, 10, 100, 1000, 10_000, 100_000], ["1", "10", "100", "1 000", "10 000", "100 000+"], fontsize=14)
    ax.minorticks_off()
    ax.grid(axis="x", color="#dfe3e8")
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.text(0.05, 0.965, "The cable could break at the first dry fire", fontsize=21, weight="bold", color="#b3390b", va="center")
    fig.text(0.05, 0.93, "How many dry fires until each part breaks, cracks or wears out", fontsize=15, color="#444", va="center")
    fig.text(0.05, 0.02, "Bar: lowest to highest. Dot: best estimate. Striped: we don't know enough.\nCalculated, never tested. A dry fire can always break the bow.", fontsize=13, color="#444")
    fig.subplots_adjust(left=0.05, right=0.96, top=0.905, bottom=0.125)
    fig.savefig(HERE.parents[2] / "docs" / "cards" / "DRYFIRE-COUNT_parts.png")


def main() -> None:
    R = rows()
    (HERE / "answer.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
    f = lambda v: "no data" if v[0] is None else " / ".join(f"{x:,}".replace(",", " ") + ("+" if x == CAP else "") for x in v)  # noqa: E731
    t = ["Written by `answer.py`. Dry fires, low / likely / high; 0 = the first one can do it.", "", "| Part | First permanent mark | Replace | Crack or break | Label |", "|---|---|---|---|---|"]
    t += [f"| {x['part']} | {x['first_mark']} | {f(x['replace'])} | {f(x['crack'])} | {x['label']} |" for x in R]
    (HERE / "answer.md").write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(t))
    picture(R)


if __name__ == "__main__":
    main()
