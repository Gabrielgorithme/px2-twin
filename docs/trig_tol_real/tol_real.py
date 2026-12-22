"""TRIG-TOL-REAL: tolerance draws of the trigger latch at the bow's real latch force (331 and 408 N), new release block.

Model: TRIG-SELFHOLD's (docs/trig_selfhold/selfhold.py cadcase / job): px2_twin latch_contact on the CAD contact outlines,
the release block cut from its saved STEP, the sear set by its CAD nose dowel, the sear's own deflection. Nothing edited there.

Draws, all put on that model:
  sb00-sb11  SEAR-BUSH's 12 draws (hold_twin.mc_devs, chk1 band d12), mapped by map_sb()
  sh00-sh15  TRIG-SELFHOLD's 16 draws (selfhold.tols), which also move the block along its face
  one-at-a-time ends of every band (oat), then corners with every input at its worse end at once
Columns: mu 0.30 with the springs that open most (S1 143.7, P02 43.1, mu_st 0.005) for the hold and the longest travel;
mu 0.05 with the lightest pull (S1 134.4, P02 43.1, mu_st 0.001) for the pull floor and the shortest travel; mu005h is
mu 0.05 with the opening springs (hold only).

    python docs/trig_tol_real/tol_real.py run <set>[+<set>...] [workers]  -> audit_out/trig_tol_real/rows.jsonl
    python docs/trig_tol_real/tol_real.py show [text]
    python docs/trig_tol_real/tol_real.py table    -> docs/trig_tol_real/tol_real.json and hold.png
Labels: geometry measured on CAD exports; angles and forces simulated (2D); bands, springs, friction assumed.
"""
import copy
import functools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for q in (ROOT / "docs" / "trig_hold", ROOT / "docs" / "trigger_chk1", ROOT / "docs" / "trig_selfhold", ROOT):
    sys.path.insert(0, str(q))
import selfhold as H  # noqa: E402

RAW = ROOT / "audit_out" / "trig_tol_real"
H.RAW = RAW
COL = {"mu030": dict(mu=0.30, S1=143.7, P02=43.1, mu_st=0.005), "mu005": dict(mu=0.05, S1=134.4, P02=43.1, mu_st=0.001),
       "mu005h": dict(mu=0.05, S1=143.7, P02=43.1, mu_st=0.005)}
# band ends (mm). nose z: nut catch face 0.08 + nut pivot 0.048 + dowel seat 0.02; block: pocket 0.05 + outline 0.02 along
# the face, SEAR-BUSH's face band 0.08 across it; pivots 0.04 holes + 0.008 play
BAND = {"nose_x": 0.068, "nose_z": 0.148, "axle_x": 0.02, "axle_z": 0.02, "blk_n": 0.08, "blk_t": 0.07,
        "sear_x": 0.048, "sear_z": 0.048, "trig_x": 0.048, "trig_z": 0.048}
ZERO = {"nose": [0.0, 0.0], "axle": [0.0, 0.0], "blk": [0.0, 0.0], "piv": {"sear": [0.0, 0.0], "trigger": [0.0, 0.0]}}
OUT_KEYS = ("R6_deg", "hold_latch_deg", "break_deg", "pull_r38_N")


@functools.lru_cache(None)
def _cad_block():
    import cad_shape
    return cad_shape._extract0()


def _cache_cad():
    """cad_shape.extract() once per process (same step, same result; it re-meshes the export every call)."""
    import cad_shape
    if not hasattr(cad_shape, "_extract0"):
        cad_shape._extract0 = cad_shape.extract
        cad_shape.extract = lambda step=cad_shape.STEP, face_r=cad_shape.FACE_R: copy.deepcopy(_cad_block())


