"""STR-SIZE: size PX2's primary string and cables in BCY Dynaflight 97, servings in BCY Halo .017 / .030.

Hand sizing (no new physics): loads from BAL-04 (lumped shot model, interpolated log-log over its EA band and scaled
to E 40 and to the (b) knob energy), rope rules of thumb for strength, packing and bending, seat geometry from the
CAD reads (cam_grooves_hooks.md, bolt.md, TRIG-NUT section 6, AS-SIZE, TENS-OPT). Writes data/string_spec.json.

    python docs/strings/str_size.py            -> data/string_spec.json, tables on stdout
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "string_spec.json"

IN2MM, LB2N, FT2M = 25.4, 4.448222, 0.3048

# ---------------------------------------------------------------- materials (cited or typical)
MAT = {
    "dynaflight97": dict(
        fibre="100 % Dyneema SK75 (BCY Bowstring.php)", ft_per_lb_waxed=6700,  # BCY Crossbow.php / Bowstring.php
        strand_break_lbf=125.0,  # Lancaster Archery listing; BCY no longer publishes break strengths
        strand_break_label="retailer figure (Lancaster Archery, 125 lb); BCY: 'no longer published'",
        wax_frac=0.08, rho_waxed=0.96, rho_fibre=0.975,  # typical, not published
        E_fibre_GPa=116.0,  # SK75 yarn, typical (DSM data 109-132 GPa); not published by BCY
        cord_mod_eff=(0.50, 0.70, 0.85),  # fraction of fibre modulus a twisted, pre-stretched string keeps: typical
    ),
    "halo_017": dict(d_in=0.017, break_lbf=75, ft_per_lb=7000, src="BCY Serving.php"),
    "halo_030": dict(d_in=0.030, break_lbf=215, ft_per_lb=2850, src="BCY Serving.php / Crossbow.php"),
}
# TWIN-MEAS: DESIGN_LOCK 2 (Gabriel 12-09): the string maker's datasheet values count as measured. The BCY figures
# above are; the retailer's strand break (BCY no longer publishes one) and the typical values stay assumed.
DATASHEET_PROVENANCE = dict(
    measured=["fibre", "ft_per_lb_waxed", "g_per_m_per_strand"],
    assumed=["strand_break_N", "strand_EA_kN", "strand_diameter"],
    rule="run2/DESIGN_LOCK.md section 2 (Gabriel 12-09): the maker's datasheet values (BCY) count as measured; the "
         "retailer's strand break and the typical values (EA, packing, wax, densities) stay assumed (TWIN-MEAS)")
PACK = (0.75, 0.82, 0.90)  # bundle packing fraction, twisted under tension: (loose, nominal, tight); typical
SERV_K = (0.80, 0.90, 1.00)  # fraction of the serving thread diameter a tight serving adds per side; typical
ETA_ASSY = 0.75  # realised fraction of the strand sum in a made endless string (load sharing, throats); typical


def bend_eff(D_over_d: float) -> float:
    """Bend-over-pin efficiency of a fibre cord, 1 - 0.5/sqrt(D/d) (HMPE rope rule of thumb, typical).
    Below D/d = 1 (an edge) it is held at 0.50, a knot-like bend."""
    return 0.50 if D_over_d < 1.0 else 1.0 - 0.5 / math.sqrt(D_over_d)


m = MAT["dynaflight97"]
STRAND_G_PER_M = 453.592 / (m["ft_per_lb_waxed"] * FT2M)  # 0.2221 g/m waxed
STRAND_AREA_SOLID = STRAND_G_PER_M / m["rho_waxed"]  # mm^2 of waxed strand
STRAND_FIBRE_AREA = STRAND_G_PER_M * (1 - m["wax_frac"]) / m["rho_fibre"]  # mm^2
STRAND_BREAK_N = m["strand_break_lbf"] * LB2N  # 556 N
STRAND_EA_KN = tuple(STRAND_FIBRE_AREA * m["E_fibre_GPa"] * f for f in m["cord_mod_eff"])  # kN per strand


def d_bundle(n: int, pack: float = PACK[1]) -> float:
    return math.sqrt(4 * n * STRAND_AREA_SOLID / (math.pi * pack))


def d_band(n: int, serving: str | None) -> tuple[float, float, float]:
    """(small, nominal, large) diameter, bare or served."""
    t = MAT[serving]["d_in"] * IN2MM if serving else 0.0
    return (d_bundle(n, PACK[2]) + 2 * t * SERV_K[0], d_bundle(n, PACK[1]) + 2 * t * SERV_K[1],
            d_bundle(n, PACK[0]) + 2 * t * SERV_K[2])


def serving_g_per_m(n: int, serving: str) -> float:
    s = MAT[serving]; t = s["d_in"] * IN2MM; lin = 453.592 / (s["ft_per_lb"] * FT2M)
    return lin * math.pi * (d_bundle(n) + t) / t  # touching turns: one turn per thread diameter


# ---------------------------------------------------------------- loads (BAL-04, simulated; E 35, knob at (a))
EA_PTS = (75.0, 300.0, 1200.0)
BAL04 = {  # run maxima per side, N
    ("shot154", "Tp"): (500.0, 679.0, 666.0), ("shot154", "Ts"): (985.0, 1311.0, 1281.0),
    ("dry", "Tp"): (359.0, 858.0, 1929.0), ("dry", "Ts"): (708.0, 1657.0, 3690.0),
}
F_E40 = 40.0 / 35.0  # BAL-04 section 2: scale by E/35 (assumed linear)
F_KNOB_B = 16.015 / 15.24  # TENS-OPT (b) stored energy against STR-03's pick (a), loads taken ~ energy (conservative)
F_LOAD = F_E40 * F_KNOB_B
STATIC = {"Tp": 186.76 * F_E40, "Ts": 640.0}  # rear stop: Tp from draw_force (E35) scaled; Ts STR-03 E40 rear stop
TWIN_LP, TWIN_LS_B, R_BRACE = 230.573, 167.562, 2.5319  # twin Lp, Ls at (b) (TENS-OPT), Ts/Tp at brace (family)


def load(case: str, which: str, ea: float) -> float:
    v = BAL04[(case, which)]
    i = 0 if ea <= EA_PTS[1] else 1
    b = math.log(v[i + 1] / v[i]) / math.log(EA_PTS[i + 1] / EA_PTS[i])
    return v[i] * (ea / EA_PTS[i]) ** b * F_LOAD


def ea_eff(ea_p: float, ea_c: float) -> float:
    """The twin's single EA (shot_dynamics: k = EA / (Lp + r^2 Ls)) for a primary and cable of different EA."""
    w = R_BRACE ** 2 * TWIN_LS_B
    return (TWIN_LP + w) / (TWIN_LP / ea_p + w / ea_c)


