"""STR-13: the anchors CAD-10 gives in place of STR-02's moved anchors, each solved exactly (no interpolation).

Every point is read from data/cad_snapshots/2026-12-01_anchor_envelope.json (CAD-10 r4, merged):
- anchors["roomy_pair_for_B(-165,-15)"]["point"]: B(-170.5, +-31.0), in place of B(-165, -15) (SUP 17:25);
- anchors["envelope_and_nearest"][...]["recommended_nearest"]["point"] for B(-95, 60), B(-95, 75) and the two
  readings CAD-10 gives for B(-95, 67.5) (one on each neighbour's cam path);
- B(-115, 45), the STR-02 max-fill pick, as it stands (CAD-10: inside the envelope; 'no carrier drawn').
At each point only the cable length moves (the anchor is fixed), on the strain line of each family.
"""

from __future__ import annotations

import json

from shapely.geometry import Point

from px2_twin.sims.string_opt.buildable import OUT, envelope, pattern_search, read_rows, ROOT


def points() -> list[dict]:
    env = envelope()
    a = env["anchors"]
    out = [dict(name="roomy_pair_for_B(-165,-15)", replaces="B(-165, -15)", point=a["roomy_pair_for_B(-165,-15)"]["point"],
                label="body-plate bracket 18.5 mm out from OutPlateV2 (CAD-10 r4)")]
    for e in a["envelope_and_nearest"]:
        p = e["recommended_nearest"]["point"]
        if e["anchor"] == [-165.0, -15.0]:
            continue  # superseded by the roomy pair (SUP 2026-12-01 17:25)
        if e["anchor"] == [-115.0, 45.0]:
            out.append(dict(name="B(-115,45)", replaces="STR-02 max-fill pick", point=p, label="no carrier drawn"))
            continue
        out.append(dict(name=f"nearest_to_B({e['anchor'][0]:g},{e['anchor'][1]:g})_{e['case']}",
                        replaces=f"B({e['anchor'][0]:g}, {e['anchor'][1]:g})", point=p,
                        label="between-limbs bracket (CAD-10 recommended nearest)"))
    return out


def _seed_ls(x: float, y: float) -> tuple[float, float]:
    """Cable length and primary of the nearest STR-02 mesh-track row with a valid-ish solve."""
    rows = [r for r in read_rows(ROOT / "docs" / "strings" / "map_sweep.csv") if r.get("track") == "mesh"
            and r.get("Ls_abs_req_mm") is not None and r.get("status") == "ok"]
    r = min(rows, key=lambda r: (r["post_x"] - x) ** 2 + (r["post_y"] - y) ** 2 + 0.01 * (r.get("dLp_mm") or 0) ** 2)
    return float(r["Ls_abs_req_mm"]), float(r["dLp_mm"])


def run_points(store, workers: int, families=("P1_w30", "P1_w25", "P2")) -> dict:
    res_path = OUT / "points_results.json"
    res = json.loads(res_path.read_text()) if res_path.exists() else {}
    for p in points():
        x, y = float(p["point"][0]), float(p["point"][1])
        reg = Point(x, y).buffer(1e-3)
        ls0, d0 = _seed_ls(x, y)
        for fam in families:
            key = f"{p['name']}|{fam}"
            if key in res:
                continue
            sr = pattern_search(store, reg, fam, (x, y, ls0, d0 + (22.0 if fam == "P2" else 0.0)), workers,
                                steps=((0, 6.0), (0, 3.0), (0, 1.5), (0, 0.75)), log=lambda s: print(s, flush=True))
            b = sr["best"]
            res[key] = dict(p, x=x, y=y, ls=b["ls"], E=b["E"], dLp=b["row"].get("dLp_mm"), history=sr["history"],
                            why_last=b["ev"].get("why"), flat_last=b["ev"].get("flat"))
            res_path.write_text(json.dumps(res, indent=1))
            print(key, res[key]["E"], b["ls"], flush=True)
    return res
