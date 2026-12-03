"""TRIG-CHK2: nut closing on the real midarm eye (R12), TRIG-03 final nut (v3b16 + 1.25 insert, s_in 3.90).

The latch twin closes the nut with the closer rod + closer bushing and models a legacy R3.0 'rear bushing' at the
rear pin. In the CAD the only body at the rear pin inside the nut band (nut |y| <= 3.30) is the midarm eye
(PlateMidarmV2 / _M thin zone, |y| <= 2.5 after CAD-03 centring). This script replaces the rear bushing by the real
midarm outline (PlateMidarmV2 y-slab section from data/cad_snapshots/2026-11-30_trigger_zone_envelope.json, the
eye R4.0 blending into the R25 profile), moved with the real linkage (rear pin S on z 6.0, crank pin on the lever
R 86.4 about P(-229.89, 6.0), midarm L 125.4), so the eye turns with the midarm as the carriage reaches the rear stop.
Nothing in px2_twin is changed: _build_latch_cfg and _bush_frame are wrapped at run time.

Variants (all on the TRIG-03 final spec; closer rod + closer bushing as in the twin unless stated):
  twin         : the twin as audited for TRIG-03 (legacy rear bushing R3.0, no eye)
  eye40        : real CAD eye (R4.0 + profile) instead of the rear bushing
  eye475       : TRIG-22 Ø5 option: eye grown to R4.75 (union with the CAD outline)
  eye40_only   : real eye, closer rod and closer bushing removed (does the eye close the nut by itself?)
  eyerel       : fix (a): CAD midarm minus everything the nut sweeps over the closing poses + CLEAR
  eye475rel    : fix (a) on the TRIG-22 Ø5 eye (R4.75)
  nutrel       : fix (b): CAD eye kept, nut minus everything the midarm sweeps over the closing poses + CLEAR
  nutrel475    : fix (b) nut run against the TRIG-22 Ø5 eye (R4.75)

    python docs/trigger_v3/trigchk2_closing.py <variant,...> [F_N,...]
        -> scratch/trigchk2_closing_<variants>_<forces>.json (rows also printed); committed summary: trigchk2_closing_tables.json
"""
import copy
import functools
import json
import math
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from shapely.geometry import Point, Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from px2_twin.core.frames import DEFAULT_NUT_ORIGIN_B, n_to_b  # noqa: E402
from px2_twin.sims.latch_contact import sim as L  # noqa: E402

SPEC = HERE / "trigger_v3_trig03_final_spec.json"
ENV = ROOT / "data" / "cad_snapshots" / "2026-11-30_trigger_zone_envelope.json"
OUT = ROOT / "scratch"

P_LEVER = (-229.89, 6.0)
R_CRANK = 86.4
L_MID = 125.4
S0 = (-19.1777, 6.0)           # rear pin at stow (CAD)
C0 = (-144.1332, -4.5493)      # crank pin at stow (CAD)
CLIP_R = 22.0                  # midarm outline kept within this radius of the rear pin (nut reach < 20)
CLEAR = 0.3                    # relief clearance (the twin's midarm_clear_mm)
XS_SWEEP = [-183.52 + 0.1 * k for k in range(86)]            # rear pin x over the last 8.5 mm of the stroke
TH_SWEEP = [-6.0 + 0.5 * k for k in range(105)]               # nut angle (twin N sense, + = open) -6..+46


def midarm_angle_B(x_s: float) -> float:
    """Angle (rad, frame B x-z) of the rear-pin -> crank-pin line for rear pin x_s on z 6.0."""
    d = x_s - P_LEVER[0]
    ca = (R_CRANK ** 2 + d ** 2 - L_MID ** 2) / (2 * R_CRANK * d)
    a = math.acos(max(-1.0, min(1.0, ca)))
    cx, cz = P_LEVER[0] + R_CRANK * math.cos(a), P_LEVER[1] - R_CRANK * math.sin(a)
    return math.atan2(cz - 6.0, cx - x_s)


TH0 = math.atan2(C0[1] - S0[1], C0[0] - S0[0])


