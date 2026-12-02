"""TRIG-14 (audit 1, finding 2): write the route (b) inputs as committed data CORE can cite.

  nut_pivot_nutv2_outline_B.json   CAD NutV2-1 outline, face y +3.4 (band 1.5..3.4), frame B points, chord 0.001 mm,
                                   read by TRIG-16's reader from the merged CAD-02 snapshot (2026-12-01_asbuilt.json).
  nut_pivot_v3b16_spec.json        trigger_v3.generate(parameters of trigger_v3_candidate + nut_base "cad_nutv2",
                                   nut_base_outline_B = the file above, nut_pivot_B = the CAD bore B(-185.9867, 16.0)).
                                   Same format as data/cad_snapshots/trigger_v3_candidate.json.

The spec regenerates bit-identically from its own "parameters" (test_trig14). Run from the repository root:
    python -m docs.trigger_v3.make_v3b16_spec      (or: python docs/trigger_v3/make_v3b16_spec.py)
"""
import json
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "docs" / "trigger_v3"))

OUT = ROOT / "docs" / "trigger_v3"
CAD_BORE_16 = [-185.9867, 16.0]


def build():
    import nut_pivot_cases as C
    from px2_twin.sims.latch_contact import trigger_v3 as G
    outline = C.nutv2_outline_B()          # unrounded: the exact points the TRIG-14 runs used
    params = {**C.V3_SPEC["parameters"], "nut_base": "cad_nutv2", "nut_base_outline_B": outline,
              "nut_pivot_B": list(CAD_BORE_16)}
    spec = {"generator": C.V3_SPEC["generator"], "parameters": params,
            "note": ("Generated: do not edit by hand. Regenerate with trigger_v3.generate(parameters). TRIG-14 route (b): "
                     "v3 candidate re-derived on the CAD NutV2 outline about the CAD bore B(-185.9867, 16.0)."),
            **G.generate(params)}
    out_doc = {"note": ("CAD NutV2-1 outline, face y +3.4 (band 1.5..3.4, no slot), frame B (x, z) mm, chord 0.001 mm, "
                        "read with px2_twin.sims.latch_contact.asbuilt_geometry from data/cad_snapshots/2026-12-01_asbuilt.json "
                        "(merged CAD-02). Geometry: CAD."),
               "bore_B": CAD_BORE_16, "points_B": outline}
    return out_doc, spec


if __name__ == "__main__":
    o, s = build()
    (OUT / "nut_pivot_nutv2_outline_B.json").write_text(json.dumps(o, indent=1), encoding="utf-8", newline="\n")
    (OUT / "nut_pivot_v3b16_spec.json").write_text(json.dumps(s, indent=1), encoding="utf-8", newline="\n")
    print(len(o["points_B"]), "outline points;", {k: len(v) for k, v in s["profiles_rel_B"].items()})
