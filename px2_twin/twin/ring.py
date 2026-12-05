"""TWIN-RING: the twin's access to shot_dynamics.ringdown (the after-shot ring-down past BAL-03's end).

service.py holds no physics and calls the sims only through shot_dynamics.sim's entry points (TWIN-PLAN 3.2.1,
px2_twin/twin/test_service.py); like build.py for run_build, this module is the twin-side bridge to the ring-down
sim: BAL-11's ring-down stretch table on a build's family (built once, about 45 s, kept on disk next to the
run_build cache), its Fields per EA, and the run for one shot setting. No physics here either.
"""

from __future__ import annotations

import pickle
from pathlib import Path
from typing import Any

from px2_twin.sims.shot_dynamics.ringdown import VERSION, ring_fields, ring_table, ringdown

RING_VERSION = VERSION


def load_ring_table(setup: Any, path: Path | None) -> dict:
    """The ring-down stretch table on ``setup``'s family: read from ``path`` when it exists, else built and written
    there (``path`` None: built, not kept). The file name should carry RING_VERSION."""
    if path is not None and path.exists():
        return pickle.loads(path.read_bytes())
    table = ring_table(setup)
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(table))
        tmp.replace(path)
    return table


def ring_run(setup: Any, ea_n: float, table: dict, fields_cache: dict[float, Any], sd: dict[str, Any],
             bolt_gr: float | None) -> dict[str, Any]:
    """shot_dynamics.ringdown for one setting (``sd``: its shot_dynamics output); the Fields per EA are kept in
    ``fields_cache``."""
    if ea_n not in fields_cache:
        fields_cache[ea_n] = ring_fields(setup, ea_n, table)
    return ringdown(fields_cache[ea_n], setup, sd, bolt_gr)
