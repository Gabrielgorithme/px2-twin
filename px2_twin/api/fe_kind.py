"""TOY-FE: stamp each FE field summary with its meta file's ``field_kind`` (the page's port of
``fe_fields._approx_follow`` reads it: the limbs' beam fields keep their rule).

Kept in ``px2_twin/api`` on purpose: ``twin/build.py`` hashes every .py file under core/twin/sims/effort into the
build caches' key, so a change there makes the merge tree warm p2_sized cold (829 s measured 12-19, over the
tests' 600 s warm limit). This module is outside that fingerprint."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_PREFIX = "/api/fe_fields/"


def add_field_kind(cat: dict[str, Any], base_dir: Path | None = None) -> dict[str, Any]:
    """Add ``field_kind`` to every summary in ``cat['fields']`` whose meta JSON carries one (in place; returns cat)."""
    from px2_twin.twin.fe_fields import FE_FIELDS_DIR

    base = Path(base_dir or FE_FIELDS_DIR)
    for f in cat.get("fields") or []:
        url = ((f.get("urls") or {}).get("meta") or "").split("?", 1)[0]
        if not url.startswith(_PREFIX):
            continue
        try:
            meta = json.loads((base / url[len(_PREFIX):]).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(meta, dict) and meta.get("field_kind"):
            f["field_kind"] = meta["field_kind"]
    return cat
