"""E37-SWITCH: every check judged at the old limb design case (E 40) or on a cycle count, re-judged at the design case
E 37 (DESIGN_LOCK 2, Gabriel 12-14) with the as-built tip assembly 73.08 g (BOW-CAD) and, for fatigue, at the 5 000-shot
design life x scatter factor 5 = 25 000 cycles (DESIGN_LOCK 2, Gabriel 12-14).

No re-solve of any FE model: each stress is the audited one (file named per row) scaled by the ratio of the load that
drives it, from the twin's own runs (docs/e37_switch/twin_runs.json, simulated):
- static, cocking and latched forces: E37 / E40 = 0.9250 (exactly 37/40 in draw_force and carriage_statics; the tip
  mass does not enter them);
- a 154 gr shot: E37 with 73.08 g over E40 with 61.43 g (the old basis): cable Ts x1.0130, axle x1.0119 (the heavier
  tip raises the shot peaks 8 %, more than E37 takes off);
- a dry fire: same, at EA 270 / 300 kN (the EA the old rows were judged at): Ts x0.977, axle x0.977;
- a row first judged at E 35 with the old tip (cam, Tensioner fatigue): x1.1326 (Ts, E37 + 73.08 g over E35 + 61.43 g).
Linear elastic, so a stress scales with its load (the basis every source used to scale between E 30, 35 and 40).

Fatigue allowables, R = 0, each row on its original S-N source:
- project 7075 model (Dowling Basquin sf' 1466 MPa, b -0.143; Marin ka 0.838 machined; Goodman / SWT): the one
  MID-BR, CAD-STOW, STR-16, PLATE-FIX, BOW-CAD and SEAR-7075B use; 1e5: Goodman 311.9 / SWT 303.4, 25 000: 358.9 / 369.8;
- AS-SIZE's rows (cam, Tensioner: S 240 MPa at 1e5 reversed, Su 572, Goodman on a 0 -> max cycle) give one point
  only: extended to 25 000 cycles with the same Basquin slope b -0.143 (x1.219 on S). Both are shown; the verdict is
  the lower margin (conservative).

ALLOWABLE-7075 (12-21, Gabriel: one 7075-T6 value for the whole build): every "new" limit on a 7075 part is
px2_twin/core/allowables.py's yield 460 MPa or fatigue 338 MPa (R 0, 25 000 cycles). The "old" column keeps the limit
the source was judged at; the two S-N models above are now only the source of the old column. Loads are untouched.

Margin classes (this task's, stated in the handoff): FAIL < 1.00 <= TIGHT < 1.10 <= PASS.

    python docs/e37_switch/verdicts.py   -> docs/e37_switch/verdicts.json, verdicts.md
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from px2_twin.core.allowables import FATIGUE_7075_25K_MPA as FAT, SY_7075_MPA as SY  # noqa: E402

RUNS = json.loads((HERE / "twin_runs.json").read_text(encoding="utf-8"))["cases"]
SU_7075 = 572.0
B_SLOPE = -0.143
KA = 0.838  # Marin 4.51 Su^-0.265 = 0.8384, rounded to 0.838 as every source row did (358.9 / 369.8 at 25 000)


def project_7075(n: float) -> dict:
    s = 1466.0 * (2.0 * n) ** B_SLOPE * KA
    return {"goodman": 2.0 / (1.0 / s + 1.0 / SU_7075), "swt": math.sqrt(2.0) * s}


def assize_smax(n: float, s1e5: float = 240.0, su: float = SU_7075) -> float:
    """AS-SIZE's Goodman on a 0 -> max cycle: smax allowed, with S extended from 1e5 by the Basquin slope."""
    s = s1e5 * (n / 1e5) ** B_SLOPE
    return 2.0 / (1.0 / s + 1.0 / su)


def assize_margin_to_smax(m: float, s: float = 240.0, su: float = SU_7075) -> float:
    """The smax that gives AS-SIZE margin m (S / equivalent reversed) at 1e5."""
    sar = s / m
    return sar / (0.5 + sar / (2.0 * su))


P25, P1E5 = project_7075(25000), project_7075(1e5)
A25, A1E5 = assize_smax(25000), assize_smax(1e5)


