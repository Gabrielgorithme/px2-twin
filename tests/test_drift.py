"""Drift detector (CORE-01): CAD as built vs the twin's DesignSpec."""

from __future__ import annotations

import copy
import hashlib
import json
import math
import shutil

import pytest

from px2_twin.core.cad_import import load_snapshot
from px2_twin.core.drift import (
    ASBUILT_FILE,
    DIAGNOSED,
    ENVELOPE_FILE,
    EXPLAINED,
    KNOWN_EXPORTS,
    PACK_DIR,
    FIELD_MAP,
    KNOWN_SNAPSHOTS,
    LATCH_FACES_FILE,
    POSITIONS_FILE,
    SLOT_PLATES,
    _READERS,
    Cad,
    compare,
    design_leaves,
    read_cad,
    unclassified_exports,
)
from px2_twin.core.engine import apply_overrides, load_preset
from px2_twin.core.paths import EXPORTS_DIR, PRESETS_DIR, SNAPSHOTS_DIR
from tools.drift import run as drift_cli

# Frozen inputs (CLAUDE.md): their bytes must never change. Hashes taken on 2026-11-30 at commit 609050b.
FROZEN_SHA256 = {
    PRESETS_DIR / "cad_baseline.json": "b2b1a5790ab76f285e1014951c847c67df5d3d6d26b5e69397874f68cd153d68",
    PRESETS_DIR / "frozen_2026_11_29.json": "03a7daeed34a0fb7ad1625b3614e09b356897cdcec11df5b0c6fe12349bb6493",
    PRESETS_DIR / "frozen_cad_nut_z16.json": "c1d6f7253099eb85ea453634e31f0f8181b934c67d853a5eb06cb67af99cb6e7",
    SNAPSHOTS_DIR / "2026-11-29_baseline.json": "4f7fa257542a0337b5f09cb0cb81e9f528ed6a71a39a3c27ca8d23bd01526928",
}


AS_BUILT = "asbuilt_2026_12_01"  # CORE-09: the as-built preset that reads CAD-02's snapshot

# Rows that are red on every as-built preset on purpose (CORE-09 acceptance): string-holding materials until TRIG-09/10 and
# CAD-05, and the Load primary string against the twin's zero until STR-11 has run the CAD string.
# The sear entry stays (TWIN-LABELS, 12-22): the live builds say 7075-T6, but these rows compare the as-built presets of
# 11-30 / 12-01 (kept as merged, twin "4140 steel") with CAD-02's snapshot of 12-01, where the sear was still 6061-T6. A
# 7075-T6 label in the preset would be red too.
KNOWN_RED = {"latch.nut_material_name", "latch.sear_material_name", "derived:string_primary_half", "derived:string_primary_parts",
             "derived:string_primary_kink_centre", "derived:string_primary_z", "derived:string_primary_cam_point"}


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
    rows = _rows(AS_BUILT, readings)
    for path, spec in FIELD_MAP.items():
        if isinstance(spec, Cad) and path not in KNOWN_RED:
            assert rows[path].status in ("match", "explained"), rows[path]
    for k in ("alpha_stow", "alpha_catch", "alpha_full_draw", "alpha_rear_stop", "crank_margin_stow"):
        assert rows[f"derived:{k}"].status == "match", rows[f"derived:{k}"]
    # The two CAD asymmetries the twin's mirror models cannot represent (cause named by CAD-02, still red), plus the rows
    # that stay red on purpose. Nothing else.
    assert {f for f, r in rows.items() if r.status == "drift"} == {"derived:midarm_neg_band_y", "derived:secondary_post_neg_B"} | KNOWN_RED
    assert not [f for f, r in rows.items() if r.status == "unread"]


def test_asbuilt_2026_11_30_now_shows_the_slider_change(readings):
    """CORE-09: the 2026-11-30 preset stays as merged; CAD-02 shows its pre-change 4.5 slider end is wrong on both sides."""
    rows = _rows("asbuilt_2026_11_30", readings)
    extra = {"plates_sliders.mid_bore_inner_y_mm", "derived:slider_ends_neg_y"}
    assert {f for f, r in rows.items() if r.status == "drift"} == {"derived:midarm_neg_band_y", "derived:secondary_post_neg_B"} | KNOWN_RED | extra
    r = rows["plates_sliders.mid_bore_inner_y_mm"]
    assert (r.twin, r.cad) == (4.5, 3.2) and ASBUILT_FILE in r.source


def test_new_asbuilt_preset_changes_only_what_cad02_gives():
    a = load_preset(AS_BUILT).model_dump()
    b = load_preset("asbuilt_2026_11_30").model_dump()
    changed = {f"{s}.{k}" for s in a if isinstance(a[s], dict) for k in a[s] if a[s][k] != b[s][k]}
    assert changed == {"plates_sliders.mid_bore_inner_y_mm", "lever.grip_radius_mm"}
    assert a["plates_sliders"]["mid_bore_inner_y_mm"] == 3.2 and a["lever"]["grip_radius_mm"] == 216.77
    # string-holding materials are not copied from the CAD into a preset (CORE-09): they stay the twin's until TRIG-09/10
    assert (a["latch"]["nut_material_name"], a["latch"]["sear_material_name"]) == ("7075-T6", "4140 steel")
    desc = load_preset(AS_BUILT).description
    assert "Assumed, not read from the CAD: grip_radius_mm" in desc and "Kept from before" in desc
    # audit CORE-09.1 finding 2: the half gap is not a CAD value (the CAD pair is face to face) and must not be listed as confirmed
    confirmed, kept = desc.split("Kept from before")[0], desc.split("Kept from before")[1]
    assert "midarm_gap_half_mm" not in confirmed and "midarm_gap_half_mm 0.5" in kept and "NOT confirmed by the CAD" in kept


def test_asbuilt_differs_from_frozen_only_where_the_cad_says():
    a = load_preset("asbuilt_2026_11_30").model_dump()
    f = load_preset("frozen_2026_11_29").model_dump()
    changed = {f"{s}.{k}" for s in a if isinstance(a[s], dict) for k in a[s] if a[s][k] != f[s][k]}
    assert changed == {
        "lever.crank_radius_mm", "lever.midarm_length_mm", "lever.grip_radius_mm", "plates_sliders.t_midarm_mm",
        "stow.cad_lever_tip_x_B", "stow.cad_lever_top_z_B", "latch.nut_thickness_mm", "latch.bolt_groove_width_mm",
        "latch.bolt_nock_tang_width_mm",  # not a CAD value: the 2.5 mm flat tang of CAD_CHANGES sec. 10, bounded by the CAD groove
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
    for f in (ENVELOPE_FILE, LATCH_FACES_FILE, POSITIONS_FILE, ASBUILT_FILE):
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
    """Either every committed snapshot and export is classified, or the CLI refuses with 3 (never a silent pass)."""
    unknown = [p.name for p in SNAPSHOTS_DIR.glob("*.json") if p.name not in KNOWN_SNAPSHOTS] + unclassified_exports()
    rc = drift_cli(["--preset", "asbuilt_2026_11_30", "--quiet"])
    assert rc == (3 if unknown else 1)


def test_cad02_snapshot_and_cad01_pack_are_classified_and_read():
    """Request CORE-1796084558 / CORE-1796084709: main must not exit 3 on CAD-02's snapshot or the CAD-01 pack."""
    assert ASBUILT_FILE in KNOWN_SNAPSHOTS and KNOWN_SNAPSHOTS[ASBUILT_FILE].startswith("read")
    assert PACK_DIR in KNOWN_EXPORTS and KNOWN_EXPORTS[PACK_DIR].startswith("read")
    assert drift_cli(["--preset", AS_BUILT, "--quiet"]) == 1  # red rows remain on purpose; not 3


def test_stale_gate_watches_the_exports_folder(tmp_path, capsys):
    """Audit CORE-01.3 out of scope 2: an unclassified export pack must stop the CLI like an unclassified snapshot."""
    sdir = _known_copy(tmp_path / "s") if (tmp_path / "s").mkdir() is None else None
    edir = tmp_path / "e"
    _pack_copy(edir, *_load_pack())
    assert drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(edir), "--quiet"]) == 1
    (edir / "2026-12-02_v2").mkdir()
    assert drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(edir), "--quiet"]) == 3
    assert "KNOWN_EXPORTS" in capsys.readouterr().out
    assert drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(edir), "--quiet", "--allow-stale"]) == 1


