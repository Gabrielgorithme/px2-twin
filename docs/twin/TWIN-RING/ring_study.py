"""TWIN-RING study: the shot's aftermath past BAL-03's end on the twin build p2_pick, and its loads against sizing.

    python docs/twin/TWIN-RING/ring_study.py [out.json]   (default: docs/twin/TWIN-RING/ring_study.json; about 5 min)

Runs shot_dynamics.ringdown (the twin's after_shot.ring_down) for 154 / 250 / 400 gr and the dry fire at the build's
EA 300 kN, the dry fire and 154 gr at EA 75 / 1200 kN (BAL-04's band, assumed), and 250 gr and the dry fire at dt
0.25 us (step sensitivity). Then compares the largest load after BAL-03's audited end with what each part was sized
for: AS-SIZE's table (docs/handoffs/AS-SIZE.md section 2, stresses at BAL-04's loads), scaled linearly by the new
load over the same run's BAL-03 peak (the case AS-SIZE sized). Everything is simulated on assumed inputs.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

# AS-SIZE section 2 (docs/handoffs/AS-SIZE.md), dry fire column at EA 300 kN and EA 1200 kN, stress MPa (or load N for
# the cords) and the allowable; the load each row follows. Linear scaling with the load (assumed, as AS-SIZE's own
# "largest EA" column does; for a contact row this overstates the stress, i.e. it is conservative).
AS_SIZE_ROWS = [
    # part, load, stress at dry EA 300, at dry EA 1200, allowable
    ("Cam primary post R4.0, as decided: post root (FE)", "Tp", 478.0, 1075.0, 503.0),
    ("Cam primary post: groove", "Tp", 237.0, 532.0, 503.0),
    ("Cam primary post: lug and pillar", "Tp", 369.0, 830.0, 503.0),
    ("Primary string half, served eye (N vs 6000 N, assumed)", "Tp", 858.0, 1929.0, 6000.0),
    ("Cam H1 boss R8: boss root (FE)", "Ts", 445.0, 990.0, 503.0),
    ("Cam H1: cable groove", "Ts", 160.0, 357.0, 503.0),
    ("Cam H1: hole wall", "Ts", 142.0, 316.0, 503.0),
    ("Cam primary lobe at the H1 boss root", "Ts", 325.0, 724.0, 503.0),
    ("CableKnob 6061: cable on the groove", "Ts", 74.0, 164.0, 276.0),
    ("CableKnob: countersink on the M6 head", "Ts", 85.0, 189.0, 276.0),
    ("M6x16 10.9: shear, clamped", "Ts", 124.0, 275.0, 542.0),
    ("M6x16: no-preload upper bound (cantilever)", "Ts", 443.0, 987.0, 940.0),
    ("Tensioner 6061: slot-end bearing", "Ts", 81.0, 181.0, 276.0),
    ("Tensioner 6061: ligament shear-out", "Ts", 46.0, 102.0, 159.0),
    ("Tensioner 6061: ear root", "Ts", 155.0, 346.0, 276.0),
    ("Cable, eyes on R8 / R7.5 (N vs 7200 N, assumed)", "Ts", 1657.0, 3690.0, 7200.0),
    ("Cam bore 10: sleeve bearing", "pin", 32.0, 72.0, 503.0),
    ("Cam bore 10: shear-out", "pin", 28.0, 63.0, 290.0),
    ("Cam bore: 1.0 wall behind the hub groove", "pin", 102.0, 227.0, 503.0),
    ("Bore sleeve CuSn8: pin bearing", "pin", 54.0, 121.0, 200.0),
    ("6x25 axle pin, hardened dowel ISO 8734", "pin", 329.0, 733.0, 1300.0),
    ("LimbClamp axle half-bore 6061: bearing", "pin", 89.0, 198.0, 276.0),
    ("LimbClamp 7075-T6 wall 3.0: slot wall (FE)", "clamp", 125.0, 278.0, 503.0),
    ("LimbClamp 7075: R1.5 exit edge (line contact)", "clamp", 228.0, 340.0, 840.0),
]
# AS-SIZE / BAL-04 load columns (N): 154 / 250 / 400 gr, dry EA 300, dry EA 1200
BAL04 = {"Tp": (679.0, 447.0, 270.0, 858.0, 1929.0), "Ts": (1311.0, 869.0, 548.0, 1657.0, 3690.0),
         "pin": (1702.0, 1129.0, 713.0, 2146.0, 4785.0), "clamp": (1407.0, 937.0, 644.0, 1775.0, 3938.0)}
ROW_KEY = {"Tp": "Tp_peak_N", "Ts": "Ts_peak_N", "pin": "axle_peak_N", "clamp": "clamp_peak_N"}
NEW_KEY = {"Tp": "Tp_N", "Ts": "Ts_N", "pin": "pin_N", "clamp": "clamp_N"}


def main(out: str) -> None:
    from px2_twin.sims.shot_dynamics.ringdown import ring_fields, ringdown
    from px2_twin.twin.service import TwinService

    t0 = time.time()
    svc = TwinService(disk_cache=True)
    b = svc.warm("p2_pick")
    sd0 = b.res.sims["shot_dynamics"]
    ring = svc.ring_output("p2_pick", 250.0, 300.0, sd0)  # builds or loads the ring table (disk cache)
    assert b.ring_table is not None and ring["summary"]["stop_reason"]
    runs = []
    # (bolt, EA kN, BAL-03 step us or None = the run's 0.5, step after BAL-03's end: "auto" = the twin's, None = 0.5)
    settings = [(154.0, 300.0, None, "auto"), (250.0, 300.0, None, "auto"), (400.0, 300.0, None, "auto"),
                (None, 300.0, None, "auto"), (None, 75.0, None, "auto"), (None, 1200.0, None, "auto"),
                (154.0, 75.0, None, "auto"), (154.0, 1200.0, None, "auto"),
                (154.0, 300.0, None, None), (250.0, 300.0, None, None), (250.0, 300.0, 0.25, None),
                (None, 300.0, 0.25, None), (None, 1200.0, None, None)]
    for gr, ea, dt, da in settings:
        t1 = time.time()
        base = svc.shot_output("p2_pick", gr, ea)
        if dt is not None:
            base = dict(base, dt_us=dt)
        f = ring_fields(b.setup, ea * 1e3, b.ring_table)
        r = ringdown(f, b.setup, base, gr) if da == "auto" else ringdown(f, b.setup, base, gr, dt_after_us=da)
        row = base["dry_fire"] if gr is None else next(x for x in base["rows"] if float(x["bolt_gr"]) == gr)
        runs.append({"bolt_gr": gr, "ea_kN": ea, "dt_us": base["dt_us"], "dt_after": da, "summary": r["summary"],
                     "bal03_peaks": {k: row[v] for k, v in ROW_KEY.items()}, "bal03_t_end_ms": row["t_end_ms"],
                     "bal03_t_exit_ms": row["t_exit_ms"], "secs": time.time() - t1})
        s = r["summary"]
        print(gr, ea, dt, da, s["stop_reason"], round(s["run_end_ms"], 3), s["settled_t_ms"],
              {k: round(v["value"], 1) for k, v in s["peaks_after_audited_end"].items()}, round(time.time() - t1, 1),
              flush=True)
    # loads after BAL-03's end against what the parts were sized for
    margins = []
    for r in runs:
        if r["dt_us"] != 0.5 or r["dt_after"] != "auto":
            continue
        gr, ea = r["bolt_gr"], r["ea_kN"]
        col = {154.0: 0, 250.0: 1, 400.0: 2}.get(gr) if gr is not None else ({300.0: 3, 1200.0: 4}.get(ea))
        if col is None or (gr is not None and ea != 300.0):
            continue
        pk = r["summary"]["peaks_after_audited_end"]
        for name, load, s300, s1200, allow in AS_SIZE_ROWS:
            new = float(pk[NEW_KEY[load]]["value"])
            ratio = new / float(r["bal03_peaks"][load])  # the new window against the same run's BAL-03 peak
            if gr is None:
                base_s = s300 if col == 3 else s1200
            else:
                base_s = s300 * BAL04[load][col] / BAL04[load][3]  # AS-SIZE scales its rows with the load
            stress = base_s * ratio
            margins.append({"case": "dry fire" if gr is None else f"{gr:g} gr", "ea_kN": ea, "part": name,
                            "load": load, "new_window_N": new, "bal03_peak_N": r["bal03_peaks"][load],
                            "ratio_to_sized": ratio, "sized_stress": base_s, "new_stress": stress,
                            "allowable": allow, "margin": allow / stress if stress > 0 else None,
                            "sized_margin": allow / base_s})
    Path(out).write_text(json.dumps({"runs": runs, "margins": margins, "secs": time.time() - t0,
                                     "note": __doc__}, indent=1, default=float), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(REPO / "docs" / "twin" / "TWIN-RING" / "ring_study.json"))
