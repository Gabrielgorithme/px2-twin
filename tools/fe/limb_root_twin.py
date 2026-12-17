"""LIMB-ROOT-TWIN: LIMB-ROOT's solved 2D root and tip fields packed for the twin (no solve).
The root files are on LIMB-CROWN2's retainer crown f_R300e since 12-12 (R 300 face, head 23.3 mm; LIMB-CROWN's method,
summary rows docs/fe/limb_crown/results.json).

Reads data/fe_fields/limb_root/<root|tip>_<state>.json (px2.fe_field2d v1, LIMB-ROOT), the 2D decks' limb element
columns (docs/fe/limb_root root2d.root_case / tip2d.tip_case: the deck is built, never solved) and FE-LIMB's beam
stations (docs/fe/limb/fe_limb_results.json), and writes data/fe_fields/limb_root/twin_limb_root.json
(format px2.limb_root_twin v1), which px2_twin/web/3d/fe_limb_root.js draws on the four limbs.

What is drawn where (limb arc length s from the clamp point B, the twin rig's contract root point):
- root: LIMB-ROOT's root field over s -58 (butt) .. ROOT_S_MAX (30, LIMB-ROOT's beam check station, -0.5..-2.2 %
  against the twin's beam there); FE-LIMB's beam field beyond.
- tip: LIMB-ROOT's tip field over a -2.663 (the first node column of LIMB-ROOT's exit zone a >= -3, tip2d.py) .. 17 (the limb end
  on the slot floor), a = s - 182; FE-LIMB's beam field before.
- The field is LIMB-ROOT's 0.25 mm x 11-level grid plus, at their own s, the face extrema of LIMB-ROOT's tables (FE
  node values, the grid's columns fall up to 0.125 mm beside them), so the drawn peaks equal the tables exactly.
Run: PYTHONPATH=. python -m tools.fe.limb_root_twin
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "data" / "fe_fields" / "limb_root"
OUT = SRC / "twin_limb_root.json"
STATES = ["brace", "full", "rear_stop", "shot", "full_E40", "rear_stop_E40"]
ROOT_S_MAX = 30.0
EXIT_ZONE_A = -3.0  # LIMB-ROOT's tip exit zone: a >= -3 (tip2d.py); the drawn tip starts at its first node column
FREE_LENGTH = 182.0
# the FE-LIMB limb field (load_case) each LIMB-ROOT state stands beside; dry fire has no LIMB-ROOT state
CASE_MAP = {"latched_E35": "full", "latched_E40": "full_E40", "shot_peak_154gr_E35": "shot", "brace_E35": "brace"}


def _grid(js):
    e = np.array([[np.nan if v is None else v for v in r] for r in js["eps_x_pct"]], float)
    return np.asarray(js["x"], float), np.asarray(js["n"], float), e


def _insert(x, e, xs, face_row, val):
    """Insert a column at xs (linear in x between its neighbours), its face value set to the table's node value."""
    if np.any(np.abs(x - xs) < 1e-6):
        k = int(np.argmin(np.abs(x - xs)))
        e[face_row, k] = val
        return x, e
    k = int(np.searchsorted(x, xs))
    t = (xs - x[k - 1]) / (x[k] - x[k - 1])
    col = e[:, k - 1] + t * (e[:, k] - e[:, k - 1])
    col[face_row] = val
    return np.insert(x, k, xs), np.insert(e, k, col, axis=1)


def _cut(x, e, lo, hi):
    """The grid restricted to [lo, hi], with end columns interpolated at lo and hi."""
    out_x, cols = [], []
    for v in (lo, hi):
        if v < x[0] - 1e-9 or v > x[-1] + 1e-9:
            raise ValueError(f"cut {v} outside the grid {x[0]}..{x[-1]}")
    keep = (x > lo + 1e-9) & (x < hi - 1e-9)
    for v in (lo,):
        k = min(max(int(np.searchsorted(x, v)), 1), len(x) - 1)
        t = (v - x[k - 1]) / (x[k] - x[k - 1])
        out_x.append(v)
        cols.append(e[:, k - 1] + t * (e[:, k] - e[:, k - 1]))
    out_x += list(x[keep])
    cols += [e[:, i] for i in np.nonzero(keep)[0]]
    k = min(max(int(np.searchsorted(x, hi)), 1), len(x) - 1)
    t = (hi - x[k - 1]) / (x[k] - x[k - 1])
    out_x.append(hi)
    cols.append(e[:, k - 1] + t * (e[:, k] - e[:, k - 1]))
    return np.asarray(out_x), np.column_stack(cols)