def test_cad00_cross_checks_agree_with_envelope(readings):
    rows = _rows("asbuilt_2026_11_30", readings)
    xs = {k: r for k, r in rows.items() if k.startswith("cad_crosscheck:")}
    assert set(xs) == {"cad_crosscheck:crank_R", "cad_crosscheck:midarm_L", "cad_crosscheck:alpha_stow",
                       "cad_crosscheck:rear_pin_stow_x", "cad_crosscheck:lever_pivot", "cad_crosscheck:front_curve_R",
                       "cad_crosscheck:front_curve_arc", "cad_crosscheck:carriage_dx", "cad_crosscheck:closer_rod_C",
                       "cad_crosscheck:crank_margin_stow", "cad_crosscheck:mirror:body_plates_y", "cad_crosscheck:mirror:carriage_gap",
                       "cad_crosscheck:mirror:midarm_attach_offset", "cad_crosscheck:mirror:lever_reach_tip",
                       } | {f"cad_crosscheck:slots:{pl}" for pl in SLOT_PLATES[1:]} | {
                       # CORE-09: CAD-02 snapshot against the CAD-01 pack, the envelope and the quoted documents
                       "cad_crosscheck:pack:slider_y", "cad_crosscheck:pack:carriage_plate_band",
                       "cad_crosscheck:pack:carriage_plate_band_mirror", "cad_crosscheck:pack:nut_material",
                       "cad_crosscheck:pack:sear_material", "cad_crosscheck:pack:limb_material", "cad_crosscheck:pack:limb_density",
                       "cad_crosscheck:pack:limb_width", "cad_crosscheck:doc:slider_across_flats", "cad_crosscheck:doc:carriage_plate_t",
                       "cad_crosscheck:doc:limb_width", "cad_crosscheck:doc:limb_thickness", "cad_crosscheck:doc:limb_E",
                       "cad_crosscheck:doc:string_seat_C", "cad_crosscheck:asb:nut_pivot", "cad_crosscheck:asb:post_pos",
                       "cad_crosscheck:asb:post_neg", "cad_crosscheck:asb:post_loop_on_knob", "cad_crosscheck:asb:lever_reach",
                       "cad_crosscheck:mirror:slider_y", "cad_crosscheck:mirror:carriage_plate_band", "cad_crosscheck:asb:midarm_levels",
                       # rework CORE-09.1 finding 1: the rear stop from the PinPaths sketch, with its quoted value as a cross-check
                       "cad_crosscheck:doc:rear_stop_x", "cad_crosscheck:asb:rear_stop_x_slot",
                       "cad_crosscheck:asb:rear_stop_x_local", "cad_crosscheck:asb:rear_path_z"}
    assert all(r.status == "match" for r in xs.values()), {k: (r.twin, r.cad) for k, r in xs.items()}
    # an injected disagreement between the two CAD reads is reported
    bad = copy.deepcopy(readings)
    bad["cad00_crank_R"].value = 86.5
    assert _rows("asbuilt_2026_11_30", bad)["cad_crosscheck:crank_R"].status == "drift"


def test_crank_pin_at_stow(readings):
    assert _rows("asbuilt_2026_11_30", readings)["derived:crank_pin_stow_B"].status == "match"
    r = _rows("frozen_2026_11_29", readings)["derived:crank_pin_stow_B"]
    assert r.status == "drift" and abs(r.delta[0]) > 1.0  # R 85 / L 126.75 puts the crank pin 1.38 mm off


# --------------------------------------------------------------------------------------
# Readers: every test below edits a COPY of the snapshot files, as a CAD pass would, and runs the real readers.
# --------------------------------------------------------------------------------------

BASE_DRIFT = {"derived:midarm_neg_band_y", "derived:secondary_post_neg_B"}  # the two known CAD asymmetries


def _load():
    return [json.loads((SNAPSHOTS_DIR / f).read_text(encoding="utf-8")) for f in (ENVELOPE_FILE, LATCH_FACES_FILE, POSITIONS_FILE)]


def _load_asb():
    return json.loads((SNAPSHOTS_DIR / ASBUILT_FILE).read_text(encoding="utf-8"))


PACK_SRC = EXPORTS_DIR / PACK_DIR
PACK_MESHES = ("4.3x0_Oblong_Slider__Default.stl", "2x2_Oblong_Slider__Default.stl", "PlateSliderV3__Default.stl",
               "PlateSliderV3_M__Default.stl", "25mm_Limb__Default.stl")


def _load_pack():
    tr = json.loads((PACK_SRC / "transforms.json").read_text(encoding="utf-8"))
    mass = json.loads((PACK_SRC / "mass_properties.json").read_text(encoding="utf-8"))
    return tr, mass, {}


def _pack_copy(edir, tr, mass, stl):
    """A CAD-01 pack in a temporary exports folder: the two JSON files and the meshes the readers use (stl: name -> bytes override)."""
    pdir = edir / PACK_DIR
    (pdir / "meshes").mkdir(parents=True, exist_ok=True)
    (pdir / "transforms.json").write_text(json.dumps(tr), encoding="utf-8")
    (pdir / "mass_properties.json").write_text(json.dumps(mass), encoding="utf-8")
    for m in PACK_MESHES:
        if m in stl:
            (pdir / "meshes" / m).write_bytes(stl[m])
        else:
            shutil.copy(PACK_SRC / "meshes" / m, pdir / "meshes" / m)
    return edir


def _write(tmp_path, env, lf, pos, asb=None):
    (tmp_path / ENVELOPE_FILE).write_text(json.dumps(env), encoding="utf-8")
    (tmp_path / LATCH_FACES_FILE).write_text(json.dumps(lf), encoding="utf-8")
    if pos is not None:
        (tmp_path / POSITIONS_FILE).write_text(json.dumps(pos), encoding="utf-8")
    if asb is not None:
        (tmp_path / ASBUILT_FILE).write_text(json.dumps(asb), encoding="utf-8")
    return tmp_path


def _x(fn):
    """Marks an edit of the CAD-02 snapshot or the CAD-01 pack: it takes one dict X (env, lf, pos, asb, tr, mass, stl)."""
    fn.ext = True
    return fn


def _parts(env, name):
    for g in (env["midarm_plates"], env["lever_plates_bonus"]["parts"], env["neighbours"]):
        for p in g:
            if p["name"] == name:
                yield p


def _loops(env, name):
    for p in _parts(env, name):
        for f in p["side_faces_B"]:
            yield from f["loops"]


def _segs(env, name):
    for lp in _loops(env, name):
        yield from lp["segments"]


def _move(seg, dx=0.0, dz=0.0):
    for k in ("p0", "p1", "pm", "c"):
        if seg.get(k) is not None:
            seg[k] = [seg[k][0] + dx, seg[k][1] + dz]
    if "pts" in seg:
        seg["pts"] = [[q[0] + dx, q[1] + dz] for q in seg["pts"]]


def _slot(env, which, plate="SliderBody_MidPlateV2-1"):
    """Slot openings of a body plate: the rear slot is the opening around the rear pin, the front slot the one around the front pin."""
    probe = (-100.0, 6.0) if which == "rear" else (-100.0, 17.0)  # a point inside the straight run of each slot

    def holds(lp):
        zs = [q[1] for s in lp["segments"] for q in (s.get("pts") or [s.get("p0"), s.get("p1")]) if q]
        xs = [q[0] for s in lp["segments"] for q in (s.get("pts") or [s.get("p0"), s.get("p1")]) if q]
        return min(xs) < probe[0] < max(xs) and min(zs) < probe[1] < max(zs) and max(zs) - min(zs) < 30 and (
            (max(zs) < 12) == (which == "rear"))

    out = [lp for lp in _loops(env, plate) if not lp["outer"] and len(lp["segments"]) > 1 and holds(lp)]
    assert len(out) == 2, (plate, which, len(out))  # one per side face of the plate
    return out


REAR_PIN, C0 = (-19.1777, 6.0), (-15.21, 0.0)


def m_symmetric(env, lf, pos):
    """Remove the two known asymmetries, so that a clean CAD gives exit 0."""
    k1 = next(_parts(env, "CableKnob-1"))["y_range_B"]
    for p in _parts(env, "CableKnob-2"):
        p["y_range_B"] = [-k1[1], -k1[0]]
    for p in _parts(env, "PlateMidarmV2_M-1"):
        for f in p["side_faces_B"]:
            f["level_mm"] = round(f["level_mm"] - 1.0, 4)


def m_crank_dim(env, lf, pos):
    env["source_dims"]["crank_R"]["value_mm"] = 87.0


def m_lever_pivot(env, lf, pos):
    env["frame"]["landmarks"]["lever_pivot"]["cad_world_xz"][1] = 7.0


def m_rear_stop(env, lf, pos):
    env["linkage"]["rear_pin_x_rear_stop_B"] = -182.0


def m_front_pin_moved(env, lf, pos):
    pos["load_saved_pose"]["front_pin_B_xz"][0] += 0.5


