"""The bow's outline that every folding-handle study is checked against must be solid metal, not two thin side faces.

On 12-24 `body(7.4)` had lost the middle of HandleMiddle: the mesh was sliced without closing the cut."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def interface():
    sys.path.insert(0, str(ROOT / "docs" / "handles" / "fold"))
    try:
        import interface
        yield interface
    finally:
        sys.path.remove(str(ROOT / "docs" / "handles" / "fold"))
        sys.modules.pop("interface", None)


def test_middle_of_the_bow_is_solid(interface, monkeypatch, tmp_path):
    from shapely.geometry import Point
    monkeypatch.setattr(interface, "CACHE", tmp_path)       # not from an old cache file
    assert interface.body(7.4).contains(Point(-300.0, -15.0))
