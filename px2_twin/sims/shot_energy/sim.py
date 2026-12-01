"""shot_energy plugin: BAL-02 energy-balance launch model (see energy.py and elastic.py for the model)."""

from __future__ import annotations

from typing import Any

from px2_twin.core.registry import SimModule
from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec
from px2_twin.sims.shot_energy.elastic import ElasticFields
from px2_twin.sims.shot_energy.energy import (
    EA_NOMINAL_N,
    LATCHED_X_CORE04,
    ZETA_NOMINAL,
    ShotPath,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.schema import LaunchRow, ShotEnergyOutput

PROVENANCE = (
    "simulated: energy balance on the draw_force path and BAL-01 virtual masses, closed by the bow's response on an "
    "elastic string; masses, string EA and string damping are assumed; limb E assumed (preset). Upper estimate: "
    "no limb modes, hysteresis or friction"
)
WAITING = (
    "energy for the shot waits for STR-09 (latched position and nut-face bend; in rework), STR-11 and TRIG-14; "
    "see docs/ballistics/shot_energy.md section 2 for the range"
)
# North Star section 3: floor of 11 J at the bolt, and the efficiency it assumes for PX2 today (65 %, assumed).
FLOOR_J = 11.0
NORTH_STAR_ASSUMED_EFFICIENCY = 0.65


def _row(r: dict[str, Any]) -> LaunchRow:
    return LaunchRow(**{k: r[k] for k in LaunchRow.model_fields})


def latched_x(path: ShotPath, upstream: dict[str, Any]) -> tuple[float, str]:
    """Latched string x for this preset: latch_contact's first trigger_pull frame.

    Fallbacks, each named in the returned source so that no preset carries another preset's position
    unmarked: the CORE-04 constant of the frozen preset if latch_contact was not given (direct callers
    only; the engine always gives it), full draw if the position is outside this draw curve.
    """
    lc = upstream.get("latch_contact")
    if lc is not None:
        lc = lc.model_dump() if hasattr(lc, "model_dump") else lc
        fr = [f for f in lc.get("frames", []) if f.get("phase") == "trigger_pull"]
        if fr:
            x = float(fr[0]["string_B"][0])
            if path.x.min() <= x <= path.x.max():
                return x, "latch_contact of this preset, first trigger_pull frame (simulated)"
            return float(path.x.min()), f"full draw: latch_contact's latched x {x:.3f} is outside this draw curve"
        return float(path.x.min()), "full draw: latch_contact gave no trigger_pull frame for this preset"
    if path.x.min() <= LATCHED_X_CORE04 <= path.x.max():
        return LATCHED_X_CORE04, ("fallback, latch_contact not supplied: CORE-04 constant of the frozen preset "
                                  "(cycle contract section 7), not computed for this preset")
    return float(path.x.min()), "full draw: latch_contact not supplied and the CORE-04 constant is outside this draw curve"


class ShotEnergySim(SimModule):
    name = "shot_energy"
    label = "Shot energy balance (0D)"
    plane = "0D"
    version = "2.0.0"
    # latch_contact gives the latched string position of the preset in hand (audit BAL-02.1 finding 3)
    requires = ["draw_force", "latch_contact"]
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
        fields = ElasticFields(path)
        rows = [launch(path, b, s_l, EA_NOMINAL_N, ZETA_NOMINAL, fields=fields) for b in bolts]
        rigid = [launch(path, b, s_l, None) for b in bolts]
        e_shot = path.energy_above_brace(s_l)
        needed = FLOOR_J / e_shot if e_shot > 0 else float("inf")
        out = ShotEnergyOutput(
            provenance=PROVENANCE,
            latched_string_x_B=x_l,
            latched_source=src,
            s_release_mm=s_l,
            E_shot_J=e_shot,
            E_full_draw_J=path.energy_above_brace(float(path.s[-1])),
            U_brace_J=path.U_brace,
            ea_N=EA_NOMINAL_N,
            zeta=ZETA_NOMINAL,
            m0_g=float(path.m[0]),
            dry_fire_nock_mps=dry_fire_speed(path, s_l),
            rows=[_row(r) for r in rows],
            rigid_upper_bound=[_row(r) for r in rigid],
            efficiency_needed_for_floor=needed,
            waiting_for=WAITING,
        )
        r154 = rows[0]
        at_assumed = NORTH_STAR_ASSUMED_EFFICIENCY * e_shot
        checks = [
            # One check, and it can fail: it does not use this model's efficiency (an upper estimate proves
            # nothing against a floor). It asks whether the energy for the shot reaches the floor at the
            # efficiency the North Star assumes. It fails when the limbs store too little (E_shot < 16.9 J).
            CheckResult(
                id="shot_energy_bolt_floor",
                sim=self.name,
                name="Bolt energy at the North Star's assumed 65 % efficiency against the 11 J floor",
                value=round(at_assumed, 2),
                limit=FLOOR_J,
                unit="J",
                margin=round(at_assumed - FLOOR_J, 2),
                status="PASS" if at_assumed > FLOOR_J else "WARN",
                validation_level="assumed",
                note=f"energy for the shot {e_shot:.2f} J (simulated, E assumed) x 0.65 (assumed, North Star section 3); "
                f"the floor needs {needed * 100:.0f} % efficiency. This model gives {r154['KE_bolt_J']:.1f} J at "
                f"{r154['bolt_gr']:.0f} gr, an upper estimate (no limb modes, hysteresis or friction), not used for the status. "
                "WARN, not FAIL: a target, not a rule.",
            ),
        ]
        return out, checks


SIM = ShotEnergySim()
