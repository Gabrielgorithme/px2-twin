"""Tests for persistent build-cache source fingerprinting (px2_twin/twin/build.py)."""

from __future__ import annotations

import re

from px2_twin.core.engine import TwinEngine
from px2_twin.twin import build as B


def test_code_fingerprint_is_sha256_and_included_in_cache_key(monkeypatch):
    fp = B._code_fingerprint()
    assert re.fullmatch(r"[0-9a-f]{64}", fp)
    defn = B.load_definition("p2_pick")
    eng = TwinEngine()
    k1 = B.cache_key("p2_pick", defn, eng)
    monkeypatch.setattr(B, "_code_fingerprint", lambda: "0" * 64)
    k2 = B.cache_key("p2_pick", defn, eng)
    assert k1 != k2
