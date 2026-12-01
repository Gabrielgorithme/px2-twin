"""SimModule contract, auto-discovery, and topological DAG resolution."""

from __future__ import annotations

import importlib
import pkgutil
from abc import ABC, abstractmethod
from collections import deque
from typing import Any, ClassVar

from pydantic import BaseModel

from px2_twin.core.schema import CadSnapshot, CheckResult, DesignSpec


class SimModule(ABC):
    """Base contract for every PX2 simulation plugin."""

    name: ClassVar[str]
    label: ClassVar[str]
    plane: ClassVar[str]  # "XY" | "XZ" | "Y" | "3D" | "0D"
    version: ClassVar[str] = "1.0.0"
    requires: ClassVar[list[str]] = []
    design_sections: ClassVar[tuple[str, ...] | None] = None
    # CORE-03: a sim that keeps calibration items of its own (``<namespace>.<item>`` in
    # CalibrationData) sets this; the engine then calls ``run(..., calibration=items)`` with
    # ``items = calibration_items(cal, namespace)`` (docs/core/calibration.md). Only when items exist.
    calibration_namespace: ClassVar[str | None] = None
    OutputModel: ClassVar[type[BaseModel]]

    def design_cache_slice(self, design_dict: dict[str, Any]) -> Any:
        """Return the portion of DesignSpec dict that affects this simulation."""
        if self.design_sections is None:
            return design_dict
        return {sec: design_dict[sec] for sec in self.design_sections}

    @abstractmethod
    def run(
        self,
        design: DesignSpec,
        cad: CadSnapshot,
        upstream: dict[str, BaseModel],
    ) -> tuple[BaseModel, list[CheckResult]]:
        """Execute simulation in canonical Body frame B."""


def discover_sims() -> dict[str, SimModule]:
    """Scan px2_twin.sims.<name>.sim for exported SIM instances."""
    import px2_twin.sims as sims_pkg

    found: dict[str, SimModule] = {}
    for mod_info in pkgutil.iter_modules(sims_pkg.__path__):
        if not mod_info.ispkg:
            continue
        mod_name = f"px2_twin.sims.{mod_info.name}.sim"
        try:
            mod = importlib.import_module(mod_name)
        except ModuleNotFoundError as exc:
            if exc.name == mod_name:
                continue
            raise
        sim = getattr(mod, "SIM", None)
        if sim is not None:
            if not isinstance(sim, SimModule):
                raise TypeError(f"{mod_name}.SIM must subclass SimModule")
            if sim.name in found:
                raise ValueError(f"Duplicate sim name: {sim.name}")
            found[sim.name] = sim
    return found


def resolve_dag(sims: dict[str, SimModule], targets: list[str] | None = None) -> list[str]:
    """Return topological execution order for all sims (or closure of targets)."""
    if targets is None:
        needed = set(sims.keys())
    else:
        needed = set()
        stack = list(targets)
        while stack:
            cur = stack.pop()
            if cur not in sims:
                raise KeyError(f"Unknown sim: {cur}")
            if cur not in needed:
                needed.add(cur)
                stack.extend(sims[cur].requires)

    indeg = {name: 0 for name in needed}
    children: dict[str, list[str]] = {name: [] for name in needed}
    for name in needed:
        for dep in sims[name].requires:
            if dep not in sims:
                raise KeyError(f"Sim '{name}' requires unknown sim '{dep}'")
            indeg[name] += 1
            children[dep].append(name)

    q = deque(sorted(n for n, d in indeg.items() if d == 0))
    order: list[str] = []
    while q:
        cur = q.popleft()
        order.append(cur)
        for ch in sorted(children[cur]):
            indeg[ch] -= 1
            if indeg[ch] == 0:
                q.append(ch)

    if len(order) != len(needed):
        raise ValueError("Cycle detected in simulation dependency DAG")
    return order
