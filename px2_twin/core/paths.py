"""Filesystem path resolution for PX2 Digital Twin."""

from __future__ import annotations

from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = PACKAGE_DIR.parent
PX2_ROOT = PROJECT_DIR.parent
DATA_DIR = PROJECT_DIR / "data"
SNAPSHOTS_DIR = DATA_DIR / "cad_snapshots"
EXPORTS_DIR = DATA_DIR / "cad_exports"
PRESETS_DIR = DATA_DIR / "presets"
TEST_DATA_DIR = DATA_DIR / "test_data"
WEB_DIR = PACKAGE_DIR / "web"
HANDOFF_DIR = PX2_ROOT / "Handoff_2026-11-29"