def c(key, *path):
    v = RUNS[key]
    for p in path:
        v = v[p]
    return v


B35, B37, B40, T35, T37, T40 = ("E35_tipbase", "E37_tipbase", "E40_tipbase", "E35_tip73.08", "E37_tip73.08", "E40_tip73.08")
R_STATIC = c(B37, "latched_nut_N") / c(B40, "latched_nut_N")
R_SHOT_TS = c(T37, "shots", "154", "Ts_peak_N") / c(B40, "shots", "154", "Ts_peak_N")
R_SHOT_AX = c(T37, "shots", "154", "axle_peak_N") / c(B40, "shots", "154", "axle_peak_N")
R_SHOT_TS_35 = c(T37, "shots", "154", "Ts_peak_N") / c(B35, "shots", "154", "Ts_peak_N")
R_250_TS_35 = c(T37, "shots", "250", "Ts_peak_N") / c(B35, "shots", "154", "Ts_peak_N")
R_DRY270_TS = c(T37, "dry_fire_EA270", "Ts_peak_N") / c(B40, "dry_fire_EA270", "Ts_peak_N")
R_DRY270_AX = c(T37, "dry_fire_EA270", "axle_peak_N") / c(B40, "dry_fire_EA270", "axle_peak_N")
R_DRY300_TS = c(T37, "dry_fire_EA300", "Ts_peak_N") / c(B40, "dry_fire_EA300", "Ts_peak_N")
R_DRY300_AX = c(T37, "dry_fire_EA300", "axle_peak_N") / c(B40, "dry_fire_EA300", "axle_peak_N")
RATIOS = dict(static_E37_over_E40=R_STATIC, shot154_Ts=R_SHOT_TS, shot154_axle=R_SHOT_AX, shot154_Ts_over_E35_oldtip=R_SHOT_TS_35,
              shot250_Ts_over_154_E35_oldtip=R_250_TS_35, dry270_Ts=R_DRY270_TS, dry270_axle=R_DRY270_AX,
              dry300_Ts=R_DRY300_TS, dry300_axle=R_DRY300_AX)


def cls(m):
    if m is None:
        return "n/a"
    return "FAIL" if m < 1.0 - 1e-9 else ("TIGHT" if m < 1.10 - 1e-9 else "PASS")


ROWS = []


def row(rid, group, part, check, source, old_case, new_case, old_v, new_v, unit, limit_old, limit_new, basis,
        old_margin=None, new_margin=None, note=""):
    mo = old_margin if old_margin is not None else (limit_old / old_v if (limit_old and old_v) else None)
    mn = new_margin if new_margin is not None else (limit_new / new_v if (limit_new and new_v) else None)
    ROWS.append(dict(id=rid, group=group, part=part, check=check, source=source, old_case=old_case, new_case=new_case,
                     old_value=None if old_v is None else round(old_v, 2), new_value=None if new_v is None else round(new_v, 2),
                     unit=unit, limit_old=limit_old, limit_new=limit_new,
                     old_margin=None if mo is None else round(mo, 3), new_margin=None if mn is None else round(mn, 3),
                     old_class=cls(mo), new_class=cls(mn), changed=cls(mo) != cls(mn), basis=basis, note=note))


def static(rid, part, check, source, v40, unit, limit, note="", group="static / cocking", limit_new=None):
    row(rid, group, part, check, source, "E40", "E37", v40, v40 * R_STATIC, unit, limit, limit_new or limit,
        f"x{R_STATIC:.4f} (E37/E40, twin draw_force + carriage_statics, simulated)", note=note)


# ---------------------------------------------------------------- static, cocking, latched (x 37/40)
static("S1", "nut / latch", "peak string force at the rear stop, hard limit 600 N (STR-03 pick)", "docs/established/STR-03.md",
       443.5, "N", 600.0)
row("S2", "static / cocking", "nut / latch", "peak string force, p2_sized on STR-03's holders, rear stop (hard limit 600 N)",
    "docs/e37_switch/twin_runs.json (re-run)", "E40", "E37", c(B40, "rear_stop_str03_N"), c(B37, "rear_stop_str03_N"), "N",
    600.0, 600.0, "re-run (twin p2_sized, simulated)")