def m_cad00_crank(env, lf, pos):
    pos["load_saved_pose"]["crank_R_mm"] = 86.5


def m_out_plate(env, lf, pos):
    for p in _parts(env, "SliderBody_OutPlateV2-1"):
        p["y_range_B"] = [11.0, 13.0]


def m_rear_slot_wider(env, lf, pos):  # 4.2 -> 4.4, walls and round ends together
    for lp in _slot(env, "rear"):
        for s in lp["segments"]:
            if s["type"] == "arc":
                s["r"] = 2.2
            for k in ("p0", "p1"):
                s[k][1] += 0.1 if s[k][1] > 6.0 else -0.1


def m_rear_slot_higher(env, lf, pos):  # z 6 -> 7, the whole opening
    for lp in _slot(env, "rear"):
        for s in lp["segments"]:
            _move(s, dz=1.0)


def m_rear_slot_arcs_only(env, lf, pos):  # the auditor's edit: end arcs R 2.1 -> 2.2, walls untouched (inconsistent)
    for lp in _slot(env, "rear"):
        for s in lp["segments"]:
            if s["type"] == "arc":
                s["r"] = 2.2


def m_rear_slot_gone(env, lf, pos):
    for p in _parts(env, "SliderBody_MidPlateV2-1"):
        for f in p["side_faces_B"]:
            f["loops"] = [lp for lp in f["loops"] if lp["outer"] or len(lp["segments"]) != 4]


def m_front_slot_higher(env, lf, pos):  # z 17 -> 18, the whole opening
    for lp in _slot(env, "front"):
        for s in lp["segments"]:
            _move(s, dz=1.0)


def m_front_curve_R18(env, lf, pos):  # the auditor's edit: inner wall R 14.9 -> 15.9
    for s in _segs(env, "SliderBody_MidPlateV2-1"):
        if s["type"] == "arc" and math.dist(s["c"], C0) < 0.05 and s["r"] < 16.0:
            s["r"] += 1.0


def m_front_curve_outer(env, lf, pos):  # outer wall 19.166 -> 19.5
    for s in _segs(env, "SliderBody_MidPlateV2-1"):
        if s["type"] == "arc" and math.dist(s["c"], C0) < 0.05 and s["r"] > 16.0:
            s["r"] = 19.5


def m_liner_gap(env, lf, pos):  # liner faces close to 8.5 .. 9.5: the 1.9 mm carriage plate no longer fits
    for p in _parts(env, "IgliCoating-5"):
        p["y_range_B"] = [8.0, 8.5]
    for p in _parts(env, "IgliCoating-1"):
        p["y_range_B"] = [9.5, 10.0]


def m_liner_missing(env, lf, pos):
    env["neighbours"] = [n for n in env["neighbours"] if n["name"] != "IgliCoating-5"]


def m_midarm_bore_shift(env, lf, pos):  # the auditor's edit: midarm rear bore 1.5 mm above the rear pin
    for s in _segs(env, "PlateMidarmV2-2"):
        if s["type"] == "circle" and math.dist(s["c"], REAR_PIN) < 0.05:
            s["c"][1] += 1.5


def m_midarm_thicker(env, lf, pos):  # +y midarm plate at the rear pin 2.5 -> 3.0
    for p in _parts(env, "PlateMidarmV2-2"):
        for f in p["side_faces_B"]:
            if f["level_mm"] == 3.0:
                f["level_mm"] = 3.5


def m_dowel(env, lf, pos):  # crank pin dowel shank 3.0 -> 3.5 (not a carriage pin)
    for s in _segs(env, "3x27 Dowel-1"):
        if s["type"] == "circle" and abs(s["r"] - 1.5) < 1e-6:
            s["r"] = 1.75


def m_crank_bore(env, lf, pos):  # the auditor's edit: PlateArm crank-pin bore 3.0 -> 4.0
    for s in _segs(env, "PlateArm-1"):
        if s["type"] == "circle" and math.dist(s["c"], (-144.1332, -4.5493)) < 0.05:
            s["r"] = 2.0


def m_dowel_missing(env, lf, pos):
    for g in (env["lever_plates_bonus"]["parts"], env["neighbours"]):
        g[:] = [p for p in g if p["name"] != "3x27 Dowel-1"]


def m_lever_longer(env, lf, pos):  # the stowed lever 1 mm further forward
    for s in _segs(env, "PlateArm-1"):
        _move(s, dx=1.0)


def m_post(env, lf, pos):
    for p in _parts(env, "CableKnob-1"):
        p["y_range_B"] = [p["y_range_B"][0] + 0.5, p["y_range_B"][1] + 0.5]


def m_nut_thicker(env, lf, pos):
    for f in lf["parts"]["NutV2-1"]:
        if abs(abs(f["y"]) - 3.4) < 1e-6:
            f["y"] = math.copysign(3.5, f["y"])


def m_nut_groove(env, lf, pos):  # groove 3.0 -> 4.0
    for f in lf["parts"]["NutV2-1"]:
        if abs(abs(f["y"]) - 1.5) < 1e-6:
            f["y"] = math.copysign(2.0, f["y"])


def m_nut_extra_face(env, lf, pos):
    lf["parts"]["NutV2-1"].append({"y": 0.0, "ny": 1, "tris": []})


# ---- audit CORE-01.2: CAD-00 components, the other three slot plates, the rear slot end, micrometre sizes ----

def _comps(pos):
    return pos["load_saved_pose"]["components"]


CLOSER_RODS = ("A. Slider-1/3x7.5 Dowel-1", "A. Slider-1/3x7.5 Dowel-2")


def m_closer_rod_moved(env, lf, pos):  # both stubs 1 mm along the carriage x axis (C x 5.32 -> 6.32)
    S, F = pos["load_saved_pose"]["rear_pin_B_xz"], pos["load_saved_pose"]["front_pin_B_xz"]
    tilt = math.atan2(F[1] - S[1], F[0] - S[0]) - math.atan2(11.0, 20.0)
    for k in CLOSER_RODS:
        _comps(pos)[k]["T_mm"][0] += math.cos(tilt)
        _comps(pos)[k]["T_mm"][2] += math.sin(tilt)


def m_closer_rod_suppressed(env, lf, pos):
    for k in CLOSER_RODS:
        _comps(pos)[k]["suppressed"] = True


def m_closer_rod_deleted(env, lf, pos):
    for k in CLOSER_RODS:
        del _comps(pos)[k]


def m_closer_rod_one_left(env, lf, pos):
    _comps(pos)[CLOSER_RODS[1]]["suppressed"] = True


def m_limb_removed(env, lf, pos):  # the auditor's edit: one limb gone from CAD-00 and from the envelope list
    del _comps(pos)["A. Riser-1/25mm Limb-4"]
    env["limbs_in_box"] = [x for x in env["limbs_in_box"] if not x["instance"].endswith("25mm Limb-4")]


def m_limb_suppressed(env, lf, pos):
    _comps(pos)["A. Riser-1/25mm Limb-1"]["suppressed"] = True


def m_carriage_plate_shifted(env, lf, pos):  # the auditor's edit: PlateSliderV3-4 0.4 mm in y
    _comps(pos)["A. Slider-1/PlateSliderV3-4"]["T_mm"][1] += 0.4


def m_carriage_pin_part_thicker(env, lf, pos):  # the 3x33 Dowel part file (carriage pins) 3.0 -> 3.5
    for s in _segs(env, "3x33 Dowel-1"):
        if s["type"] == "circle" and abs(s["r"] - 1.5) < 1e-6:
            s["r"] = 1.75


def m_rear_pin_other_part(env, lf, pos):  # the rear pin becomes a part the envelope has no geometry of
    _comps(pos)["A. Slider-1/3x33 Dowel-2"]["file"] = "Fasteners\\4mm\\4x33 Dowel.SLDPRT"


def m_front_pin_gone(env, lf, pos):
    del _comps(pos)["A. Slider-1/3x33 Dowel-1"]


def m_midarm_bore_small(env, lf, pos):  # midarm rear bore 3.1 -> 2.8: the 3 mm pin no longer passes
    for s in _segs(env, "PlateMidarmV2-2"):
        if s["type"] == "circle" and math.dist(s["c"], REAR_PIN) < 0.05:
            s["r"] = 1.4


def m_out_front_slot_higher(env, lf, pos):  # the auditor's edits on the +y out plate
    for lp in _slot(env, "front", "SliderBody_OutPlateV2-1"):
        for s in lp["segments"]:
            _move(s, dz=1.0)


def _widen(lp, mid_z, dw):
    for s in lp["segments"]:
        if s["type"] == "arc":
            s["r"] += dw / 2
        for k in ("p0", "p1"):
            s[k][1] += dw / 2 if s[k][1] > mid_z else -dw / 2