# ---------------------------------------------------------------- the design
N_PRIMARY, N_CABLE = 10, 14
SF_SHOT, SF_DRY, CREEP_MAX = 2.5, 1.5, 0.10  # targets (decision 2)
CAM_DRYFIRE_EA = 266.0  # kN, cam roots R0.2 at (b), E35 (TENS-OPT section 9); 320 in AS-SIZE

# seats: groove bottom radius (contact surface) and wrap; twin pitch radius = bottom + 1.5 (Ø3 cord)
# the cable knob in his CAD since 2027-01-01 (KNOB-B-CAD): smallest groove floor (tightest bend, so the seat judged), the floors
# milled to take up cable, the eye's throat from the knob's centre, the groove's mid-plane in frame B
KNOB_R, KNOB_FLOORS_D, KNOB_THROAT, KNOB_Z = 8.3, (16.6, 17.0, 17.4, 17.8, 18.2, 18.6, 19.0), 23.5, 21.0
SEATS = {
    "primary": [
        # name, zone, contact radius (D/2) or None, carried by the whole bundle (body) or one loop leg, groove width
        dict(seat="bolt nock tang rear round R1.25", zone="centre", R=1.25, part="body", width=None, cases=("shot154", "static")),
        dict(seat="NutV2 string groove r2.25 (concave) / R0.5 claw roll-out", zone="centre", R=0.5, part="body",
             width=4.5, cases=("static",)),
        dict(seat="carriage hook notch R1.5 (sharp plate edge at |y| 10)", zone="centre", R=0.0, part="body",
             width=3.0, cases=("static",)),
        dict(seat="cam primary track (R8 hub, R6, R33, R10), groove 3.0 x 1.5", zone="end", R=4.5, part="body",
             width=3.0, cases=("shot154", "dry", "static")),
        dict(seat="cam R4.0 primary post, groove 3.0, bottom R2.5", zone="loop", R=2.5, part="leg", width=3.0,
             cases=("shot154", "dry", "static")),
    ],
    "cable": [
        dict(seat="cam R11 cable disc, groove 3.0 x 1.5", zone="body", R=9.5, part="body", width=3.0, cases=("shot154", "dry", "static")),
        dict(seat="cam H1 boss R8 pitch (bottom R6.5), groove 3.0; Ø6.97 hole inside", zone="loop_cam", R=6.5,
             part="leg", width=3.0, cases=("shot154", "dry", "static")),
        dict(seat="CableKnob groove, floor D16.6 (smallest of 16.6 to 19.0), R1.5 at z 21, room z 19.0 to 22.5", zone="loop_knob", R=KNOB_R, part="leg", width=3.5,
             cases=("shot154", "dry", "static")),
    ],
}
SERVING = {"primary": {"centre": "halo_017", "end": "halo_017", "loop": "halo_017"},
           "cable": {"body": None, "loop_cam": "halo_017", "loop_knob": "halo_030"}}


