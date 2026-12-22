"""TRIG-TOL-REAL: tol_real.json and hold.png from the rows of tol_real.py (python docs/trig_tol_real/tol_real.py table)."""
import json

import numpy as np

import ledge as L
import tol_real as T

HERE = T.HERE
RESTS = (-0.70, -0.80, -0.90, -1.00, -1.10, -1.20, -1.585)
NEED_DEG, STOP_DEG = 19.82, 21.75                       # TRIG-INSERT (meshes); TRIG-STOP-TRIM's saved window, at rest -0.80


def mc(n=200000, seed=1222):
    """Share of builds past 0 deg / with the ledge touching, uniform bands summed on the one-at-a-time slopes (331 N, mu 0.30)."""
    g = np.random.default_rng(seed)
    u = lambda a: g.uniform(-a, a, n)
    piv = lambda: u(0.02) + u(0.02) + u(0.008)
    x = {"nose_x": u(0.02) + piv(), "nose_z": u(0.02) + piv() + u(0.08), "axle_x": u(0.02), "axle_z": u(0.02), "blk_n": u(0.08),
         "blk_t": u(0.05) + u(0.02), "sear_x": piv(), "sear_z": piv(), "trig_x": piv(), "trig_z": piv()}
    s, R = T.sens(), T.rows_ok()
    sl = L.sens()
    dh = sum(x[k] * s[k]["R6_deg"] / T.BAND[k] for k in x)
    dg = sum(x[k] * sl[k] / T.BAND[k] for k in x if k in sl) + u(0.02) + u(0.01)
    out = {}
    for r in (-0.80, -0.90, -1.00):
        h, g0 = R[T.nm("nom", 331.0, "mu030", r)]["R6_deg"] + dh, L.gap(None, r)[0] + dg
        out[f"{r:+.2f}"] = {"hold_half_p50_p99.9_max_deg": [round(float(v), 3) for v in (np.median(h), np.quantile(h, .999), h.max())],
                            "share_opening_by_itself": float((h > 0).mean()), "ledge_gap_p0.1_min_mm": [
                                round(float(v), 3) for v in (np.quantile(g0, .001), g0.min())], "share_ledge_touch": float((g0 < 0).mean())}
    return out


def scatter(R):
    b = {t: R[f"scat_{t}_base"]["R6_deg"] for t in ("nom", "sh14", "sb00")}
    step = max(abs(R[f"scat_{t}_{v}"]["R6_deg"] - b[t]) for t in b for v in ("step0.5", "step0.9", "step1.13"))
    d = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    y = np.array([R["scat_nom_base" if v == 0 else f"scat_nom_S1{v:+.1f}"]["R6_deg"] for v in d])
    p = np.polyfit(d, y, 1)
    return {"steps_max_deg": round(step, 6), "spring_slope_deg_per_Nmm": round(float(p[0]), 4),
            "neighbouring_springs_off_the_line_max_deg": round(float(np.abs(y - np.polyval(p, d)).max()), 4),
            "P02_+-0.5_deg": round(max(abs(R[f"scat_nom_P02{v}"]["R6_deg"] - b["nom"]) for v in ("+0.5", "-0.5")), 4),
            "bound_reading_deg": 0.005, "bound_used_deg": 0.05,
            "why": "0.05 = TRIG-SELFHOLD's model scatter (outline, sear deflection); the reading itself adds 0.005"}


