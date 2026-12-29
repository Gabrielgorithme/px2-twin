"""CAD-RESYNC-MOUNT: the numbers behind the Effort rows of the new cable mount and the rear limb holder, each read from a finished solve of the saved shape.
No new solve here. Writes effort_src.json: "mount" (arm, knob and screw, between the screw's squeeze alone and the dry fire's 5050 N), "holder", and "table": CAD-RESYNC-LAST's
design table with the tensioner, cable_anchor and knob_screw rows of the new parts, and rear_holder added.

    python docs/cad/CAD-RESYNC-MOUNT/effort_src.py
line(name, Ts) is the straight line through a spot's two points, for the rows of parts squeezed by a screw (a constant plus k Ts).
Simulated on assumed inputs (screw clamp, friction, handbook limits)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
OUT, TAKEUP = HERE / "effort_src.json", "18813fd2e50ce555"
J = lambda p: json.loads((REPO / p).read_text(encoding="utf-8"))  # noqa: E731
SCREW_SY, SCREW_AMP = 1080.0, 256.0


def line(name, Ts):
    a, b = json.loads(OUT.read_text(encoding="utf-8"))["mount"][name]["at_N_MPa"]
    return a[1] + (b[1] - a[1]) * (Ts - a[0]) / (b[0] - a[0])


def main():
    import numpy as np

    from scipy.interpolate import LinearNDInterpolator

    from tools import fe
    from tools.fe import ccx
    sub, k = J("docs/dryfire/parts/takeup.json")["sub"]["hole_small"], J("docs/dryfire/parts/knob_edge.json")
    ke = k["shots"]
    f = {n: fe.load(k[n]["key"]).fields() for n in ("clamp", "dry")}                         # KNOB-EDGE's pair: the screw's squeeze alone, and with 5050 N of cable
    top = fe.load(TAKEUP).fields()                                                           # the smaller knob, the tighter screw
    ids = lambda q, b: np.unique(q["tets"][q["body"] == b])  # noqa: E731
    core = lambda q: (lambda i: i[q["nodes"][i, 2] < 11.7])(ids(q, 2))  # noqa: E731
    peak = lambda q, i: float(q["vm"][i].max())  # noqa: E731
    SA, SU = 338.0, 529.0

    def pair(pick):
        """Clamp-alone and dry-fire tensors at the same points of a body."""
        a, b = pick(f["clamp"]), pick(f["dry"])
        t = LinearNDInterpolator(f["clamp"]["nodes"][a], f["clamp"]["stress"][a])(f["dry"]["nodes"][b])
        ok = np.isfinite(t).all(1)
        return t[ok], f["dry"]["stress"][b][ok], f["dry"]["nodes"][b][ok]

    def goodman(a, b, w):
        amp, mean = ccx.von_mises(b - a) * w / 2, ccx.von_mises(a + (b - a) * w / 2)
        u = amp / ((SA / 2) / (1 - SA / 2 / SU)) + mean / SU
        i = int(u.argmax())
        return float(u[i])

    kn = pair(lambda q: ids(q, 1))
    small = peak(top, ids(top, 1)) / 167.4                                                   # small groove against the big one it was solved on, dry fire (takeup.json hole_big knob, groove)
    sc = pair(core)
    swing = float((ccx.von_mises(sc[1] - sc[0]) / 2).max())
    pocket, rear = sub["pocket"]["h 0.12"][0], sub["rear"]["h 0.12"][0]
    eq = {"scaled to 1520 N": 1520.0, "whole 5050 N each shot (bound)": 5050.0}
    tight = 9.2 / 7.84                                                                       # the tightest screw against KNOB-EDGE's
    mount = {"pocket": {"Ts_N": 5050.0, "MPa": pocket, "coarser_MPa": sub["pocket"]["h 0.25"][0]}, "rear_corner": {"Ts_N": 5050.0, "MPa": rear},
             "hole_edge_fatigue": {"at_N_MPa": [[n, round(ke[q]["u"] * SA, 1)] for q, n in eq.items()], "note": "u of docs/dryfire/parts/knob_edge.json shots (steady squeeze and swing, Goodman) times 338 MPa"},
             "knob": {"at_N_MPa": [[0.0, round(peak(f["clamp"], ids(f["clamp"], 1)), 1)], [5050.0, round(max(peak(f["dry"], ids(f["dry"], 1)), peak(top, ids(top, 1))), 1)]],
                      "note": "screw's squeeze alone, and the higher of the two dry-fire solves (groove floors D17.4 and D15.0)"},
             "knob_fatigue": {"at_N_MPa": [[n, round(goodman(kn[0], kn[1], small * n / 5050) * SA, 1)] for n in (1520.0, 5050.0)], "small_groove_over_big": round(small, 3),
                              "note": "as KNOB-EDGE's edge: Goodman on the squeeze-alone and dry-fire solves, the swing raised by the small groove's factor and scaled to the shot, times 338 MPa"},
             "screw_core": {"at_N_MPa": [[0.0, round(peak(f["clamp"], core(f["clamp"])) * tight, 1)], [5050.0, round(max(peak(top, core(top)), 771.5), 1)]],
                            "note": "squeeze alone raised to the tightest screw, 9.2 kN; dry fire as solved at 9.2 kN (nut and washer in one piece, which reads high: KNOB-EDGE)"},
             "screw_swing": {"Ts_N": 5050.0, "half_swing_MPa": round(swing, 1), "note": "largest half difference of the two KNOB-EDGE solves in the thread core, 0 to 5050 N"}}
    h, s = json.loads((HERE / "holder_import.json").read_text(encoding="utf-8"))["states"], J("docs/dryfire/holder_pinhole/shots.json")
    fat = max(v["holder 7075"]["u"] for k, v in s.items() if "p10fin" in k and "holder 7075" in v)
    holder = {"dry_clamp_N": 3920.0, "dry_MPa": h["dry"]["peak_MPa"], "shot_clamp_N": 1608.0, "shot_MPa": h["shot"]["peak_MPa"], "shot_fatigue_u": round(fat, 4), "shot_fatigue_eq_MPa": round(fat * 338.0, 1),
              "note": "slipping joint, screws at 2.69 kN (docs/dryfire/holder_pinhole)"}
    j = J("docs/cad/CAD-RESYNC-LAST/effort_src.json")
    L, t = j["loads_N"], dict(j["table"])
    lin = lambda q, T: q["at_N_MPa"][0][1] + (q["at_N_MPa"][1][1] - q["at_N_MPa"][0][1]) * (T - q["at_N_MPa"][0][0]) / (q["at_N_MPa"][1][0] - q["at_N_MPa"][0][0])  # noqa: E731
    S, D = L["shot"]["Ts"], L["dry_fire"]["Ts"]
    here = "this file"
    t["tensioner"] = {"shot": round(max(pocket / 5050 * S / 338, lin(mount["hole_edge_fatigue"], S) / 338), 3), "dry_fire": round(pocket * D / 5050 / 460, 3), "from": here}
    t["cable_anchor"] = {"shot": round(max(lin(mount["knob_fatigue"], S) / 338, lin(mount["knob"], S) / 460), 3), "dry_fire": round(lin(mount["knob"], D) / 460, 3), "from": here}
    t["knob_screw"] = {"shot": round(max(lin(mount["screw_core"], S) / SCREW_SY, mount["screw_swing"]["half_swing_MPa"] * S / 5050 / SCREW_AMP), 3), "dry_fire": round(lin(mount["screw_core"], D) / SCREW_SY, 3), "from": here}
    t["rear_holder"] = {"shot": round(max(holder["shot_fatigue_eq_MPa"] * L["shot"]["clamp"] / 1608 / 338, holder["shot_MPa"] / 460), 3), "dry_fire": round(holder["dry_MPa"] * L["dry_fire"]["clamp"] / holder["dry_clamp_N"] / 460, 3), "from": here}
    OUT.write_text(json.dumps({"label": "simulated on assumed inputs", "loads_N": L, "mount": mount, "holder": holder, "table": t}, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"mount": mount, "holder": holder, "table": {k: t[k] for k in ("tensioner", "cable_anchor", "knob_screw", "rear_holder")}}, indent=1))


if __name__ == "__main__":
    main()