def m_out_rear_slot_wider(env, lf, pos):  # 4.2 -> 4.6
    for lp in _slot(env, "rear", "SliderBody_OutPlateV2-1"):
        _widen(lp, 6.0, 0.4)


def m_out_curve_R18(env, lf, pos):  # inner wall R 14.9 -> 15.9 on the out plate only
    for s in _segs(env, "SliderBody_OutPlateV2-1"):
        if s["type"] == "arc" and math.dist(s["c"], C0) < 0.05 and s["r"] < 16.0:
            s["r"] += 1.0


def m_mirror_mid_rear_slot_higher(env, lf, pos):  # z 6 -> 7 on the -y mid plate
    for lp in _slot(env, "rear", "MirrorSliderBody_MidPlateV2-2"):
        for s in lp["segments"]:
            _move(s, dz=1.0)


def m_mirror_out_slot_gone(env, lf, pos):
    gone = [id(lp) for lp in _slot(env, "rear", "MirrorSliderBody_OutPlateV2-2")]
    for p in _parts(env, "MirrorSliderBody_OutPlateV2-2"):
        for f in p["side_faces_B"]:
            f["loops"] = [lp for lp in f["loops"] if id(lp) not in gone]


def m_rear_slot_shorter(env, lf, pos):  # the auditor's edit: rear round end centre x -184.97 -> -180.0 (+y mid plate)
    for lp in _slot(env, "rear"):
        for s in lp["segments"]:
            for k in ("p0", "p1", "pm", "c"):
                if s.get(k) is not None and s[k][0] < -180.0:
                    s[k][0] += 4.969735


def m_rear_slot_4_microns(env, lf, pos):  # 4.2 -> 4.204, walls and round ends together
    for lp in _slot(env, "rear"):
        _widen(lp, 6.0, 0.004)


def m_outer_wall_small(env, lf, pos):  # the auditor's edit: outer wall R 19.166048 -> 19.157 (clearance 0.050 -> 0.041)
    for s in _segs(env, "SliderBody_MidPlateV2-1"):
        if s["type"] == "arc" and math.dist(s["c"], C0) < 0.05 and s["r"] > 16.0:
            s["r"] = 19.157


def m_inner_wall_5_microns(env, lf, pos):  # inner wall R 14.9 -> 14.905 (Rc 17.0 -> 17.005)
    for s in _segs(env, "SliderBody_MidPlateV2-1"):
        if s["type"] == "arc" and math.dist(s["c"], C0) < 0.05 and s["r"] < 16.0:
            s["r"] += 0.005


def m_mirror_out_plate_y(env, lf, pos):  # the -y out plate 0.5 mm further out
    for p in _parts(env, "MirrorSliderBody_OutPlateV2-2"):
        p["y_range_B"] = [-13.0, -11.0]


def m_mirror_liner(env, lf, pos):  # -y liner gap 8.0..10.0 -> 8.0..9.5
    for p in _parts(env, "IgliCoating-6"):
        p["y_range_B"] = [-10.0, -9.5]


def m_mirror_midarm_bore_shift(env, lf, pos):
    for s in _segs(env, "PlateMidarmV2_M-1"):
        if s["type"] == "circle" and math.dist(s["c"], REAR_PIN) < 0.05:
            s["c"][1] += 0.3


def m_mirror_lever_longer(env, lf, pos):  # only the -y lever plate 1 mm further forward
    for s in _segs(env, "PlateArm_ M-1"):
        _move(s, dx=1.0)


def m_rear_pin_stow_moved(env, lf, pos):  # the saved rear pin 0.2 mm forward in both files (bores and slots follow in neither)
    env["linkage"]["validation_vs_saved_assembly"]["cad_slider_pin_B"][0] += 0.2
    pos["load_saved_pose"]["rear_pin_B_xz"][0] += 0.2


# ---- CORE-09: edits of the CAD-02 snapshot and the CAD-01 pack ----
TWIN_STRING = {"parts": (5.352, 2.251, 115.1877, 43.7052), "kink": (-182.143, 5.352), "z": 25.51, "cam": (-67.3434, 14.9175)}


def _asb_string_set(X, parts=None, kink=None, z=None, cam=None, stated_delta=0.0):
    """Write a Load primary string into the CAD-02 copy, consistently in path_per_half, the sketch segment list and the stated sum."""
    pr = X["asb"]["strings"]["Load"]["primary"]
    path, sk = pr["path_per_half"], pr["sketch"]["Sketch2"]
    roles = {"straight from the centreline": 0, "kink arc": 1, "span to the cam": 2, "wrap on the cam": 3}
    old = {}
    for seg in path:
        for start, i in roles.items():
            if seg["part"].startswith(start):
                old[i] = seg
    if parts is not None:
        for i, seg in old.items():
            prev = round(seg["length"], 4)
            seg["length"] = parts[i]
            for coll in (sk["lines"], sk["spline_lengths"], sk["arcs"]):
                for e in coll:
                    if not e["construction"] and round(e["length"], 4) == prev:
                        e["length"] = parts[i]
        pr["length_mm"]["handoff_convention_per_half"]["value"] = round(sum(parts), 4) + stated_delta
    if kink is not None or z is not None:
        c = old[1]["c_B"]
        old[1]["c_B"] = [kink[0] if kink else c[0], kink[1] if kink else c[1], z if z is not None else c[2]]
    if cam is not None:
        old[2]["to_B"] = [cam[0], cam[1], old[2]["to_B"][2]]


@_x
def m_clean_asb(X):
    """The clean CAD-02 copy: the two asymmetries removed as m_symmetric does in the envelope, the nut and sear given the twin's
    materials and the Load primary string set to the twin's own (so that the deliberate red rows are green on this copy only)."""
    a = X["asb"]
    cp = a["strings"]["anchors"]["secondary"]["cable_posts"]
    cp["CableKnob-2"]["axis_B_xy"] = [cp["CableKnob-1"]["axis_B_xy"][0], -cp["CableKnob-1"]["axis_B_xy"][1]]
    a["y_extents"]["PlateMidarmV2_M-1"]["y_levels"] = [round(v - 1.0, 4) for v in a["y_extents"]["PlateMidarmV2_M-1"]["y_levels"]]
    a["materials"]["assigned"]["NutV2"]["material"] = "7075-T6 (SN)"
    a["materials"]["assigned"]["Sear"]["material"] = "4140 steel"
    X["mass"]["components"]["A. Slider-1/NutV2-1"]["material"] = "7075-T6 (SN)"
    X["mass"]["components"]["A. Slider-1/Sear-1"]["material"] = "4140 steel"
    _asb_string_set(X, TWIN_STRING["parts"], TWIN_STRING["kink"], TWIN_STRING["z"], TWIN_STRING["cam"])


@_x
def m_asb_slider_inner_3(X):
    e = X["asb"]["y_extents"]["4.3x0_Oblong_Slider_rear_pin_+y"]
    e["y"][0], e["inner_end_y"] = 3.0, 3.0


@_x
def m_asb_slider_outer_15(X):
    ye = X["asb"]["y_extents"]
    for k in ("2x2_Oblong_Slider_front_pin_+y", "2x2_Oblong_Slider_rear_pin_+y"):
        ye[k]["y"][1], ye[k]["outer_end_y"] = 15.0, 15.0


@_x
def m_asb_one_2x2_moved(X):
    e = X["asb"]["y_extents"]["2x2_Oblong_Slider_front_pin_+y"]
    e["y"], e["outer_end_y"] = [11.0, 15.0], 15.0


@_x
def m_asb_carriage_plate_moved(X):
    X["asb"]["y_extents"]["PlateSliderV3-4"]["y"] = [8.3, 10.2]


@_x
def m_asb_mirror_slider(X):
    X["asb"]["y_extents"]["mirror_side_from_boxes"]["4.3x0 Oblong Slider-3"] = [-7.5, -3.5]


@_x
def m_asb_midarm_levels(X):
    X["asb"]["y_extents"]["PlateMidarmV2-2"]["y_levels"] = [0.5, 3.2, 6.0, 6.95]


@_x
def m_asb_seat_moved(X):
    ch = X["asb"]["string_seat"]["seat_channel_C"]
    ch["axis_from"][0] += 0.1
    ch["axis_to"][0] += 0.1


@_x
def m_asb_armspacer_moved(X):
    X["asb"]["lever_grip"]["armspacer_radius_range_mm"] = [220.0, 235.0]


@_x
def m_asb_nut_6061(X):
    X["asb"]["materials"]["assigned"]["NutV2"]["material"] = "6061-T6 (SS)"


@_x
def m_asb_sear_7075(X):
    X["asb"]["materials"]["assigned"]["Sear"]["material"] = "7075-T6 (SN)"


