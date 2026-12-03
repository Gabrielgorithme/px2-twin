"""TRIG-03 option A: candidate specs, the latch audit on them, and a render of the nut catch blade (frame B, to scale).

Writes (generated, do not edit by hand):
  docs/trigger_v3/trigger_v31_nut_optA_spec.json, ..._optA2_spec.json, ..._optA4_spec.json : trigger_v3_candidate +
      the parameter files trig03_optA_params.json (s_in 2.88, as decided), trig03_optA2_params.json (s_in 3.2,
      shoulder 1.0 from the catch edge) and trig03_optA4_params.json (chosen in rework 2: s_in 3.4, shoulder 2.2 from
      the catch edge, inboard of the contact path). Usable as latch.profile_spec_file. Not released; TRIG-10 releases.
  docs/trigger_v3/trig03_optA_nut.png : nut catch zone, as released vs A4, plus the inboard end, the shoulder and the
      catch edge close up.
  docs/trigger_v3/trig03_optA6_nut.png, trig03_optA7_nut.png, trig03_optA7n_nut.png : A6 / A7 (rework 5) / A7n (rework 6) (rework 4: ground insert, 7075 reliefs): overview, the shoulder drawn
      seated and with the insert lifted by the heel bond line 0.02 and 0.08, the inboard end and the catch edge.
      (trigger_v31_nut_optA6_spec.json is written with the others.)
  audit_out/trig03_optA*/ : tools.latch_audit report and contact render on each spec (--tool-r 1.0, edge break 0.1).

    python docs/trigger_v3/trig03_optA_spec_and_render.py [variant ...]   (latch audit on the named variants only;
                                                                          all specs and renders are always written)
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
VARIANTS = {"optA": "trig03_optA_params.json", "optA2": "trig03_optA2_params.json", "optA4": "trig03_optA4_params.json",
            "optA6": "trig03_optA6_params.json", "optA7": "trig03_optA7_params.json",
            "optA7n": "trig03_optA7n_params.json"}


def specs():
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))
    out = {}
    for k, f in VARIANTS.items():
        over = json.loads((HERE / f).read_text(encoding="utf-8"))
        params = {**cand["parameters"], **over}
        spec = {**cand, **G.generate(params), "parameters": params, "name": f"trigger_v31_nut_{k}",
                "note": (f"TRIG-03 option A candidate (generated: do not edit by hand): trigger_v3_candidate + {f}. "
                         "Not released; TRIG-10 releases.")}
        path = HERE / f"trigger_v31_nut_{k}_spec.json"
        path.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8", newline="\n")
        out[k] = path
    return out


def audit(name, spec_path):
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.core.engine import TwinEngine, load_preset
    from tools import latch_audit as LA
    design = load_preset("trigger_v3_candidate")
    design.latch.profile_spec_file = str(spec_path)
    eng, cad = TwinEngine(), load_snapshot()
    eng.clear_cache()
    lc = eng.run(design, cad=cad).sims["latch_contact"]
    out = ROOT / "audit_out" / f"trig03_{name}"
    out.mkdir(parents=True, exist_ok=True)
    rep = {"spec": str(spec_path), "captured": lc["captured"], "released": lc["released"],
           "break_deg": lc["sear_break_deg"], "pull_N": lc["peak_trigger_pull_N"], "frames": {}}
    for nm, f in LA.key_frames(lc).items():
        rep["frames"][nm] = {"contacts": LA.contact_metrics(lc, f), "as_machined": LA.as_machined_delta(lc, f, 1.0, 0.1)}
    rep["render"] = str(LA.render(lc, out, f"trig03_{name}"))
    (out / f"trig03_{name}_audit.json").write_text(json.dumps(rep, indent=2, default=str))
    return rep


def render():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]
    over = json.loads((HERE / VARIANTS["optA4"]).read_text(encoding="utf-8"))
    lc = load_snapshot().latch
    fig, axs = plt.subplots(2, 3, figsize=(18, 10.5))
    panels = [("as released: 0.65 blade, pocket open at the outboard end", {}, None),
              ("TRIG-03 A4: insert 1.0, rebate 0.35 x 2.2 (tip 0.65), s_in 3.4, filed land relief", over, None),
              ("A4 inboard end: pocket end wall 0.85, filed land + square shoulder", over, "in"),
              ("A4 shoulder (s -0.755): 7075 step face backs the insert outboard", over, "sh"),
              ("A4 catch edge: outline as released (step clipped to R8)", over, "out"),
              ("as released, catch edge (same scale)", {}, "out")]
    for ax, (title, o, zoom) in zip(axs.flat, panels):
        p = {**G.DEFAULTS, **cand, **o}
        L = G.derive(p)
        nut, _ = G._nut(p, L, lc.nut_poly_rel)
        blade = L["_nut_blade"]
        body = nut.difference(blade)
        for geom, col, lab in ((body, "#b9c0c8", "7075-T6 nut"), (blade, "#34437f", "hardened insert")):
            for k, q in enumerate([geom] if geom.geom_type == "Polygon" else list(geom.geoms)):
                if q.area < 1e-6:
                    continue
                x, y = q.exterior.xy
                ax.fill(x, y, color=col, ec="k", lw=0.5, label=lab if k == 0 else None)
        N, C, d, Pn = L["N"], L["C_ns"], L["d_ns"], L["P_n"]
        t = np.array([-d[1], d[0]])
        t = t if np.dot(t, C - N) > 0 else -t
        out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
        K = C + t * out_len
        ax.add_patch(plt.Circle(N, 1.525, fc="white", ec="k", lw=0.6))
        ax.add_patch(plt.Circle(Pn, 1.5, fc="none", ec="#c0392b", lw=1.2, label="nose dowel Ø3 at latch"))
        ax.add_patch(plt.Circle(K + d * 1.5, 1.5, fc="none", ec="#c0392b", lw=0.8, ls="--", label="dowel at the catch edge"))
        if zoom is None:
            ax.annotate("", xy=C + t * 0.9 - d * 1.5, xytext=C - d * 1.5, arrowprops=dict(arrowstyle="->", color="#c0392b"))
            ax.text(*(C + t * 0.05 - d * 1.85), "drag at release", fontsize=7, color="#c0392b")
            ax.annotate("", xy=C - t * 0.9 - d * 2.2, xytext=C - d * 2.2, arrowprops=dict(arrowstyle="->", color="#7f5f00"))
            ax.text(*(C - t * 1.6 - d * 2.55), "creep: both ways", fontsize=7, color="#7f5f00")
            c = (C + N) / 2 - t * 0.0
            ax.set_xlim(Pn[0] - 2.6, N[0] + 1.8)
            ax.set_ylim(Pn[1] - 3.6, N[1] + 1.8)
            ax.plot([Pn[0] - 2.2, Pn[0] - 1.2], [Pn[1] - 3.3] * 2, "k-", lw=2)
            ax.text(Pn[0] - 2.2, Pn[1] - 3.2, "1 mm", fontsize=7)
        else:
            st = p.get("ns_blade_end_step") or {"len_mm": 0.0}
            c = {"in": C - t * p["ns_blade_len_in_mm"], "out": K - t * 0.6,
                 "sh": C + t * (out_len - st["len_mm"]) - d * 0.8}[zoom]
            ax.set_xlim(c[0] - 1.1, c[0] + 1.1)
            ax.set_ylim(c[1] - 1.0, c[1] + 0.9)
            ax.plot([c[0] - 1.0, c[0] - 0.5], [c[1] - 0.9] * 2, "k-", lw=2)
            ax.text(c[0] - 1.0, c[1] - 0.85, "0.5 mm", fontsize=7)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("x_B (mm)")
        ax.set_ylabel("z_B (mm)")
    axs[0, 0].legend(fontsize=6.5, loc="upper left")
    fig.suptitle("PX2 nut catch insert, TRIG-03 option A, variant A4 (frame B, latched pose, side view; generated "
                 "geometry, nominal)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / "trig03_optA_nut.png", dpi=110)


A6_PANELS = [("A6: insert 1.0 ground from hardened stock, rebate 0.35 x 2.4, s_in 3.4", 0.0, None, 1.0),
             ("A6 shoulder, drawn seated: root R 0.05 (wheel corner), 7075 chamfer 0.05, floor relief 0.04", 0.0, "sh", 0.45),
             ("A6 shoulder, heel bond line b 0.08 (insert lifted): bearing flat h - b - c - e", 0.08, "sh", 0.45),
             ("A6 shoulder, b 0.02 (thinnest line): root radius clears the chamfer", 0.02, "sh", 0.45),
             ("A6 inboard end: wall relief 1.05 x 0.04, filed land", 0.0, "in", 1.0),
             ("A6 catch edge: outline as released (step clipped to R8)", 0.0, "out", 1.0)]
A7_PANELS = [("A7: insert 1.2 ground from hardened stock, rebate 0.45 x 2.4 (tip 0.75), s_in 3.4", 0.0, None, 1.0),
             ("A7 shoulder, drawn seated: root R 0.12 (wheel corner), 7075 chamfer 0.12, floor relief 0.04", 0.0, "sh", 0.5),
             ("A7 shoulder, heel bond line b 0.08 (insert lifted): bearing flat h - b - c - e", 0.08, "sh", 0.5),
             ("A7 shoulder, b 0.02 (thinnest line): root radius clears the chamfer", 0.02, "sh", 0.5),
             ("A7 inboard end: wall relief 1.05 x 0.04, pocket 0.2 deeper than A6", 0.0, "in", 1.0),
             ("A7 catch edge: end-back chamfer 0.20 keeps the insert inside the released outline", 0.0, "out", 1.0)]


A7N_PANELS = [("A7n (rework 6): A7 with the filed chamfer and reliefs replaced by a milled root notch", 0.0, None, 1.0),
              ("A7n shoulder, drawn seated: root R 0.12, notch land 0.12 x riser 0.10 (milled, DTI)", 0.0, "sh", 0.5),
              ("A7n shoulder, heel bond line b 0.08 (insert lifted): bearing flat R - b - (c+d) - e", 0.08, "sh", 0.5),
              ("A7n shoulder, b 0.02 (thinnest line): root radius clears the land", 0.02, "sh", 0.5),
              ("A7n inboard end: floor milled to the wall (setup 2), no relief", 0.0, "in", 1.0),
              ("A7n catch edge: end-back chamfer 0.20 as A7", 0.0, "out", 1.0)]


def render_a6(key="optA6", panels=None, label="TRIG-03 rework 4, variant A6"):
    """A6 / A7 close-ups. The insert is drawn seated by the generator; panels 3-4 lift it by the heel bond line b (the
    real assembly: the heel floats b above the deep floor, the tip b + 0.00..0.02 above the step top)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from shapely import affinity
    from px2_twin.core.cad_import import load_snapshot
    from px2_twin.sims.latch_contact import trigger_v3 as G
    cand = json.loads((ROOT / "data/cad_snapshots/trigger_v3_candidate.json").read_text(encoding="utf-8"))["parameters"]
    over = json.loads((HERE / VARIANTS[key]).read_text(encoding="utf-8"))
    lc = load_snapshot().latch
    p = {**G.DEFAULTS, **cand, **over}
    L = G.derive(p)
    nut, _ = G._nut(p, L, lc.nut_poly_rel)
    blade0 = L["_nut_blade"]
    body = nut.difference(blade0)
    N, C, d, Pn = L["N"], L["C_ns"], L["d_ns"], L["P_n"]
    t = np.array([-d[1], d[0]])
    t = t if np.dot(t, C - N) > 0 else -t
    out_len = p["ns_R_periphery_mm"] - float(np.linalg.norm(C - N)) - 0.05
    K = C + t * out_len
    st = p["ns_blade_end_step"]
    sh = L["_nut_step"]["shoulder_face_pt"]
    fig, axs = plt.subplots(2, 3, figsize=(18, 10.5))
    panels = panels or A6_PANELS
    for ax, (title, b, zoom, sc) in zip(axs.flat, panels):
        blade = affinity.translate(blade0, *(d * b))
        for geom, col, lab in ((body, "#b9c0c8", "7075-T6 nut"), (blade, "#34437f", "hardened insert (ground)")):
            for k, q in enumerate([geom] if geom.geom_type == "Polygon" else list(geom.geoms)):
                if q.area < 1e-6:
                    continue
                x, y = q.exterior.xy
                ax.fill(x, y, color=col, ec="k", lw=0.5, label=lab if k == 0 else None)
                for hole in q.interiors:                 # voids (chamfer gap, reliefs): drawn empty, not as 7075
                    hx, hy = hole.xy
                    ax.fill(hx, hy, color="white", ec="k", lw=0.4)
        ax.add_patch(plt.Circle(N, 1.525, fc="white", ec="k", lw=0.6))
        ax.add_patch(plt.Circle(Pn, 1.5, fc="none", ec="#c0392b", lw=1.2, label="nose dowel Ø3 at latch"))
        ax.add_patch(plt.Circle(K + d * 1.5, 1.5, fc="none", ec="#c0392b", lw=0.8, ls="--", label="dowel at the catch edge"))
        if zoom is None:
            ax.set_xlim(Pn[0] - 2.6, N[0] + 1.8)
            ax.set_ylim(Pn[1] - 3.6, N[1] + 1.8)
            ax.plot([Pn[0] - 2.2, Pn[0] - 1.2], [Pn[1] - 3.3] * 2, "k-", lw=2)
            ax.text(Pn[0] - 2.2, Pn[1] - 3.2, "1 mm", fontsize=7)
        else:
            c = {"in": C - t * p["ns_blade_len_in_mm"], "out": K - t * 0.6,
                 "sh": sh - d * (p["ns_blade_t_mm"] - st["h_mm"] / 2)}[zoom]
            ax.set_xlim(c[0] - 1.1 * sc, c[0] + 1.1 * sc)
            ax.set_ylim(c[1] - 1.0 * sc, c[1] + 0.9 * sc)
            bar = 0.1 if sc < 1 else 0.5
            ax.plot([c[0] - 1.0 * sc, c[0] - 1.0 * sc + bar], [c[1] - 0.9 * sc] * 2, "k-", lw=2)
            ax.text(c[0] - 1.0 * sc, c[1] - 0.85 * sc, f"{bar:g} mm", fontsize=7)
            if zoom == "sh" and b > 0:
                ax.text(c[0] - 1.0 * sc, c[1] + 0.75 * sc, f"insert lifted {b:g} toward the face", fontsize=7)
        ax.set_aspect("equal")
        ax.grid(alpha=0.25)
        ax.set_title(title, fontsize=8.5)
        ax.set_xlabel("x_B (mm)")
        ax.set_ylabel("z_B (mm)")
    axs[0, 0].legend(fontsize=6.5, loc="upper left")
    fig.suptitle(f"PX2 nut catch insert, {label} (frame B, latched pose, side view; generated "
                 "geometry, nominal; bond line shown by lifting the insert)", fontsize=10)
    fig.tight_layout()
    fig.savefig(HERE / f"trig03_{key}_nut.png", dpi=110)


def main():
    paths = specs()
    render()
    render_a6()
    render_a6("optA7", A7_PANELS, "TRIG-03 rework 5, variant A7")
    render_a6("optA7n", A7N_PANELS, "TRIG-03 rework 6, variant A7n (milled root notch)")
    only = sys.argv[1:]
    for k, pth in paths.items():
        if only and k not in only:
            continue
        r = audit(k, pth)
        print(k, {x: r[x] for x in ("captured", "released", "break_deg", "pull_N", "render")})
        for nm, f in r["frames"].items():
            print("  ", nm, json.dumps(f["contacts"], default=str)[:400])


if __name__ == "__main__":
    main()