def _largest(P):
    return Polygon(P.exterior) if P.geom_type == "Polygon" else Polygon(max(P.geoms, key=lambda g: g.area).exterior)


@functools.lru_cache(maxsize=None)
def eye_outline_B_rel(variant: str) -> Polygon:
    """Midarm thin-zone outline (y-slab inside the nut band) relative to the rear pin, stow orientation, frame B."""
    env = json.loads(ENV.read_text(encoding="utf-8"))
    m = next(p for p in env["midarm_plates"] if p["name"] == "PlateMidarmV2-2")
    slab = next(s for s in m["y_slabs"] if s["y0"] == 0.5)        # 0.5..3.0 before CAD-03 centring -> 0..2.5 after
    P = unary_union([Polygon(s["exterior"], s.get("interiors", [])) for s in slab["section_B"]])
    P = _largest(P.intersection(Point(S0).buffer(CLIP_R, quad_segs=64)))
    if variant.startswith("eye475") or variant == "eye475rel":
        P = _largest(unary_union([P, Point(S0).buffer(4.75, quad_segs=64)]))
    if variant in ("eyerel", "eye475rel"):
        P = _largest(P.difference(nut_swept_in_midarm_frame().buffer(CLEAR, quad_segs=16)))
    P = P.simplify(0.005)
    return Polygon([(x - S0[0], z - S0[1]) for x, z in P.exterior.coords[:-1]])


VARIANT = {"v": "twin"}
_orig_build = L._build_latch_cfg
_orig_frame = L._bush_frame


def _patched_build(design, cad):
    cfg = _orig_build(design, cad)
    v = VARIANT["v"]
    if v == "twin":
        return cfg
    cfg = copy.deepcopy(cfg)
    bush = [b for b in cfg["bushings"] if b["name"] != "rear bushing"]
    if v.endswith("_only"):
        bush = [b for b in bush if b["name"] != "closer bushing"]
        cfg["slider"]["pins"] = [p for p in cfg["slider"]["pins"] if p["name"] != "closer rod"]
    rel = eye_outline_B_rel({"nutrel": "eye40", "nutrel475": "eye475"}.get(v, v.replace("_only", "")))
    poly_n = [[-x, z] for x, z in rel.exterior.coords[:-1]]            # N frame: x mirrored
    bush.append({"name": "midarm eye", "pin": 0, "follow": "midarm", "hitsNut": True, "poly": poly_n})
    cfg["bushings"] = bush
    return cfg


def _patched_frame(cfg, ps, b):
    if b.get("follow") != "midarm":
        return _orig_frame(cfg, ps, b)
    w = L._to_world(ps, cfg["slider"]["pins"][0]["p"])
    xb, _ = n_to_b(w[0], w[1], nut_origin_b=DEFAULT_NUT_ORIGIN_B)
    return w[0], w[1], -(midarm_angle_B(xb) - TH0)                     # mirrored frame: rotation sign flips


L._build_latch_cfg = _patched_build
L._bush_frame = _patched_frame


def _nut_B(spec=None) -> Polygon:
    spec = spec or json.loads(SPEC.read_text(encoding="utf-8"))
    piv = spec["pivots_B"]["nut"]
    return Polygon([(piv[0] + x, piv[1] + z) for x, z in spec["profiles_rel_B"]["nut"]]).buffer(0), tuple(piv)


def _poses():
    return [(xs, th) for xs in XS_SWEEP for th in TH_SWEEP]


@functools.lru_cache(maxsize=None)
def nut_swept_in_midarm_frame() -> Polygon:
    """Union of the nut (B, rotated by the twin's angle th: B rotation = -th, mirrored axes) over the closing poses,
    expressed in the midarm's stow frame (B, absolute, rear pin at S0)."""
    from shapely import affinity
    nut, piv = _nut_B()
    rel = eye_outline_B_rel("eye475")
    zone = Polygon([(x + S0[0], z + S0[1]) for x, z in rel.exterior.coords]).buffer(CLEAR + 0.2)
    out = []
    for xs, th in _poses():
        n = affinity.rotate(nut, -th, origin=piv)
        a = math.degrees(midarm_angle_B(xs) - TH0)
        n = affinity.translate(n, S0[0] - xs, 0.0)
        n = affinity.rotate(n, -a, origin=S0)
        if n.intersects(zone):
            out.append(n.intersection(zone))
    return unary_union(out)


