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
    dry_fire_rigid_bound,
    dry_fire_speed,
    launch,
)
from px2_twin.sims.shot_energy.masses import GRAIN_G
from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass
from px2_twin.sims.shot_energy.schema import EnergyCase, LaunchRow, ShotEnergyOutput

PROVENANCE = (  # {limb_E}: the build's own label
    "simulated: energy balance on the draw_force path and BAL-01 virtual masses, closed by the bow's response on an "
    "elastic string inside the closure's domain, by the direct solution of the same elastic system outside it and "
    "at zero bolt mass (each row's method); masses, string EA and string damping are assumed; "
    "{limb_E}. The closure's band against the direct solution (-3.5 to -0.1 points) and the bolt mass where the "
    "method switches were scanned on the frozen build (cad_baseline: -3.8 to -0.1, switch at 247 gr, inside the bolt "
    "grid); docs/ballistics/shot_energy.md section 1 item 5. Upper estimate: no limb modes, hysteresis or friction"
)
WAITING = (
    "energy for the shot: STR-09 is merged (docs/strings/baseline.md section 8); the string (STR-11) and the nut "
    "pivot (TRIG-14) are open, so the shot is shown over 18.7 to 19.6 J at E 35 and no single figure is as-built; "
    "see docs/ballistics/shot_energy.md section 2"
)
E_SHOT_BASIS = (
    "limb energy above brace at the latched x on draw_force's string kink (y 5.352, the CAD Load pose of 2026-11-29 "
    "that fixes the string length): the frozen design's reference path, not the as-built nut (STR-09 section 8)"
)
# Energy for the shot at E 35 GPa, J above brace (simulated, E assumed). SUP 2026-12-01 06:55 and STR-09 section 8.
# These are the frozen build's numbers: for another preset the plugin uses its own E_shot, and these are not applied.
ENERGY_RANGE_E35: list[tuple[str, float, str]] = [
    ("frozen nut (face 3.25), handoff string 166.50 + 20 - lowest", 18.708,
     "docs/strings/baseline.md section 8 (STR-09, merged; simulated, E assumed)"),
    ("today's CAD nut (face 3.4), handoff string 166.50 + 20", 18.766,
     "docs/strings/baseline.md section 8 (STR-09, merged; simulated, E assumed)"),
    ("today's CAD nut (face 3.4), today's CAD string 164.81 + 20 - highest", 19.562,
     "auditor's run for audit STR-09.2 O1 via SUP 06:55 (simulated, E assumed, not audited; STR-11 owns the string)"),
]
RANGE_BOLTS_GR = (154.0, 250.0, 400.0)  # Gabriel 2026-12-01: 154, 250 and ~400 gr side by side
FROZEN_PRESET = "frozen_2026_11_29"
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
    version = "2.2.0"  # STRETCH-ON: energies count the strings' stretch where the draw does; fixed lengths unchanged
    # latch_contact gives the latched string position of the preset in hand (audit BAL-02.1 finding 3)
    requires = ["draw_force", "latch_contact"]
    design_sections = ("limbs_strings", "solver")
    OutputModel = ShotEnergyOutput

    def run(self, design: DesignSpec, cad: CadSnapshot, upstream: dict) -> tuple[ShotEnergyOutput, list[CheckResult]]:
        df = upstream["draw_force"]
        from px2_twin.sims.draw_force.sim import limb_frame_cad

        # LIMB-TWIN, audited in SHOT-REAUDIT: the masses and the virtual mass are placed in the limb frame draw_force
        # solved (crown_tpu: TipGrip free 212, axle (10, 7.76); rigid: the snapshot, bit-identical). virtual_mass
        # takes the tip frame from draw_force's own points (limb_xy[-1] is its free-length end), so the tip-rest CoM,
        # the rigid limb length and the free-limb mass must be measured from that same end; the snapshot's end
        # (free 182, axle (40, 7.76)) is 30 mm inboard of it on crown_tpu. Same axle, same total limb mass.
        # hook_pin_y_B is a riser (frame B) height, not a limb field: limb_frame_cad leaves it as it is.
        cad_m = limb_frame_cad(design, cad)
        mm = load_mass_model(design, cad_m)
        vm = virtual_mass(df, mm, design.limbs_strings.secondary_post_B, cad_m.limb.free_length_mm, cad.hook_pin_y_B)
        path = ShotPath(df, vm)
        x_l, src = latched_x(path, upstream)
        s_l = path.s_at_x(x_l)
        bolts = [float(b) for b in mm.v("bolt_mass_candidates_g")]
        fields = ElasticFields(path)
        rows = [launch(path, b, s_l, EA_NOMINAL_N, ZETA_NOMINAL, fields=fields) for b in bolts]
        rigid = [launch(path, b, s_l, None) for b in bolts]
        e_shot = path.energy_above_brace(s_l)
        # the range belongs to the frozen build latched at E 35 (19.497 J on this path); not applied to anything else
        frozen = getattr(design, "name", None) == FROZEN_PRESET and abs(e_shot - 19.497) < 0.01
        cases = []
        if frozen:
            for lab, e, csrc in ENERGY_RANGE_E35:
                rr = [launch(path, g * GRAIN_G, s_l, EA_NOMINAL_N, ZETA_NOMINAL, e_shot_j=e, fields=fields) for g in RANGE_BOLTS_GR]
                cases.append(EnergyCase(label=lab, E_shot_J=e, source=csrc, rows=[_row(r) for r in rr]))
        rng = [min(c.E_shot_J for c in cases), max(c.E_shot_J for c in cases)] if cases else [e_shot, e_shot]
        needed = FLOOR_J / e_shot if e_shot > 0 else float("inf")
        out = ShotEnergyOutput(
            provenance=PROVENANCE.format(limb_E=design.limbs_strings.limb_E_label()),
            latched_string_x_B=x_l,
            latched_source=src,
            s_release_mm=s_l,
            E_shot_J=e_shot,
            E_full_draw_J=path.energy_above_brace(float(path.s[-1])),
            U_brace_J=path.U_brace,
            ea_N=EA_NOMINAL_N,
            zeta=ZETA_NOMINAL,
            m0_g=float(path.m[0]),
            dry_fire_nock_mps=dry_fire_speed(path, s_l, fields=fields),
            dry_fire_rigid_bound_mps=dry_fire_rigid_bound(path, s_l),
            E_shot_basis=E_SHOT_BASIS if frozen else E_SHOT_BASIS + "; the as-built range of the frozen build is not applied to this preset",
            E_shot_range_J=rng,
            energy_cases=cases,
            rows=[_row(r) for r in rows],
            rigid_upper_bound=[_row(r) for r in rigid],
            efficiency_needed_for_floor=needed,
            waiting_for=WAITING,
        )
        r154 = rows[0]
        range_note = (f"as-built range {rng[0]:.2f} to {rng[1]:.2f} J, {NORTH_STAR_ASSUMED_EFFICIENCY * rng[0]:.2f} to "
                      f"{NORTH_STAR_ASSUMED_EFFICIENCY * rng[1]:.2f} J at 65 %" if cases else
                      "draw_force path of this preset; the frozen build's as-built range is not applied")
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
                note=f"energy for the shot {e_shot:.2f} J (simulated, {design.limbs_strings.limb_E_label()}; {range_note}) x 0.65 (assumed, North Star section 3); "
                f"the floor needs {needed * 100:.0f} % efficiency. This model gives {r154['KE_bolt_J']:.1f} J at "
                f"{r154['bolt_gr']:.0f} gr, an upper estimate (no limb modes, hysteresis or friction), not used for the status. "
                "WARN, not FAIL: a target, not a rule.",
            ),
        ]
        return out, checks


SIM = ShotEnergySim()
