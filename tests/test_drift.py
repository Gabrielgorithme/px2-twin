"""Drift detector (CORE-01): CAD as built vs the twin's DesignSpec."""

from __future__ import annotations

import copy
import hashlib
import shutil

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.drift import (
    ENVELOPE_FILE,
    EXPLAINED,
    FIELD_MAP,
    KNOWN_SNAPSHOTS,
    LATCH_FACES_FILE,
    POSITIONS_FILE,
    Cad,
    compare,
    design_leaves,
    read_cad,
)
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.core.paths import PRESETS_DIR, SNAPSHOTS_DIR
from tools.drift import run as drift_cli

# Frozen inputs (CLAUDE.md): their bytes must never change. Hashes taken on 2026-11-30 at commit 609050b.
FROZEN_SHA256 = {
    PRESETS_DIR / "cad_baseline.json": "b2b1a5790ab76f285e1014951c847c67df5d3d6d26b5e69397874f68cd153d68",
    PRESETS_DIR / "frozen_2026_11_29.json": "03a7daeed34a0fb7ad1625b3614e09b356897cdcec11df5b0c6fe12349bb6493",
    PRESETS_DIR / "frozen_cad_nut_z16.json": "c1d6f7253099eb85ea453634e31f0f8181b934c67d853a5eb06cb67af99cb6e7",
    SNAPSHOTS_DIR / "2026-11-29_baseline.json": "4f7fa257542a0337b5f09cb0cb81e9f528ed6a71a39a3c27ca8d23bd01526928",
}


@pytest.fixture(scope="module")
def readings():
    return read_cad(SNAPSHOTS_DIR)


def _rows(preset, readings, **overrides):
    d = load_preset(preset)
    if overrides:
        d = apply_overrides(d, overrides)
    return {r.field: r for r in compare(d, readings, load_snapshot())}


def test_every_designspec_leaf_is_classified_once():
    leaves = design_leaves()
    assert len(leaves) == len(set(leaves))
    assert set(leaves) == set(FIELD_MAP), (set(leaves) ^ set(FIELD_MAP))


def test_known_drift_crank_and_midarm(readings):
    rows = _rows("frozen_2026_11_29", readings)
    crank, midarm = rows["lever.crank_radius_mm"], rows["lever.midarm_length_mm"]
    assert (crank.status, crank.twin, crank.cad) == ("drift", 85.0, 86.4)
    assert (midarm.status, midarm.twin, midarm.cad) == ("drift", 126.75, 125.4)
    assert "D6@Sketch1@PlateArm" in crank.source
    assert "D14@Sketch1@PlateMidarmV2" in midarm.source
    # the consequence the CAD change log states: alpha at the rear stop 148.1 with the old linkage
    assert rows["derived:alpha_rear_stop"].status == "drift"
    assert abs(rows["derived:alpha_rear_stop"].twin - 148.1) < 0.05


def test_every_compared_row_names_its_cad_source(readings):
    for r in compare(load_preset("frozen_2026_11_29"), readings, load_snapshot()):
        if r.status in ("match", "drift", "explained"):
            assert r.source and r.kind in ("snapshot", "document", "document/snapshot"), r


def test_cad_fields_are_all_compared(readings):
    rows = _rows("frozen_2026_11_29", readings)
    for path, spec in FIELD_MAP.items():
        if isinstance(spec, Cad):
            assert rows[path].status in ("match", "drift", "explained"), (path, rows[path].status)


def test_asbuilt_preset_matches_the_cad(readings):
    rows = _rows("asbuilt_2026_11_30", readings)
    for path, spec in FIELD_MAP.items():
        if isinstance(spec, Cad):
            assert rows[path].status in ("match", "explained"), rows[path]
    for k in ("alpha_stow", "alpha_catch", "alpha_full_draw", "alpha_rear_stop", "crank_margin_stow"):
        assert rows[f"derived:{k}"].status == "match", rows[f"derived:{k}"]
    # The two remaining drifts are CAD asymmetries the twin's mirror models cannot represent (filed with the CAD lane).
    assert {f for f, r in rows.items() if r.status == "drift"} == {"derived:midarm_neg_band_y", "derived:secondary_post_neg_B"}


def test_asbuilt_differs_from_frozen_only_where_the_cad_says():
    a = load_preset("asbuilt_2026_11_30").model_dump()
    f = load_preset("frozen_2026_11_29").model_dump()
    changed = {f"{s}.{k}" for s in a if isinstance(a[s], dict) for k in a[s] if a[s][k] != f[s][k]}
    assert changed == {
        "lever.crank_radius_mm", "lever.midarm_length_mm", "lever.grip_radius_mm", "plates_sliders.t_midarm_mm",
        "stow.cad_lever_tip_x_B", "stow.cad_lever_top_z_B", "latch.nut_thickness_mm", "latch.bolt_groove_width_mm",
    }
    assert a["latch"]["nut_pivot_B"] == [-185.99, 17.0] or tuple(a["latch"]["nut_pivot_B"]) == (-185.99, 17.0)