static("S3", "lever / hand", "hand force at the ArmSpacer grip, limit 120 N (STR-03 pick)", "docs/established/STR-03.md",
       105.6, "N", 120.0)
static("S4", "lever / hand", "hand force, CableKnob at TENS-OPT (b), limit 120 N", "docs/established/TENS-OPT.md", 115.0, "N", 120.0)
static("S5", "lever / hand", "hand force, CableKnob at TENS-OPT (c), limit 120 N", "docs/established/TENS-OPT.md", 120.0, "N", 120.0,
       note="(c) sat exactly on the limit at E40; it is the knob position for limbs measured at E <= 37")
static("S6", "crank pin 3x27", "bending, CAD generic alloy steel 620.4 MPa (TWIN-12 row; the build uses the hardened dowel, S7)",
       "docs/twin/hand_rows.json crank_pin_bending_alloy_steel (regenerated)", 581.115, "MPa", 620.4)
static("S7", "crank pin 3x27", "bending, hardened ISO 8734 dowel 1300 MPa (DESIGN_LOCK 4)",
       "docs/twin/hand_rows.json crank_pin_bending_dowel (regenerated)", 581.115, "MPa", 1300.0)
static("S8", "lever pivot pin", "bending, hardened dowel 1300 MPa", "docs/twin/hand_rows.json lever_pivot_pin_bending_dowel",
       326.14, "MPa", 1300.0)
static("S9", "lever plates", "in-plane bending at the hand peak", "docs/twin/hand_rows.json lever_arm_bending", 91.81, "MPa",
       round(91.81 / 0.3326, 1), limit_new=SY)
static("S10", "rear pin Ø5", "bending while cocking (mu 0.3, loose bound), limit 500 MPa", "docs/established/CAD-C.md", 243.0, "MPa", 500.0)
row("S11", "static / cocking", "carriage M2.5x16 12.9 screw", "no-gap margin at the rear stop, oiled (preload band assumed)",
    "DESIGN_LOCK 4 / TWIN-FIX3", "E40", "E37", None, None, "margin", None, None,
    f"required no-gap preload x{R_STATIC:.4f} (1094 N at E40 -> {1094 * R_STATIC:.0f} N, CAR-W), margin / {R_STATIC:.4f}",
    old_margin=1.08, new_margin=1.08 / R_STATIC)
row("S12", "static / cocking", "carriage M2.5x16 12.9 screw", "no-gap margin at the rear stop, dry",
    "DESIGN_LOCK 4 / TWIN-FIX3", "E40", "E37", None, None, "margin", None, None,
    f"as S11", old_margin=0.96, new_margin=0.96 / R_STATIC,
    note="the oiled rule (DESIGN_LOCK 4) stays: it is the build sheet's; dry now also keeps the joint closed")
row("S13", "static / cocking", "MidPlateV2 front bridge (7075)", "static SF on every case, target >= 1.5 at the design case",
    "docs/established/MID-BR.md", "E40", "E37", None, None, "SF", None, None, f"SF / {R_STATIC:.4f} x {SY:g}/455",
    old_margin=1.54, new_margin=1.54 / R_STATIC * SY / 455.0)
row("S14", "static / cocking", "MidPlateV2 stow bridge (CAD-STOW)", "L1 cocking SF", "docs/established/CAD-STOW.md", "E40", "E37",
    126.0, 126.0 * R_STATIC, "MPa", None, None, f"SF / {R_STATIC:.4f} x {SY:g}/455", old_margin=3.61, new_margin=3.61 / R_STATIC * SY / 455.0)
row("S15", "static / cocking", "ArmSpacer", "von Mises at the hand peak", "docs/established/FE-HANDLE.md", "E40", "E37", 2.87,
    2.87 * R_STATIC, "MPa", None, None, f"x{R_STATIC:.4f}", old_margin=1 / 0.010, new_margin=1 / (0.010 * R_STATIC))