@_x
def m_asb_limb_22(X):
    X["asb"]["limb"]["width_mm"]["value"] = 22.0


@_x
def m_asb_limb_card_45(X):
    X["asb"]["limb"]["material_card"]["EX_GPa"] = 45.0


@_x
def m_asb_string_z(X):
    _asb_string_set(X, z=25.0)


@_x
def m_asb_string_span_longer(X):
    parts = list(TWIN_STRING["parts"])
    parts[2] = 116.1877
    _asb_string_set(X, parts=tuple(parts))


@_x
def m_asb_string_inconsistent(X):
    _asb_string_set(X, parts=TWIN_STRING["parts"], stated_delta=0.5)


@_x
def m_asb_post_moved(X):
    X["asb"]["strings"]["anchors"]["secondary"]["cable_posts"]["CableKnob-1"]["axis_B_xy"][1] += 0.5


def _rear_lines(X):
    """The rear-pin path line (z 6) of both PinPaths sketches in the CAD-02 snapshot copy."""
    sk = X["asb"]["pin_paths"]["as_drawn"]["sketches"]
    return [ln for name in ("PinPaths-SliderBody_SlotMaster", "PinPathsLocal") for ln in sk[name]["lines"] if ln["p0_B"][2] == 6.0]


@_x
def m_asb_rear_stop_moved(X):
    """A CAD pass that moves the rear stop 1 mm forward: both sketches and the slot-derived value (audit CORE-09.1 finding 1)."""
    for ln in _rear_lines(X):
        ln["p0_B"][0] += 1.0
    X["asb"]["pin_paths"]["rear"]["x_from"] += 1.0


@_x
def m_asb_rear_stop_sketch_only(X):
    """Only the master sketch line moves: the slot-derived value and the second sketch no longer agree with it."""
    _rear_lines(X)[0]["p0_B"][0] += 1.0


@_x
def m_asb_rear_line_gone(X):
    sk = X["asb"]["pin_paths"]["as_drawn"]["sketches"]["PinPaths-SliderBody_SlotMaster"]
    sk["lines"] = [ln for ln in sk["lines"] if ln["p0_B"][2] != 6.0]


@_x
def m_asb_nut_pivot(X):
    X["asb"]["nut_pivot"]["value_B"][1] = 16.5


@_x
def m_asb_blade_short(X):
    X["asb"]["trigger_finger"]["front_edge"]["radius_from_pivot_range_mm"] = [12.539, 30.0]


@_x
def m_asb_gone(X):
    X["asb"] = {"version": "x"}


@_x
def m_pack_slider_moved(X):
    X["tr"]["components"]["A. Slider-1/4.3x0 Oblong Slider-2"]["Load"]["T_mm"][1] += 0.2


@_x
def m_pack_plate_moved(X):
    X["tr"]["components"]["A. Slider-1/PlateSliderV3-4"]["Load"]["T_mm"][1] += 0.3


@_x
def m_pack_slider_mesh_swapped(X):
    X["tr"]["components"]["A. Slider-1/4.3x0 Oblong Slider-2"]["mesh"] = "meshes/2x2_Oblong_Slider__Default.stl"


@_x
def m_pack_limb_narrow(X):
    """The limb mesh scaled to 22 mm along its width axis, as a CAD pass that narrowed the strip would export it."""
    import numpy as np
    name = "25mm_Limb__Default.stl"
    b = bytearray((PACK_SRC / "meshes" / name).read_bytes())
    n = int.from_bytes(b[80:84], "little")
    dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    tri = np.frombuffer(bytes(b), dtype=dt, count=n, offset=84).copy()
    tri["v"][:, :, 2] *= 22.0 / 25.0  # part z is the axis mapped onto B z (the width)
    X["stl"][name] = bytes(b[:84]) + tri.tobytes()


@_x
def m_pack_nut_material(X):
    X["mass"]["components"]["A. Slider-1/NutV2-1"]["material"] = "6061-T6 (SS)"


