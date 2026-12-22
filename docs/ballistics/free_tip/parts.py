"""SHOT-FREE-TIP step 4: every shot-loaded part's u at the free-tip loads, beside today's.

    python -m docs.ballistics.free_tip.parts        writes parts.json and parts.md from runs.json

Nothing is re-solved: each part's stress today (its own FE or hand check, named in the row) is scaled with the load that
drives it, as `docs/dryfire/rejudge/rejudge.py` does. Loads per side, N; stress MPa. "At target" is the driving load at which
the part reaches u 0.85 (the cam: margin 1.3, u 0.769).

The knob lip is clamp-dominated: its stress is read from AS-SIZE-FE's table at the worst clamp of 4.17-5.83 kN and judged
whole on the fatigue limit, which is on the safe side (most of it is steady clamp stress).

The two Tensioner M4x12 (one per riser half) carry the cable pull 0.7533 Ts each, plus their share of the riser half's twist
(LOADPATH_CHECK item 1). Share: an elastic screw group of equal shear springs, no friction and no help from the 45 deg ribs,
both forces added as if parallel: an upper bound by hand, `assumed`.
"""

from __future__ import annotations

import json
from pathlib import Path

from docs.dryfire.rejudge.rejudge import AS4, CLAMP, DX, GRADES, LIP_TS, SF, W3, lip, screw

HERE = Path(__file__).resolve().parent
TARGET, CAM = 0.85, 1.0 / 1.3
TWIST = 77.0 + 10.0  # N m per half at the shot's stop: limb roots 77, Tensioner pull 4-10 (LOADPATH_CHECK, assumed)
# screw axes x, y (docs/cad/CAD-GND/after_Load.json): four M4x18 per half, and the Tensioner's M4x12
M18 = [(-292.444, 13.45), (-284.444, 4.45), (-269.444, 4.45), (-262.444, 13.45)]
M12 = (-241.644, 5.2)
FAT_THREAD = 256.0  # +- MPa, rolled 12.9 thread at 25 000 cycles (LOADPATH item 4, assumed)


def twist_share(inner_only: bool = False) -> float:
    """Shear on the M4x12, N, from TWIST on an elastic group of equal screws."""
    pts = (M18[1:3] if inner_only else M18) + [M12]
    cx, cy = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
    r2 = [(x - cx) ** 2 + (y - cy) ** 2 for x, y in pts]
    return TWIST * 1e3 * r2[-1] ** 0.5 / sum(r2)


def knob_lip(ts: float) -> float:
    """Worst clamp of the band; below the table's last clamp / Ts ratio the load is held at the table's end (safe side)."""
    return max(lip(max(ts, c / (8000.0 / LIP_TS) * 1.0001), c) for c in CLAMP)


def m12(ts: float, inner: bool = False) -> float:
    return (DX * ts + twist_share(inner)) / (0.577 * GRADES["12.9"] * AS4)


# part, spot, driving load, u(load), target, label, source
def rows(cam_k) -> list[tuple]:
    return [
        ("Cam, today's CAD", "worst spot", "cam", lambda k: 1.023 * k / cam_k, CAM, "simulated", "docs/cam_stronger/fe_balanced.json"),
        ("Cam, stronger shape s13", "worst spot", "cam", lambda k: 0.761 * k / cam_k, CAM, "simulated", "docs/cam_stronger/fe_balanced.json"),
        ("Cable knob", "lip, worst clamp", "Ts", lambda t: knob_lip(t) / SF, TARGET, "simulated, clamp assumed", "docs/as_size_fe/report.json"),
        ("Cable knob", "groove", "Ts", lambda t: 46.73e-3 * t / SF, TARGET, "simulated", "docs/handoffs/FE-KNOB.md"),
        ("Knob screw M6x20 12.9", "one shot, on yield", "Ts", lambda t: max(screw(t, c) for c in CLAMP) / GRADES["12.9"], TARGET, "assumed (hand, upper bound)", "docs/dryfire/rejudge/rejudge.py"),
        ("Knob screw M6x20 12.9", "fatigue, bending", "Ts", lambda t: 0.5 * t * 3.5 / W3 / FAT_THREAD, TARGET, "assumed (hand, upper bound)", "docs/reviews/LOADPATH_2026-12-22.md item 4"),
        ("Tensioner", "knob slot edge", "Ts", lambda t: 169.3 * t / 1348.7 / SF, TARGET, "simulated", "docs/dryfire/rejudge/rejudge.py"),
        ("Tensioner", "rear corner R3", "Ts", lambda t: 114.5e-3 * t / SF, TARGET, "simulated", "docs/tens_resolve/corner/final.json"),
        ("Limb clamp", "axle bore end", "pin", lambda p: 189.4 * p / 1985.0 / SF, TARGET, "simulated", "docs/dryfire/rejudge/rejudge.py"),
        ("Limb clamp", "wall beside the limb slot", "pin", lambda p: 157.0 * p / 1985.0 / SF, TARGET, "simulated", "docs/dryfire/rejudge/rejudge.py"),
        ("Axle pin 6x25", "bending, on yield", "pin", lambda p: 0.1532706 * p / 1300.0, TARGET, "assumed (hand)", "docs/as_size/hand_checks.json"),
        ("Bearing HK0608 (Koyo, his choice)", "static rating 1950 N", "pin", lambda p: p / 1950.0, TARGET, "simulated load, maker's rating", "docs/reviews/CAM_BEARING_2026-12-14.md"),
        ("Bearing HK0608 (SKF, not the chosen make)", "static rating 1730 N", "pin", lambda p: p / 1730.0, TARGET, "simulated load, maker's rating", "docs/reviews/CAM_BEARING_2026-12-14.md"),
        ("Tensioner M4x12 12.9", "shear, cable pull only", "Ts", lambda t: DX * t / (0.577 * GRADES["12.9"] * AS4), TARGET, "assumed (hand)", "docs/dryfire/rejudge/rejudge.py"),
        ("Tensioner M4x12 12.9", "with twist, 4 M4x18 per half", "Ts", m12, TARGET, "assumed (hand, upper bound)", "docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1"),
        ("Tensioner M4x12 12.9", "with twist, inner 2 M4x18 only", "Ts", lambda t: m12(t, True), TARGET, "assumed (hand, upper bound)", "docs/reviews/LOADPATH_CHECK_2026-12-22.md item 1"),
    ]