@functools.lru_cache(maxsize=None)
def midarm_swept_in_nut_frame(variant="eye40") -> Polygon:
    """Union of the midarm outline over the closing poses, in the nut's rest frame (B, absolute, nut at 0)."""
    from shapely import affinity
    nut, piv = _nut_B()
    zone = nut.buffer(CLEAR + 0.2)
    out = []
    for xs, th in _poses():
        e = affinity.rotate(eye_B_at(xs, variant), th, origin=piv)
        if e.intersects(zone):
            out.append(e.intersection(zone))
    return unary_union(out)


def nut_relieved_spec(spec: dict) -> dict:
    spec = copy.deepcopy(spec)
    nut, piv = _nut_B(spec)
    cut = midarm_swept_in_nut_frame().buffer(CLEAR, quad_segs=16)
    new = _largest(nut.difference(cut)).simplify(0.002)
    spec["profiles_rel_B"]["nut"] = [[x - piv[0], z - piv[1]] for x, z in new.exterior.coords[:-1]]
    return spec


def eye_B_at(x_s: float, variant: str = "eye40") -> Polygon:
    """Midarm outline in frame B at rear pin x_s (for plots / overlap checks)."""
    rel = eye_outline_B_rel(variant)
    a = midarm_angle_B(x_s) - TH0
    c, s = math.cos(a), math.sin(a)
    return Polygon([(x_s + x * c - z * s, 6.0 + x * s + z * c) for x, z in rel.exterior.coords[:-1]])


def run(variant: str, F: float, mu: float) -> dict:
    import nut_pivot_cases as C
    VARIANT["v"] = variant
    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    if variant.startswith("nutrel"):
        spec = nut_relieved_spec(spec)
    d = C.design_for(f"chk2_{variant}", mu, spec=spec, nut_pivot=tuple(spec["pivots_B"]["nut"]))
    r, _ = C.run_design(d, force_N=F)
    lc = r.sims["latch_contact"]
    lc = lc if isinstance(lc, dict) else lc.model_dump(mode="json")
    app = [f for f in lc["frames"] if f["phase"] in ("approach", "rear_stop")]
    return {"variant": variant, "F_N": F, "mu": mu, "captured": lc["captured"], "released": lc["released"],
            "max_interf_mm": lc["max_interf_mm"], "interf_at_mm": lc["interf_at_mm"], "interf_what": lc["interf_what"],
            "min_push_deg": lc["min_push_deg"], "min_push_at_mm": lc["min_push_at_mm"],
            "min_push_limit_deg": lc["min_push_limit_deg"], "th_rear_deg": lc["th_rear_deg"],
            "th_latched_deg": lc["th_latched_deg"], "min_pin_gap_mm": lc["min_pin_gap_mm"],
            "N_ns": lc["latched_N_ns_N"], "break_deg": lc["sear_break_deg"], "pull_N": lc["peak_trigger_pull_N"],
            "nut_deg_vs_t": [[f["t_mm"], f["nut_deg"]] for f in app][::3]}


def _job(j):
    return run(*j)


def main(variants: str, forces: str = "517"):
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(v, float(F), mu) for v in variants.split(",") for F in forces.split(",") for mu in (0.05, 0.15, 0.30)]
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(_job, jobs))
    for r in rows:
        print(r["variant"], r["F_N"], r["mu"], "cap", r["captured"], "rel", r["released"],
              "interf", round(r["max_interf_mm"], 3), r["interf_what"], "push", round(r["min_push_deg"], 2),
              "@", r["min_push_at_mm"], "th_rear", round(r["th_rear_deg"], 2), "N_ns", r["N_ns"], flush=True)
    (OUT / f"trigchk2_closing_{variants.replace(',', '_')}_{forces.replace(',', '_')}.json").write_text(
        json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
