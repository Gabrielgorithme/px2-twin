"""DRAW-STRETCH: strings that stretch, an option of the draw model (off by default; off is bit-identical).

STRETCH-ON: a design with ``limbs_strings.string_ea_draw_N`` (the twin's build p2_sized) has the option on in every
draw_force solve; the frozen presets and the comparison builds do not carry the value and keep fixed lengths.

Without the option draw_force keeps each string's length fixed at every draw. With it, each string is a linear spring:

    L(T) = L0 (1 + (T - T0) / EA)

L0 is the length the model already uses (``Lp_mm`` per primary half, ``Ls_mm`` per cable, the wrapped part included)
and T0 the tension at which the string has that length (``lengths_at``):

- "brace" (default): the strings are the twin's lengths on the bow at rest, the convention of STR-SIZE's build lengths
  (px2_twin.core.string_model.length_corrections). The brace state is then today's by construction.
- "slack": the strings are the twin's lengths with no load on them.
- (Tp0, Ts0) in N: the lengths are true at those tensions, e.g. those of a jig.

Strain energy of one string: L0 T^2 / (2 EA); the bow has two primary halves and two cables. ``DrawPoint.U_J`` stays the
limbs' energy alone; the output's ``stored_energy_J`` is limbs + strings, so the work-energy check still closes.

Not modelled: friction of the string in the cam groove (one tension over the whole wrapped length), the eye loops'
own stretch, creep, a stiffness that changes with load or speed. EA is `assumed`
(docs/strings/CORD_STIFFNESS_2026-12-22.md, slow drawing: 170 kN, 145 to 195). Results are `simulated`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel

from px2_twin.sims.draw_force.schema import DrawForceOutput


@dataclass(frozen=True)
class StringStretch:
    """EA in N of the primary and of one cable (None = the primary's), and where the lengths are true."""

    ea_primary_N: float
    ea_cable_N: float | None = None
    lengths_at: str | tuple[float, float] = "brace"

    def __post_init__(self) -> None:
        for ea in (self.ea_primary_N, self.ea_cable):
            if not (math.isfinite(ea) and ea > 0.0):
                raise ValueError(f"string EA must be a positive number of newtons, got {ea}")
        if isinstance(self.lengths_at, str):
            if self.lengths_at not in ("brace", "slack"):
                raise ValueError(f"lengths_at must be 'brace', 'slack' or (Tp0, Ts0), got {self.lengths_at!r}")
        elif len(self.lengths_at) != 2:
            raise ValueError("lengths_at as tensions takes (Tp0, Ts0)")

    @property
    def ea_cable(self) -> float:
        return float(self.ea_primary_N if self.ea_cable_N is None else self.ea_cable_N)

    def reference_tensions(self, tp_brace_rigid: float, ts_brace_rigid: float) -> tuple[float, float]:
        if self.lengths_at == "brace":
            return float(tp_brace_rigid), float(ts_brace_rigid)
        if self.lengths_at == "slack":
            return 0.0, 0.0
        return float(self.lengths_at[0]), float(self.lengths_at[1])


class StretchState(BaseModel):
    """What the option used and the strings' part of the energy."""

    ea_primary_N: float
    ea_cable_N: float
    lengths_at: str
    Tp0_N: float
    Ts0_N: float
    Lp0_mm: float  # length of one primary half at Tp0
    Ls0_mm: float  # length of one cable at Ts0

    def stretch_mm(self, tp: float, ts: float) -> tuple[float, float]:
        """Growth of one primary half and of one cable from their reference lengths, mm."""
        return self.Lp0_mm * (tp - self.Tp0_N) / self.ea_primary_N, self.Ls0_mm * (ts - self.Ts0_N) / self.ea_cable_N

    def energy_J(self, tp: float, ts: float) -> float:
        """Strain energy of the whole bow's strings (two halves, two cables) from slack, J."""
        return (self.Lp0_mm * tp**2 / self.ea_primary_N + self.Ls0_mm * ts**2 / self.ea_cable_N) / 1000.0


def design_stretch(design: Any) -> StringStretch | None:
    """The stretch the design asks for (``limbs_strings.string_ea_draw_N``), None for fixed lengths."""
    ea = getattr(design.limbs_strings, "string_ea_draw_N", None)
    return None if ea is None else StringStretch(float(ea))


def state_of(df_out: Any) -> StretchState | None:
    """The stretch a draw_force output (model or dump) was solved with; None for fixed lengths."""
    st = df_out.get("string_stretch") if isinstance(df_out, dict) else getattr(df_out, "string_stretch", None)
    return StretchState.model_validate(st) if isinstance(st, dict) else st


def stored_J(df_out: Any, point: Any) -> float:
    """Elastic energy of the bow at a solved point of ``df_out`` (its brace, points or probes): the limbs' U_J, plus the
    strings' when they stretch. Its difference between two points is the work of the hook force between them."""
    d = point if isinstance(point, dict) else {k: getattr(point, k) for k in ("U_J", "Tp_N", "Ts_N")}
    st = state_of(df_out)
    return float(d["U_J"]) + (0.0 if st is None else st.energy_J(float(d["Tp_N"]), float(d["Ts_N"])))


class StretchedDrawForceOutput(DrawForceOutput):
    """draw_force's output with the option on. A separate class, so the default output has no new field."""

    string_stretch: StretchState
