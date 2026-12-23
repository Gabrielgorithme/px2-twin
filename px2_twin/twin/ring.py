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

from px2_twin.sims.shot_dynamics.ringdown import VERSION, dry_fields, dry_table, ring_fields, ring_table, ringdown

RING_VERSION = VERSION


def load_ring_table(setup: Any, path: Path | None) -> dict:
    """The ring-down stretch table on ``setup``'s family: read from ``path`` when it exists, else built and written
    there (``path`` None: built, not kept). The file name should carry RING_VERSION."""
    if path is not None and path.exists():
        return pickle.loads(path.read_bytes())
    return _keep(ring_table(setup), path)


def _keep(table: dict, path: Path | None) -> dict:
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(pickle.dumps(table))
        tmp.replace(path)
    return table


def load_dry_table(setup: Any, defn: dict[str, Any], cad: Any, path: Path | None) -> dict:
    """DRYFIRE-RING: the dry fire's solved past-brace poses and stretch table (``ringdown.dry_table``, 1-3 min) of a
    build definition, kept like the ring table."""
    from px2_twin.twin.build import build_design, cam_polylines

    if path is not None and path.exists():
        return pickle.loads(path.read_bytes())
    design = build_design(defn)
    return _keep(dry_table(setup, design, cad, cam_polylines(defn, design)), path)


def setting_fields(setup: Any, ea_n: float, bolt_gr: float | None, table: dict, dry: dict | None,
                   fields_cache: dict[Any, Any]) -> Any:
    """The ring-down's Fields for one setting, kept in ``fields_cache``: per EA with a bolt, ("dry", EA) for the dry
    fire (``dry``: load_dry_table's)."""
    key = ("dry", ea_n) if bolt_gr is None else ea_n
    if key not in fields_cache:
        fields_cache[key] = dry_fields(setup, ea_n, dry) if bolt_gr is None else ring_fields(setup, ea_n, table)
    return fields_cache[key]


def ring_run(setup: Any, ea_n: float, table: dict | None, fields_cache: dict[Any, Any], sd: dict[str, Any],
             bolt_gr: float | None, dry: dict | None = None) -> dict[str, Any]:
    """shot_dynamics.ringdown for one setting (``sd``: its shot_dynamics output); the Fields per EA are kept in
    ``fields_cache``."""
    return ringdown(setting_fields(setup, ea_n, bolt_gr, table, dry, fields_cache), setup, sd, bolt_gr)