def loop_len(throat: float, rc: float) -> float:
    """Eye loop centreline: two legs tangent from the throat plus the wrap, at centreline radius rc."""
    return 2 * math.sqrt(throat ** 2 - rc ** 2) + rc * (math.pi + 2 * math.asin(rc / throat))


def build_primary(n: int) -> dict:
    """Lengths at brace (Tp 32 N), from STR-03 section 8 (Ø3 pitch) corrected for this cord's centreline offsets."""
    d_end = d_band(n, "halo_017")[1]; d_leg = d_band(n // 2, "halo_017")[1]
    track_turn = math.radians(188.742 + 86.100)  # brace: R8-R6-R33 wrap + R10 dead end (CAD-A3 string_paths, Preload)
    dL = track_turn * (d_end / 2 - 1.5)
    loop = loop_len(12.0, 2.5 + d_leg / 2)
    half = 265.42 + dL
    return dict(
        half_centre_to_throat_mm=round(half, 2), half_twin_pitch_mm=265.42, track_correction_mm=round(dL, 2),
        throat_to_throat_mm=round(2 * half, 2), eye_loop_mm=round(loop, 2), eye_loop_twin_mm=37.91,
        with_both_eyes_mm=round(2 * half + 2 * loop, 2), throat_from_post_centre_mm=12.0,
        turns_on_jig=n // 2, tolerance="build 0 to +2 mm long per half, never short; twist to length (STR-03 section 8)",
        servings=[dict(what="centre", thread="Halo .017", length_mm=100, where="centred on the string centre, +-50 mm: "
                       "nock, NutV2 claws (|y| <= 3.4), carriage hooks (|y| 8.1-10.0)"),
                  dict(what="end, each side", thread="Halo .017", length_mm=round(128.7 + 10.0),
                       where="from the eye throat over the tail, R10 and the whole cam track, to 10 mm past the brace "
                             "tangent point (throat -> brace tangent 128.7 mm)"),
                  dict(what="eye loop, each end", thread="Halo .017", length_mm=round(loop),
                       where="the whole loop round the R4.0 post, legs served separately before closing the throat")],
        bare_between_servings_mm_per_half=round(136.7 - 10.0 - 50.0, 1))


def build_cable(n: int) -> dict:
    d_body = d_band(n, None)[1]
    d_h1 = d_band(n // 2, "halo_017")[1]; d_kn = d_band(n // 2, "halo_030")[1]
    dL_brace = math.radians(39.424) * (d_body / 2 - 1.5)  # R11 wrap at brace (CAD-A3 string_paths, (b))
    dL_full = math.radians(128.425) * (d_body / 2 - 1.5)
    return dict(
        knob_centre_to_cam_throat_mm=round(165.58 + dL_brace, 2), twin_pitch_mm=165.58,
        R11_correction_brace_mm=round(dL_brace, 2), R11_correction_full_draw_mm=round(dL_full, 2),
        R11_effective_radius_mm=round(9.5 + d_body / 2, 3),
        cam_eye_loop_mm=round(loop_len(12.0, 6.5 + d_h1 / 2), 2), cam_eye_loop_twin_mm=54.70,
        knob_eye_loop_mm=round(loop_len(KNOB_THROAT, KNOB_R + d_kn / 2), 2),
        knob_eye=dict(throat_from_knob_centre_mm=KNOB_THROAT, centreline_radius_mm=round(KNOB_R + d_kn / 2, 3), z_B_mm=KNOB_Z,
                      groove_floor_D_mm=list(KNOB_FLOORS_D), source="KNOB-B-CAD (docs/strings/knob_size.json, cable_length.json); the CAD's CableKnob"),
        turns_on_jig=n // 2,
        tolerance="build 0 to +2 mm long, never short; a larger knob takes up 0 to 2.8 mm (the knob sits in a plain hole and cannot slide)",
        servings=[dict(what="cam eye loop (H1)", thread="Halo .017", length_mm=round(loop_len(12.0, 6.5 + d_h1 / 2)),
                       where="the whole loop round the H1 boss"),
                  dict(what="knob eye loop", thread="Halo .030", length_mm=round(loop_len(KNOB_THROAT, KNOB_R + d_kn / 2)),
                       where="the whole loop round the CableKnob"),
                  dict(what="throat bindings", thread="Halo .017", length_mm=5,
                       where="5 mm over each throat where the two legs join (not in a groove)")],
        body="bare from throat to throat: the R11 disc groove takes 2.24 mm bare, a served body (3.02) would not fit")


BUILD = {"primary": build_primary, "cable": build_cable}


def size_run(run: str, n: int, ea_band: tuple[float, float, float], ea_tw: tuple[float, float, float]) -> dict:
    T = "Tp" if run == "primary" else "Ts"
    rows = []
    for s in SEATS[run]:
        serv = SERVING[run][s["zone"]]
        nb = n if s["part"] == "body" else n // 2  # a loop leg holds half the strands at half the tension
        d_load = d_bundle(nb)
        dD = 2 * s["R"] / d_load
        eb = bend_eff(dD)
        strength = n * STRAND_BREAK_N * ETA_ASSY * eb  # per run tension it can carry at this wrap
        dsv = d_band(nb, serv)
        L = {"shot154_E40": load("shot154", T, ea_tw[2]), "dry_E40_EAhi": load("dry", T, ea_tw[2]),
             "dry_E40_EA1200": load("dry", T, 1200.0), "static_rear_stop_E40": STATIC[T]}
        L = {k: v for k, v in L.items() if k.split("_")[0] in s["cases"]}
        sf = {k: strength / v for k, v in L.items()}
        fit = None
        if s["width"] is not None:
            fit = dict(width_mm=s["width"], d_max_mm=round(dsv[2], 3), clearance_worst_mm=round(s["width"] - dsv[2], 3),
                       result="PASS" if dsv[2] <= s["width"] else "FAIL")
        rows.append(dict(seat=s["seat"], zone=s["zone"], serving=serv, strands_at_seat=nb, d_bundle_mm=round(d_load, 3),
                         D_over_d=round(dD, 2), bend_eff=round(eb, 3), strength_N=round(strength),
                         d_served_band_mm=[round(x, 3) for x in dsv], offset_mm=round(dsv[1] / 2, 3),
                         offset_band_mm=[round(dsv[0] / 2, 3), round(dsv[2] / 2, 3)],
                         twin_offset_mm=1.5, loads_N={k: round(v) for k, v in L.items()},
                         sf={k: round(v, 2) for k, v in sf.items()}, fit=fit))
    return dict(rows=rows)


def main() -> dict:
    ea_p = tuple(N_PRIMARY * k for k in STRAND_EA_KN)
    ea_c = tuple(N_CABLE * k for k in STRAND_EA_KN)
    ea_tw = tuple(ea_eff(a, b) for a, b in zip(ea_p, ea_c))
    runs = []
    for run, n, ea in (("primary", N_PRIMARY, ea_p), ("cable", N_CABLE, ea_c)):
        r = size_run(run, n, ea, ea_tw)
        T = "Tp" if run == "primary" else "Ts"
        worst = {}
        for case in ("shot154_E40", "dry_E40_EAhi"):
            w = min((x for x in r["rows"] if case in x["sf"]), key=lambda x: x["sf"][case])
            worst[case] = dict(seat=w["seat"], sf=w["sf"][case])
        d_body = d_band(n, None)
        mass_bare = n * STRAND_G_PER_M
        served = {z: s for z, s in SERVING[run].items() if s}
        runs.append(dict(
            id=run, count=1 if run == "primary" else 2,
            strands=n, construction="endless, two end loops", tension_symbol=T,
            governing_case=("dry fire at the string's own upper EA, E40 (" + worst["dry_E40_EAhi"]["seat"] + ")"),
            loads_N=dict(static_rear_stop_E40=round(STATIC[T]), shot154_E40=round(load("shot154", T, ea_tw[2])),
                         dry_E40_EAnom=round(load("dry", T, ea_tw[1])), dry_E40_EAhi=round(load("dry", T, ea_tw[2])),
                         dry_E40_EA1200=round(load("dry", T, 1200.0))),
            raw_strand_sum_N=round(n * STRAND_BREAK_N),
            creep_fraction_static=round(STATIC[T] / (n * STRAND_BREAK_N), 4),
            worst=worst,
            d_bare_mm=round(d_body[1], 3), d_bare_band_mm=[round(x, 3) for x in d_body],
            d_served_mm={row["zone"]: row["d_served_band_mm"][1] for row in r["rows"]},
            d_served_band_mm={row["zone"]: row["d_served_band_mm"] for row in r["rows"]},
            serving_by_zone=SERVING[run],
            mass_g_per_m=dict(bare=round(mass_bare, 3), **{
                f"served_{z}" + ("_per_leg" if z.startswith("loop") else ""): round(
                    (n if not z.startswith("loop") else n // 2) * STRAND_G_PER_M
                    + serving_g_per_m(n if not z.startswith("loop") else n // 2, sv), 3) for z, sv in served.items()}),
            EA_kN=round(ea[1], 1), EA_range_kN=[round(ea[0], 1), round(ea[2], 1)],
            centreline_offset_mm={row["seat"]: row["offset_mm"] for row in r["rows"]},
            build=BUILD[run](n),
            seats=r["rows"]))
    spec = dict(
        task="STR-SIZE", date="2026-12-04", updated="2027-01-01 CAD-RESYNC-KNOB: the cable's knob end on KNOB-B-CAD's knob (was floor D15.0, throat 22)",
        label="measured (maker datasheet values, DESIGN_LOCK 2) / assumed (retailer and typical material data) / loads "
              "simulated (BAL-04); per field in materials.string.provenance and materials.servings.*.provenance",
        source="docs/strings/str_size.py; docs/handoffs/STR-SIZE.md",
        materials=dict(
            string=dict(name="BCY Dynaflight 97", fibre=m["fibre"], ft_per_lb_waxed=m["ft_per_lb_waxed"],
                        g_per_m_per_strand=round(STRAND_G_PER_M, 4), strand_break_N=round(STRAND_BREAK_N, 1),
                        strand_break_label=m["strand_break_label"],
                        strand_EA_kN=[round(x, 2) for x in STRAND_EA_KN], strand_EA_label="typical (SK75 116 GPa x "
                        "0.50/0.70/0.85 of fibre modulus kept in a twisted string), not published",
                        strand_diameter="not published (BCY: strands are flat); bundle diameter from mass and packing "
                        f"{PACK} (typical)", provenance=DATASHEET_PROVENANCE),
            servings={k: dict(d_mm=round(v["d_in"] * IN2MM, 3), break_N=round(v["break_lbf"] * LB2N),
                              g_per_m=round(453.592 / (v["ft_per_lb"] * FT2M), 4), source=v["src"],
                              provenance="measured (maker datasheet, DESIGN_LOCK 2)")
                      for k, v in MAT.items() if k.startswith("halo")}),
        rules=dict(eta_assembly=ETA_ASSY, bend_eff="1 - 0.5/sqrt(D/d), 0.50 below D/d 1 (typical)",
                   sf_shot_min=SF_SHOT, sf_dry_min=SF_DRY, creep_static_max=CREEP_MAX,
                   load_scaling=f"BAL-04 x E40/35 ({F_E40:.3f}) x knob (b) energy ({F_KNOB_B:.3f})"),
        twin=dict(EA_kN=round(ea_tw[1], 1), EA_range_kN=[round(ea_tw[0], 1), round(ea_tw[2], 1)],
                  note="single EA for shot_dynamics (k = EA/(Lp + r^2 Ls)), primary and cable in series at brace "
                       f"(Lp {TWIN_LP}, Ls {TWIN_LS_B}, r {R_BRACE}); cam dry-fire limit {CAM_DRYFIRE_EA} kN "
                       "(TENS-OPT, E35)"),
        runs=runs)
    return spec


if __name__ == "__main__":
    spec = main()
    OUT.write_text(json.dumps(spec, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("twin EA", spec["twin"])
    for r in spec["runs"]:
        print("\n==", r["id"], r["strands"], "strands; EA", r["EA_kN"], r["EA_range_kN"], "loads", r["loads_N"],
              "creep", r["creep_fraction_static"], "bare", r["d_bare_band_mm"], "mass", r["mass_g_per_m"])
        for s in r["seats"]:
            print(f"  {s['seat'][:55]:55s} {s['serving']} n{s['strands_at_seat']} d{s['d_bundle_mm']} D/d {s['D_over_d']}"
                  f" eb {s['bend_eff']} str {s['strength_N']} served {s['d_served_band_mm']} sf {s['sf']} fit {s['fit']}")
