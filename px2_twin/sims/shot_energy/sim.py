"""shot_energy plugin: BAL-02 energy-balance launch model (see energy.py for the model)."""

from __future__ import annotations

from typing import Any

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.shot_energy.energy import (
    EA_NOMINAL_N,
    KAPPA_NOMINAL,
    LATCHED_X_CORE04,
    ShotPath,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.schema import LaunchRow, ShotEnergyOutput

PROVENANCE = (
    "simulated: energy balance on the draw_force path and BAL-01 virtual masses; masses, string EA and "
    "the decoupling constant kappa are assumed; limb E assumed (preset)"
)
WAITING = (
    "energy for the shot waits for STR-09 (latched position and nut-face bend; in rework), STR-11 and TRIG-14; "
    "see docs/ballistics/shot_energy.md section 2 for the range"
)


def _row(r: dict[str, Any]) -> LaunchRow:
    return LaunchRow(**{k: r[k] for k in LaunchRow.model_fields})


def latched_x(path: ShotPath, upstream: dict[str, Any]) -> tuple[float, str]:
    """Latched string x: latch_contact's first trigger_pull frame if it was run, else CORE-04's value
    for the frozen preset; if that is outside this draw curve, full draw (and the source says so)."""
    lc = upstream.get("latch_contact")
    if lc is not None:
        lc = lc.model_dump() if hasattr(lc, "model_dump") else lc
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr:
            x = float(fr[0]["string_B"][0])
            if path.x.min() <= x <= path.x.max():
                return x, "latch_contact, first trigger_pull frame (simulated)"
    if path.x.min() <= LATCHED_X_CORE04 <= path.x.max():
        return LATCHED_X_CORE04, "CORE-04 cycle contract section 7, latch_contact on the frozen preset (simulated)"
    return float(path.x.min()), "full draw: the CORE-04 latched x is outside this draw curve (no latch position)"


class ShotEnergySim(SimModule):
    name = "shot_energy"
    label = "Shot energy balance (0D)"
    plane = "0D"
    version = "1.0.0"
    requires = ["draw_force"]
    design_sections = ("limbs_strings", "solver")
    OutputModel = ShotEnergyOutput

    def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict) -> tuple[ShotEnergyOutput, list[CheckResult]]:
        df = upstream["draw_force"]
        mm = load_mass_model(design, cad)
        vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad.limb.free_length_mm, cad.hook_pin_y_B)
        path = ShotPath(df, vm)
        x_l, src = latched_x(path, upstream)
        s_l = path.s_at_x(x_l)
        bolts = [float(b) for b in mm.v("bolt_mass_candidates_g")]
        rows = [launch(path, b, s_l, EA_NOMINAL_N, KAPPA_NOMINAL) for b in bolts]
        rigid = [launch(path, b, s_l, None) for b in bolts]
        out = ShotEnergyOutput(
            provenance=PROVENANCE,
            latched_string_x_B=x_l,
            latched_source=src,
            s_release_mm=s_l,
            E_shot_J=path.energy_above_brace(s_l),
            E_full_draw_J=path.energy_above_brace(float(path.s[-1])),
            U_brace_J=path.U_brace,
            ea_N=EA_NOMINAL_N,
            kappa=KAPPA_NOMINAL,
            m0_g=float(path.m[0]),
            dry_fire_nock_mps=dry_fire_speed(path, s_l),
            rows=[_row(r) for r in rows],
            rigid_upper_bound=[_row(r) for r in rigid],
            waiting_for=WAITING,
        )
        worst = max(abs(r["balance_residual_J"]) for r in rows + rigid)
        r154 = rows[0]
        checks = [
            CheckResult(
                id="shot_energy_balance_closed",
                sim=self.name,
                name="Energy balance closes (E = KE bolt + KE string + KE kept by the bow)",
                value=worst,
                limit=1e-6,
                unit="J",
                margin=1e-6 - worst,
                status="PASS" if worst <= 1e-6 else "FAIL",
                validation_level="simulated",
                note="bookkeeping identity of the model; the physical losses it leaves out are listed in shot_energy.md",
            ),
            CheckResult(
                id="shot_energy_bolt_floor",
                sim=self.name,
                name="Bolt energy at the lightest candidate bolt against the North Star floor (> 11 J)",
                value=round(r154["KE_bolt_J"], 2),
                limit=11.0,
                unit="J",
                margin=round(r154["KE_bolt_J"] - 11.0, 2),
                status="PASS" if r154["KE_bolt_J"] > 11.0 else "WARN",
                validation_level="simulated",
                note=f"{r154['bolt_gr']:.0f} gr, efficiency {r154['efficiency']:.3f}; model without hysteresis, "
                "limb modes or friction, so an upper estimate. WARN, not FAIL: a target, not a rule.",
            ),
        ]
        return out, checks


SIM = ShotEnergySim()