# (reader exercised, edit, row that must report it, its status, the CAD value it must show or None)
CASES = [
    ("_read_dims", m_crank_dim, "lever.crank_radius_mm", "drift", 87.0),
    ("_read_pivots", m_lever_pivot, "lever.pivot_B", "drift", (-229.8867, 7.0)),
    # Rework CORE-09.1 finding 1: the rear stop is read from the PinPaths sketch (CAD-02). The quoted value the envelope export
    # echoes is now the right-hand side of a cross-check, so the same edit is reported there (and on alpha at the rear stop).
    ("_read_linkage", m_rear_stop, "cad_crosscheck:doc:rear_stop_x", "drift", -182.0),
    ("_read_linkage", m_rear_stop, "derived:alpha_rear_stop", "drift", None),
    ("_read_asb_pin_paths", m_asb_rear_stop_moved, "carriage.rear_stop_x_B", "drift", -182.5197),
    ("_read_asb_pin_paths", m_asb_rear_stop_moved, "cad_crosscheck:doc:rear_stop_x", "drift", -183.52),
    ("_read_asb_pin_paths", m_asb_rear_stop_sketch_only, "cad_crosscheck:asb:rear_stop_x_slot", "drift", -183.5197),
    ("_read_asb_pin_paths", m_asb_rear_stop_sketch_only, "cad_crosscheck:asb:rear_stop_x_local", "drift", -183.5197),
    ("_read_asb_pin_paths", m_asb_rear_line_gone, "carriage.rear_stop_x_B", "unread", None),
    ("_read_positions", m_cad00_crank, "cad_crosscheck:crank_R", "drift", 86.5),
    ("_read_positions", m_front_pin_moved, "carriage.dx", "drift", 20.5114),
    ("_read_front_pin_path", m_front_pin_moved, "stow.arc_deg", "drift", None),
    ("_read_front_pin_path", m_front_pin_moved, "cad_crosscheck:front_curve_R", "drift", None),
    ("_read_plate_levels", m_out_plate, "plates_sliders.out_inner_y_mm", "drift", 11.0),
    ("_read_rear_slot", m_rear_slot_wider, "plates_sliders.slot_width_mm", "drift", 4.4),
    ("_read_rear_slot", m_rear_slot_higher, "carriage.zR", "drift", 7.0),
    ("_read_rear_slot", m_rear_slot_arcs_only, "plates_sliders.slot_width_mm", "unread", None),
    ("_read_rear_slot", m_rear_slot_gone, "carriage.zR", "unread", None),
    ("_read_front_slot", m_front_slot_higher, "carriage.zF", "drift", 18.0),
    ("_read_front_slot", m_front_curve_R18, "stow.Rc_mm", "drift", 18.0),
    ("_read_front_slot", m_front_curve_outer, "derived:front_curve_outer_wall_R", "drift", 19.5),
    ("_read_liners", m_liner_gap, "derived:plate_y_band_in_liner_gap", "drift", (8.5, 9.5)),
    ("_read_liners", m_liner_missing, "derived:plate_y_band_in_liner_gap", "unread", None),
    ("_read_midarm", m_midarm_bore_shift, "carriage.qz", "drift", 1.5),
    ("_read_midarm", m_midarm_thicker, "plates_sliders.t_midarm_mm", "drift", 3.0),
    ("_read_crank_pin", m_dowel, "derived:crank_pin_dowel_d", "drift", 3.5),
    ("_read_crank_pin", m_crank_bore, "derived:crank_pin_bore_d", "drift", 4.0),
    ("_read_crank_pin", m_dowel_missing, "derived:crank_pin_dowel_d", "unread", None),
    ("_read_lever", m_lever_longer, "stow.cad_lever_tip_x_B", "drift", -2.042),
    ("_read_posts", m_post, "limbs_strings.secondary_post_B", "drift", (-188.187, 28.1769)),
    ("_read_nut", m_nut_thicker, "latch.nut_thickness_mm", "drift", 7.0),
    ("_read_nut", m_nut_groove, "latch.bolt_groove_width_mm", "drift", 4.0),
    ("_read_nut", m_nut_extra_face, "latch.bolt_groove_width_mm", "unread", None),
    ("_read_crank_margin", m_crank_dim, "derived:crank_margin_stow", "drift", 1.691),
    ("_read_crank_margin", m_rear_pin_stow_moved, "cad_crosscheck:crank_margin_stow", "drift", 1.09),
    ("_read_plate_levels", m_mirror_out_plate_y, "cad_crosscheck:mirror:body_plates_y", "drift", (3.5, 7.5, 11.0, 13.0)),
    ("_read_liners", m_mirror_liner, "cad_crosscheck:mirror:carriage_gap", "drift", (8.0, 9.5)),
    ("_read_midarm", m_mirror_midarm_bore_shift, "cad_crosscheck:mirror:midarm_attach_offset", "drift", (0.0, 0.3)),
    ("_read_lever_mirror", m_mirror_lever_longer, "cad_crosscheck:mirror:lever_reach_tip", "drift", None),
    # ---- audit CORE-01.2 ----
    ("_read_closer_rod", m_closer_rod_moved, "carriage.closer_rod_C", "drift", (6.3225, 11.0)),
    ("_read_closer_rod", m_closer_rod_suppressed, "carriage.has_closer_rod", "drift", False),
    ("_read_closer_rod", m_closer_rod_deleted, "carriage.has_closer_rod", "drift", False),
    ("_read_closer_rod", m_closer_rod_deleted, "carriage.closer_rod_C", "unread", None),
    ("_read_closer_rod", m_closer_rod_one_left, "carriage.has_closer_rod", "unread", None),
    ("_read_limbs", m_limb_removed, "derived:limbs_per_cam_neg", "drift", 1),
    ("_read_limbs", m_limb_suppressed, "limbs_strings.limbs_per_cam", "drift", 1),
    ("_read_carriage_plate", m_carriage_plate_shifted, "derived:carriage_plate_top_y", "drift", 10.4),
    ("_read_carriage_pins", m_carriage_pin_part_thicker, "plates_sliders.dowel_d_mm", "drift", 3.5),
    ("_read_carriage_pins", m_carriage_pin_part_thicker, "derived:front_pin_dowel_d", "drift", 3.5),
    ("_read_carriage_pins", m_rear_pin_other_part, "plates_sliders.dowel_d_mm", "unread", None),
    ("_read_carriage_pins", m_front_pin_gone, "derived:front_pin_dowel_d", "unread", None),
    ("_read_midarm", m_midarm_bore_small, "derived:rear_pin_fits_midarm_bore", "drift", 2.8),
    ("_read_slot_plates", m_out_front_slot_higher, "cad_crosscheck:slots:SliderBody_OutPlateV2-1", "drift", None),
    ("_read_slot_plates", m_out_rear_slot_wider, "cad_crosscheck:slots:SliderBody_OutPlateV2-1", "drift", None),
    ("_read_slot_plates", m_out_curve_R18, "cad_crosscheck:slots:SliderBody_OutPlateV2-1", "drift", None),
    ("_read_slot_plates", m_mirror_mid_rear_slot_higher, "cad_crosscheck:slots:MirrorSliderBody_MidPlateV2-2", "drift", None),
    ("_read_slot_plates", m_mirror_out_slot_gone, "cad_crosscheck:slots:MirrorSliderBody_OutPlateV2-2", "unread", None),
    ("_read_rear_slot", m_rear_slot_shorter, "derived:rear_stop_within_rear_slot", "drift", -180.0),
    ("_read_rear_slot", m_rear_slot_4_microns, "plates_sliders.slot_width_mm", "drift", 4.204),
    ("_read_front_slot", m_outer_wall_small, "derived:front_curve_outer_wall_R", "drift", 19.157),
    ("_read_front_slot", m_inner_wall_5_microns, "stow.Rc_mm", "drift", 17.005),
    # ---- CORE-09: CAD-02 as-built snapshot, every field it gives ----
    ("_read_asb_y_extents", m_asb_slider_inner_3, "plates_sliders.mid_bore_inner_y_mm", "drift", 3.0),
    ("_read_asb_y_extents", m_asb_slider_inner_3, "cad_crosscheck:pack:slider_y", "drift", None),
    ("_read_asb_y_extents", m_asb_slider_outer_15, "plates_sliders.out_bore_outer_y_mm", "drift", 15.0),
    ("_read_asb_y_extents", m_asb_one_2x2_moved, "plates_sliders.out_bore_outer_y_mm", "unread", None),
    ("_read_asb_y_extents", m_asb_carriage_plate_moved, "plates_sliders.plate_y_band", "drift", (8.3, 10.2)),
    ("_read_asb_y_extents", m_asb_mirror_slider, "cad_crosscheck:mirror:slider_y", "drift", None),
    ("_read_asb_y_extents", m_asb_mirror_slider, "derived:slider_ends_neg_y", "drift", (14.5, 3.5)),
    ("_read_asb_y_extents", m_asb_midarm_levels, "cad_crosscheck:asb:midarm_levels", "drift", None),
    ("_read_asb_string_seat", m_asb_seat_moved, "derived:string_seat_on_channel_axis", "drift", None),
    ("_read_asb_grip", m_asb_armspacer_moved, "derived:grip_radius_on_armspacer", "drift", (220.0, 235.0)),
    ("_read_asb_materials", m_asb_nut_6061, "latch.nut_material_name", "drift", None),
    ("_read_asb_materials", m_asb_sear_7075, "latch.sear_material_name", "drift", None),
    ("_read_asb_limb", m_asb_limb_22, "limbs_strings.limb_width_mm", "drift", 22.0),
    ("_read_asb_limb", m_asb_limb_card_45, "limbs_strings.E_GPa", "drift", 45.0),
    ("_read_asb_strings", m_asb_string_z, "derived:string_primary_z", "drift", 25.0),
    ("_read_asb_strings", m_asb_string_span_longer, "derived:string_primary_half", "drift", 167.4959),
    ("_read_asb_strings", m_asb_string_inconsistent, "derived:string_primary_half", "unread", None),
    ("_read_asb_posts", m_asb_post_moved, "cad_crosscheck:asb:post_pos", "drift", None),
    ("_read_asb_posts", m_asb_post_moved, "cad_crosscheck:asb:post_loop_on_knob", "drift", None),
    ("_read_asb_nut_pivot", m_asb_nut_pivot, "cad_crosscheck:asb:nut_pivot", "drift", None),
    ("_read_asb_trigger_blade", m_asb_blade_short, "derived:trigger_finger_on_blade", "drift", (12.539, 30.0)),
    ("_read_asb_y_extents", m_asb_gone, "plates_sliders.mid_bore_inner_y_mm", "unread", None),
    # ---- CORE-09: CAD-01 pack ----
    ("_read_pack_y", m_pack_slider_moved, "cad_crosscheck:pack:slider_y", "drift", None),
    ("_read_pack_y", m_pack_plate_moved, "cad_crosscheck:pack:carriage_plate_band", "drift", None),
    ("_read_pack_sections", m_pack_slider_mesh_swapped, "plates_sliders.slider_across_flats_mm", "drift", 6.0),
    ("_read_pack_sections", m_pack_limb_narrow, "cad_crosscheck:pack:limb_width", "drift", None),
    ("_read_pack_materials", m_pack_nut_material, "cad_crosscheck:pack:nut_material", "drift", None),
]


def _fails(rows):
    return {f for f, r in rows.items() if r.status in ("drift", "unread")}


def _mutated_rows(tmp_path, *edits):
    """Edits run on copies of every CAD input (snapshots and pack). With m_symmetric the copy is also made clean in the CAD-02
    snapshot and the pack (m_clean_asb): known asymmetries removed, the twin's nut/sear materials and string written in, so that
    only the edit under test is red."""
    env, lf, pos = _load()
    tr, mass, stl = _load_pack()
    X = {"env": env, "lf": lf, "pos": pos, "asb": _load_asb(), "tr": tr, "mass": mass, "stl": stl}
    if m_symmetric in edits:
        m_clean_asb(X)
    for e in edits:
        if getattr(e, "ext", False):
            e(X)
        else:
            e(env, lf, pos)
    sdir = _write(tmp_path / "s" if (tmp_path / "s").mkdir() is None else None, env, lf, pos, X["asb"])
    edir = _pack_copy(tmp_path / "e", X["tr"], X["mass"], X["stl"])
    return sdir, {r.field: r for r in compare(load_preset(AS_BUILT), read_cad(sdir, edir), load_snapshot())}


def test_every_reader_has_a_mutation_case():
    assert {fn.__name__ for _, fn in _READERS} == {c[0] for c in CASES}


def test_cli_zero_on_a_clean_symmetric_cad(tmp_path, capsys):
    """Exit 0 path, through the real readers: the CAD copy with its two known asymmetries removed and the deliberate red rows
    (string-holding materials, Load string) set to the twin's values in the copy."""
    sdir, rows = _mutated_rows(tmp_path, m_symmetric)
    assert not _fails(rows), _fails(rows)
    ex = ["--exports-dir", str(sdir.parent / "e")]
    assert drift_cli(["--snapshot-dir", str(sdir), *ex, "--preset", AS_BUILT, "--quiet"]) == 0
    assert "no unexplained drift" in capsys.readouterr().out
    assert drift_cli(["--snapshot-dir", str(sdir), *ex, "--preset", AS_BUILT, "--quiet", "--strict"]) == 1  # pending remain