row("S16", "static / cocking", "PlateSliderV3_M window corner r0.75 (7075)", "max principal at the rear stop vs fatigue 25 000 cycles",
    "docs/established/PLATE-FIX.md (quoted: PLATE-FIX re-judged it at E37)", "E40", "E37", 347.6, 321.6, "MPa",
    round(P25["goodman"], 1), FAT, "quoted (PLATE-FIX, x37/40)")
row("S17", "static / cocking", "SliderBody_OutPlateV2 front slot rear end, in 6061-T6 (FE-MOVE3)", "cycle peak vs Sy 276",
    "docs/established/FE-MOVE3.md", "E40", "E37", 300.6, 278.0, "MPa", 276.0, 276.0, "quoted (FE-MOVE3 cycle_E37)",
    note="fails in 6061 at both; the plate is 7075 since PLATE-FIX (S18)")
row("S18", "static / cocking", "SliderBody_OutPlateV2 front slot rear end, 7075-T6 (PLATE-FIX)", "cycle peak vs fatigue 25 000 cycles",
    "docs/established/PLATE-FIX.md", "E40", "E37", 300.6, 278.0, "MPa", round(P25["goodman"], 1), FAT,
    "quoted (FE-MOVE3 / PLATE-FIX)")
static("S19", "PlateSliderV3 notch R1.5 (7075)", "von Mises at the string seat, E40 rear stop, vs Sy (STR-16)",
       "px2_twin/effort/rows.json slider_notch_r15 / plate_slider_notch_round_metrics.json", 234.7, "MPa", 503.0, limit_new=SY,
       note="STR-16's worst case is the 600/517 overload (238.3 MPa), unchanged by the switch")
static("S20", "MidPlateV2 bridge (FE-CCX cross-check)", "vm peak, L1 cocking vs MID-BR design value 147.9", "docs/established/FE-CCX.md",
       78.1, "MPa", 147.9)
row("S21", "static / cocking", "limbs", "bending strain at full draw, limit 0.77 % (a geometry result: same at every E)",
    "docs/e37_switch/twin_runs.json (re-run)", "E40", "E37", c(B40, "limb_strain_full_pct"), c(B37, "limb_strain_full_pct"), "%",
    0.77, 0.77, "re-run (twin p2_sized, simulated)")
static("S22", "carriage sliders", "string force on the sliders at the rear stop (600 N is no wall here, DESIGN_LOCK 2)",
       "docs/established/STR-SEAT.md", 442.8, "N", None)
static("S23", "CableKnob post", "cable tension at the rear stop", "docs/established/STR-03.md", 640.0, "N", None)
static("S24", "limb root / R40 crown", "peak contact pressure, rear stop, no cushion (no allowable in the source)",
       "px2_twin/effort/rows.json limb_root_crown_pressure", 46.5, "MPa", None)
static("S25", "LimbClamp exit edge R1.5", "edge pressure, assumed upper bound, stiff cushion (STR-08)", "docs/established/STR-08.md",
       159.0, "MPa", None)

# ---------------------------------------------------------------- a 154 gr shot (E40, old tip -> E37, 73.08 g)
SHOT = f"x{R_SHOT_TS:.4f} on Ts (E37 + 73.08 g over E40 + 61.43 g, twin shot_dynamics, simulated)"
SHOT_AX = f"x{R_SHOT_AX:.4f} on the axle load (as SHOT)"
row("H1", "154 gr shot", "Tensioner #1 (FE-BOW)", "S-root peak vs Sy", "docs/established/FE-BOW.md", "E40", "E37+tip",
    436.0, 436.0 * R_SHOT_TS, "MPa", 503.0, SY, SHOT)
row("H2", "154 gr shot", "Tensioner (TENS-ROOT2), wing at (c)", "peak vs Sy", "docs/established/TENS-ROOT2.md", "E40", "E37+tip",
    445.0, 445.0 * R_SHOT_TS, "MPa", 503.0, SY, SHOT)
row("H3", "154 gr shot", "Tensioner (TENS-ROOT2), N4 root at (c)", "peak vs Sy", "docs/handoffs/TENS-ROOT2.md section 7",
    "E40", "E37+tip", 414.0, 414.0 * R_SHOT_TS, "MPa", 503.0, SY, SHOT)
