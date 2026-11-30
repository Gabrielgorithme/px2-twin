"""Loader for the PX2 latch run files (gzip JSON written by docs/trigger_v2/gate3_tolerance.py).

Start every plot, video or analysis of the Gate 3 runs from here. Schema: README.md in this folder.

    from load import load_run, pose, index_runs
    run = load_run("audit_out/review_runs/corners/nominal_mu0.15.json.gz")
    run.frames["nut_deg"]            # numpy array, one value per frame
    polys = pose(run, 200)           # every part polygon placed at frame 200 (Frame B, mm)

CLI (from DigitalTwin/):
    python docs/trigger_v2/viz/load.py index audit_out/review_runs audit_out/review_runs/index.csv
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

PARTS = ("nut", "sear", "trigger")
SCALAR_KEYS = ("t_mm", "nut_deg", "sear_deg", "trigger_deg", "N_ns_N", "N_st_N", "F_trigger_N")
VEC_KEYS = ("rear_pin_B", "string_B", "contact_ns_B", "fn_ns_B", "contact_st_B", "fn_st_B")
CURVE_KEYS = ("trigger_deg", "sear_deg", "nut_deg", "N_ns_N", "N_st_N", "F_trigger_N", "neutral_deg")


@dataclass
class Run:
    path: Path
    case: str
    mu: float
    raw: dict
    pivots: dict[str, np.ndarray]                 # part -> (2,) pivot in B
    rest: dict[str, np.ndarray]                   # part -> (n,2) outline in B at sim angle 0
    rest_sear_vs_nut: list[np.ndarray]            # sear rings the nut sees (centre plate + cross dowel), B at 0
    frames: dict[str, np.ndarray] = field(default_factory=dict)
    curve: dict[str, np.ndarray] = field(default_factory=dict)

    @property
    def summary(self) -> dict:
        return self.raw["summary"]

    @property
    def perturbation(self) -> dict:
        return self.raw.get("perturbation", {})

    def phase_slice(self, phase: str) -> np.ndarray:
        return np.flatnonzero(self.frames["phase"] == phase)

    def latched_index(self) -> int | None:
        """Last pull-away frame with a nut-sear contact (the latched pose the checks use)."""
        idx = [i for i in self.phase_slice("pull_away") if not np.isnan(self.frames["contact_ns_B"][i, 0])]
        return idx[-1] if idx else None

    def rel(self, part: str) -> np.ndarray:
        """Outline relative to its pivot (the generator's profiles_rel_B)."""
        return self.rest[part] - self.pivots[part]


def _vec(rows, key) -> np.ndarray:
    out = np.full((len(rows), 2), np.nan)
    for i, f in enumerate(rows):
        v = f.get(key)
        if v is not None:
            out[i] = v
    return out


def load_run(path: str | Path) -> Run:
    path = Path(path)
    with gzip.open(path, "rt") as fh:
        d = json.load(fh)
    piv = {k: np.asarray(v, float) for k, v in d["pivots_B"].items()}
    rest = {k: np.asarray(d["polygons_B_at_rest"][k], float) for k in PARTS}
    svn = [np.asarray(r, float) for r in d["polygons_B_at_rest"].get("sear_vs_nut") or []]
    fr = d["frames"]
    frames = {k: np.array([np.nan if f.get(k) is None else f[k] for f in fr], float) for k in SCALAR_KEYS}
    frames.update({k: _vec(fr, k) for k in VEC_KEYS})
    frames["phase"] = np.array([f["phase"] for f in fr])
    frames["holder"] = np.array([f.get("holder") or "" for f in fr])
    tc = d.get("trigger_curve") or []
    curve = {k: np.array([np.nan if s.get(k) is None else s[k] for s in tc], float) for k in CURVE_KEYS}
    curve["sear_held"] = np.array([bool(s.get("sear_held")) for s in tc])
    return Run(path, d["case"], float(d["mu"]), d, piv, rest, svn, frames, curve)


def place_abs(poly_rest: np.ndarray, pivot: np.ndarray, deg: float) -> np.ndarray:
    """Rotate an outline given in B at sim angle 0 to sim angle `deg`: parts turn by -deg about their pivot in B
    (same convention as px2_twin latch_contact._place_b)."""
    a = math.radians(-deg)
    c, s = math.cos(a), math.sin(a)
    r = poly_rest - pivot
    return np.column_stack([pivot[0] + r[:, 0] * c - r[:, 1] * s, pivot[1] + r[:, 0] * s + r[:, 1] * c])


def place(run: Run, part: str, deg: float) -> np.ndarray:
    return place_abs(run.rest[part], run.pivots[part], deg)


def angles_at(run: Run, i: int) -> dict[str, float]:
    f = run.frames
    return {"nut": float(f["nut_deg"][i]), "sear": float(f["sear_deg"][i]), "trigger": float(f["trigger_deg"][i])}


def pose(run: Run, i: int) -> dict[str, object]:
    """All part outlines (B, mm) at frame i, plus the sear rings the nut meets."""
    ang = angles_at(run, i)
    out: dict[str, object] = {p: place(run, p, ang[p]) for p in PARTS}
    out["sear_vs_nut"] = [place_abs(r, run.pivots["sear"], ang["sear"]) for r in run.rest_sear_vs_nut]
    return out


# ---------------- index ----------------
INDEX_COLS = ("file", "set", "case", "mu", "captured", "released", "break_deg", "neutral_deg", "pull_N", "N_ns", "N_st",
              "max_interf_mm", "interf_what", "min_push_deg", "th_rear", "R1_ns_corner_mm", "R3_engagement_mm",
              "R4_st_corner_mm", "R14", "travel_step_mm", "trigger_step_deg", "n_frames",
              "tol_ns_face_mm", "tol_st_face_mm", "nose_dx", "nose_dz", "tail_dx", "tail_dz", "off_nut", "off_sear",
              "off_trigger", "edge_break_mm", "piv_nut_dx", "piv_nut_dz", "piv_sear_dx", "piv_sear_dz", "piv_trig_dx",
              "piv_trig_dz")


def _row(path: Path, root: Path) -> dict:
    with gzip.open(path, "rt") as fh:
        d = json.load(fh)
    s, dev = d["summary"], d.get("perturbation") or {}
    al = s.get("at_latch") or {}
    ns, st = al.get("ns") or {}, al.get("st") or {}
    ck = s.get("checks", {})
    piv = dev.get("_piv") or {}
    g = lambda k, i=None, sub=None: (dev.get(k, {}) or {}).get(sub) if sub else ((dev.get(k) or [None, None])[i] if i is not None else dev.get(k))
    r14 = s.get("R14")
    return {
        "file": str(path.relative_to(root)).replace("\\", "/"), "set": path.parent.name, "case": s["case"], "mu": s["mu"],
        "captured": s["captured"], "released": s["released"], "break_deg": s["break_deg"], "neutral_deg": s["neutral_deg"],
        "pull_N": s["pull_N"], "N_ns": s["N_ns"], "N_st": s["N_st"], "max_interf_mm": s["max_interf_mm"],
        "interf_what": s.get("interf_what", ""), "min_push_deg": s["min_push_deg"], "th_rear": s["th_rear"],
        "R1_ns_corner_mm": min(ns.values()) if ns else None, "R3_engagement_mm": st.get("trigger"),
        "R4_st_corner_mm": (ck.get("latch_corner_contact") or {}).get("value"),
        "R14": (r14 or {}).get("status") if r14 else "",
        "travel_step_mm": d["solver"]["latch_travel_step_mm"], "trigger_step_deg": d["solver"]["latch_trigger_step_deg"],
        "n_frames": len(d["frames"]),
        "tol_ns_face_mm": dev.get("tol_ns_face_mm", 0.0), "tol_st_face_mm": dev.get("tol_st_face_mm", 0.0),
        "nose_dx": g("tol_nose_dowel_B", 0) or 0.0, "nose_dz": g("tol_nose_dowel_B", 1) or 0.0,
        "tail_dx": g("tol_tail_dowel_B", 0) or 0.0, "tail_dz": g("tol_tail_dowel_B", 1) or 0.0,
        "off_nut": g("tol_offset_mm", sub="nut") or 0.0, "off_sear": g("tol_offset_mm", sub="sear") or 0.0,
        "off_trigger": g("tol_offset_mm", sub="trigger") or 0.0,
        "edge_break_mm": dev.get("edge_break_mm", d["nominal_parameters"].get("edge_break_mm", 0.1)),
        "piv_nut_dx": (piv.get("nut") or [0, 0])[0], "piv_nut_dz": (piv.get("nut") or [0, 0])[1],
        "piv_sear_dx": (piv.get("sear") or [0, 0])[0], "piv_sear_dz": (piv.get("sear") or [0, 0])[1],
        "piv_trig_dx": (piv.get("trigger") or [0, 0])[0], "piv_trig_dz": (piv.get("trigger") or [0, 0])[1],
    }


def index_runs(runs_dir: str | Path, out_csv: str | Path) -> int:
    """One row per run file under runs_dir (recursive). Paths in the CSV are relative to runs_dir."""
    root = Path(runs_dir)
    files = sorted(root.rglob("*.json.gz"))
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=INDEX_COLS)
        w.writeheader()
        for p in files:
            w.writerow(_row(p, root))
    return len(files)


def read_index(index_csv: str | Path) -> list[dict]:
    with open(index_csv, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "index":
        print(f"indexed {index_runs(sys.argv[2], sys.argv[3])} runs -> {sys.argv[3]}")
    else:
        raise SystemExit(__doc__)