@pytest.mark.parametrize("case", CASES, ids=[f"{c[0]}:{c[1].__name__}->{c[2]}" for c in CASES])
def test_reader_reports_a_cad_change(tmp_path, case):
    """On an otherwise clean CAD, the edit must turn the named row red with the CAD's new value. Never silent."""
    _reader_name, edit, field, status, cad = case
    _sdir, rows = _mutated_rows(tmp_path, m_symmetric, edit)
    r = rows[field]
    assert r.status == status, (field, r.status, r.twin, r.cad, r.source)
    if cad is not None:
        if isinstance(cad, tuple):
            assert all(abs(a - b) < 2e-3 for a, b in zip(r.cad, cad)), r.cad
        else:
            assert abs(r.cad - cad) < 2e-3, r.cad
    if status == "drift" and getattr(edit, "ext", False):
        assert ASBUILT_FILE in r.source or PACK_DIR in r.source, r.source  # the row names the source key it read
    if status == "unread":
        assert "reader _read" in r.source and r.cad is None  # says which reader failed and why


def test_cli_fails_and_names_the_field_when_the_cad_moves(tmp_path, capsys):
    """Audit CORE-01.1 finding 1: stow curve R17 -> R18 on an otherwise clean CAD gave exit 0."""
    sdir, _ = _mutated_rows(tmp_path, m_symmetric, m_front_curve_R18)
    out_json = tmp_path / "out" / "drift.json"
    assert drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(sdir.parent / "e"), "--preset", AS_BUILT, "--quiet",
                      "--json", str(out_json)]) == 1
    out = capsys.readouterr().out
    assert "[DRIFT    ] stow.Rc_mm" in out and "CAD 18" in out
    assert json.loads(out_json.read_text(encoding="utf-8"))["presets"][AS_BUILT]["counts"]["drift"] >= 1


def test_cli_reports_unreadable_cad_without_a_traceback(tmp_path, capsys):
    """Audit CORE-01.1 finding 2: a changed snapshot must give rows and exit 1, not an IndexError."""
    sdir, _ = _mutated_rows(tmp_path, m_symmetric, m_rear_slot_gone, m_dowel_missing, m_nut_extra_face, m_liner_missing)
    assert drift_cli(["--snapshot-dir", str(sdir), "--exports-dir", str(sdir.parent / "e"), "--preset", AS_BUILT, "--quiet"]) == 1
    out = capsys.readouterr().out
    for field in ("carriage.zR", "plates_sliders.slot_width_mm", "derived:crank_pin_dowel_d", "latch.bolt_groove_width_mm"):
        assert f"[UNREAD   ] {field}" in out, field
    assert "unread CAD value" in out


def test_missing_positions_file_is_a_failure_not_a_skip(tmp_path, capsys):
    env, lf, _pos = _load()
    m_symmetric(env, lf, None)
    sdir = _write(tmp_path, env, lf, None)
    rows = {r.field: r for r in compare(load_preset(AS_BUILT), read_cad(sdir), load_snapshot())}
    for field in ("carriage.dx", "carriage.zF", "stow.Rc_mm", "stow.arc_deg", "derived:crank_pin_stow_B", "cad_crosscheck:crank_R"):
        assert rows[field].status == "unread", (field, rows[field].status)
    assert drift_cli(["--snapshot-dir", str(sdir), "--preset", "asbuilt_2026_11_30", "--quiet"]) == 1


def test_unparsable_snapshot_is_exit_2(tmp_path, capsys):
    sdir = _known_copy(tmp_path)
    (sdir / LATCH_FACES_FILE).write_text("{not json", encoding="utf-8")
    assert drift_cli(["--snapshot-dir", str(sdir), "--quiet"]) == 2
    assert "error" in capsys.readouterr().out


def test_a_cad_field_without_its_reading_is_unread_never_pending(readings):
    """Any reading a Cad field needs, when absent, fails the run (it used to be `pending`, i.e. exit 0)."""
    design, cad = load_preset("asbuilt_2026_11_30"), load_snapshot()
    for path, spec in FIELD_MAP.items():
        if not isinstance(spec, Cad):
            continue
        r2 = copy.deepcopy(readings)
        del r2[spec.keys[0]]
        row = {r.field: r for r in compare(design, r2, cad)}[path]
        assert row.status == "unread", (path, row.status)


def test_grip_radius_is_not_presented_as_a_cad_value(readings):
    """Audit CORE-01.1 finding 4: the CAD defines no grip point. Pending, with the lever reach as an upper bound only."""
    rows = _rows("asbuilt_2026_11_30", readings)
    assert rows["lever.grip_radius_mm"].status == "pending"
    assert rows["derived:grip_radius_within_lever_reach"].status == "match"
    # CORE-09: CAD-02's ArmSpacer centroid (216.77) is shown beside it, still pending (the choice is an assumption), and bounded
    new = _rows(AS_BUILT, readings)
    assert new["lever.grip_radius_mm"].status == "pending" and abs(new["lever.grip_radius_mm"].cad - 216.7747) < 1e-4
    assert new["derived:grip_radius_on_armspacer"].status == "match"
    assert _rows("frozen_2026_11_29", readings)["derived:grip_radius_on_armspacer"].status == "drift"  # 228.96 is off the ArmSpacer
    # the 2026-11-29 grip point is beyond the lever as built
    assert _rows("frozen_2026_11_29", readings)["derived:grip_radius_within_lever_reach"].status == "drift"
    assert "Assumed, not read from the CAD: grip radius" in load_preset("asbuilt_2026_11_30").description


def test_cad_materials_are_red_not_explained(readings):
    """Audit CORE-01.1 finding 5, then CORE-09: the CAD's 6061-T6 on NutV2 and Sear is now read; the rows are drift, never
    explained or diagnosed away, on every preset, until TRIG-09/10 set the material and CAD-05 assigns it."""
    for preset in ("frozen_2026_11_29", "asbuilt_2026_11_30", AS_BUILT):
        rows = _rows(preset, readings)
        for f, twin in (("latch.nut_material_name", "7075-T6"), ("latch.sear_material_name", "4140 steel")):
            assert (rows[f].status, rows[f].twin, rows[f].cad) == ("drift", twin, "6061-T6"), rows[f]
            assert "materials.assigned" in rows[f].source
    assert not [e for e in EXPLAINED if "material" in e.field] and not [g for g in DIAGNOSED if "material" in g.field]


def test_only_the_edited_plate_or_pin_is_blamed(tmp_path):
    """Audit CORE-01.2 findings 2 and 3: a change on one plate or one pin must not be reported on another."""
    _sdir, rows = _mutated_rows(tmp_path, m_symmetric, m_out_curve_R18)
    assert _fails(rows) == {"cad_crosscheck:slots:SliderBody_OutPlateV2-1"}, _fails(rows)
    assert rows["stow.Rc_mm"].status == "match"  # the +y mid plate, which the field row reads, did not change
    r = rows["cad_crosscheck:slots:SliderBody_OutPlateV2-1"]
    assert r.delta[8] == -1.0 and all(v == 0 for i, v in enumerate(r.delta) if i != 8), r.delta  # inner wall R only


def test_crank_pin_change_is_not_blamed_on_the_carriage_pins(tmp_path):
    _sdir, rows = _mutated_rows(tmp_path, m_symmetric, m_dowel)
    assert rows["plates_sliders.dowel_d_mm"].status == "match" and rows["derived:front_pin_dowel_d"].status == "match"
    assert _fails(rows) == {"derived:crank_pin_dowel_d"}, _fails(rows)
    # and the source of the field row says which component it is and where the diameter was read
    src = rows["plates_sliders.dowel_d_mm"].source
    assert "A. Slider-1/3x33 Dowel-2" in src and "rear pin axis" in src and "same part file and configuration" in src


def test_closer_rod_comes_from_the_cad_components(readings):
    """Audit CORE-01.2 finding 1: C(5.32, 11) and True were typed constants."""
    rows = _rows("asbuilt_2026_11_30", readings)
    for f in ("carriage.closer_rod_C", "carriage.has_closer_rod", "limbs_strings.limbs_per_cam"):
        assert rows[f].kind == "snapshot" and "components" in rows[f].source, rows[f]
    assert all(abs(a - b) < 1e-3 for a, b in zip(rows["carriage.closer_rod_C"].cad, (5.3225, 11.0)))


