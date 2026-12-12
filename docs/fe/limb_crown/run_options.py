"""LIMB-CROWN options batch: each candidate crown in LIMB-ROOT's 2D model (4 local CalculiX workers, one line per case).
Run: python docs/fe/limb_crown/run_options.py <batch>   -> docs/fe/limb_crown/results.json (merged by case key)"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "fe" / "limb_root"))
sys.path.insert(0, str(HERE.parents[2]))
OUT = HERE / "results.json"
TPU = dict(E=30.0, nu=0.45)  # TPU 95A, `assumed` (Shore 95A ~ 25-40 MPa)

BATCHES = {
    "options": [dict(state=s, geo=g) for g in ("a_R60", "a_R80", "b_R120", "b_R150", "b_R200w") for s in ("full", "rear_stop")],
    "b3": [dict(state=s, geo="b3_R140") for s in ("full", "rear_stop", "brace", "shot")],
    "b3_more": [dict(state=s, geo="b3_R140") for s in ("full_E40", "rear_stop_E40")],
    # (the E 40 states were also queued here by mistake while b3_more solved them: the two runs shared one deck and one
    # read a part-written result, so b3_R140's E 40 rows are discarded; the E 40 verdict rows are the drawn batch's)
    "b3_sens": [dict(state="full", geo="b3_R140", mat="soft"), dict(state="full", geo="b3_R140", mat="stiff"),
                dict(state="full", geo="b3_R140", cushion=True), dict(state="rear_stop", geo="b3_R140", cushion=True),
                dict(state="full", geo="b3_R140", dens=2), dict(state="full", geo="cad", cushion=True)],
    "drawn": [dict(state=s, geo="b3_drawn") for s in ("full", "rear_stop", "brace", "shot", "full_E40", "rear_stop_E40")],
    # LIMB-CROWN2 (12-12): one-sided rockers on the same boss
    "crown2": [dict(state=s, geo=g) for g in ("c_R200", "c_R250", "c_R300", "c_R350") for s in ("full", "rear_stop")],
    "crown2w": [dict(state="full", geo=g) for g in ("f_R450", "f_R300")],
    "crown2w_more": [dict(state="full", geo=g) for g in ("w_R450", "f_R600")]
    + [dict(state="rear_stop", geo=g) for g in ("c_R300", "c_R350")],
    # session 2 (Winder): the decisive full-draw cases first
    "crown2s2": [dict(state="full", geo=g) for g in ("f_R450", "f_R300", "c_R300", "c_R350")],
    # verification of the pick f_R300 (method of b3_sens / drawn: rear stop, mesh x2, material range, cushion, E 40)
    "f300_ver": [dict(state="full", geo="f_R300", dens=2), dict(state="rear_stop", geo="f_R300"),
                 dict(state="full", geo="f_R300", mat="soft"), dict(state="full", geo="f_R300", mat="stiff"),
                 dict(state="full", geo="f_R300", cushion=True), dict(state="full_E40", geo="f_R300")],
    "f300_more": [dict(state=s, geo="f_R300") for s in ("brace", "shot", "rear_stop_E40")],
    "f300e": [dict(state=s, geo="f_R300e") for s in ("full", "rear_stop")],
    # verification of the drawn pick f_R300e (session 3): mesh x2, material range, cushion, then every field state
    "f300e_ver": [dict(state="full", geo="f_R300e", dens=2), dict(state="full", geo="f_R300e", mat="soft"),
                  dict(state="full", geo="f_R300e", mat="stiff"), dict(state="full", geo="f_R300e", cushion=True),
                  dict(state="rear_stop", geo="f_R300e", mat="soft")],
    "f300e_soft": [dict(state="full", geo="f_R300e", mat="soft")],
    "f300e_fields": [dict(state=s, geo="f_R300e") for s in ("brace", "shot", "full_E40", "rear_stop_E40")],
    "collect": [],  # filled in main: every case of every batch, re-read from the cached solves (no new solve)
    "round2": [dict(state=s, geo=g) for g in ("b2_R150", "b2_R160") for s in ("full", "rear_stop")],
}


def key(kw):
    return "|".join(f"{k}={kw[k]}" for k in sorted(kw))


def _one(kw):
    sys.path.insert(0, str(HERE.parents[1] / "fe" / "limb_root"))
    import root2d
    o = root2d.solve_root(**kw)
    o["case"] = key(kw)
    try:  # LIMB-CROWN2: keep the verdict decomposition in results.json (the .frd caches live in scratch only)
        sys.path.insert(0, str(HERE))
        import post
        o["decomp"] = post.decompose(**kw)
    except Exception as e:  # noqa: BLE001
        o["decomp"] = dict(failed=str(e))
    dat = Path(str(o.get("_inp", ""))) if o.get("_inp") else None
    return o


def run(cases, workers=4):
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    with ProcessPoolExecutor(min(workers, len(cases))) as ex:
        futs = {ex.submit(_one, kw): kw for kw in cases}
        for f in as_completed(futs):
            kw = futs[f]
            try:
                o = f.result()
            except Exception as e:
                print("FAILED", kw, e, flush=True)
                o = dict(**kw, failed=str(e))
            res[key(kw)] = o
            OUT.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    b = sys.argv[1]
    cases = BATCHES[b] if b != "collect" else [kw for k, v in BATCHES.items()
                                                    if k in ("options", "b3", "b3_sens", "drawn") for kw in v
                                                    if kw.get("geo") != "b_R200w"]
    for kw in cases:
        if "cushion" in kw and kw["cushion"] is True:
            kw["cushion"] = TPU
    run(cases, int(sys.argv[2]) if len(sys.argv) > 2 else 4)
