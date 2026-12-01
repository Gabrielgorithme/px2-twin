"""Files owned by CORE in data/presets and docs/core are LF (.gitattributes is `* -text`).

Added by CORE-20 rework after audit CORE-20.1 finding 1 (and CORE-02.1 finding 1):
a Windows `write_text` without newline="\\n" committed CRLF, which JSON-level tests cannot see.
"""
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(
    p for pattern in ("data/presets/*.json", "docs/core/*.md", "docs/core/*.py")
    for p in ROOT.glob(pattern)
)


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_file_is_lf(path):
    assert b"\r" not in path.read_bytes(), f"{path.relative_to(ROOT)} contains CR bytes"


def test_generator_output_is_byte_identical_to_committed_preset(tmp_path, monkeypatch):
    import importlib.util
    import json

    spec = importlib.util.spec_from_file_location("mk", ROOT / "docs/core/make_gabriel_limits_preset.py")
    mk = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mk)
    committed = (ROOT / "data/presets" / f"{mk.NAME}.json").read_bytes()
    expected = (json.dumps(mk.build(), indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    assert committed == expected
