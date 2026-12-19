"""Build the time-domain model's inputs from a design and a CAD snapshot (BAL-03).

One function per step, so the plugin and the study use the same chain:

- ``solve_family``: draw_force's static family with the string bent at a given kink y (the nock, SUP
  2026-12-01 05:50) through ``DRAW_SIM.solve_at_string_x(design, cad, [], kink_y=..., length_kink_y=...)``,
  points and over-travel merged on that holder, and BAL-01's virtual masses on the same points
  (``load_mass_model`` + ``virtual_mass``; mass items from the CAD export, ``assumed``; calibration items go
  in as ``overrides``), and the same bodies referred to beta (``model.referred_bow_mass_beta``, the dynamics' mu).
- ``wrap_table``: the stretch table delta(beta, s) of ``model.build_wrap_table`` (EA-independent, about 5 s).
- ``fields``: ``model.Fields`` for one string EA.

Masses are BAL-01's (``px2_twin/sims/shot_energy/masses.py``): when CAD-01's export changes, the swap is a
data change there; nothing here holds a mass.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from px2_twin.core.schema import CadSnapshot, DesignSpec
from px2_twin.sims.shot_dynamics.model import (Family, Fields, build_family, family_beta, referred_bow_mass_beta,
                                               rigid_bodies)


@dataclass
class Setup:
    """Everything one holder needs: the family, its draw_force output and the mass model used."""

    family: Family
    df_out: Any
    mass_model: Any
    cam_polyline: tuple
    kink_y: float
    length_kink_y: float | None
    wrap: dict | None = None

    def fields(self, ea_n: float, k_at_brace: bool = False, **kw: Any) -> Fields:
        """Fields for one EA; the stretch table is built once per holder and reused."""
        f = Fields(self.family, ea_n, self.cam_polyline, wrap_table=self.wrap, k_at_brace=k_at_brace, **kw)
        self.wrap = f.wrap
        return f


def cam_polyline(design: DesignSpec, cad: CadSnapshot) -> tuple:
    from px2_twin.sims.draw_force.sim import _build_cam_polylines

    return _build_cam_polylines(cad.cam, step=design.solver.cam_polyline_step_mm)[0]


def merged_points(df_out: Any) -> dict:
    """draw_force output as a dict with its over-travel points merged into ``points`` (sorted, no repeats)."""
    od = df_out.model_dump() if hasattr(df_out, "model_dump") else dict(df_out)
    pts = sorted(list(od["points"]) + list(od.get("overtravel_points") or []), key=lambda p: p["draw_mm"])
    keep = [pts[0]]
    for p in pts[1:]:
        if p["draw_mm"] > keep[-1]["draw_mm"] + 1e-6:
            keep.append(p)
    od2 = dict(od)
    od2["points"] = keep
    od2["overtravel_points"] = []
    return od2


def solve_family(design: DesignSpec, cad: CadSnapshot, kink_y: float | None, length_kink_y: float | None = None,
                 mass_overrides: dict[str, dict] | None = None, df_out: Any = None, source: str = "",
                 kink_r: float | None = None) -> Setup:
    """Static family on the holder at ``kink_y`` (None = the snapshot's hook_pin_y_B, draw_force's points).

    df_out: an already solved draw_force output on that holder (the engine's, when kink_y is None and the
    string is the preset's), to skip the 3 to 8 s solve.
    """
    from px2_twin.sims.draw_force.sim import SIM as DRAW_SIM
    from px2_twin.sims.shot_energy.masses import load_mass_model, virtual_mass

    ky = float(cad.hook_pin_y_B) if kink_y is None else float(kink_y)
    from px2_twin.sims.draw_force.sim import limb_frame_cad

    cad_m = limb_frame_cad(design, cad)  # LIMB-TWIN: the bodies in draw_force's limb frame (TipGrip on crown_tpu)
    mm = load_mass_model(design, cad_m, overrides=mass_overrides)  # first: a bad item is refused before the solve
    if df_out is None:
        # kink always explicit: with kink_y None draw_force solves its over-travel on another holder (the nut), and
        # points and over-travel would then be merged from two holders (Uc residual 1.5 J, found by the study)
        df_out, _ = DRAW_SIM.solve_at_string_x(design, cad, [], kink_y=ky, length_kink_y=length_kink_y, kink_r=kink_r)
    od = merged_points(df_out)
    post = design.limbs_strings.secondary_post_B
    vm = virtual_mass(od, mm, post, cad_m.limb.free_length_mm, ky)
    fam = build_family(od, vm, post, ky, float(cad.hook_pin_r_mm) if kink_r is None else float(kink_r), source=source,
                       bodies=rigid_bodies(mm, cad_m.limb.axle_offset_local))
    # the bow mass referred to beta from the kinematics (audit BAL-03.2 F2), on the same points and masses
    fam.mu_beta_terms = referred_bow_mass_beta(fam, family_beta(fam), mm, cad_m.limb.free_length_mm)
    return Setup(family=fam, df_out=df_out, mass_model=mm, cam_polyline=cam_polyline(design, cad), kink_y=ky,
                 length_kink_y=length_kink_y)
