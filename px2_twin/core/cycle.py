"""Cycle timeline contract v1: one schema for the full PX2 cycle, in frame B.

This is the interface between the simulations and the 3D viewer (VIS) and the shot
models (BAL). Specification: ``docs/core/cycle_contract.md``.

The schema is here. The per-sim adapters are in ``px2_twin.core.cycle_adapters``. They
only read sim outputs; no sim is changed or rerun by building a timeline.

Usage::

    from px2_twin.core.cycle import CycleModel
    cm = CycleModel.from_result(twin_result)
    s = cm.sample(0.5)          # CycleSample at cycle coordinate u = 0.5
    tl = cm.timeline(n=241)     # CycleTimeline, 241 samples uniform in u
    tl = cm.timeline()          # every native sim sample, mapped to u

Units and frame: mm, N, MPa, deg, J, frame B (+X forward, +Y LeftCam side, +Z up).
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from px2_twin.core.schema import Provenance

CONTRACT_VERSION = "1.0.0"

PhaseName = Literal[
    "return",
    "catch",
    "draw",
    "latch",
    "stow",
    "trigger_pull",
    "release",
    "launch",
    "after_shot",
]
PHASES: tuple[str, ...] = (
    "return",
    "catch",
    "draw",
    "latch",
    "stow",
    "trigger_pull",
    "release",
    "launch",
    "after_shot",
)

Vec3 = tuple[float, float, float]

# Rotation axes, frame B. Parts that move in the XZ plane rotate about -Y: a positive angle is
# counter-clockwise when the XZ plane is drawn with +X to the right and +Z up (the view from the
# -Y side). Same sign as the carriage tilt (nose-up positive) and frames.c_to_b.
AXIS_XZ: Vec3 = (0.0, -1.0, 0.0)
# Cams turn in the XY plane about +Z: positive is counter-clockwise seen from above (frames.cam_to_b).
AXIS_XY: Vec3 = (0.0, 0.0, 1.0)

StringHolder = Literal["carriage", "nut", "free", "brace"]
PartKind = Literal["rigid_xz", "rigid_xy", "flexible", "not_simulated"]


class Scalar(BaseModel):
    """One number with its unit, the sim it comes from and its provenance."""

    value: float | bool | str | None
    unit: str = ""
    source: str
    provenance: Provenance = "simulated"


class RigidPose(BaseModel):
    """Pose of a rigid part: its reference point and its rotation from the reference orientation.

    A point p_ref given in the part's reference geometry (see ``PartInfo.reference``) is placed at
    ``origin_B + R(axis_B, angle_deg) @ p_ref``. The y component of ``origin_B`` is 0 for every
    part simulated in the XZ plane: no sim models y, the part keeps its CAD y.
    """

    origin_B: Vec3
    axis_B: Vec3
    angle_deg: float
    source: str
    provenance: Provenance = "simulated"


class Shape(BaseModel):
    """A flexible part (limb, string leg) as a polyline in frame B."""

    points_B: list[Vec3]
    source: str
    provenance: Provenance = "simulated"


class Force(BaseModel):
    """A force a sim computes. ``on`` names the part it acts on."""

    id: str
    on: str
    value_N: float
    point_B: Vec3 | None = None
    direction_B: Vec3 | None = None
    source: str
    provenance: Provenance = "simulated"
    note: str = ""


class Contact(BaseModel):
    """A contact a sim knows. ``active`` false means the sim says the contact is open."""

    id: str
    bodies: tuple[str, str]
    active: bool
    point_B: Vec3 | None = None
    normal_B: Vec3 | None = None
    normal_force_N: float | None = None
    source: str
    provenance: Provenance = "simulated"


class Missing(BaseModel):
    """Something the contract has a place for and no sim provides at this point of the cycle."""

    item: str
    reason: str
    owner: str = ""


class CycleSample(BaseModel):
    """The whole machine at one point u of the cycle."""

    contract_version: str = CONTRACT_VERSION
    u: float
    phase: PhaseName
    segment: str
    phase_progress: float
    coord_name: str
    coord_value: float
    coord_unit: str
    simulated: bool
    string_holder: StringHolder | None = None
    poses: dict[str, RigidPose] = Field(default_factory=dict)
    shapes: dict[str, Shape] = Field(default_factory=dict)
    scalars: dict[str, Scalar] = Field(default_factory=dict)
    forces: list[Force] = Field(default_factory=list)
    contacts: list[Contact] = Field(default_factory=list)
    missing: list[Missing] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class Segment(BaseModel):
    """A stretch of one phase driven by one native coordinate of one sim."""

    phase: PhaseName
    name: str
    u0: float
    u1: float
    coord_name: str
    coord_unit: str
    coord_start: float
    coord_end: float
    sources: list[str]
    simulated: bool
    n_native: int
    description: str


class PartInfo(BaseModel):
    id: str
    label: str
    kind: PartKind
    reference: str
    geometry_ref: dict[str, Any] = Field(default_factory=dict)
    source: str


class Seam(BaseModel):
    """A jump at a segment boundary: two sims, or two parts of one sim, disagree there."""

    u: float
    between: str
    quantity: str
    before: float
    after: float
    delta: float
    unit: str
    note: str = ""


class CycleEvent(BaseModel):
    u: float
    phase: PhaseName
    source: str
    msg: str


class PointResult(BaseModel):
    """A sim that evaluates one pose only (slider_beam), placed on the timeline."""

    sim: str
    u: float | None
    phase: PhaseName | None
    where: str
    values: dict[str, Scalar]


class CycleTimeline(BaseModel):
    contract_version: str = CONTRACT_VERSION
    preset_name: str
    cad_version: str
    sim_versions: dict[str, str] = Field(default_factory=dict)
    phases: list[PhaseName] = Field(default_factory=lambda: list(PHASES))
    parts: list[PartInfo]
    segments: list[Segment]
    seams: list[Seam]
    events: list[CycleEvent]
    point_results: list[PointResult]
    samples: list[CycleSample]


def place_rigid(pose: RigidPose, pts_ref: list[list[float]] | list[tuple[float, ...]], plane: str) -> list[Vec3]:
    """Place a part's reference points with its pose. Reference of the contract's convention.

    ``plane`` names the plane the 2D reference points live in: "XZ" (points are (x, z), y = 0) or
    "XY" (points are (x, y), z = 0). Rotation is right-handed about ``pose.axis_B``.
    """
    import math

    ax = pose.axis_B
    a = math.radians(pose.angle_deg)
    c, s = math.cos(a), math.sin(a)
    kx, ky, kz = ax
    out: list[Vec3] = []
    for p in pts_ref:
        if plane == "XZ":
            v = (float(p[0]), 0.0, float(p[1]))
        elif plane == "XY":
            v = (float(p[0]), float(p[1]), 0.0)
        else:
            raise ValueError(f"plane must be XZ or XY, got {plane}")
        # Rodrigues: v c + (k x v) s + k (k.v)(1 - c)
        kv = kx * v[0] + ky * v[1] + kz * v[2]
        cx = ky * v[2] - kz * v[1]
        cy = kz * v[0] - kx * v[2]
        cz = kx * v[1] - ky * v[0]
        r = (
            v[0] * c + cx * s + kx * kv * (1 - c),
            v[1] * c + cy * s + ky * kv * (1 - c),
            v[2] * c + cz * s + kz * kv * (1 - c),
        )
        o = pose.origin_B
        out.append((o[0] + r[0], o[1] + r[1], o[2] + r[2]))
    return out


def __getattr__(name: str) -> Any:  # lazy import: cycle_adapters imports this module
    if name == "CycleModel":
        from px2_twin.core.cycle_adapters import CycleModel

        return CycleModel
    raise AttributeError(name)
