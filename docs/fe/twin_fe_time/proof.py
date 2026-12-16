import json, sys
sys.path.insert(0, ".")
from px2_twin.twin.fe_fields import compute_fe_scales, fe_sample_loads
p = json.load(open("scratch/tl.json"))
sc = compute_fe_scales(p)
S = p["samples"]
def row(fid, idx, chs):
    out = []
    for i in idx:
        e = sc["fields"][fid]["samples"][i]; ld = fe_sample_loads(S[i])
        out.append((i, S[i]["segment"], S[i].get("string_holder"), *[round(ld[c]["value"], 3) if c in ld else None for c in chs],
                    e["status"], e.get("scale"), e.get("u_peak_live"), (e.get("pins") or None) and len(e["pins"])))
    return out
launch = [i for i, s in enumerate(S) if s["segment"] == "launch"]
after = [i for i, s in enumerate(S) if s["segment"] == "after_shot"]
ring = [i for i, s in enumerate(S) if s["segment"] == "ring_down"]
pick = launch[::3] + [launch[-1]] + after[::2] + ring[:12:2] + ring[12::10]
print("RiserLeft shot field: i seg holder limb_strain% clamp_N status k u")
for r in row("RiserLeft/shot_154gr_E40", pick, ["limb_strain_pct", "clamp_N"]): print(r)
print("RearLimbHolder shot field")
for r in row("RearLimbHolder/shot_154gr_E40", pick[:8], ["limb_strain_pct", "clamp_N"]): print(r)
rel = [i for i, s in enumerate(S) if s["segment"] in ("trigger_pull", "release")]
pl = rel[-6:] + launch[:4] + [launch[-1]] + after[:2] + ring[:2]
for fid in ["PlateSliderV3/latched_rear_stop_E40_cock", "PlateMidarmV2/latched_rear_stop_E40_cock", "SliderBody_MidPlateV2/L1_cocking_MID_BR_pick_7075",
            "SliderBody_OutPlateV2/moving_cocking_outplate_E40", "SliderBody_MidPlate2/latched_517_mu030", "Sear/L2_latched_600N_mu030_4140"]:
    print(fid)
    for r in row(fid, pl, ["hook_N", "midarm_N", "nut_string_N"]): print("  ", r)
