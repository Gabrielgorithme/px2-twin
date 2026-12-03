"""TRIG-MFG: TRIG-CHK2 pass 3's metal-only block check (docs/trigger_chk2/chk2v3_metal_block.py, unchanged solver) on
the TRIG-MFG block variants (docs/trigger_mfg/block_geom.py: 'lobe' rejected, 'pin' chosen): glue zero, floor and
end wall as unilateral contacts, roller at 7 points latch -> release tangent, N_st run maxima and D12 corner maxima,
friction +-0.005. The capture feature (lobe arc / dowel) has no contact pairs: if a seated equilibrium exists without
it (LCP solved, no violation), it carries nothing in service and is the backstop that replaces TRIG-FIX's lips.
Variant 'pinhole' = 'pin' with the block's Ø1.05 dowel hole meshed as a void (the 2D section at the roller's
mid-plane cuts through it); the dowel itself is a hand check in the handoff.

    python docs/trigger_mfg/mfg_block_fe.py lobe:1 lobe:2 pin:1 pin:2 pinhole:1 pinhole:2   -> docs/trigger_mfg/mfg_block_fe.json
Loads simulated (TRIG-FIX run maxima); stresses assumed (2D plane strain, rigid contact); nothing measured.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs" / "trigger_chk2"))

import block_geom as BG  # noqa: E402
import chk2v2_peel_block as PB  # noqa: E402
import chk2v3_metal_block as MB  # noqa: E402

OUT = HERE / "mfg_block_fe.json"


def _with_pin_hole():
    """Mesh the block's Ø1.05 dowel hole as a void (staircase, empty in service: the dowel carries nothing)."""
    import numpy as np
    base = MB.DryBlock.mat

    def mat(self, u, v):
        if (u - BG.PIN_UV[0]) ** 2 + (v - BG.PIN_UV[1]) ** 2 < (BG.PIN_HOLE / 2) ** 2:
            return 0
        return base(self, u, v)
    MB.DryBlock.mat = mat
    return np


def run(job):
    variant, level = job
    if variant == "pinhole":
        _with_pin_hole()
        variant = "pin"
    blade, body = BG.geometry(variant)
    uv = [PB.to_uv(p) for p in blade.exterior.coords]
    if variant in ("pin", "relief"):                                 # end-wall contact line on the block as cut
        MB.U_END = max(u for u, v in uv if 0.5 < v < 1.75)
    PB.geometry = lambda: (blade, body)
    r = MB.run(level)
    r["variant"] = job[0]
    return r


def main(argv):
    from concurrent.futures import ProcessPoolExecutor
    jobs = [(a.split(":")[0], int(a.split(":")[1])) for a in argv] or [("pin", 1), ("pin", 2)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        allres = list(ex.map(run, jobs))
    prev = json.loads(OUT.read_text()) if OUT.exists() else {}
    out = {"doc": __doc__.split("\n\n")[0], "geometry_pin": BG.checks(), "N_st_run_max_N": MB.N_ST,
           "N_st_corner_max_N": MB.N_ST_CORNER, "levels": prev.get("levels", {}),
           "reference_pass3_L2_600_run_max": prev.get("reference_pass3_L2_600_run_max")}
    for r in allres:
        summ = {}
        for F in (517, 600):
            for tag in ("run_max", "corner_max"):
                sub = [c for c in r["cases"] if c["F"] == F and c["case"] == tag]
                summ[f"{F}_{tag}"] = {
                    "floor_R_N_max": max(c["floor"]["R_N_over_roller_width"] for c in sub),
                    "floor_p_peak_inner_MPa": max(c["floor"]["p_peak_inner_MPa"] for c in sub),
                    "floor_contact_len_min_mm": min(c["floor"]["contact_len_mm"] for c in sub),
                    "floor_contact_spans": sorted({tuple(c["floor"]["contact_from_to"]) for c in sub}),
                    "end_R_N_max": max(c["end_wall"]["R_N_over_roller_width"] for c in sub),
                    "end_p_peak_inner_MPa": max(c["end_wall"]["p_peak_inner_MPa"] for c in sub),
                    "al_vm_near_max_MPa": max(c["al_vm_near_max_MPa"] for c in sub),
                    "al_vm_near_p95_MPa": max(c["al_vm_near_p95_MPa"] for c in sub),
                    "lcp_viol_um_max": max(c["lcp_viol_um"] for c in sub)}
        key = f"{r['variant']}_L{r['level']}"
        out["levels"][key] = {k: r[k] for k in ("n_nodes", "pairs", "floor_backed_u", "end_wall_v")}
        out["levels"][key]["summary"] = summ
    OUT.write_text(json.dumps(out, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")
    for lv, r in out["levels"].items():
        print("level", lv, r["n_nodes"], r["pairs"], r["floor_backed_u"], r["end_wall_v"])
        for k, v in r["summary"].items():
            print(" ", k, v)


if __name__ == "__main__":
    main(sys.argv[1:])
