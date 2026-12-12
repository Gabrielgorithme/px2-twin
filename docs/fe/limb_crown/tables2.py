"""LIMB-CROWN2 options table: one-sided rockers (apex moved rearward on the boss) and two widened-boss probes, from the
cached solves (scratch/limb_root) via LIMB-CROWN's tables.row (post_root + LIMB-ROOT 5d decomposition).
Run: PYTHONPATH=. python docs/fe/limb_crown/tables2.py [extra]  -> prints markdown, writes docs/fe/limb_crown/summary2.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "fe" / "limb_root"))
sys.path.insert(0, str(HERE))  # first: limb_root has its own tables.py
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("crown_tables", HERE / "tables.py")  # not limb_root/tables.py
_ct = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ct)
row = _ct.row
import crowns  # noqa: E402

TARGET, LIM = 0.70, 0.77
GEOS = ["b3_drawn", "c_R200", "c_R250", "c_R300", "c_R350", "w_R450", "w_R600", "f_R300", "f_R300e", "f_R450", "f_R600"]


def main():
    out = {}
    print("| crown | apex shift rearward, mm | fits the 11.4 mm boss | state | compression face, % (bending + contact) | "
          "FE grid min, % | tension face, % | p max FE / flat, MPa | tau max, MPa | contact s, mm | "
          "tangent / smooth end, deg (spare) | full-draw verdict vs 0.70 / 0.77 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    extra = [json.loads(a) for a in sys.argv[1:]]
    cases = [dict(geo=g, state=s) for g in GEOS for s in ("full", "rear_stop")] + extra
    for kw in cases:
        try:
            o = row(**kw)
        except Exception as e:  # noqa: BLE001
            print(f"| {kw} | not readable: {e} |")
            continue
        if o is None:
            continue
        g = crowns.OPTIONS[kw["geo"]]()
        k = "|".join(f"{a}={kw[a] if a != 'cushion' else 'TPU30'}" for a in sorted(kw))
        o["apex_shift_mm"], o["fits_boss"] = getattr(g, "apex_shift", 0.0), g.fits_boss
        out[k] = o
        comp = -o["comp_total_pct"]
        st = kw["state"] + "".join(f" {a} {kw[a]}" for a in ("mat", "dens") if a in kw) + (" cushion" if "cushion" in kw else "")
        if kw["state"].startswith("full"):
            v = ("PASS 0.70" if comp <= TARGET else "over 0.70") + (", PASS 0.77" if comp <= LIM else ", FAIL 0.77")
        else:
            v = "WARN (rear stop)" if comp > LIM else "under 0.77"
        v += ", tau " + ("ok" if abs(o["tau_max_MPa"]) <= 15 else "FAIL") + ", slope " + ("ok" if o["crown_margin_deg"] >= 2 else "short")
        print(f"| {kw['geo']} | {o['apex_shift_mm']:.2f} | {'yes' if g.fits_boss else 'no'} | {st} | {o['comp_total_pct']:.3f} "
              f"({o['bending_pct']:.3f} {o['contact_part_pct']:+.3f}) | {o['fe_min_pct']:.3f} | {o['top_max_pct']:.3f} | "
              f"{o['p_max_MPa']:.1f} / {o['p_crown_max_flat_MPa']:.1f} | {abs(o['tau_max_MPa']):.1f} | "
              f"{o['contact_s'][0]:.2f}..{o['contact_s'][1]:.2f} | {o['limb_tangent_at_contact_deg']:.2f} / "
              f"{o['crown_front_tangent_deg']:.2f} ({o['crown_margin_deg']:.2f}) | {v} |")
    (HERE / "summary2.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
