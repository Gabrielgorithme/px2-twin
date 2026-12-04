"""TWIN-UI3-B: the instrument-grid page keeps every element of the workstation (static checks, no browser).

The page reuses the shared viewer.js and ws/workstation.js unchanged; they find their windows and controls by id, so
every id of ws.html must exist in ws_v/b/index.html. The drawing is checked by stills_b.py (screenshots and an in-page
layout check).
"""

from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from px2_twin.api.server import app

HERE = Path(__file__).resolve().parent
WS = HERE.parents[1] / "ws.html"


def _ids(html: str) -> set[str]:
    return set(re.findall(r'\bid="([^"]+)"', html))


def test_every_workstation_id_is_on_the_page():
    page = (HERE / "index.html").read_text(encoding="utf-8")
    missing = _ids(WS.read_text(encoding="utf-8")) - _ids(page)
    assert not missing, f"ids of ws.html missing in ws_v/b: {sorted(missing)}"
    for tag in ("/web/3d/viewer.js", "/web/3d/ws/workstation.js", "/web/3d/ws_v/b/b.js", 'searchParams.set("build", "p2_pick")'):
        assert tag in page


def test_every_window_sits_in_a_tile_page():
    page = (HERE / "index.html").read_text(encoding="utf-8")
    wins = set(re.findall(r'(?:data-pages="|\|)([\w-]+):', page))
    for w in ("w-view", "w-sec", "w-latch", "w-carr", "w-pins", "w-igl", "w-cam", "w-link", "w-now", "w-draw", "w-hand",
              "w-strain", "w-shot", "w-v", "ws-energy", "ws-matrix"):
        assert w in wins or w == "w-view", w
        assert f'id="{w}"' in page


def test_page_is_served():
    c = TestClient(app)
    for f in ("index.html", "b.js", "b.css"):
        assert c.get(f"/web/3d/ws_v/b/{f}").status_code == 200