@functools.lru_cache(None)
def face_dirs():
    """Unit vectors in B at the latched nominal contact: n out of the block's face to the roller, t along it (up, to the
    release edge)."""
    s = json.loads(Path(H.make_spec(nominal("dirs", 331.0, "mu030", -0.80))).read_text(encoding="utf-8"))
    st, S, T = s["cad_contact"]["sear_trigger"], s["pivots_B"]["sear"], s["pivots_B"]["trigger"]
    r = H.rot(st["dowel"]["c_rel_sear_B"], -2.63)         # sim angles are clockwise in B (x, z)
    c = st["blade"]["chain_rel_trigger_B"][0]["c"]
    v = [S[0] + r[0] - T[0] - c[0], S[1] + r[1] - T[1] - c[1]]
    m = math.hypot(*v)
    n = [v[0] / m, v[1] / m]
    t = [-n[1], n[0]] if n[0] > 0 else [n[1], -n[0]]
    return n, t


def case(name, F, col, rest, tol=None, **kw):
    return H.cadcase(name, F, COL[col]["mu"], rest, tol=tol, block="copy", v=H.ver("copy"),
                     **{**{k: v for k, v in COL[col].items() if k != "mu"}, **kw})


def nominal(name, F, col, rest, **kw):
    return case(name, F, col, rest, **kw)


def vec(x):
    """Draw from one value per BAND input (mm)."""
    n, t = face_dirs()
    g = lambda k: float(x.get(k, 0.0))
    return {"nose": [g("nose_x"), g("nose_z")], "axle": [g("axle_x"), g("axle_z")],
            "blk": [g("blk_n") * n[i] + g("blk_t") * t[i] for i in (0, 1)],
            "piv": {"sear": [g("sear_x"), g("sear_z")], "trigger": [g("trig_x"), g("trig_z")]}}


def map_sb(d):
    """SEAR-BUSH d12 sample on the CAD outlines. Nut pivot and catch face go on the nose dowel (same relative place; the
    catch normal is within 3 deg of z). The block-face term moves the block along the face's normal. The outline offsets
    and the edge break touch no working surface, as in SEAR-BUSH's generator (roller on the block's R4 / R1.5 arcs, dowel
    on the catch face): dropped."""
    n, _ = face_dirs()
    p, f = d["_piv"], d["tol_st_face_mm"]
    return {"nose": [d["tol_nose_dowel_B"][0] - p["nut"][0], d["tol_nose_dowel_B"][1] - p["nut"][1] + d["tol_ns_face_mm"]],
            "axle": d["tol_tail_dowel_B"], "blk": [f * n[0], f * n[1]], "piv": {"sear": p["sear"], "trigger": p["trigger"]}}


def draws():
    import hold_twin
    out = {f"sb{i:02d}": map_sb(d) for i, d in enumerate(hold_twin.mc_devs()[:12])}
    out.update({f"sh{i:02d}": t for i, t in enumerate(H.tols())})
    return out


def rows_ok():
    return {k: v for k, v in H.load().items() if "error" not in v}


def sens(R=None):
    """d(output)/d(input at its + band end), half the +/- difference, at 331 N mu 0.30, rest -0.80."""
    R = R or rows_ok()
    return {k: {o: 0.5 * (R[f"oat_{k}+"][o] - R[f"oat_{k}-"][o]) for o in OUT_KEYS} for k in BAND}


def corner(which):
    """Every input at its band end, signs from the one-at-a-time runs. open: least hold; long: longest travel;
    short: shortest travel; light: lightest pull."""
    key, sg = {"open": ("R6_deg", 1), "latch": ("hold_latch_deg", 1), "long": ("break_deg", 1), "short": ("break_deg", -1),
               "light": ("pull_r38_N", -1), "firm": ("hold_latch_deg", -1)}[which]
    s = sens()
    return {k: math.copysign(b, sg * s[k][key]) for k, b in BAND.items()}


CORNERS = ("open", "latch", "long", "short", "light")
CELLS = [(F, c) for F in (331.0, 408.0) for c in ("mu030", "mu005")]


def nm(tag, F, col, rest):
    return f"{tag}_{F:.0f}_{col}_r{rest:+.2f}"


