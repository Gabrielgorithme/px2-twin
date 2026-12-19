"""SEAR-CAD session 8: the close stop (A5) re-checked on the CAD read-back of TriggerLeft (working copy with the hook
bands, the liner pocket and the R1.5 corners drawn), instead of CAD-D3's trigL_faces_after.json.

Why: CAD-D3's read-back predates SEAR-BUSH, which regenerated the trigger's roller pocket for the Ø7 bush (arc R10.771,
docs/handoffs/SEAR-BUSH.md decision 9): at close_cad.json's contact point B(-205.187, 2.248) Gabriel's TriggerLeft edge
lies 1.006 mm inside the outline the twin used. Same method and constants as close_cad.py (sear rotated about its pivot,
trigger at rest, 0.01 deg steps from latch - 1 to 14 deg); only the trigger outline changes.

    python docs/sear_cad/close_cad_rb.py [docs/sear_cad/trigL_faces_rb_s8.json] [close_rb_check.json]
Session 9: `python docs/sear_cad/close_cad_rb.py docs/sear_cad/trigL_faces_rb_s9.json close_rb_check_s9.json` on
Gabriel's UNTOUCHED TriggerLeft (read 12-18 20:12 from PX2.SLDASM, read-only), plus the half's whole silhouette.
Labels: geometry from the CAD read-back (SolidWorks, session 8), contacts simulated (2D sweeps).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import close_ear as CE  # noqa: E402  (puts docs/trigger_hw on the path)
import design_point as DP  # noqa: E402
import hook as HK  # noqa: E402
import hw_geom as H  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from shapely.ops import unary_union  # noqa: E402


def faces_from(path):
    F = json.loads(Path(path).read_text(encoding="utf-8"))
    out, every = {}, []
    for z, loops in F.items():
        polys = [(lp["outer"], Polygon(H._m2B(H._chain(lp))).buffer(0)) for lp in loops]
        outer = unary_union([p for o, p in polys if o])
        every.append(outer)
        if float(z) not in (-5.25, 0.0):  # session 9: intermediate step faces only enter the silhouette
            continue
        inner = unary_union([p for o, p in polys if not o]) if any(not o for o, _ in polys) else Polygon()
        out["-5.25" if float(z) == -5.25 else "0.0"] = outer.difference(inner)
    if len(F) > 2:  # session 9: the whole half's silhouette (every z-face's outer loop, holes ignored: conservative)
        out["silhouette"] = unary_union(every)
    return out


def main(path, out_name="close_rb_check.json"):
    rb, tw = faces_from(path), H.trigger_faces()
    P = HK.sear_plates()
    C = unary_union([P["cheek_m"], P["cheek_p"]])
    S = unary_union(list(P.values()))
    rest, latch = DP.TH_REST, DP.A_LATCH
    rows = {}
    for name, F in (("readback", rb), ("twin_CAD-D3", tw)):
        for k in [k for k in ("-5.25", "0.0", "silhouette") if k in F]:
            Tr = affinity.rotate(F[k], -rest, origin=CE.PT)
            for nm, body in (("cheeks", C), ("all plates", S)):
                fc = CE.first_contact(body, Tr, latch - 1.0, 14.0, 0.01)
                gap = float(affinity.rotate(body, -latch, origin=CE.PS).distance(Tr))
                rows[f"{name} {k} {nm}"] = {"first_contact_deg": fc, "gap_at_latch_mm": round(gap, 3)}
                print(name, k, nm, rows[f"{name} {k} {nm}"], flush=True)
    out = {"_labels": "simulated (2D sweeps, sear rotated about its pivot with the trigger at rest), outlines: CAD "
                      "read-back vs CAD-D3", "outline_file": Path(path).name, "rest_deg": rest, "latch_deg": latch, "rows": rows}
    (HERE / out_name).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(HERE / "trigL_faces_rb_s8.json"),
         sys.argv[2] if len(sys.argv) > 2 else "close_rb_check.json")
