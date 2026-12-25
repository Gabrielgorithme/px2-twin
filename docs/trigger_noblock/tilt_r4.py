"""ROLLER-TILT: TRIG-NOBLOCK's contact and tilt model (noblock.py, imported unchanged) on today's sear roller and block:
Ø7 bush on the R4 face (TRIG-SELFHOLD), 7075 at Sy 460 MPa (ledger #24). TRIG-NOBLOCK's own table is reproduced first.

    python docs/trigger_noblock/tilt_r4.py contact        -> tilt_r4.json "tilt", "repro", "contact" (seconds)
    python docs/trigger_noblock/tilt_r4.py latch [procs]  -> audit_out/roller_tilt/rows.jsonl (24 latch runs)
    python docs/trigger_noblock/tilt_r4.py table          -> tilt_r4.json "latch"
Labels: N_st and latch rows simulated (2D latch twin); Hertz / tilt model, tolerances and limits assumed (hand).
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]
import noblock as NB  # noqa: E402
from px2_twin.core.allowables import SY_7075_MPA as SY  # noqa: E402

OUT = HERE / "tilt_r4.json"
RAW = ROOT / "audit_out" / "roller_tilt"
R_ROLLER, R_FACE, L = 3.5, 4.0, 5.4                     # bush 6.0 less two 0.3 edge breaks, as TRIGGER-FIELD
R_EFF = R_ROLLER * R_FACE / (R_ROLLER + R_FACE)
LIMIT, FIRST_YIELD = 2.31 * SY, 1.67 * SY               # shakedown (ledger #38), first yield
N_ST = {"600": 420.4, "408": 285.7, "331": 235.5}       # N, mu 0.30, TRIG-SELFHOLD / TRIGGER-FIELD
TILTS = (0.0, 0.69, 1.3, 2.0)                           # mrad; to bear evenly the high end must sink tilt x L, the middle half
SUNK = 0.010                                            # mm, latch check
SPAN = 8.75                                             # mm, sear cheek mid-planes: its STEP has the two Ø2 holes at y 0-1.75
                                                        # and 8.75-10.5 (checked by read_span)


def strip(N, l=L, R=R_EFF):
    """(mean load N/mm, stiffness of the line N/mm per mm) as inside noblock.misaligned."""
    q = N / l
    b = math.sqrt(4 * q * R / (math.pi * NB.ES_SA))
    return q, math.pi * NB.ES_SA / (2 * math.log(4 * R / b) - 1)


def capped(N, th, p_lim=LIMIT, l=L, R=R_EFF):
    """The same line once its high end has yielded just enough to sit at p_lim: (end pressure, dent there, um)."""
    import numpy as np
    q, k = strip(N, l, R)
    ql = p_lim ** 2 * math.pi * R / NB.ES_SA
    x = np.linspace(-l / 2, l / 2, 2001)
    lo, hi = -0.05, 0.05
    for _ in range(80):
        d = (lo + hi) / 2
        F = np.trapezoid(np.clip(k * (d + th * x), 0, ql), x)
        lo, hi = (d, hi) if F < N else (lo, d)
    qe = k * (d + th * l / 2)
    return math.sqrt(min(qe, ql) * NB.ES_SA / (math.pi * R)), 1e3 * max(0.0, (qe - ql) / k)


def axle_share(N):
    """Share of the tilt left at the contact when the Ø2 axle bends under the tilting moment (simply supported on the
    cheeks, moment spread linearly over the contact length). Hand; needles, cheeks and halves taken rigid."""
    import numpy as np
    x = np.linspace(0, SPAN / 2, 4001)
    dx, EI, c = x[1] - x[0], 210000.0 * math.pi * 2.0 ** 4 / 64, L / 2
    w = np.where(x <= c, x, 0.0) * 12 / L ** 3          # N/mm for a moment of 1 N mm, odd in x
    R_end = 1.0 / SPAN                                  # end reaction
    cum = lambda f: np.concatenate([[0], np.cumsum((f[1:] + f[:-1]) / 2) * dx])
    V = R_end - (cum(w)[-1] - cum(w))                   # shear; M(0) = 0 by symmetry
    y = cum(cum(cum(V)))
    y = np.abs(y - y[-1] * x / x[-1]) / EI              # deflection, 0 at the middle and at the support
    on = x <= c
    slope = np.trapezoid((y * x)[on], x[on]) / np.trapezoid((x * x)[on], x[on])
    kc = strip(N)[1] * L ** 3 / 12
    return 1 / (1 + kc * slope)


def read_span():
    """Bore and cheek y extents at the roller axle, from the saved sear (docs/cad/SEAR-ROUNDS-CAD/Sear_saved.step)."""
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(ROOT / "docs/cad/SEAR-ROUNDS-CAD/Sear_saved.step"))
        gmsh.model.occ.synchronize()
        out = []
        for d, t in gmsh.model.getEntities(2):
            if gmsh.model.getType(d, t) == "Cylinder":
                b = gmsh.model.getBoundingBox(d, t)
                s = sorted(round(b[i + 3] - b[i], 3) for i in range(3))
                out.append((s, [round(v, 3) for v in b]))
        holes = sorted({(b[2], b[5]) for s, b in out if s == [1.0, 1.75, 2.0]})
        assert abs(sum(holes[1]) / 2 - sum(holes[0]) / 2 - SPAN) < 1e-3, holes
        return holes
    finally:
        gmsh.finalize()


def tilt():
    """Tilt of the roller line against the block, mrad (all assumed; TRIG-HW 5.1's reaming wander of 0.005 mm)."""
    t = {"sear_pivot_pin_0.005_over_18": 0.005 / 18, "trigger_pivot_pin_0.005_over_18": 0.005 / 18, "bond_residual": 1e-4,
         f"axle_hole_0.005_over_{SPAN}": 0.005 / SPAN, "block_face_to_back_taper_0.005_over_7": 0.005 / 7}
    t = {k: 1e3 * v for k, v in t.items()}
    v = list(t.values())
    return {"terms_mrad": {k: round(x, 2) for k, x in t.items()}, "pins_only_worst_mrad": round(sum(v[:3]), 2),
            "with_axle_worst_mrad": round(sum(v[:4]), 2), "all_worst_mrad": round(sum(v), 2),
            "all_typical_rss_mrad": round(math.sqrt(sum(x * x for x in v)), 2),
            "axle_holes_not_reamed_together_0.02_mrad": round(20 / SPAN, 2)}


def write(**kw):
    d = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    d.update(kw)
    OUT.write_text(json.dumps(d, indent=1) + "\n", encoding="utf-8", newline="\n")


def contact():
    old = {r["case"][:3]: r["7075"] for r in json.loads((HERE / "noblock.json").read_text(encoding="utf-8"))["rows"]}
    repro = {c[:3]: {f"{t}": [old[c[:3]][f"{t:.1f}mrad"], round(NB.misaligned(n, NB.L_ST, NB.R_EFF, t * 1e-3, NB.ES_SA))]
                     for t in NB.TILTS_MRAD} for c, n in NB.N_ST.items()}
    assert all(a == b for r in repro.values() for a, b in r.values()), repro
    p = lambda n, t, l=L, R=R_EFF: NB.misaligned(n, l, R, t * 1e-3, NB.ES_SA)
    rows = []
    for F, n in N_ST.items():
        p0 = p(n, 0)
        for t in TILTS:
            c, dent = capped(n, t * 1e-3)
            rows.append({"F_N": int(F), "N_st_N": n, "tilt_mrad": t, "before_MPa": round(p(n, t)), "before_u": round(p(n, t) / LIMIT, 3),
                         "dent_when_even_um": {"middle": round(t * L / 2, 1), "high_end": round(t * L, 1)}, "even_MPa": round(p0), "even_u": round(p0 / LIMIT, 3),
                         "dent_when_growth_stops_um": round(dent, 1), "end_when_growth_stops_MPa": round(c),
                         "axle_bends_before_MPa": round(p(n, t * axle_share(n)))})
    n = N_ST["600"]
    c_st, c_al = (1 - NB.NU_ST ** 2) / NB.E_ST, (1 - NB.NU_AL ** 2) / NB.E_AL
    ap = [1e3 * NB.approach(n, L, ((c_st, R_ROLLER), (c, R_FACE)), NB.half_width(n, L, R_EFF, e))
          for c, e in ((c_st, NB.ES_SS), (c_al, NB.ES_SA))]
    q, k = strip(n)
    face = {"middle_sinks_when_even_at_2.0_mrad": round(TILTS[-1] * L / 2, 1), "aligned_dent_iso76_scaled": round(1e3 * 1e-4 * 2 * R_ROLLER, 1),
            "extra_elastic_vs_steel": round(ap[1] - ap[0], 1)}
    var = {"bush_5.9_L_5.3": (n, 5.3, R_EFF), "bush_5.9_breaks_0.4_L_5.1": (n, 5.1, R_EFF), "N_st_+5pct": (1.05 * n, L, R_EFF)}
    write(labels="N_st and latch simulated; Hertz / tilt model, tolerances, limits assumed; one-line hand model, no FE",
          limits_MPa={"shakedown_2.31Sy": round(LIMIT, 1), "first_yield_1.67Sy": round(FIRST_YIELD, 1), "Sy": SY},
          tilt=tilt(), repro_noblock_old_vs_now_MPa=repro, contact=rows,
          at_600N={"tilt_that_reaches_limit_before_run_in_mrad": round(1e3 * 2 * (q * (LIMIT / p(n, 0)) ** 2 - q) / (k * L), 2),
                   "share_of_tilt_left_when_axle_bends": round(axle_share(n), 2), "face_sinks_at_most_um": face,
                   "sum_um": round(sum(face.values()), 1), "latch_checked_with_um": 1e3 * SUNK,
                   "varied": {a: {"even_MPa": round(p(m, 0, l, r)), "even_u": round(p(m, 0, l, r) / LIMIT, 3),
                                  "before_1.3_MPa": round(p(m, 1.3, l, r))} for a, (m, l, r) in var.items()}})


def latch_cases():
    sys.path.insert(0, str(ROOT / "docs" / "trig_tol_real"))
    import tol_real as T
    T.RAW = T.H.RAW = RAW
    return T, [T.case(f"{tag}_{F:.0f}_{c}_r{r:+.2f}", F, c, r, tol=T.vec({"blk_n": -SUNK}) if tag == "sunk" else None)
               for r in (-1.00, -0.80) for F in (331.0, 408.0, 600.0) for c in ("mu030", "mu005") for tag in ("nom", "sunk")]


def job(o):
    T, _ = latch_cases()
    return T.H.job(o)


def latch(workers="4"):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    import multiprocessing as mp
    T, todo = latch_cases()
    import real_load as R
    RAW.mkdir(parents=True, exist_ok=True)
    R._base_pickle()
    print(T.H.cad_sear_ref(), flush=True)
    done = T.rows_ok()
    todo = [o for o in todo if o["name"] not in done]
    T._cache_cad()
    for o in todo:
        T.H.make_spec(o)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn")) as ex:
        for f in as_completed([ex.submit(job, o) for o in todo]):
            with (RAW / "rows.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(f.result(), default=float) + "\n")
            T.H.line(f.result())


def table():
    T, cases = latch_cases()
    R = T.rows_ok()
    keep = {"pull_r38_N": 2, "R6_deg": 3, "hold_latch_deg": 3, "break_deg": 3, "N_st_latch_N": 1}
    out = {}
    for o in cases:
        if o["name"].startswith("nom"):
            a, b = R[o["name"]], R["sunk" + o["name"][3:]]
            out[o["name"][4:]] = {**{k: [round(a[k], d), round(b[k], d)] for k, d in keep.items()},
                                  "captured_released": [bool(a["captured"] and a["released"]), bool(b["captured"] and b["released"])]}
    write(**{"latch_nominal_vs_sunk_0.010mm": out})
    for k, v in out.items():
        print(k, v)


if __name__ == "__main__":
    {"contact": contact, "latch": latch, "table": table, "span": lambda: print(read_span())}[sys.argv[1]](*sys.argv[2:])