def sets(which):
    f = which.split(":")
    if f[0] == "nom":                                   # nom:<rest>,<rest>
        return [nominal(nm("nom", F, c, r), F, c, r) for r in map(float, f[1].split(","))
                for F, c in (CELLS + [(331.0, "mu005h")] if r == -0.80 else CELLS)]
    if f[0] == "scat":                                  # step and neighbouring springs, nominal and two draws
        D = {"nom": None, "sh14": draws()["sh14"], "sb00": draws()["sb00"]}
        V = {"step0.5": dict(step=0.5), "step0.9": dict(step=0.9), "step1.13": dict(step=1.13)}
        S = {f"S1{d:+.1f}": dict(S1=143.7 + d) for d in (-1.0, -0.5, 0.5, 1.0)}
        S.update({f"P02{d:+.1f}": dict(P02=43.1 + d) for d in (-0.5, 0.5)})
        return [case(f"scat_{t}_{v}", 331.0, "mu030", -0.80, tol=T, **k) for t, T in D.items()
                for v, k in {"base": {}, **V, **(S if t == "nom" else {})}.items()]
    if f[0] == "oat":
        return [case(f"oat_{k}{s}", 331.0, "mu030", -0.80, tol=vec({k: b if s == "+" else -b})) for k, b in BAND.items()
                for s in "+-"]
    if f[0] == "draw":                                  # draw:<rest>[:names]
        D, r = draws(), float(f[1])
        N = f[2].split(",") if len(f) > 2 else list(D)
        return [case(nm(k, F, c, r), F, c, r, tol=D[k]) for k in N for F, c in CELLS]
    if f[0] == "corner":                                # corner:<rest>[:names]
        r = float(f[1])
        N = f[2].split(",") if len(f) > 2 else CORNERS
        return [case(nm(f"c_{k}", F, c, r), F, c, r, tol=vec(corner(k))) for k in N for F, c in CELLS]
    if f[0] == "bench":                                 # bench:<rest>: the 517 N bench load (pull and travel tests)
        r, D = float(f[1]), draws()
        T = {"nom": None, "sh14": D["sh14"], "sh06": D["sh06"], "c_open": vec(corner("open")), "c_long": vec(corner("long"))}
        return [case(nm(k, 517.0, c, r), 517.0, c, r, tol=t) for k, t in T.items() for c in ("mu030", "mu005")]
    raise SystemExit(which)


_make_spec0 = H.make_spec


def make_spec(o):
    """H.make_spec, but a moved block (blk) leaves the trigger halves where they are: the outline left of x = 16 rel. to the
    trigger pivot (the ledge under the roller; the block starts at 16.9) goes back by the block's shift."""
    p = Path(_make_spec0(o))
    if not o.get("blk") or not any(o["blk"]):
        return str(p)
    out = p.with_name(p.stem + "_h.json")
    if not out.exists():
        s = json.loads(p.read_text(encoding="utf-8"))
        b = H.rot(o["blk"], -(o["rest"] - H.BENCH0))
        s["profiles_rel_B"]["trigger"] = [[q[0] - b[0], q[1] - b[1]] if q[0] < 16.0 else q for q in s["profiles_rel_B"]["trigger"]]
        tmp = out.with_suffix(f".{id(o)}.tmp")
        tmp.write_text(json.dumps(s) + "\n", encoding="utf-8", newline="\n")
        tmp.replace(out)
    return str(out)


H.make_spec = make_spec


def job(o):
    H.RAW = RAW
    return H.job(o)


def run(which, workers="4"):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    import multiprocessing as mp
    import real_load as R
    RAW.mkdir(parents=True, exist_ok=True)
    R._base_pickle()
    H.cad_sear_ref()
    done = rows_ok()
    todo = [o for w in which.split("+") for o in sets(w) if o["name"] not in done]
    print(len(todo), "to run", flush=True)
    _cache_cad()
    for o in todo:
        H.make_spec(o)
    with ProcessPoolExecutor(max_workers=int(workers), mp_context=mp.get_context("spawn")) as ex:
        for ft in as_completed([ex.submit(job, o) for o in todo]):
            r = ft.result()
            with (RAW / "rows.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(r, default=float) + "\n")
            H.line(r)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(*sys.argv[2:])
    elif sys.argv[1] == "show":
        for r in H.load().values():
            if len(sys.argv) < 3 or sys.argv[2] in r["name"]:
                H.line(r)
    elif sys.argv[1] == "table":
        import report
        report.table()
