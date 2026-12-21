"""Latch-sim loads, Frame-B contact vectors, analytic Hertz/tilt formulas, and FE post-processing helpers."""

from __future__ import annotations

import math

import numpy as np

from px2_twin.core.allowables import FATIGUE_7075_25K_MPA, SHEAR_7075_MPA, SY_7075_MPA

# Exact TRIG-FIX / TRIG-HW latched-state loads (docs/handoffs/TRIG-FIX.md §3 & docs/trigger_hw/hw_twin.json)
CASES = {
    "600_mu030": dict(F=600.0, mu=0.30, N_ns=1012.4, N_st=380.3),
    "600_mu015": dict(F=600.0, mu=0.15, N_ns=959.3, N_st=348.6),
    "517_mu030": dict(F=517.0, mu=0.30, N_ns=872.3, N_st=327.5),
    "517_mu015": dict(F=517.0, mu=0.15, N_ns=826.6, N_st=300.2),
}

# Frame-B latched vectors (docs/trigger_hw/hw_twin.json, x-z plane; y=0 mid-plane)
STRING_B = np.array([-182.863, 24.954])
CONTACT_NS_B = np.array([-192.036, 13.694])
N_NS_XZ = np.array([-0.0428, 0.9991])       # unit normal nut -> sear
T_NS_XZ = np.array([0.9991, 0.0428])        # unit tangent inboard along catch face
CONTACT_ST_B = np.array([-198.973, -0.149])
N_ST_XZ = np.array([0.9637, -0.2668])       # unit normal sear -> trigger block

NUT_PIVOT_B = np.array([-185.9867, 16.0000])
SEAR_PIVOT_B = np.array([-195.4327, 9.5901])
TRIG_PIVOT_B = np.array([-215.8867, 6.0000])

# Materials & allowables (MPa)
STEEL_E = 210000.0
STEEL_NU = 0.30
AL_E = 71700.0
AL_NU = 0.33

ALLOWABLES = {
    "nut_static_s1": 1000.0,       # D2 58-61 HRC, 600 N
    "nut_fatigue_s1": 763.5,       # D2 58-61 HRC, 517 N
    "contact_R9a": 3000.0,         # >= 58 HRC steel contact pressure
    "pin_static": 1200.0,          # ISO 8734 hardened dowel, 0.6 Rm
    "pin_fatigue": 700.0,          # pulsating fatigue at real load
    "sear_Sy": 655.0,              # 4140 Q&T assumed
    "al_Sy": SY_7075_MPA,              # 7075-T6 Sy
    "al_shear": SHEAR_7075_MPA,    # 7075-T6 0.577 Sy
    "al_bearing": 250.0,           # 7075-T6 bearing allowable
    # TWIN-GAB4 (DESIGN_LOCK 3, Gabriel 12-11: TriggerReleaseBlock is 7075-T6, TRIG-NOBLOCK option 1); was O1/D2
    # 58-62 HRC at 1000 / 763.5. Since ALLOWABLE-7075 (12-21) both are the build's
    # one 7075 value, 460 static / 338 fatigue at 25 000 cycles (503 / 303.4 at 1e5 before).
    # How 303.4 was built: largest max stress at 1e5 cycles, R = 0 (each shot loads and unloads the block), machined surface:
    # Basquin sf' 1466 MPa, b -0.143 (Dowling Table 9.1, 7075-T6) -> sigma_ar 255.9 MPa; Marin ka 0.838 (Shigley,
    # machined, Su 572) -> 214.6 MPa; SWT smax = sqrt(2) x 214.6 = 303.4 MPa (Goodman gives 312.1: SWT is the lower).
    # assumed; the same model as px2_twin/sims/carriage_statics/plate_notch_fe.py fatigue_7075.
    "block_static": SY_7075_MPA,   # 7075-T6 Sy (assumed)
    "block_fatigue": FATIGUE_7075_25K_MPA,  # 7075-T6, 25 000 cycles R = 0 (assumed)
    "block_dowel_bend": 1500.0,
    "block_dowel_shear": 600.0,
}

# Analytic Hertz line-contact constants (docs/trigger_chk1/chk1.py lines 69-94)
E_STAR = 1.0 / (2.0 * (1.0 - STEEL_NU**2) / STEEL_E)  # 115384.615 MPa
L_NS = 6.40
R_NOSE = 1.50


def hertz_0mrad(N: float, L: float = L_NS, R: float = R_NOSE) -> dict:
    q = N / L
    p0 = math.sqrt(q * E_STAR / (math.pi * R))
    b = math.sqrt(4.0 * q * R / (math.pi * E_STAR))
    return {"p0_MPa": p0, "half_width_b_mm": b, "contact_width_2b_mm": 2.0 * b}


def hertz_tilted(N: float, tilt_mrad: float, L: float = L_NS, R: float = R_NOSE) -> float:
    if tilt_mrad <= 0:
        return hertz_0mrad(N, L, R)["p0_MPa"]
    theta = tilt_mrad * 1e-3
    q_u = N / L
    b = math.sqrt(4.0 * q_u * R / (math.pi * E_STAR))
    k_l = math.pi * E_STAR / (2.0 * math.log(4.0 * R / b) - 1.0)
    if theta * L <= 2.0 * q_u / k_l:
        q_max = q_u + k_l * theta * L / 2.0
    else:
        Lc = min(math.sqrt(2.0 * N / (k_l * theta)), L)
        q_max = 2.0 * N / Lc
    return math.sqrt(q_max * E_STAR / (math.pi * R))


def principal_stresses(S: np.ndarray) -> np.ndarray:
    """Return sorted principal stresses (s1 >= s2 >= s3) of shape (N, 3) from CalculiX stress (N, 6)."""
    xx, yy, zz, xy, yz, zx = S.T
    T = np.zeros((len(S), 3, 3), dtype=float)
    T[:, 0, 0] = xx
    T[:, 1, 1] = yy
    T[:, 2, 2] = zz
    T[:, 0, 1] = T[:, 1, 0] = xy
    T[:, 1, 2] = T[:, 2, 1] = yz
    T[:, 0, 2] = T[:, 2, 0] = zx
    evals = np.linalg.eigvalsh(T)
    return evals[:, ::-1]


def equilibrium_summary(result: dict) -> dict:
    """Compute applied vs total reaction force equilibrium error (%)."""
    app = np.asarray(result["applied"], float)
    reac = np.asarray(result["reaction"], float)
    net = app + reac
    scale = max(float(np.linalg.norm(app)), float(np.linalg.norm(reac)), 1.0)
    err_pct = 100.0 * float(np.linalg.norm(net)) / scale
    return {
        "applied_N": [round(float(x), 2) for x in app],
        "reaction_N": [round(float(x), 2) for x in reac],
        "net_residual_N": [round(float(x), 3) for x in net],
        "rel_error_pct": round(err_pct, 4),
    }


def frame_b_3d(xz: np.ndarray) -> np.ndarray:
    return np.array([float(xz[0]), 0.0, float(xz[1])])
