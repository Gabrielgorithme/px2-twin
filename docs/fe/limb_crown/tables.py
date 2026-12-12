"""LIMB-CROWN tables for the handoff, from the cached solves (scratch/limb_root) via post.decompose and root2d.post_root.
Run: python docs/fe/limb_crown/tables.py  -> prints markdown, writes docs/fe/limb_crown/summary.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "fe" / "limb_root"))
import post  # noqa: E402
import root2d as R  # noqa: E402

LIM = 0.77


def row(**kw):
    c = R.root_case(**kw)
    sta = c["inp"].with_suffix(".sta")
    txt = sta.read_text() if sta.exists() else ""
    if not txt.strip() or abs(float(txt.split()[-2]) - 1.0) > 1e-9:  # only finished solves (the .frd grows meanwhile)
        return None
    o = R.post_root(c)
    o.pop("profile", None)
    o.update(post.decompose(**kw))
    return o


def main():
    out = {}
    cases = [("cad", s) for s in ("full", "rear_stop")]
    cases += [(g, s) for g in ("a_R60", "a_R80", "b_R120", "b_R150", "b3_R140") for s in ("full", "rear_stop")]
    cases += [("b3_R140", s) for s in ("brace", "shot")]
    cases += [("b3_drawn", s) for s in ("full", "rear_stop", "brace", "shot", "full_E40", "rear_stop_E40")]
    extra = [dict(geo="b3_R140", state="full", mat="soft"), dict(geo="b3_R140", state="full", mat="stiff"),
             dict(geo="b3_R140", state="full", dens=2),
             dict(geo="b3_R140", state="full", cushion=dict(E=30.0, nu=0.45)),
             dict(geo="b3_R140", state="rear_stop", cushion=dict(E=30.0, nu=0.45)),
             dict(geo="cad", state="full", cushion=dict(E=30.0, nu=0.45))]
    allkw = [dict(geo=g, state=s) for g, s in cases] + extra
    print("| crown | case | compression face under contact, % (bending + contact) | tension face max, % | "
          "p max (FE width / 25 mm flat), MPa | tau max, MPa | contact s | limb tangent / smooth-crown end, deg (spare) | "
          "cushion force, N | verdict |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for kw in allkw:
        try:
            o = row(**kw)
        except Exception as e:  # noqa: BLE001
            print(f"| {kw} | not readable: {e} |")
            continue
        if o is None:
            continue
        k = "|".join(f"{a}={kw[a] if a != 'cushion' else 'TPU30'}" for a in sorted(kw))
        out[k] = o
        st = kw["state"]
        comp = -o["comp_total_pct"]
        full = st.startswith("full")
        v = []
        if st in ("full", "full_E40"):
            v.append("comp PASS" if comp <= LIM else "comp FAIL")
        elif st.startswith("rear_stop"):
            v.append("comp WARN" if comp > LIM else "comp ok")
        if full:
            v.append("tension PASS" if o["top_max_pct"] <= LIM else "tension FAIL")
        v.append("tau PASS" if abs(o["tau_max_MPa"]) <= 15.0 else "tau FAIL")
        v.append("slope PASS" if o["crown_margin_deg"] >= 2.0 else "slope FAIL")
        cf = o.get("cushion_F_N")
        tag = " ".join(f"{a} {kw[a]}" for a in ("mat", "dens") if a in kw) + (" cushion TPU 30 MPa" if "cushion" in kw else "")
        print(f"| {kw['geo']} | {st} {tag} | {o['comp_total_pct']:.3f} ({o['bending_pct']:.3f} {o['contact_part_pct']:+.3f}); "
              f"base grid {o['fe_min_pct']:.3f} | {o['top_max_pct']:.3f} | {o['p_max_MPa']:.1f} / {o['p_crown_max_flat_MPa']:.1f} | "
              f"{abs(o['tau_max_MPa']):.1f} | {o['contact_s'][0]:.2f}..{o['contact_s'][1]:.2f} | "
              f"{o['limb_tangent_at_contact_deg']:.2f} / {o['crown_front_tangent_deg']:.2f} ({o['crown_margin_deg']:.2f}) | "
              f"{'' if not cf else f'{cf[1]:.1f}'} | {', '.join(v)} |")
    (HERE / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
