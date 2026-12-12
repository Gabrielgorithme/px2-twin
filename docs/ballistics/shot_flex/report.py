"""SHOT-FLEX: tables from study.py's JSON.

    python docs/ballistics/shot_flex/report.py <study.json> <out.txt>
"""

from __future__ import annotations

import json
import math
import sys

E_SHOT = 14.393597166771485  # run_build p2_sized shot_dynamics E_shot_J (nut-held, simulated, E 35 GPa assumed)
FLOOR = 11.0
GR = 0.06479891
# Not modelled anywhere, EFFICIENCY_GAP 3c (assumed): central and worst delta-eta at 154 gr
UNMODELLED = {"hysteresis full loop vs (pi/4)eta": (-0.010, -0.030), "cam off its static angle": (-0.005, -0.020),
              "string on rail and flight groove": (-0.010, -0.020), "nut release (string off the claws)": (-0.010, -0.020),
              "out-of-plane motion": (-0.010, -0.030)}


def main() -> None:
    res = json.load(open(sys.argv[1], encoding="utf-8"))
    L: list[str] = []
    p = L.append
    key = {}
    for r in res:
        key[(r["tag"], r.get("name"), r["gr"], r["ea"], r.get("k"))] = r

    def g(tag, name, gr, ea, k=None):
        return key.get((tag, name, gr, ea, k))

    p(f"# SHOT-FLEX on p2_sized, E_shot {E_SHOT:.3f} J, latched x -183.135, dt 0.5 us unless said. Simulated on assumed inputs.")
    p("\n## 1. BAL-03 (twin, model.simulate) against BAL-11 'off' (seam), and BAL-11's four losses one at a time")
    p("EA kN | bolt gr | BAL-03 eta | off eta | d(off) | modes | string 8 | axle 0.15 | hyst | all four | all: KE J | all: v m/s | res max mJ")
    for ea in (158.9, 222.5, 270.2):
        for gr in (154.0, 250.0, 400.0):
            b = g("bal03", None, gr, ea)
            o = g("cfg", "off", gr, ea)
            d = {n: g("cfg", n, gr, ea) for n in ("modes", "string", "axle", "hyst", "all")}
            if not (b and o and all(d.values())):
                p(f"{ea} | {gr:.0f} | missing")
                continue
            res_max = max(x["res"] for x in [o] + list(d.values())) * 1e3
            p(f"{ea:.1f} | {gr:.0f} | {b['eff']:.4f} | {o['eff']:.4f} | {o['eff'] - b['eff']:+.1e} | "
              + " | ".join(f"{d[n]['eff'] - o['eff']:+.4f}" for n in ("modes", "string", "axle", "hyst", "all"))
              + f" | {d['all']['ke']:.3f} | {d['all']['v']:.3f} | {res_max:.2f}")
    p("\n## 2. Flex off the static path: tip-free modes (flex.py) in place of BAL-11's clamped-tip modes")
    p("EA kN | bolt gr | off eta | flex only d | clamped modes d | flex + string + axle + hyst: eta | KE J | v m/s | "
      "margin to 11 J | vib at exit J | res mJ")
    for ea in (158.9, 222.5, 270.2):
        for gr in (154.0, 250.0, 400.0):
            o, fo, f3, m = (g("cfg", "off", gr, ea), g("flex", "flex only", gr, ea), g("flex", "flex+3", gr, ea),
                            g("cfg", "modes", gr, ea))
            if not (o and fo and f3 and m):
                p(f"{ea} | {gr:.0f} | missing")
                continue
            p(f"{ea:.1f} | {gr:.0f} | {o['eff']:.4f} | {fo['eff'] - o['eff']:+.4f} | {m['eff'] - o['eff']:+.4f} | "
              f"{f3['eff']:.4f} | {f3['ke']:.3f} | {f3['v']:.3f} | {f3['ke'] - FLOOR:+.3f} | "
              f"{f3['part'].get('limb_vibration_J', 0):.4f} | {max(fo['res'], f3['res']) * 1e3:.2f}")
    fi = next((r["info"] for r in res if r.get("tag") == "flex" and r.get("info")), {})
    p(f"tip-free modes (ref beta {fi.get('beta_ref', 0):.1f} mm): " + ", ".join(f"{x:.0f}" for x in fi.get("freq", []))
      + f" Hz; tip body {fi.get('tip_m_g', 0):.2f} g; n_F in the tip frame {fi.get('nF')}; largest share of the static"
      f" path's KE captured by the modes {fi.get('frac_max', 0):.3f}")
    p("\n## 3. Flex model convergence and cross-checks (154 gr, EA 222.5, flex only = tip-free modes, no other loss)")
    o = g("cfg", "off", 154.0, 222.5)
    b = g("bal03", None, 154.0, 222.5)
    for tag, lab in (("conv_modes", "modes"), ("conv_dt", "dt us"), ("conv_elem", "elements"), ("beta_ref", "ref beta / stroke"),
                     ("rigid", "EI x"), ("clampcheck", "clamped interface"), ("flex_eta3", "modal eta x3")):
        rows = sorted([r for r in res if r["tag"] == tag], key=lambda r: (r["gr"], r.get("k") or 0))
        for r in rows:
            ref = g("cfg", "off", r["gr"], 222.5) or o
            fr = (r.get("info") or {}).get("freq", [])
            p(f"  {lab:18s} {r.get('k')!s:6s} {r['gr']:.0f} gr: eta {r['eff']:.5f}, d vs off {r['eff'] - ref['eff']:+.5f}, "
              f"vib {r['part'].get('limb_vibration_J', 0):.4f} J, res {r['res'] * 1e3:.3f} mJ, f1 {fr[0] if fr else 0:.0f} Hz")
    if b and o:
        p(f"  BAL-03 {b['eff']:.5f}; BAL-11 off {o['eff']:.5f}; BAL-11 clamped modes 4 "
          f"{g('cfg', 'modes', 154.0, 222.5)['eff']:.5f}")
    p("\n## 3b. Sensitivity of the largest modelled terms (154 gr, EA 222.5, every other loss nominal)")
    a = g("cfg", "all", 154.0, 222.5)
    for r in sorted([r for r in res if r["tag"] in ("sens_axle", "sens_hyst")], key=lambda r: (r["tag"], r["k"])):
        p(f"  {r['tag']} {r['k']:.4f}: eta {r['eff']:.4f} ({r['ke']:.3f} J), d vs all-nominal {r['eff'] - a['eff']:+.4f}, "
          f"res {r['res'] * 1e3:.2f} mJ")
    p("\n## 4. eta / KE band against the 11 J floor (needs eta >= %.4f on E_shot)" % (FLOOR / E_SHOT))
    cen = sum(v[0] for v in UNMODELLED.values())
    worst = sum(v[1] for v in UNMODELLED.values())
    p(f"  unmodelled terms (assumed, EFFICIENCY_GAP 3c at 154 gr): central {cen:+.3f}, worst {worst:+.3f}; scaled to the "
      "heavier bolts by the bow's share of the hand-over (x 0.6 at 250 gr, x 0.35 at 400 gr, assumed)")
    for gr, sc in ((154.0, 1.0), (250.0, 0.6), (400.0, 0.35)):
        for ea in (158.9, 222.5, 270.2):
            f3 = g("flex", "flex+3", gr, ea)
            if not f3:
                continue
            e_c, e_w = f3["eff"] + sc * cen, f3["eff"] + sc * worst
            m = gr * GR * 1e-3
            p(f"  {gr:.0f} gr EA {ea:.1f}: simulated {f3['eff']:.4f} ({f3['eff'] * E_SHOT:.2f} J, "
              f"{f3['eff'] * E_SHOT - FLOOR:+.2f}); with unmodelled central {e_c:.3f} ({e_c * E_SHOT:.2f} J, "
              f"{e_c * E_SHOT - FLOOR:+.2f}); worst {e_w:.3f} ({e_w * E_SHOT:.2f} J); v {math.sqrt(2 * e_c * E_SHOT / m):.2f} m/s central")
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
