"""STRING-SWING: the string's one load and its band, from runs.json. Writes load.json.

    python -m docs.dryfire.swing.load
Each run gives one number: the string's highest force at its cam post over the 60 ms. The second swing is chaotic (a string 0.01 mm higher at
the nut moves it by hundreds of N), so no single run is the answer: the 30 drawn sets are read as a crowd, all at rule 28's cord (EA 313 kN).
design = the 90th percentile with the guide in the way, to the nearest 50 N; typical = the median; band = lowest and highest draw."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def top(r: dict, k: str = "string_cam") -> float:
    return max(r[f"{k}_first"][0], r[f"{k}_later"][0])


def stats(rs: list[dict]) -> dict:
    v = np.array([top(r) for r in rs])
    f, s = (np.array([r[f"string_cam_{k}"][0] for r in rs]) for k in ("first", "later"))
    q = lambda x: dict(zip(("low", "p10", "median", "p90", "high"), np.percentile(x, (0, 10, 50, 90, 100)).round(0)))  # noqa: E731
    late = [r["string_cam_later"][1] for r in rs]
    rng = np.random.default_rng(1)
    b = np.percentile(rng.choice(v, (4000, len(v))), 90, axis=1)
    return dict(runs=len(v), peak_N=q(v), first_swing_N=q(f), later_N=q(s), later_peak_in_second_swing=int(sum(t < 25 for t in late)), later_swing_is_the_higher=int((s > f).sum()),
                p90_sampling_error_N=np.percentile(b, (5, 95)).round(0).tolist())


def main() -> dict:
    d = json.loads((HERE / "runs.json").read_text(encoding="utf-8"))
    pairs = [k for k in d if k.startswith("draw") and "no contact" not in k and f"{k}, no contact" in d]
    a, b = stats([d[k] for k in pairs]), stats([d[f"{k}, no contact"] for k in pairs])
    near = [k for k in d if k == "likely" or k.startswith("nut ") and "no contact" not in k]
    out = dict(label="simulated on assumed inputs; per side, at the cam post, limb E 37 GPa, EA 313 kN", design_N=round(a["peak_N"]["p90"] / 50) * 50.0, typical_N=round(a["peak_N"]["median"] / 50) * 50.0,
               with_guide=a, no_contact=b, guide_raises_the_peak_in=int(sum(top(d[k]) > top(d[f"{k}, no contact"]) + 1 for k in pairs)),
               cut_short={k: d[k]["valid_to_ms"] for k in d if isinstance(d[k], dict) and d[k].get("valid_to_ms", 60) < 59.9},
               others={k: {w: [round(float(np.percentile([d[n][f"{q}_{w}"][0] for n in pairs], p))) for p in (0, 50, 100)] for w in ("first", "later")} for k, q in (("cable", "cable"), ("axle", "axle"), ("limb end", "limb_end"))},
               same_case_string_height_within_20_um={k: top(d[k]) for k in near}, other_cords={k: top(v) for k, v in d.items() if k.startswith("EA ")},
               guide_push_N=[round(float(np.percentile([d[k]["guide_push_N"] for k in pairs], p))) for p in (0, 50, 90, 100)])
    (HERE / "load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