kn_pre = 33.0 * 8.0
row("H4", "154 gr shot", "CableKnob thin lip (7075 since CAD-TOUCH)", "peak at 8 kN M6 preload vs Sy",
    "docs/established/AS-SIZE-FE.md", "E40", "E37+tip", 358.0, kn_pre + (358.0 - kn_pre) * R_SHOT_TS, "MPa", 503.0, SY,
    f"preload part 33 MPa/kN x 8 kN = {kn_pre:.0f} MPa fixed, cable part {358.0 - kn_pre:.0f} MPa " + SHOT,
    note="in 6061 (as AS-SIZE-FE judged it) 0.77 -> 0.77, FAIL both; the part is 7075 now")
row("H5", "154 gr shot", "LimbClamp blind-bore corner R0.5", "max tension vs Sy", "docs/established/BOW-CAD.md", "E40", "E37+tip",
    189.4, 189.4 * R_SHOT_AX, "MPa", 503.0, SY, SHOT_AX + "; BOW-CAD's 1985 N clamp load is AS-SIZE-FE's E40 (c)")
cam35 = 352.9
row("H6", "154 gr shot", "cam H1 boss root, trial 13 (Gabriel's LeftCam)", "part max vs Sy (FE-1212, at Ts 1404 N = E35, old tip)",
    "docs/handoffs/FE-1212.md session 16", "E40", "E37+tip",
    cam35 * c(B40, "shots", "154", "Ts_peak_N") / c(B35, "shots", "154", "Ts_peak_N"), cam35 * R_SHOT_TS_35, "MPa", 503.0, SY,
    f"E40 column: x{c(B40, 'shots', '154', 'Ts_peak_N') / c(B35, 'shots', '154', 'Ts_peak_N'):.4f}; E37+tip: x{R_SHOT_TS_35:.4f} on Ts over FE-1212's basis")
row("H7", "154 gr shot", "CableKnob M6x16 10.9 screw, 8 kN, arm 3.5 mm", "tension + bending margin (AS-SIZE-FE hand)",
    "docs/established/AS-SIZE-FE.md", "E40", "E37+tip", None, None, "margin", None, None,
    "not re-derived: preload-dominated, the cable share rises 1.3 %; margin moves by well under 1 % (judgement, assumed)",
    old_margin=0.92, new_margin=0.92, note="arm 2.5 mm: 1.09 (TIGHT) unchanged; the torque is open (BUILD_READINESS item 3)")

# ---------------------------------------------------------------- dry fire (E40, old tip -> E37, 73.08 g)
row("D1", "dry fire", "Tensioner T6 wing +2.5 mm at knob C (DRY-FIX)", "peak at EA 270 vs Sy", "docs/established/DRY-FIX.md",
    "E40 EA270", "E37+tip EA270", 494.0, 494.0 * R_DRY270_TS, "MPa", 503.0, SY,
    f"x{R_DRY270_TS:.4f} on Ts (dry fire EA 270, twin, simulated)")
row("D2", "dry fire", "riser lip M4 screws holding the Tensioner, 12.9 (HANDLES)", "shear margin, worst unstopped dry fire C EA 270",
    "docs/established/HANDLES.md", "E40 EA270", "E37+tip EA270", None, None, "margin", None, None,
    f"margin / {R_DRY270_TS:.4f} (Ts)", old_margin=2.16, new_margin=2.16 / R_DRY270_TS)
row("D3", "dry fire", "same screws in 8.8", "shear margin", "docs/established/HANDLES.md", "E40 EA270", "E37+tip EA270", None, None,
    "margin", None, None, f"margin / {R_DRY270_TS:.4f} (Ts)", old_margin=1.26, new_margin=1.26 / R_DRY270_TS)
r_riser = max(R_DRY300_TS, R_DRY300_AX)
row("D4", "dry fire", "RiserLeft dry-fire slot end (7075, FE-RISER-MAT)", "peak at EA 300 vs Sy",
    "DESIGN_LOCK 2 / docs/established/FE-RISER-MAT.md", "E40 EA300", "E37+tip EA300", 344.7, 344.7 * r_riser, "MPa", 503.0, SY,
    f"x{r_riser:.4f} (larger of Ts and axle, dry fire EA 300, twin, simulated)")