def test_rear_stop_is_read_from_the_pinpaths_sketch_and_bounded_by_the_slot(readings):
    """Audit CORE-01.2 finding 4, then audit CORE-09.1 finding 1: CAD-02's merged snapshot reads the PinPaths sketch, so the row is a
    snapshot read (it was a quoted value, kind document, until then) and the quoted -183.52 is a cross-check."""
    rows = _rows("asbuilt_2026_11_30", readings)
    r = rows["carriage.rear_stop_x_B"]
    assert r.status == "match" and r.kind == "snapshot" and abs(r.cad - (-183.5197)) < 1e-6
    assert ASBUILT_FILE in r.source and "PinPaths-SliderBody_SlotMaster" in r.source and "No snapshot re-reads" not in r.source
    x = rows["cad_crosscheck:doc:rear_stop_x"]
    assert x.status == "match" and (x.twin, x.cad) == (-183.5197, -183.52)
    for f in ("cad_crosscheck:asb:rear_stop_x_slot", "cad_crosscheck:asb:rear_stop_x_local", "cad_crosscheck:asb:rear_path_z"):
        assert rows[f].status == "match", rows[f]
    # a twin rear stop 0.02 mm away from the sketch line is seen
    assert _rows("asbuilt_2026_11_30", readings, **{"carriage.rear_stop_x_B": -183.54})["carriage.rear_stop_x_B"].status == "drift"
    for rd in readings.values():
        assert "No snapshot re-reads" not in rd.source, rd.key
    b = rows["derived:rear_stop_within_rear_slot"]
    assert b.status == "match" and b.kind == "snapshot" and abs(b.cad - (-184.9697)) < 1e-3
    # a twin rear stop behind the end of the CAD slot is reported
    assert _rows("asbuilt_2026_11_30", readings, **{"carriage.rear_stop_x_B": -185.5})["derived:rear_stop_within_rear_slot"].status == "drift"


def test_size_rows_see_a_few_micrometres(readings):
    """Audit CORE-01.2 finding 5: the 0.05 mm wall clearance must not hide inside the tolerance."""
    for field, override in (("derived:front_curve_outer_wall_R", {"plates_sliders.slot_wall_clearance_mm": 0.041}),
                            ("plates_sliders.slot_width_mm", {"plates_sliders.slot_width_mm": 4.195}),
                            ("stow.Rc_mm", {"stow.Rc_mm": 17.004}),
                            ("plates_sliders.dowel_d_mm", {"plates_sliders.dowel_d_mm": 2.995})):
        assert _rows("asbuilt_2026_11_30", readings, **override)[field].status == "drift", field


def test_nock_tang_must_enter_the_cad_groove(readings):
    assert _rows("asbuilt_2026_11_30", readings)["derived:nock_tang_fits_groove"].status == "match"
    assert _rows("frozen_2026_11_29", readings)["derived:nock_tang_fits_groove"].status == "drift"  # 6.0 tang, 3.0 CAD groove


def test_quoted_matches_are_tagged_in_the_cli(tmp_path, capsys):
    sdir = _known_copy(tmp_path)
    drift_cli(["--snapshot-dir", str(sdir), "--preset", "asbuilt_2026_11_30"])
    out = capsys.readouterr().out
    assert "[MATCH-DOC] plates_sliders.slider_flat_mm" in out and "[MATCH-DOC] carriage.hx" in out
    assert "[MATCH    ] carriage.rear_stop_x_B" in out  # read from the CAD-02 snapshot since rework CORE-09.1 finding 1
    assert "[MATCH    ] carriage.closer_rod_C" in out and "[MATCH    ] plates_sliders.dowel_d_mm" in out
    assert "match rows are MATCH-DOC" in out


# --------------------------------------------------------------------------------------
# CORE-09: CAD-02 as-built snapshot and CAD-01 pack
# --------------------------------------------------------------------------------------

def test_each_cad02_edit_is_blamed_on_its_own_rows_only(tmp_path):
    """On the clean copy, a CAD-02 or pack edit turns red exactly the rows that read it."""
    for edit, expect in ((m_asb_slider_outer_15, {"plates_sliders.out_bore_outer_y_mm", "cad_crosscheck:pack:slider_y",
                                                  "cad_crosscheck:mirror:slider_y"}),
                         (m_asb_nut_6061, {"latch.nut_material_name", "cad_crosscheck:pack:nut_material"}),
                         (m_asb_seat_moved, {"derived:string_seat_on_channel_axis"}),
                         (m_asb_rear_stop_moved, {"carriage.rear_stop_x_B", "cad_crosscheck:doc:rear_stop_x"}),
                         (m_pack_plate_moved, {"cad_crosscheck:pack:carriage_plate_band"})):
        sub = tmp_path / edit.__name__
        sub.mkdir()
        _sdir, rows = _mutated_rows(sub, m_symmetric, edit)
        assert _fails(rows) == expect, (edit.__name__, _fails(rows))


def test_missing_pack_is_unread_not_skipped(tmp_path):
    rows = {r.field: r for r in compare(load_preset(AS_BUILT), read_cad(SNAPSHOTS_DIR, tmp_path), load_snapshot())}
    for f in ("plates_sliders.slider_across_flats_mm", "cad_crosscheck:pack:slider_y", "cad_crosscheck:pack:nut_material"):
        assert rows[f].status == "unread" and "_read_pack" in rows[f].source, rows[f]


def test_strings_are_compared_on_the_sketch_not_the_body_figures(readings):
    """SUP 2026-12-01 02:00 (1): handoff convention, CAD today against the twin's zero, drift and not explained."""
    rows = _rows(AS_BUILT, readings)
    half, parts = rows["derived:string_primary_half"], rows["derived:string_primary_parts"]
    assert half.status == "drift" and abs(half.cad - 164.81) < 1e-3 and abs(half.twin - 166.4959) < 1e-3
    assert parts.cad == (3.5236, 2.2273, 115.8625, 43.1967)
    assert abs(parts.twin[0] - 5.352) < 1e-9 and abs(parts.twin[2] - 115.1877) < 1e-3 and abs(parts.twin[3] - 43.7052) < 1e-3
    assert rows["derived:string_primary_kink_centre"].cad == (-182.1434, 3.5236)
    assert (rows["derived:string_primary_z"].twin, rows["derived:string_primary_z"].cad) == (25.51, 25.3888)
    for f in KNOWN_RED:
        assert rows[f].status == "drift" and "Cause named" not in rows[f].note
    for r in rows.values():
        assert not (isinstance(r.cad, float) and (460.0 <= r.cad <= 461.3 or 288.0 <= r.cad <= 289.3)), r  # body figures not used


def test_explained_and_diagnosed_entries_quote_cad02(readings):
    rows = _rows(AS_BUILT, readings)
    nut = rows["latch.nut_pivot_B"]
    assert nut.status == "explained" and "TRIG-14" in nut.note and "R 6.750" in nut.note and "R 5.4652" in nut.note
    assert "coaxial at B(-185.9867, 16.0)" in nut.note and "same outline, wrong pivot" not in nut.note
    assert "ripped" in rows["limbs_strings.limb_width_mm"].note
    for f, quote in (("derived:midarm_neg_band_y", "Distance1 = 0.55"), ("derived:secondary_post_neg_B", "HandleMiddle")):
        assert rows[f].status == "drift" and "Cause named, still red" in rows[f].note and quote in rows[f].note, rows[f]
    # a diagnosis pins both values: if the CAD side moves, the quote is no longer attached
    r2 = copy.deepcopy(readings)
    r2["post_neg"].value = (-188.187, -28.0)
    assert "Cause named" not in _rows(AS_BUILT, r2)["derived:secondary_post_neg_B"].note


def test_pending_fields_carry_cad02_reasons(readings):
    rows = _rows(AS_BUILT, readings)
    for f in ("latch.nut_th_min_deg", "latch.nut_th_max_deg"):
        assert rows[f].status == "pending" and rows[f].note.startswith("not in the CAD: no stop feature"), rows[f]
    tf = rows["latch.trigger_finger_radius_mm"]
    assert tf.status == "pending" and tf.note.startswith("partial") and tf.cad == (12.539, 45.916)
    assert "17.86" not in tf.note and "23.61" not in tf.note  # the upper lobe, not the blade (SUP 2026-12-01 02:00 (2))
    assert rows["derived:trigger_finger_on_blade"].status == "match"
    assert {f for f, r in rows.items() if r.status == "pending"} == {
        "latch.nut_th_min_deg", "latch.nut_th_max_deg", "latch.trigger_finger_radius_mm", "latch.nut_sear_contact_radius_mm",
        "lever.grip_radius_mm"}


def test_no_reason_string_says_no_source_gives_a_value_cad02_gives():
    """Request CORE-1796084709: reason strings that said 'no source gives' are corrected."""
    for path, spec in FIELD_MAP.items():
        text = getattr(spec, "reason", "") + getattr(spec, "note", "")
        assert "no source gives" not in text and "no snapshot exports" not in text, path
