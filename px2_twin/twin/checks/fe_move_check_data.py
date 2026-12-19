"""FE-MOVE check data generator for GPU-MOVE: writes live_u for 5 named samples of the default setting.

Outputs under data/fe_fields/SliderBody_MidPlateV2/_check/ (the main export), or, with ``--mesh-set <set>``, under
data/fe_fields/SliderBody_MidPlateV2/<set>/_check/ for the mesh-set variant of the field (TWIN-FE-PICK's
``<part>/<set>/<stem>.json``; TOY-FE decision 17: one list per mesh set, /api/fe_check?mesh_set= picks it):
  - moving_5samples.f32  (5 x n_full float32 array in vertex order)
  - moving_5samples.json (sample indices, pins, expected peaks)
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from px2_twin.twin.effort_timeline import sample_loads
from px2_twin.twin.fe_fields import FE_FIELDS_DIR, evaluate_field_scale
from px2_twin.twin.fe_moving import live_u, load_moving_encoded
from px2_twin.twin.service import TwinService


def generate(out_dir: Path | None = None, mesh_set: str | None = None) -> dict:
    part_dir = FE_FIELDS_DIR / "SliderBody_MidPlateV2"
    if mesh_set:
        part_dir = part_dir / mesh_set  # the variant's meta; its moving files resolve below like the main ones
    jp = part_dir / "L1_cocking_MID_BR_pick_7075.json"
    meta = json.loads(jp.read_text(encoding="utf-8"))
    sc = meta["scaling"]
    if mesh_set:
        assert meta.get("mesh_set") == mesh_set, f"variant {jp} is on {meta.get('mesh_set')!r}, not {mesh_set!r}"
    assert sc["mode"] == "moving", f"expected moving mode, got {sc.get('mode')!r}"

    svc = TwinService()
    svc.warm("p2_pick")
    tl = json.loads(svc.timeline("p2_pick", bolt_gr=250, ea_kN=300, n=241, ringdown=True, smooth=True))
    samps = tl["samples"]

    active = [i for i, s in enumerate(samps) if "carriage_N1_N" in (s.get("scalars") or {})]
    neg_n2 = [i for i in active if samps[i]["phase"] == "draw" and samps[i]["scalars"]["carriage_N2_N"]["value"] < 0.0]
    pos_n2 = [i for i in active if samps[i]["phase"] == "draw" and samps[i]["scalars"]["carriage_N2_N"]["value"] > 0.0]
    latch_close = [i for i in active if samps[i]["phase"] == "latch"]
    peak_idx = max(active, key=lambda i: abs(samps[i]["scalars"]["carriage_N1_N"]["value"]))

    picked = [
        ("draw_start", active[0]),
        ("draw_early_neg_n2", neg_n2[len(neg_n2) // 2]),
        ("draw_mid_pos_n2", pos_n2[len(pos_n2) // 2]),
        ("latch_approach", latch_close[0]),
        ("latch_peak_n1", peak_idx),
    ]

    mv_files = sc["files"]
    c_path = part_dir / mv_files["coarse"] if (part_dir / mv_files["coarse"]).is_file() else FE_FIELDS_DIR / mv_files["coarse"]
    f_path = part_dir / mv_files["fine"] if (part_dir / mv_files["fine"]).is_file() else FE_FIELDS_DIR / mv_files["fine"]
    r_path = part_dir / mv_files["row"] if (part_dir / mv_files["row"]).is_file() else FE_FIELDS_DIR / mv_files["row"]
    enc = load_moving_encoded(c_path, f_path, r_path, sc["axis"])
    al = float(meta["allowable_MPa"])

    rows_u = []
    rows_meta = []
    for label, idx in picked:
        s = samps[idx]
        sl = sample_loads(s)
        ev = evaluate_field_scale(meta, sl, sample=s, base_dir=FE_FIELDS_DIR, part_dir=part_dir)
        pins = [(float(q), float(f)) for q, f in ev["pins"]]
        u_arr = live_u(enc, pins, 1.0 / al).astype("<f4")
        rows_u.append(u_arr)
        rows_meta.append({
            "name": label,
            "sample_index": int(idx),
            "u_timeline": round(float(s["u"]), 6),
            "phase": s["phase"],
            "segment": s["segment"],
            "rear_pin_x_B": round(float(s["poses"]["carriage"]["origin_B"][0]), 4),
            "N1_N": round(float(s["scalars"]["carriage_N1_N"]["value"]), 4),
            "N2_N": round(float(s["scalars"]["carriage_N2_N"]["value"]), 4),
            "pins": ev["pins"],
            "status": ev["status"],
            "u_peak_live": ev["u_peak_live"],
            "max_u_f32": round(float(u_arr.max()), 6),
        })

    dest = Path(out_dir) if out_dir is not None else (part_dir / "_check")
    dest.mkdir(parents=True, exist_ok=True)
    stacked = np.stack(rows_u, axis=0).astype("<f4")
    (dest / "moving_5samples.f32").write_bytes(stacked.tobytes())
    summary = {
        "format": "px2.fe_move_check",
        "version": "1.0",
        "field_id": "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075",
        "part": meta["part"],
        "n_samples": len(picked),
        "n_vertices": int(stacked.shape[1]),
        "dtype": "float32",
        **({"mesh_set": mesh_set} if mesh_set else {}),
        "twin_request": {"build": "p2_pick", "bolt_gr": 250, "ea_kN": 300, "n": 241, "ringdown": True, "smooth": True},
        "file": "moving_5samples.f32",
        "samples": rows_meta,
    }
    (dest / "moving_5samples.json").write_text(json.dumps(summary, indent=1), encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--mesh-set", default=None, help="write the list of the field's mesh-set variant (<part>/<set>/_check/)")
    res = generate(mesh_set=ap.parse_args().mesh_set)
    print(json.dumps(res, indent=1))
