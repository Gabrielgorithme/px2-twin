"""CORE-28: the drift guard's classification lives in data/cad_snapshots/classification.json (owned by the CAD lane).

Same guard as before: an unclassified snapshot or export still stops the CLI with exit 3; a missing or malformed
classification file is an error (exit 2, --allow-stale included), never a skip.
"""

from __future__ import annotations

import json
import shutil

import pytest

from px2_twin.core import drift as D
from px2_twin.core.paths import SNAPSHOTS_DIR
from tools.drift import run as drift_cli

READ_SNAPSHOTS = (D.ENVELOPE_FILE, D.LATCH_FACES_FILE, D.POSITIONS_FILE, D.ASBUILT_FILE)


def _repo_cls() -> dict:
    return json.loads(D.CLASSIFICATION_FILE.read_text(encoding="utf-8"))


@pytest.fixture
def sdir(tmp_path):
    d = tmp_path / "snap"
    d.mkdir()
    for f in READ_SNAPSHOTS:
        shutil.copy(SNAPSHOTS_DIR / f, d / f)
    return d


@pytest.fixture
def edir(tmp_path):
    d = tmp_path / "exp"
    d.mkdir()
    return d  # empty: the CAD-01 pack rows read `unread`, which is exit 1 like the drift rows; the guard is what is tested


def _write(tmp_path, obj, name="cls.json") -> str:
    p = tmp_path / name
    p.write_text(obj if isinstance(obj, str) else json.dumps(obj), encoding="utf-8")
    return str(p)


def _cli(sdir, edir, cls, *extra):
    return drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(edir), "--classification", cls, "--quiet", *extra])


# ---- entries are read from the file ----

def test_known_tables_are_the_file():
    raw = _repo_cls()
    assert D.KNOWN_SNAPSHOTS == raw["snapshots"] and D.KNOWN_EXPORTS == raw["exports"]
    assert D.CLASSIFICATION_FILE == SNAPSHOTS_DIR / "classification.json"
    assert "classification.json" in D.KNOWN_SNAPSHOTS  # it sits in the snapshot folder and classifies itself


def test_entry_read_from_the_file(tmp_path, sdir, edir):
    raw = _repo_cls()
    (sdir / "2026-12-09_CAD-99_new.json").write_text("{}", encoding="utf-8")
    (edir / "2026-12-09_CAD-99").mkdir()
    assert _cli(sdir, edir, _write(tmp_path, raw)) == 3
    raw["snapshots"]["2026-12-09_CAD-99_new.json"] = "not read yet: test entry"
    assert _cli(sdir, edir, _write(tmp_path, raw)) == 3  # the export is still unclassified
    raw["exports"]["2026-12-09_CAD-99"] = "not read yet: test entry"
    assert _cli(sdir, edir, _write(tmp_path, raw)) == 1  # classified in the file -> the drift rows decide, not the guard
    assert D.newer_unread_snapshots(sdir, tmp_path / "cls.json") == []
    assert D.unclassified_exports(edir, tmp_path / "cls.json") == []


def test_cad13_files_are_classified_by_name():
    """SUP 2026-12-01 18:40, request CORE-1796145375 from CAD-13."""
    assert D.KNOWN_SNAPSHOTS["2026-12-01_CAD-13_limb_root_screw.json"].startswith("not read yet")
    assert D.KNOWN_EXPORTS["2026-12-01_CAD-13"].startswith("not read yet")


# ---- the guard is unchanged ----

def test_unclassified_snapshot_still_fails(tmp_path, sdir, edir, capsys):
    cls = str(D.CLASSIFICATION_FILE)
    assert _cli(sdir, edir, cls) == 1
    (sdir / "2026-12-09_unseen.json").write_text("{}", encoding="utf-8")
    assert _cli(sdir, edir, cls) == 3
    out = capsys.readouterr().out
    assert "2026-12-09_unseen.json" in out and "KNOWN_SNAPSHOTS" in out and "classification.json" in out
    assert _cli(sdir, edir, cls, "--allow-stale") == 1