def mesh_columns():
    """Corner s (root) and a (tip) of LIMB-ROOT's limb element columns (dens 1, the base mesh the fields come from),
    and the layers through the thickness. Read from the deck builders (no solve)."""
    sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_root"))
    import root2d as R  # noqa: E402
    import tip2d as TP  # noqa: E402
    out = {}
    # LIMB-CROWN2 (12-12): the root fields are on the retainer crown f_R300e (the field file's summary.geo): same deck
    geo = json.loads((SRC / "root_full.json").read_text(encoding="utf-8"))["summary"].get("geo", "cad")
    for kind, mk in (("root", lambda st: R.root_case(st, geo=geo)), ("tip", TP.tip_case)):
        c = mk("full")
        L = c["L"]
        X = np.asarray(c["deck"].nodes, float)
        cols = X[L[0::2, 0] - 1, 0]
        layers = X[L[0, 0::2] - 1, 1]
        out[kind] = dict(cols=[round(float(v), 5) for v in cols], n_layers=int(len(layers) - 1),
                         layer_n=[round(float(v), 5) for v in layers])
    return out


def _tip_exit_s():
    """s of the tip field's exit edge (a = 0): the CAD clamp mouth since TWIN-GAB5 (the tip field file's summary exit_s),
    182 for LIMB-ROOT's original fields."""
    js = json.loads((SRC / "tip_full.json").read_text(encoding="utf-8"))
    return float(js["summary"].get("exit_s", FREE_LENGTH))


def _grip(stn, exit_s, a_min, n):
    """TWIN-GAB5: the limb's beam strain between the free length (s 182) and the tip field's first column (exit_s + a_min):
    the straight tip carries the same end force, M(s) = M(182) - Fn (s - 182) (docs/fe/limb_root/tip_cad.py), bending
    linear through the thickness, every 2 mm (the stations drawn in the mesh view). x: s - 182."""
    sys.path.insert(0, str(REPO / "docs" / "fe" / "limb_root"))
    import tip_cad  # noqa: E402
    L = json.loads((REPO / "docs" / "fe" / "limb_root" / "loads_tip_cad.json").read_text(encoding="utf-8"))
    L0 = json.loads((REPO / "docs" / "fe" / "limb_root" / "loads.json").read_text(encoding="utf-8"))
    st, st0 = L["states"][stn], L0["states"][stn]
    hi = exit_s + a_min - FREE_LENGTH
    xs = sorted(set([0.0] + [float(v) for v in np.arange(2.0, hi, 2.0)] + [round(hi, 5)]))
    m182 = st0["tip_exit"]["M_Nmm"]
    top0, bot0 = st0["tip_exit"]["top_pct"], st0["tip_exit"]["bot_pct"]
    rows = []
    for nn in n:
        r = []
        for x in xs:
            k = tip_cad.m_at(st, FREE_LENGTH + x) / m182
            top, bot = top0 * k, bot0 * k
            r.append(round((top + bot) / 2 + (top - bot) / 2 * nn / 2.5, 6))
        rows.append(r)
    E = np.array(rows)
    return dict(x=[round(x, 5) for x in xs], eps_pct=rows, drawn_max_pct=round(float(E.max()), 6),
                drawn_min_pct=round(float(E.min()), 6),
                source="beam: M(182) - Fn (s - 182) on the straight tip, bending linear in n (TWIN-GAB5, tip_cad.py)")


