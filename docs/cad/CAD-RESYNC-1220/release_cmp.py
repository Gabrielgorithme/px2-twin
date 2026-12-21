"""CAD-RESYNC-1220: Play's release replay (px2_twin/toy/toy_trigger.py release_replay, unchanged) on the sear-stop
inputs before and after this task's regeneration of data/twin/builds/p2_sized_sear_stop.json (coordinator note 12-20
~11:45: W and I2 from the saved StopBlock98A, the 12-21 sear), plus the spring-only step (the unchanged script re-run on
today's environment files) to split the two causes. Display rows: the judged stop rows stay SEAR-CAD's / SEAR-MARGIN's.

    python docs/cad/CAD-RESYNC-1220/release_cmp.py OLD.json SPRING_ONLY.json  -> release_cmp.json
Labels: simulated (release model, no friction), inputs as labelled in each file.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from px2_twin.toy import toy_trigger as TT  # noqa: E402

CASES = (("368.8 N, 154 gr", 368.8, 154.0), ("408 N, dry", 408.0, 0.0), ("600 N, dry", 600.0, 0.0))
KEEP = ("E_impact_J", "deepest_open_deg", "M_peak_Nmm", "strain_max", "block_M_per_sin_Nmm", "I_sear_kg_m2")


def rows(path):
    TT.SEAR_STOP_FILE = Path(path).resolve()
    out = {}
    for lab, F0, gr in CASES:
        r = TT.release_replay(F0, bolt_gr=gr)
        s = r.get("sear_stop", r)
        out[lab] = {k: s.get(k) for k in KEEP}
    return out


def main():
    new = ROOT / "data" / "twin" / "builds" / "p2_sized_sear_stop.json"
    res = {"_labels": __doc__.split("Labels: ")[1].strip(),
           "old": rows(sys.argv[1]), "spring_only": rows(sys.argv[2]), "new": rows(new)}
    (HERE / "release_cmp.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for lab, *_ in CASES:
        print(lab, {k: (res["old"][lab][k], res["spring_only"][lab][k], res["new"][lab][k]) for k in KEEP})


if __name__ == "__main__":
    main()