# the dry-fire capability: the EA at which E37 + 73.08 g reaches E40's EA 270 cable load (linear between EA 270 and 300)
lim = c(B40, "dry_fire_EA270", "Ts_peak_N")
a, b = c(T37, "dry_fire_EA270", "Ts_peak_N"), c(T37, "dry_fire_EA300", "Ts_peak_N")
ea37 = 270.0 + 30.0 * (lim - a) / (b - a)
row("D5", "dry fire", "PX2 dry fire, no yield (AS-SIZE: cam R4.0 post root)", "largest string EA (kN)", "docs/established/AS-SIZE.md",
    "E40", "E37+tip", 270.0, ea37, "kN EA", None, None,
    "EA where E37 + 73.08 g reaches the E40 EA 270 cable peak (twin, interpolated EA 270-300); the build's strings are EA 222.5",
    note="a capability, not a margin")

# ---------------------------------------------------------------- fatigue at 25 000 cycles
def fat(rid, part, check, source, s_old, n_old, s_new, basis, old_model, note="", old_basis="E35 old tip"):
    """old: as judged (s_old at n_old cycles on old_model); new: s_new at 25 000 on both models, verdict the lower."""
    if old_model == "assize":
        m_old = (assize_smax(n_old)) / s_old
        m_new = FAT / s_new
        lim_o, lim_n = round(assize_smax(n_old), 1), FAT
        amp = lambda sm, n: (240.0 * (n / 1e5) ** B_SLOPE) / ((sm / 2.0) / (1.0 - sm / (2.0 * SU_7075)))
        note = (note + f" Margins here are on "
                f"load (smax allowed / smax); on AS-SIZE's own amplitude form (S / equivalent reversed) they read "
                f"{amp(s_old, n_old):.2f} -> {amp(s_new, 25000):.2f}.").strip()
    else:
        key = old_model  # 'goodman' or 'swt' of the project model
        m_old = project_7075(n_old)[key] / s_old
        m_new = FAT / s_new
        lim_o, lim_n = round(project_7075(n_old)[key], 1), FAT
    row(rid, "fatigue 25 000 cycles", part, check, source, f"{n_old:,.0f} cycles, {old_basis}", "25 000 cycles, E37 + 73.08 g" if "shot" in check else "25 000 cycles, E37", s_old, s_new, "MPa smax",
        lim_o, lim_n, basis, old_margin=m_old, new_margin=m_new, note=note)


fat("F1", "cam H1 boss root, trial 13", "154 gr shot, 0 -> max (BUILD_READINESS item 8)", "docs/handoffs/FE-1212.md; AS-SIZE method",
    cam35, 1e5, cam35 * R_SHOT_TS_35, f"E35 old tip -> E37 + 73.08 g: x{R_SHOT_TS_35:.4f} on Ts", "assize",
    note="part max used as smax, as the readiness review did.")
fat("F2", "cam H1 boss root, trial 13", "250 gr shot, 0 -> max", "as F1", cam35 * c(B35, "shots", "250", "Ts_peak_N") / c(B35, "shots", "154", "Ts_peak_N"),
    1e5, cam35 * R_250_TS_35, f"Ts(250 gr) / Ts(154 gr, E35 old tip): old x{c(B35, 'shots', '250', 'Ts_peak_N') / c(B35, 'shots', '154', 'Ts_peak_N'):.4f}, new x{R_250_TS_35:.4f}",
    "assize")
for rid, what, m in (("F3", "wing at (c), knob 2 mm down the leg", 0.81), ("F4", "N4 root at (c)", 0.91), ("F5", "wing at (b)", 1.28)):
    s35 = assize_margin_to_smax(m)
    fat(rid, f"Tensioner (TENS-ROOT2), {what}", "154 gr shot, 0 -> max (BUILD_READINESS item 9)", "docs/handoffs/TENS-ROOT2.md section 7",
        s35, 1e5, s35 * R_SHOT_TS_35, f"smax from TENS-ROOT2's own margin {m} (E35), x{R_SHOT_TS_35:.4f} on Ts", "assize",
        note="T6's +2.5 mm wing (BOW-CAD) not re-solved at a shot: it lowers the wing peak, not the root.")