def build():
    mesh = mesh_columns()
    exit_s = _tip_exit_s()
    tip_a_min = min(c for c in mesh["tip"]["cols"] if c >= EXIT_ZONE_A - 1e-9)
    files = {}
    states = {}
    for stn in STATES:
        rec = {}
        for kind in ("root", "tip"):
            p = SRC / f"{kind}_{stn}.json"
            raw = p.read_bytes()
            files[p.name] = hashlib.sha256(raw).hexdigest()[:16]
            js = json.loads(raw)
            x, n, e = _grid(js)
            sm = js["summary"]
            top, bot = len(n) - 1, 0
            assert abs(n[top] - 2.5) < 1e-9 and abs(n[bot] + 2.5) < 1e-9
            if kind == "root":
                lo, hi = float(x[0]), ROOT_S_MAX
                peaks = dict(top_max_pct=sm["top_max_pct"], top_at=sm["top_max_s"],
                             bot_min_pct=sm["bot_min_pct"], bot_at=sm["bot_min_s"])
            else:
                lo, hi = tip_a_min, float(x[-1])
                ez = sm["exit_zone"]
                peaks = dict(top_max_pct=ez["top_max_pct"], top_at=ez["top_at"],
                             bot_min_pct=ez["bot_min_pct"], bot_at=ez["bot_at"])
                faces = (ez.get("max_face", "top"), ez.get("min_face", "bot"))  # TWIN-GAB5: the face each extreme is on
            xc, ec = _cut(x, e, lo, hi)
            g_max, g_min = float(np.nanmax(ec)), float(np.nanmin(ec))
            # the grid never exceeds the table's extrema (both read the same nodal solution)
            if g_max > peaks["top_max_pct"] + 2e-5 or g_min < peaks["bot_min_pct"] - 2e-5:
                raise ValueError(f"{kind} {stn}: grid {g_min:.5f}..{g_max:.5f} beyond the table's "
                                 f"{peaks['bot_min_pct']:.5f}..{peaks['top_max_pct']:.5f}")
            # the field files round the grid to 5 decimals: a grid value at the peak node can read up to 5e-6 points
            # over the table's 6+ decimal extremum (rear_stop_E40 0.71228 vs 0.712275); clip that rounding back
            ec = np.clip(ec, peaks["bot_min_pct"], peaks["top_max_pct"])
            fmax, fmin = faces if kind == "tip" else ("top", "bot")
            xc, ec = _insert(xc, ec, peaks["top_at"], top if fmax == "top" else bot, peaks["top_max_pct"])
            xc, ec = _insert(xc, ec, peaks["bot_at"], bot if fmin == "bot" else top, peaks["bot_min_pct"])
            assert np.all(np.diff(xc) > 0) and not np.isnan(ec).any()
            rec[kind] = dict(x=[round(float(v), 5) for v in xc],
                             eps_pct=[[round(float(v), 6) for v in row] for row in ec],
                             peaks={k: round(float(v), 6) for k, v in peaks.items()},
                             drawn_max_pct=round(float(ec.max()), 6), drawn_min_pct=round(float(ec.min()), 6))
            if kind == "root":
                cs = js.get("contact_strain") or {}
                # LIMB-CROWN2 (f_R300e): bending + the contact's own surface term on the drawn crown, its verdict against 0.77 %
                rec[kind]["contact_strain"] = {k: cs.get(k) for k in ("hertz_total_min_pct", "bending_part_pct",
                                                                       "contact_part_pct", "base_grid_min_pct",
                                                                       "contact_s", "limit_pct", "verdict")}
                rec[kind]["source"] = js.get("source")
                rec[kind]["geo"] = sm.get("geo")
            rec["E_MPa"] = float(sm["E1"])
        if exit_s > FREE_LENGTH + 1e-6:
            rec["grip"] = _grip(stn, exit_s, tip_a_min, [-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5])
        states[stn] = rec
    res = json.loads((REPO / "docs" / "fe" / "limb" / "fe_limb_results.json").read_text(encoding="utf-8"))
    # LIMB-TWIN: the crown + TPU field also holds the root segment's nodes (s 0..22); the mesh columns are the free
    # elastica's 60 elements, as before (free span from free_span_start_mm, 0 for the 12-09 rigid clamp)
    s_free0 = float(res["model"].get("free_span_start_mm", 0.0))
    s_b = [round(float(v), 4) for v in res["states"]["latched"]["field"]["s"] if v >= s_free0 - 1e-9]
    return dict(
        format="px2.limb_root_twin", version=1, source=("LIMB-ROOT (docs/handoffs/LIMB-ROOT.md, data/fe_fields/limb_root); root on LIMB-CROWN2's retainer "
                "crown f_R300e (docs/handoffs/LIMB-CROWN2.md, docs/fe/limb_crown/results.json)"),
        label="simulated (twin p2_sized loads), material assumed (nominal, mu 0.2), geometry CAD; 2D plane-stress "
              "section result, constant across the width",
        material_range=("E2 6.5-12 GPa, G12 2.8-4.8 GPa (assumed): compression face under the crown -0.693..-0.695 % "
                        "at full draw (LIMB-CROWN2 section 1b)"),
        frame=("s: arc length along the limb from the clamp point B (the twin rig's contract root point; LIMB-ROOT's "
               f"root frame); a = s - {exit_s:g} (tip, from the LimbClamp mouth, + into the slot); grip: x = s - 182 "
               "(beam, between the free length and the tip field); n: offset toward the tension face"),
        n=[-2.5, -2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0, 2.5],
        root_s_range=[-58.0, ROOT_S_MAX], tip_a_range=[tip_a_min, 17.0], free_length_mm=FREE_LENGTH,
        tip_exit_s_mm=exit_s,  # TWIN-GAB5: the tip field's a = 0 (the CAD clamp mouth)
        handover=(f"root s > 30 and tip a < {tip_a_min}: FE-LIMB's beam field (LIMB-ROOT beam checks: root s 30 -0.5..-2.2 %, "
                  "tip a -15 -1.7..-2.3 %; the tip's exit zone starts at a -3)"),
        case_map=CASE_MAP,
        allowable_pct=0.77, display_allowable_pct=0.78,
        states=states,
        mesh=dict(mesh, beam_stations_s=s_b,
                  note="root/tip: LIMB-ROOT's base-mesh CPS8R limb columns and 16 layers (the mesh the fields come "
                       "from); free length: FE-LIMB's beam element stations (draw_force elastica, 60 elements)"),
        source_files=files,
    )


def main():
    js = build()
    OUT.write_text(json.dumps(js, separators=(",", ":")), encoding="utf-8", newline="\n")
    print(OUT, OUT.stat().st_size, "bytes")
    for stn, r in js["states"].items():
        print(stn, {k: (r[k]["drawn_max_pct"], r[k]["drawn_min_pct"], len(r[k]["x"])) for k in ("root", "tip")})
    print("mesh cols", {k: len(v["cols"]) for k, v in js["mesh"].items() if isinstance(v, dict)})


if __name__ == "__main__":
    main()