def test_explanations_pin_both_values(readings):
    assert _rows("asbuilt_2026_11_30", readings)["limbs_strings.limb_width_mm"].status == "explained"
    # twin side moves -> no longer explained
    assert _rows("asbuilt_2026_11_30", readings, **{"limbs_strings.limb_width_mm": 22.0})["limbs_strings.limb_width_mm"].status == "drift"
    # CAD side moves -> no longer explained
    r2 = copy.deepcopy(readings)
    r2["nut_pivot"].value = (-185.9867, 16.5)
    assert _rows("asbuilt_2026_11_30", r2)["latch.nut_pivot_B"].status == "drift"
    assert all(e.resolves_in and e.reason for e in EXPLAINED)


def test_detects_a_cad_change(readings):
    r2 = copy.deepcopy(readings)
    r2["crank_R"].value = 86.5
    rows = _rows("asbuilt_2026_11_30", r2)
    assert rows["lever.crank_radius_mm"].status == "drift"
    # and a twin linkage that disagrees with the CAD-stated angles shows in the derived rows
    rows = _rows("asbuilt_2026_11_30", readings, **{"lever.crank_radius_mm": 86.5})
    assert rows["derived:alpha_rear_stop"].status == "drift"


def test_frozen_files_untouched():
    for path, sha in FROZEN_SHA256.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path


def _known_copy(tmp_path):
    for f in (ENVELOPE_FILE, LATCH_FACES_FILE, POSITIONS_FILE):
        shutil.copy(SNAPSHOTS_DIR / f, tmp_path / f)
    return tmp_path


def test_cli_exit_codes(tmp_path, capsys):
    sdir = str(_known_copy(tmp_path))
    assert drift_cli(["--snapshot-dir", sdir, "--preset", "frozen_2026_11_29", "--quiet"]) == 1
    out = capsys.readouterr().out
    assert "lever.crank_radius_mm" in out and "86.4" in out and "125.4" in out
    assert drift_cli(["--snapshot-dir", sdir, "--preset", "no_such_preset"]) == 2
    # any snapshot file not classified in KNOWN_SNAPSHOTS (a CAD pass drift has not seen) -> 3 unless --allow-stale
    (tmp_path / "2026-12-01_CAD-02_positions.json").write_text("{}", encoding="utf-8")
    assert drift_cli(["--snapshot-dir", sdir, "--quiet"]) == 3
    assert drift_cli(["--snapshot-dir", sdir, "--quiet", "--allow-stale"]) == 1


def test_known_snapshots_cover_the_repo_or_cli_says_stale(capsys):
    """Either every committed snapshot is classified, or the CLI refuses with 3 (never a silent pass)."""
    unknown = [p.name for p in SNAPSHOTS_DIR.glob("*.json") if p.name not in KNOWN_SNAPSHOTS]
    rc = drift_cli(["--preset", "asbuilt_2026_11_30", "--quiet"])
    assert rc == (3 if unknown else 1)


def test_cad00_cross_checks_agree_with_envelope(readings):
    rows = _rows("asbuilt_2026_11_30", readings)
    xs = {k: r for k, r in rows.items() if k.startswith("cad_crosscheck:")}
    assert set(xs) == {"cad_crosscheck:crank_R", "cad_crosscheck:midarm_L", "cad_crosscheck:alpha_stow",
                       "cad_crosscheck:rear_pin_stow_x", "cad_crosscheck:lever_pivot"}
    assert all(r.status == "match" for r in xs.values()), {k: (r.twin, r.cad) for k, r in xs.items()}
    # an injected disagreement between the two CAD reads is reported
    bad = copy.deepcopy(readings)
    bad["cad00_crank_R"].value = 86.5
    assert _rows("asbuilt_2026_11_30", bad)["cad_crosscheck:crank_R"].status == "drift"


def test_crank_pin_at_stow(readings):
    assert _rows("asbuilt_2026_11_30", readings)["derived:crank_pin_stow_B"].status == "match"
    r = _rows("frozen_2026_11_29", readings)["derived:crank_pin_stow_B"]
    assert r.status == "drift" and abs(r.delta[0]) > 1.0  # R 85 / L 126.75 puts the crank pin 1.38 mm off


def test_cli_zero_when_no_unexplained_drift(readings, monkeypatch):
    """Exit 0 path: mark the two symmetry rows as matching by making the CAD symmetric."""
    import tools.drift as td

    def symmetric(_sdir=None):
        r = copy.deepcopy(readings)
        r["midarm_neg_band"].value = (-3.0, -0.5)
        r["post_neg"].value = (-188.187, -27.677)
        return r

    monkeypatch.setattr(td, "read_cad", symmetric)
    assert td.run(["--preset", "asbuilt_2026_11_30", "--quiet", "--allow-stale"]) == 0
    assert td.run(["--preset", "asbuilt_2026_11_30", "--quiet", "--strict", "--allow-stale"]) == 1  # pending CAD values remain