fat("F6", "LimbClamp blind-bore corner R0.5", "154 gr shot (BUILD_READINESS item 4)", "docs/established/BOW-CAD.md",
    189.4, 25000, 189.4 * R_SHOT_AX, SHOT_AX, "goodman", note="BOW-CAD already judged it at 25 000 cycles; only the load moves.",
    old_basis="E40 old tip")
fat("F7", "MidPlateV2 front bridge (MID-BR)", "L1 cocking, max principal 157 MPa design value, SWT", "docs/handoffs/MID-BR.md section 3",
    157.0, 1e5, 157.0 * R_STATIC, f"x{R_STATIC:.4f}", "swt", old_basis="E40",
    note="MID-BR's 1.93 includes its notch allowance; the ratio of allowables is what moves it.")
ROWS[-1]["old_margin"] = 1.93
ROWS[-1]["new_margin"] = round(1.93 * FAT / P1E5["swt"] / R_STATIC, 3)
ROWS[-1]["old_class"], ROWS[-1]["new_class"] = cls(1.93), cls(ROWS[-1]["new_margin"])
ROWS[-1]["changed"] = ROWS[-1]["old_class"] != ROWS[-1]["new_class"]
row("F8", "fatigue 25 000 cycles", "MidPlateV2 stow bridge (CAD-STOW)", "L1 cocking, SWT", "docs/established/CAD-STOW.md", "100,000 cycles, E40",
    "25 000 cycles, E37", None, None, "SF", None, None, f"SF x {FAT / P1E5['swt']:.4f} (allowables) / {R_STATIC:.4f} (load)",
    old_margin=2.158, new_margin=2.158 * FAT / P1E5["swt"] / R_STATIC)
fat("F9", "PlateSliderV3 notch R1.5 (STR-16)", "E40 rear stop max principal, machined, SWT", "docs/strings/plate_slider_notch_round_metrics.json",
    239.0, 1e5, 239.0 * R_STATIC, f"x{R_STATIC:.4f}", "swt", old_basis="E40", note="STR-16 judged the 600/517 overload (242.7 MPa) as worst: SWT 1.25 at 1e5.")
fat("F10", "cam primary post root (AS-SIZE)", "154 gr shot, 0 -> max", "docs/handoffs/AS-SIZE.md 2.1", 172.2, 1e5, 172.2 * R_SHOT_TS_35,
    f"x{R_SHOT_TS_35:.4f} on Ts (E35 old tip -> E37 + 73.08 g)", "assize")

QUOTED = [
    dict(id="Q1", part="sear in 7075 (SEAR-7075B)", verdict="7075 plates fail at the 5 000-shot life: S9' 486 and S12 473.5 MPa vs Rp0.2 460 at 600 N (static), F5 roller lug 409 vs 338 MPa at 25 000 cycles; F3 nose-dowel hole passes 311.5 (u 0.92). The sear stays steel. The 14.8 N pull floor is not fatigue (TRIG-HOLD may raise it).", source="docs/established/SEAR-7075B.md", e_dependent="no (600 N, 517 N)"),
    dict(id="Q2", part="sear-stop dowel (TRIG-STOPS2)", verdict="796 MPa vs 992 MPa at 25 000 cycles at 408 N: pass, already judged at 25 000", source="docs/established/TRIG-STOPS2.md", e_dependent="no"),
    dict(id="Q3", part="release block 7075 (TRIG-NOBLOCK)", verdict="906 MPa contact at 600 N vs the 1062 MPa shakedown limit (2.309 x 460; was 1162), u 0.853: a no-ratchet limit at any cycle count, not a life", source="DESIGN_LOCK 3", e_dependent="no (600 N)"),
    dict(id="Q4", part="steel nut riser fillet and blend (TRIG-03)", verdict="763.5 MPa infinite-life Goodman at 517 N, u 0.876: an infinite-life limit, conservative at 25 000; unchanged", source="docs/established/TWIN-4.md", e_dependent="no (517 / 600 N)"),
    dict(id="Q5", part="latch rows R9a 1.3 mrad, trigger cheek (TWIN-4)", verdict="u 0.961 at 600 N; cheek u 0.967 at N_st 385.4 N (7075 shear yield 265.4 MPa, was 290.4 and u 0.884): judged at the hard-limit string force, not at an E", source="docs/established/TWIN-4.md", e_dependent="no"),
    dict(id="Q6", part="limbs", verdict="0.77 % at full draw, 1e5 cycles x10: unchanged by Gabriel's 12-14 decision; the strain is the same at every E (S21)", source="DESIGN_LOCK 2", e_dependent="no"),
    dict(id="Q7", part="strings and cables", verdict="consumables, replaced on condition (DESIGN_LOCK 2); STR-SIZE strength SF 3.10 / 2.56 unchanged", source="DESIGN_LOCK 2", e_dependent="-"),
]