def test_unclassified_export_still_fails(sdir, edir, capsys):
    (edir / "2026-12-09_v9").mkdir()
    assert _cli(sdir, edir, str(D.CLASSIFICATION_FILE)) == 3
    assert "2026-12-09_v9" in capsys.readouterr().out


def test_removing_an_entry_makes_the_file_unclassified(tmp_path, sdir, edir):
    raw = _repo_cls()
    (sdir / "trigger_v3_spec_B.json").write_text("{}", encoding="utf-8")
    assert _cli(sdir, edir, _write(tmp_path, raw)) == 1
    del raw["snapshots"]["trigger_v3_spec_B.json"]
    assert _cli(sdir, edir, _write(tmp_path, raw)) == 3


# ---- a missing or malformed file fails, never skips ----

def _malformed():
    good = _repo_cls()

    def m(fn):
        r = json.loads(json.dumps(good))
        fn(r)
        return r

    yield "not_json", "{ this is not json"
    yield "empty_file", ""
    yield "top_level_list", [good]
    yield "duplicate_key", '{"about": "x", "version": 1, "snapshots": {"a.json": "x", "a.json": "y"}, "exports": {"b": "x"}}'
    yield "missing_snapshots", m(lambda r: r.pop("snapshots"))
    yield "missing_exports", m(lambda r: r.pop("exports"))
    yield "extra_key", m(lambda r: r.__setitem__("snapshot", {}))
    yield "wrong_version", m(lambda r: r.__setitem__("version", 2))
    yield "empty_snapshots", m(lambda r: r.__setitem__("snapshots", {}))
    yield "exports_is_list", m(lambda r: r.__setitem__("exports", list(r["exports"])))
    yield "blank_description", m(lambda r: r["snapshots"].__setitem__("trigger_v3_spec_B.json", "  "))
    yield "description_not_str", m(lambda r: r["exports"].__setitem__("tools", None))
    yield "read_file_unlisted", m(lambda r: r["snapshots"].pop(D.ASBUILT_FILE))
    yield "read_file_relabelled", m(lambda r: r["snapshots"].__setitem__(D.ENVELOPE_FILE, "not a CAD reading"))
    yield "read_pack_relabelled", m(lambda r: r["exports"].__setitem__(D.PACK_DIR, "not read yet"))


@pytest.mark.parametrize("case", list(_malformed()), ids=lambda c: c[0])
def test_malformed_classification_fails(tmp_path, sdir, edir, capsys, case):
    _, obj = case
    cls = _write(tmp_path, obj)
    with pytest.raises(D.ClassificationError):
        D.load_classification(cls)
    with pytest.raises(D.ClassificationError):
        D.newer_unread_snapshots(sdir, cls)
    with pytest.raises(D.ClassificationError):
        D.unclassified_exports(tmp_path / "no_exports_dir", cls)  # even with no exports folder to check
    assert _cli(sdir, edir, cls) == 2
    assert _cli(sdir, edir, cls, "--allow-stale") == 2
    assert "ClassificationError" in capsys.readouterr().out


def test_missing_classification_fails(tmp_path, sdir, edir, capsys):
    cls = str(tmp_path / "absent.json")
    with pytest.raises(D.ClassificationError):
        D.load_classification(cls)
    assert _cli(sdir, edir, cls) == 2
    assert _cli(sdir, edir, cls, "--allow-stale") == 2
    assert "ClassificationError" in capsys.readouterr().out


def test_module_tables_fail_loudly_without_the_file(monkeypatch, tmp_path):
    """KNOWN_SNAPSHOTS / KNOWN_EXPORTS are never an empty fallback: a bad default file raises on access."""
    monkeypatch.setattr(D, "CLASSIFICATION_FILE", tmp_path / "absent.json")
    with pytest.raises(D.ClassificationError):
        D.KNOWN_SNAPSHOTS
    with pytest.raises(D.ClassificationError):
        D.KNOWN_EXPORTS
    with pytest.raises(D.ClassificationError):
        D.newer_unread_snapshots()
