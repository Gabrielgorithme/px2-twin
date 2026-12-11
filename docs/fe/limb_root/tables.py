"""Markdown tables for docs/handoffs/LIMB-ROOT.md from docs/fe/limb_root/results.json.
Run: python docs/fe/limb_root/tables.py"""
import json
from pathlib import Path

R = json.loads((Path(__file__).parent / "results.json").read_text(encoding="utf-8"))


def pick(kind, **kw):
    for o in R.get(kind, []):
        d = dict(geo=o.get("geo", "cad"), state=o.get("state"), mat=o.get("mat", "nom"), mu=o.get("mu", 0.2), dens=o.get("dens", 1))
        if all(d.get(k) == v for k, v in kw.items()) and "failed" not in o:
            return o
    return None


def f(v, n=2):
    return "–" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))


print("Root, CAD crown, nominal material, mu 0.2, base mesh")
print("| State | Tension face max, % (s) | Compression face min, % (s) | Contact s | Peak p on the 25 mm flat, MPa (s, local crown R) | Limb tangent / crown end slope, deg | Rear holder p, MPa | tau max, MPa | sig_n min / max, MPa | Cushion gap min..max, mm | Beam check s 30 |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for st in ("brace", "full", "rear_stop", "shot", "full_E40", "rear_stop_E40"):
    o = pick("root", geo="cad", state=st, mat="nom", mu=0.2, dens=1)
    if not o:
        continue
    cs = o["crown_contact_s"]
    print(f"| {st} | {o['top_max_pct']:.4f} ({o['top_max_s']:.1f}) | {o['bot_min_pct']:.4f} ({o['bot_min_s']:.1f}) | "
          f"{cs[0]:.2f}..{cs[1]:.2f} | {o['p_crown_max_flat_MPa']:.1f} ({o['p_crown_at_s']:.2f}, R {o['crown_local_radius_at_peak_mm']:.1f}) | "
          f"{o['limb_tangent_at_contact_deg']:.2f} / {o['crown_front_tangent_deg']:.1f} | {o['p_holder_max_MPa']:.1f} | {abs(o['tau_max_MPa']):.1f} | "
          f"{o['sig_n_min_MPa']:.1f} / {o['sig_n_max_MPa']:.1f} | {o['cushion_gap_min_mm']:.3f}..{o['cushion_gap_max_mm']:.3f} | {o['beam_check_s30']['diff_pct']:+.1f} % |")
print()
print("Root sensitivity (CAD crown): mu, material ends, mesh density")
print("| Case | Tension max, % | Compression min, % | p max flat, MPa | tau max, MPa | sig_n min, MPa | contact s | change of p vs base |")
print("|---|---|---|---|---|---|---|---|")
for st in ("full", "rear_stop"):
    b = pick("root", geo="cad", state=st, mat="nom", mu=0.2, dens=1)
    for lab, kw in (("base", {}), ("mu 0.1", dict(mu=0.1)), ("mu 0.3", dict(mu=0.3)), ("soft (E2 6.5, G12 2.8)", dict(mat="soft")),
                    ("stiff (E2 12, G12 4.8)", dict(mat="stiff")), ("mesh x2", dict(dens=2))):
        q = dict(geo="cad", state=st, mat="nom", mu=0.2, dens=1); q.update(kw)
        o = pick("root", **q)
        if not o or not b:
            continue
        cs = o["crown_contact_s"]
        print(f"| {st}, {lab} | {o['top_max_pct']:.4f} | {o['bot_min_pct']:.4f} | {o['p_crown_max_flat_MPa']:.1f} | {abs(o['tau_max_MPa']):.1f} | "
              f"{o['sig_n_min_MPa']:.1f} | {cs[0]:.2f}..{cs[1]:.2f} | {(o['p_crown_max_flat_MPa'] / b['p_crown_max_flat_MPa'] - 1) * 100:+.1f} % |")
print()
print("Cross-check: pure R 40 (STR-08's geometry) in this model vs STR-08 tables P2/P5 (str03 build, E2 12 GPa half-space)")
print("| State | Tension max, % | Compression min, % | Contact s | Tangent, deg | p max flat, MPa | tau max | mesh x2 p |")
print("|---|---|---|---|---|---|---|---|")
for st in ("brace", "full", "rear_stop", "shot"):
    o = pick("root", geo="r40", state=st, mat="nom", mu=0.2, dens=1)
    o2 = pick("root", geo="r40", state=st, mat="nom", mu=0.2, dens=2)
    if not o:
        continue
    cs = o["crown_contact_s"]
    print(f"| {st} | {o['top_max_pct']:.4f} | {o['bot_min_pct']:.4f} | {cs[0]:.2f}..{cs[1]:.2f} | {o['limb_tangent_at_contact_deg']:.2f} | "
          f"{o['p_crown_max_flat_MPa']:.1f} | {abs(o['tau_max_MPa']):.1f} | {f(o2['p_crown_max_flat_MPa'],1) if o2 else '–'} |")
print()
print("Tip in the LimbClamp (nominal, mu 0.2)")
print("| Case | Exit zone tension max, % (a) | Exit zone compression min, % (a) | Twin strain at the exit (beam), % | Exit edge p on the flat, MPa (a) | Far-end p, MPa (a) | End face p, MPa | tau max, MPa (a, n) | sig_n min / max, MPa | Beam check a -15 |")
print("|---|---|---|---|---|---|---|---|---|---|")
for lab, kw in [(s, dict(state=s)) for s in ("brace", "full", "rear_stop", "shot", "full_E40", "rear_stop_E40")] + \
        [("rear_stop mu 0.1", dict(state="rear_stop", mu=0.1)), ("rear_stop mu 0.3", dict(state="rear_stop", mu=0.3)),
         ("rear_stop soft", dict(state="rear_stop", mat="soft")), ("rear_stop stiff", dict(state="rear_stop", mat="stiff")),
         ("rear_stop mesh x2", dict(state="rear_stop", dens=2))]:
    q = dict(geo="cad", mat="nom", mu=0.2, dens=1); q.update(kw)
    o = pick("tip", **q)
    if not o:
        continue
    z = o["exit_zone"]
    pe, pf = (o["p_bot_max_MPa"], o["p_bot_at"]), (o["p_top_max_MPa"], o["p_top_at"])
    if o["p_top_max_MPa"] > o["p_bot_max_MPa"]:
        pe, pf = pf, pe
    k = 25.0 and (27.95 / 25.0)
    print(f"| {lab} | {z['top_max_pct']:.4f} ({z['top_at']:.2f}) | {z['bot_min_pct']:.4f} ({z['bot_at']:.2f}) | {z['twin_top_at_exit_pct']:.4f} | "
          f"{pe[0] * k:.1f} ({pe[1]:.2f}) | {pf[0] * k:.1f} ({pf[1]:.2f}) | {o['end_face_p_max_MPa']:.1f} | {abs(o['tau_max_MPa']):.1f} "
          f"({o['tau_at'][0]:.2f}, {o['tau_at'][1]:.2f}) | {o['sig_n_min_MPa']:.1f} / {o['sig_n_max_MPa']:.1f} | {f(o['beam_check_a-15']['diff_pct'],1)} % |")