def table():
    R, D = T.rows_ok(), T.draws()
    rd = lambda r: {k: round(r[k], 3) for k in T.OUT_KEYS}
    summ = {}
    for r in (-0.80, -1.00):
        for F, c in T.CELLS:
            q = {k: R[T.nm(k, F, c, r)] for k in D}
            w = lambda key, f: (lambda k: [round(q[k][key], 3), k])(f(q, key=lambda k: q[k][key]))
            summ[f"rest{r:+.2f}_{F:.0f}_{c}"] = {
                "n": len(q), "least_hold_half_deg": w("R6_deg", max), "least_hold_latch_deg": w("hold_latch_deg", max),
                "shortest_break_deg": w("break_deg", min), "longest_break_deg": w("break_deg", max), "lightest_pull_N": w("pull_r38_N", min),
                "all_captured": all(v["captured"] for v in q.values()), "all_released": all(v["released"] for v in q.values()),
                "window_max_is_the_half_travel_value": all(abs(v["R6_deg"] - v["R6_window_max_deg"]) < 1e-9 for v in q.values()),
                "string_squeezed_at_cocking": [k for k, v in q.items() if v["maxInterf_mm"] > 0.05]}
    led = {}
    for r in RESTS:
        g = {k: L.gap(t, r, **{"halves": 0.02, "roller": 0.01})[0] for k, t in D.items()}
        k, (w, x) = min(g, key=g.get), L.worst(r)
        led[f"{r:+.3f}"] = {"nominal_mm": round(L.gap(None, r)[0], 3), "worst_draw_mm": [round(g[k], 3), k],
                            "all_worst_corner_mm": round(w, 3), "corner_settles": L.share(T.vec(x), r)}
    out = {"labels": "simulated (2D latch_contact on CAD outlines, TRIG-SELFHOLD's model); bands, springs, friction assumed; "
                     "ledge computed from CAD, its statics by hand",
           "columns": T.COL, "bands_mm": T.BAND, "scatter": scatter(R), "sensitivity_331N_mu030_at_band_end": T.sens(R),
           "summary": summ, "ledge": led, "monte_carlo_linear_331N_mu030": mc(),
           "overtravel": {f"{r:+.2f}": {"margin_deg": round(STOP_DEG - NEED_DEG + (r + 0.80), 2)} for r in (-0.80, -0.90, -1.00, -1.10)},
           "corners": {n: rd(v) | {"released": v["released"], "string_squeezed": v["maxInterf_mm"] > 0.05} for n, v in R.items() if n.startswith("c_")},
           "corner_errors": sorted(n for n, v in T.H.load().items() if "error" in v and n not in R),
           "nominal": {n: rd(v) for n, v in R.items() if n.startswith("nom")},
           "draws": {n: rd(v) for n, v in sorted(R.items()) if n[:2] in ("sb", "sh")}, "draw_inputs_mm": D}
    (HERE / "tol_real.json").write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: out[k] for k in ("scatter", "summary", "ledge", "monte_carlo_linear_331N_mu030", "overtravel", "corners", "corner_errors", "nominal")}, indent=0, default=float))
    plot(R, D)


def plot(R, D):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, dim, blue, orange = "#191919", "#666666", "#257de0", "#f47230"
    plt.rcParams.update({"font.size": 11, "text.color": ink, "axes.labelcolor": dim, "xtick.color": dim, "ytick.color": dim})
    fig, axs = plt.subplots(1, 2, figsize=(11, 5), facecolor="#ffffff")
    X = [-0.80, -1.00]
    for ax, key, col, lab, lim, txt in (
            (axs[0], "R6_deg", "mu030", "Hold at half travel (deg), 331 N, friction 0.30", 0.0, "limit 0: above it the trigger opens by itself"),
            (axs[1], "pull_r38_N", "mu005", "Pull at the low finger position (N), 331 N, friction 0.05", 10.0, "limit 10 N: must stay above")):
        for j, r in enumerate(X):
            y = [R[T.nm(k, 331.0, col, r)][key] for k in D]
            ax.scatter(j + np.linspace(-0.16, 0.16, len(y)), y, s=40, color=blue, edgecolor="#ffffff", lw=1, zorder=3,
                       label="28 tolerance draws" if j == 0 else None)
            c = R[T.nm("c_open", 331.0, col, r)][key]
            ax.scatter([j], [c], s=80, marker="D", color=orange, edgecolor="#ffffff", lw=1, zorder=4,
                       label="every tolerance at its worst end" if j == 0 else None)
            ax.annotate(f"{c:.2f}", (j, c), xytext=(12, -14 if key == "R6_deg" and j == 0 else -4), textcoords="offset points")
        ax.axhline(lim, color=ink, lw=1.2)
        ax.annotate(txt, (0.98, lim), xytext=(0, 6 if key == "R6_deg" else -15), textcoords="offset points", ha="center", color=dim, fontsize=9.5)
        ax.set_xticks([0, 1], ["rest -0.80 deg (today)", "rest -1.00 deg (recommended)"])
        ax.set_xlim(-0.5, 1.5)
        ax.set_title(lab, fontsize=11, loc="left")
        ax.grid(axis="y", color="#efefef", lw=0.8)
        ax.set_facecolor("#ffffff")
        ax.spines[["top", "right", "left"]].set_visible(False)
    axs[0].set_ylim(-2.0, 0.3)
    axs[1].set_ylim(9.0, 16.5)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(HERE / "hold.png", dpi=110)