def load_at(f, target: float) -> float | None:
    lo, hi = 0.0, 20000.0
    if f(1e-6) >= target:
        return None
    for _ in range(60):
        m = 0.5 * (lo + hi)
        try:
            ok = f(m) < target
        except ValueError:  # past the knob table
            ok = False
        lo, hi = (m, hi) if ok else (lo, m)
    return lo


def loads() -> dict:
    db = list(json.loads((HERE / "runs.json").read_text(encoding="utf-8")).values())

    def pick(**k):
        base = dict(case="E37", gr=190.0, ea=222.5) | k
        return [r for r in db if all(r.get(a) == b for a, b in base.items())]

    plain = {"n_limb", "dt", "n_cable", "start", "tip", "zeta", "zeta_wave", "split_ea", "bearing_mu", "limb_eta"}
    today = pick(kind="lumped")[0]["peaks"] if "arc" not in pick(kind="lumped")[0] else next(r for r in pick(kind="lumped") if "arc" not in r)["peaks"]
    new = max((r for r in pick(kind="free") if not plain & set(r)), key=lambda r: r["n"])
    conv = next(r for r in pick(kind="free", n=16) if not plain & set(r))
    # the range: every 190 gr run of 16 pieces and up, cord EA 170-250, limb E 35-37, damping 0.025-0.1, friction, tip
    # mass, EA and damping together. No string damping at all (zeta 0) is a bound no cord reaches: kept apart.
    rng = [r for r in db if r["kind"] == "free" and r["gr"] == 190.0 and r["case"] != "pick" and r["n"] >= 16 and r.get("zeta") != 0.0]
    k = ("Tp", "Ts", "pin", "clamp")
    return dict(today={a: today[a] for a in k}, n16={a: conv["peaks"][a] for a in k}, finest={a: new["peaks"][a] for a in k},
                finest_n=new["n"], low={a: min(r["peaks"][a] for r in rng) for a in k},
                top={a: max(r["peaks"][a] for r in rng) for a in k}, runs_in_range=len(rng),
                undamped={a: next(r for r in pick(kind="free", n=16, zeta=0.0))["peaks"][a] for a in k})


def main() -> None:
    L = loads()
    cam = lambda p: max(p["Ts"] / 1403.998, p["Tp"] / 652.001)  # noqa: E731
    k0 = cam(L["today"])
    out = []
    for part, spot, key, f, tgt, lab, src in rows(k0):
        x = {c: (cam(L[c]) if key == "cam" else L[c][key]) for c in ("today", "n16", "top")}
        u = {c: round(f(v), 3) for c, v in x.items()}
        at = load_at(f, tgt)
        size = None if at is None else round(at * 1403.998 if key == "cam" else at)
        out.append(dict(part=part, spot=spot, load="Ts" if key == "cam" else key, u_today=u["today"], u=u["n16"], u_top=u["top"],
                        target_u=round(tgt, 3), load_at_target_N=size, passes=u["n16"] <= tgt, passes_top=u["top"] <= tgt, label=lab, source=src))
    res = dict(note="written by parts.py; per side, N", loads_N=L, twist_Nm_per_half=TWIST,
               m4x12_twist_share_N=dict(four=round(twist_share()), inner_two=round(twist_share(True))), rows=out)
    (HERE / "parts.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    md = ["| Part | Spot | Load | u today | u, free tip | u, top of range | Target u | Load at target, N | Passes | Label | Source |",
          "|" + "---|" * 11]
    for r in out:
        ps = "yes" if r["passes_top"] else "at the value, not at the top" if r["passes"] else "**no**"
        md.append(f"| {r['part']} | {r['spot']} | {r['load']} | {r['u_today']:.2f} | **{r['u']:.2f}** | {r['u_top']:.2f} | {r['target_u']:.2f} | "
                  f"{r['load_at_target_N']} | {ps} | {r['label']} | {r['source']} |")
    (HERE / "parts.md").write_text("Written by `parts.py`.\n\n" + "\n".join(md) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: res[k] for k in ("loads_N", "m4x12_twist_share_N")}, indent=1))
    print("\n".join(x[:170] for x in md))


if __name__ == "__main__":
    main()
