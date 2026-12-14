"""TWIN-FE-TIME audit: per FE part x segment, which field the viewer picks (port of FEStressView.pickSummary,
live, auto) and how its colour scale moves against the sim's loads."""
import json, sys
from collections import defaultdict
sys.path.insert(0, ".")
from px2_twin.twin.fe_fields import compute_fe_scales, discover_fe_fields
from px2_twin.twin.effort_timeline import sample_loads

LIMB_KEYS = {"brace_E35": 0.19576954389142037, "latched_E35": 0.7574834334684524, "latched_E40": 0.7574834334684121,
             "shot_peak_154gr_E35": 0.1775195129839903}

def limb_pick(lst, s, dry):
    sc = s.get("scalars", {})
    x = sc.get("limb_strain_pct") or sc.get("limb_strain_overtravel_pct")
    eps = x.get("value") if isinstance(x, dict) else x
    if not eps or not any(f["load_case"] in LIMB_KEYS for f in lst): return None
    shooting = s["phase"] in ("launch", "after_shot")
    if shooting and dry: return None
    names = ["brace_E35", "latched_E35", "shot_peak_154gr_E35"] if shooting else ["brace_E35", "latched_E35"]
    have = [n for n in names if any(f["load_case"] == n for f in lst)]
    if not have: return None
    n = min(have, key=lambda n: abs(LIMB_KEYS[n] - eps))
    return next(f for f in lst if f["load_case"] == n), eps / LIMB_KEYS[n]

def pick(lst, s, dry, scales, i):
    lp = limb_pick(lst, s, dry)
    if lp: return lp[0], {"status": "follows_limb_strain", "scale": lp[1]}
    ph = s["phase"]
    want = "dry_fire" if dry else ("shot_peak" if ph in ("launch", "after_shot") else "latched")
    def sc(f): return scales["fields"][f["id"]]["samples"][i]
    if want != "dry_fire":
        sup = next((f for f in lst if (f.get("scaling") or {}).get("mode") == "superposition"), None)
        if sup: return sup, sc(sup)
    if want == "dry_fire":
        D = next((f for f in lst if f.get("case_group") == "dry_fire"), None)
        Sh = next((f for f in lst if f.get("case_group") == "shot_peak"), None)
        L = next((f for f in lst if f.get("case_group") == "latched"), None)
        if ph not in ("launch", "after_shot"): f = L or Sh or D or lst[0]
        elif not D: f = Sh or L or lst[0]
        else:
            plastic = (D.get("governing_peak") or {}).get("twin_u", 0) > (D.get("scaling") or {}).get("valid_u_max", 1.0)
            if (D.get("scales_linearly") is not False and (D.get("scaling") or {}).get("mode") != "none") or not plastic: f = D
            elif Sh and Sh.get("scales_linearly") is not False and (Sh.get("scaling") or {}).get("mode") == "linear" and sc(Sh)["status"] != "past_yield": f = Sh
            else: f = D
        return f, sc(f)
    order = {"shot_peak": ["shot_peak", "latched"], "latched": ["latched", "shot_peak"]}[want]
    for g in order:
        hit = next((f for f in lst if f.get("case_group") == g and (f.get("scaling") or {}).get("mode") == "moving"), None) \
            or next((f for f in lst if f.get("case_group") == g), None)
        if hit: return hit, sc(hit)
    return lst[0], sc(lst[0])

def run(tl_path, dry=False, out=None):
    p = json.load(open(tl_path))
    scales = compute_fe_scales(p)
    cat = discover_fe_fields()
    by = defaultdict(list)
    for f in cat["fields"]: by[f["part"]].append(f)
    rows = []
    for part, lst in sorted(by.items()):
        segs = defaultdict(list)
        for i, s in enumerate(p["samples"]):
            f, e = pick(lst, s, dry, scales, i)
            segs[(s["phase"], s["segment"])].append((i, f, e, sample_loads(s)))
        for (ph, seg), items in segs.items():
            fields = sorted({it[1]["load_case"] for it in items})
            st = sorted({it[2]["status"] for it in items})
            cats = sorted({cat_of(it[2]) for it in items})
            ups = [it[2].get("u_peak_live") for it in items]
            kk = [it[2].get("scale") for it in items]
            f0 = items[0][1]; scl = f0.get("scaling") or {}
            ch = scl.get("channel") or ",".join(sorted({str(l.get("channel")) for l in scl.get("loads", [])}))
            if items[0][2]["status"] == "follows_limb_strain": ch = "limb_strain_pct"
            vals = [it[3].get(ch, {}).get("value") for it in items] if ch in ("limb_strain_pct","Ts_N","clamp_N","hook_N","midarm_N","hand_N","nut_string_N","N_ns_N","N_st_N","Tp_N","axle_N") else []
            rows.append(dict(cats=cats, part=part, phase=ph, segment=seg, i0=items[0][0], i1=items[-1][0], fields=fields, status=st,
                             channel=ch, scale_min=min((k for k in kk if k is not None), default=None),
                             scale_max=max((k for k in kk if k is not None), default=None),
                             load_min=min((v for v in vals if v is not None), default=None),
                             load_max=max((v for v in vals if v is not None), default=None),
                             n_load=sum(v is not None for v in vals), n=len(items),
                             u_min=min((u for u in ups if isinstance(u,(int,float))), default=None),
                             u_max=max((u for u in ups if isinstance(u,(int,float))), default=None)))
    if out: json.dump(rows, open(out, "w", newline="\n"), indent=0)
    return rows

def cat_of(e):
    st = e["status"]
    if st == "no_data" or e.get("no_data"): return "NODATA"
    if st == "unloaded" or (e.get("scale") == 0.0): return "rest"
    if st == "approximate" or st == "ratio_drift": return "APPROX"
    if st == "no_load": return "REF"
    if st == "not_scalable": return "FROZEN"
    return "OK"

def verdict(r):
    return "/".join(r["cats"])

def verdict_old(r):
    st = set(r["status"])
    if st <= {"follows_limb_strain"}: return "OK"
    if "not_scalable" in st: return "frozen" if (r["load_max"] or 0) > 1.05 * (r["load_min"] or 0) or r["n_load"] == 0 else "frozen(const load)"
    if "no_load" in st: return "baked-ref (no channel)"
    if st & {"unloaded"}: return "rest"
    return "OK"

if __name__ == "__main__":
    rows = run(sys.argv[1], dry=len(sys.argv) > 3 and sys.argv[3] == "dry", out=sys.argv[2])
    for r in rows:
        print(f"{r['part'][:26]:26s} {r['segment'][:13]:13s} {verdict(r):22s} {','.join(r['fields'])[:40]:40s} {','.join(r['status'])[:30]:30s} ch={r['channel']} k={r['scale_min']}..{r['scale_max']} load={r['load_min']}..{r['load_max']} ({r['n_load']}/{r['n']})")