def energy_table() -> list[dict]:
    out = []
    for gr in ("154", "250", "400"):
        for E, kb, kt in ((35, B35, T35), (37, B37, T37), (40, B40, T40)):
            o, n = c(kb, "shots", gr), c(kt, "shots", gr)
            out.append(dict(bolt_gr=int(gr), E_GPa=E, tip_old_g=61.43, tip_new_g=73.08,
                            KE_J=[round(o["KE_bolt_J"], 3), round(n["KE_bolt_J"], 3)],
                            v_mps=[round(o["v_bolt_mps"], 2), round(n["v_bolt_mps"], 2)],
                            efficiency=[round(o["efficiency"], 4), round(n["efficiency"], 4)],
                            Ts_peak_N=[round(o["Ts_peak_N"], 1), round(n["Ts_peak_N"], 1)],
                            Tp_peak_N=[round(o["Tp_peak_N"], 1), round(n["Tp_peak_N"], 1)],
                            axle_peak_N=[round(o["axle_peak_N"], 1), round(n["axle_peak_N"], 1)]))
    return out


def md() -> str:
    L = ["**Design case since BOLT-190 (Gabriel 12-17): the lightest bolt is 190 gr, not 154 gr.** The rows below at a "
         "154 gr shot (H1-H7, F1, F3-F6, F10) are kept as the regression record; each is re-judged at 190 gr, same "
         "method, in docs/bolt/bolt_190/rows.md (F1 cam H1 root, trial 13).", "",
         "| id | part | check | old case | old | new case | new | unit | limit old / new | margin old -> new | class | basis |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in ROWS:
        f = lambda x: "-" if x is None else f"{x:g}"
        cl = f"**{r['old_class']} -> {r['new_class']}**" if r["changed"] else f"{r['old_class']}"
        L.append(f"| {r['id']} | {r['part']} | {r['check']} | {r['old_case']} | {f(r['old_value'])} | {r['new_case']} | "
                 f"{f(r['new_value'])} | {r['unit']} | {f(r['limit_old'])} / {f(r['limit_new'])} | "
                 f"{f(r['old_margin'])} -> {f(r['new_margin'])} | {cl} | {r['basis']}{(' ' + r['note']) if r['note'] else ''} |")
    return "\n".join(L) + "\n"


def main() -> dict:
    out = dict(task="E37-SWITCH", format="px2_e37_verdicts", version=1,
               classes="FAIL < 1.00 <= TIGHT < 1.10 <= PASS (margin = limit / value)",
               allowables=dict(sy_7075=SY, fatigue_7075_25000=FAT, project_7075_25000=P25, project_7075_1e5=P1E5, assize_smax_25000=A25, assize_smax_1e5=A1E5,
                               note="R = 0 smax; project model: Dowling sf' 1466, b -0.143, ka 0.838 machined; AS-SIZE: "
                                    "S 240 at 1e5 reversed, Su 572, Goodman, extended with b -0.143; all assumed. Since 12-21 the new column uses the build's one value "
                                    "(sy_7075, fatigue_7075_25000); these models only give the old column"),
               ratios=RATIOS, rows=ROWS, quoted=QUOTED, energy=energy_table(),
               changed=[r["id"] for r in ROWS if r["changed"]])
    (HERE / "verdicts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    (HERE / "verdicts.md").write_text(md(), encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps(o["ratios"], indent=1))
    print("changed:", o["changed"])
    print(md())
