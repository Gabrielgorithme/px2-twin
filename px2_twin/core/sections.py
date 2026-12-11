"""Limb cross-section properties (frame B units: mm, mm^4).

The limb bends through its thickness: the neutral axis runs along the width at
mid-thickness. Every section below is symmetric about that axis, so the product
of inertia is zero, the principal axes stay along width/thickness, and the
extreme fibre stays at t/2. Strain = M * (t/2) / (E * I) is unchanged in form.

Modes (``LimbsStringsSpec.section_mode``):

- ``scaled_25mm``: the 25 x t stadium's I scaled linearly by width/25 and by
  (t/5)^3. Legacy (the frozen and history presets use it); not a real section
  for any width other than 25.
- ``stadium``: full stadium of width w: flat (w - t) plus two half-round ends
  of radius t/2. The schema default and the picked build's section (30 x 5,
  I 291.1 mm^4 per limb; LIMB-CLEAN 12-10).
- ``rectangular``: w x t rectangle (both rounded edges ripped off).
- ``ripped_one_edge``: a stadium stock strip ripped along one edge to width w.
  What is left is a flat of (w - t/2) with one sawn square edge, plus one
  half-round end of radius t/2:

      I = (w - t/2) * t^3 / 12 + pi * t^4 / 128

  Derivation: the rectangle part, full thickness t, has b*h^3/12 about its
  mid-thickness axis. The half-disc of radius r = t/2 has its flat (diameter)
  edge vertical, so the bending axis is one of its symmetry axes through the
  centre of the parent disc: half of the disc's pi*r^4/4 = pi*r^4/8 =
  pi*t^4/128. No parallel-axis term because both parts are centred on the
  bending axis. Equivalently, the exact mean of ``stadium`` and
  ``rectangular`` at the same w and t (two round ends, none, one).

  Valid for t/2 <= w <= stock_width - t/2: a wider rip would cut into the
  stock's other round end, and the result is no longer a full-thickness flat.

  STR's form (docs/strings/baseline.md section 6.1 on task/STR-01) is
  I = (w - 2.5)*t^3/12 + pi*t^4/128. It is identical at t = 5 (197.6 mm^4 at
  w 20). It differs when t != 5: it keeps the flat at w - 2.5 while the round
  end grows to radius t/2, so the total width becomes w - 2.5 + t/2 instead of
  w. This module uses w - t/2 so that w is always the overall width.
"""

from __future__ import annotations

import math

STOCK_WIDTH_MM = 25.0  # the 25 mm stock the 'ripped_one_edge' mode assumes (history; the build is 30 x 5, no rip)

SECTION_MODES = ("scaled_25mm", "stadium", "rectangular", "ripped_one_edge")


def ripped_one_edge_I(width: float, thickness: float, stock_width: float = STOCK_WIDTH_MM) -> float:
    """Second moment (mm^4) of a stadium strip ripped on one edge to ``width``."""
    r = thickness / 2.0
    if width < r - 1e-12:
        raise ValueError(f"ripped_one_edge: width {width} mm is below the half-round end (t/2 = {r} mm)")
    if width > stock_width - r + 1e-12:
        raise ValueError(
            f"ripped_one_edge: width {width} mm exceeds stock {stock_width} mm minus one round end "
            f"({stock_width - r} mm); the rip would cut into the far round end"
        )
    return (width - r) * thickness**3 / 12.0 + math.pi * thickness**4 / 128.0


def limb_second_moment(width: float, thickness: float, mode: str) -> float:
    """Second moment of one limb about its mid-thickness bending axis, mm^4.

    The first three branches are written expression-for-expression like
    ``px2_twin.sims.draw_force.sim._compute_I`` so results are bit-identical;
    a test holds them equal.
    """
    if mode == "scaled_25mm":
        i_25 = 20.0 * 5.0**3 / 12.0 + math.pi * 5.0**4 / 64.0
        return i_25 * (width / 25.0) * (thickness / 5.0) ** 3
    if mode == "stadium":
        flat = max(0.0, width - thickness)
        return flat * thickness**3 / 12.0 + math.pi * thickness**4 / 64.0
    if mode == "rectangular":
        return width * thickness**3 / 12.0
    if mode == "ripped_one_edge":
        return ripped_one_edge_I(width, thickness)
    raise ValueError(f"Unknown limb section_mode: {mode}")
