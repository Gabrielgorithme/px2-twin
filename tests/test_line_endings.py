"""Lane-written text files in the twin are LF only (CORE-29).

`.gitattributes` is `* -text`: git stores bytes as written, so a Windows
`write_text` without `newline="\\n"` commits CRLF. CRLF rewrites failed audits
CORE-02 #1, CORE-03 #3 and CORE-20 #1 (one full audit cycle each). This test
catches it before submit.

Scope (task CORE-29): every file git knows about (tracked, plus untracked files
that are not ignored, so a new file is caught before it is committed) matching

    px2_twin/**/*.py, tests/**/*.py, docs/**/*.md, docs/**/*.json,
    data/presets/**/*.md, data/presets/**/*.json

A file fails if it contains any CR byte (CRLF or a lone CR).

LEGACY lists the in-scope files that were CRLF on main on 2026-12-01 and lie
outside CORE's paths (SUP ruling, CORE-29 acceptance line 4). CORE does not
rewrite another lane's files, and a whole-file conversion would conflict with
any open branch touching the file. A listed file may still contain CR; once its
owner converts it to LF it passes with no change here. Any in-scope file not
on the list must be LF. The list may only shrink.
"""
from __future__ import annotations

import fnmatch
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCOPE = (
    "px2_twin/*.py",
    "tests/*.py",
    "docs/*.md",
    "docs/*.json",
    "data/presets/*.md",
    "data/presets/*.json",
)

# path -> owning lane (ops/BOARD.json, key `lanes`). CRLF on main 2026-12-01 (main e751a6f).
LEGACY: dict[str, str] = {
    # STR (21)
    "docs/strings/_archive/fatigue_v3_2026-12-01.md": "STR",
    "docs/strings/_archive/map.issue2.md": "STR",
    "docs/strings/_archive/map_summary.issue2.json": "STR",
    "docs/strings/_archive/map_tables.issue2.md": "STR",
    "docs/strings/baseline_metrics.json": "STR",
    "docs/strings/cad_string_path_metrics.json": "STR",
    "docs/strings/fatigue.md": "STR",
    "docs/strings/map.md": "STR",
    "docs/strings/map_summary.json": "STR",
    "docs/strings/map_tables.md": "STR",
    "docs/strings/positions_metrics.json": "STR",
    "docs/strings/root_model.md": "STR",
    "docs/strings/root_model_results.json": "STR",
    "docs/strings/sections_metrics.json": "STR",
    "px2_twin/sims/draw_force/root.py": "STR",
    "px2_twin/sims/string_opt/map_report.py": "STR",
    "px2_twin/sims/string_opt/mesh_track.py": "STR",
    "px2_twin/sims/string_opt/root_study.py": "STR",
    "px2_twin/sims/string_opt/sweep.py": "STR",
    "px2_twin/sims/string_opt/sweep_stages.py": "STR",
    "px2_twin/sims/string_opt/test_sweep.py": "STR",  # mixed: 73 of 120 lines CRLF
    # TRIG (3)
    "docs/trigger_v3/asbuilt_geometry_tables.json": "TRIG",
    "px2_twin/sims/latch_contact/asbuilt_geometry.py": "TRIG",
    "px2_twin/sims/latch_contact/test_asbuilt_geometry.py": "TRIG",
    # BAL (2)
    "docs/ballistics/moving_masses_resolved_frozen_2026_11_29.json": "BAL",
    "px2_twin/sims/shot_energy/test_masses.py": "BAL",
    # CAD (1)
    "docs/cad/CAD_CHANGES_2026-12-01.md": "CAD",
    # VIS (1)
    "docs/show/checks/render_checks.json": "VIS",
}

# Path prefixes each lane owns, copied from ops/BOARD.json `lanes` on 2026-12-01.
# Used only to check that every LEGACY entry is outside CORE and tagged with its real owner.
OWNERS = {
    "STR": ("px2_twin/sims/draw_force/", "px2_twin/sims/string_opt/",
            "px2_twin/sims/carriage_statics/", "docs/strings/"),
    "TRIG": ("px2_twin/sims/latch_contact/", "docs/trigger_v3/",
             "px2_twin/sims/slider_beam/", "docs/carriage/"),
    "BAL": ("px2_twin/sims/shot_energy/", "px2_twin/sims/shot_dynamics/",
            "px2_twin/sims/bolt/", "docs/ballistics/"),
    "CAD": ("docs/cad/",),
    "VIS": ("px2_twin/web/", "docs/show/", "px2_twin/sims/stow_kinematics/", "docs/stow/"),
}
CORE_PATHS = ("px2_twin/core/", "px2_twin/api/", "px2_twin/cli.py", "data/presets/",
              "tests/", "docs/core/")


def in_scope(rel: str) -> bool:
    # fnmatch's `*` crosses `/`, so "docs/*.md" matches at any depth under docs/.
    return any(fnmatch.fnmatchcase(rel, pattern) for pattern in SCOPE)


def git_known_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, capture_output=True, check=True,
    ).stdout
    return sorted({p for p in out.decode("utf-8").split("\0") if p})


def files_with_cr(root: Path, rels: list[str]) -> list[str]:
    bad = []
    for rel in rels:
        path = root / rel
        if in_scope(rel) and path.is_file() and b"\r" in path.read_bytes():
            bad.append(rel)
    return bad


def test_scope_is_not_empty():
    files = [rel for rel in git_known_files() if in_scope(rel)]
    assert len(files) > 100, f"only {len(files)} in-scope files found; git ls-files or SCOPE broken"
    for must in ("px2_twin/core/engine.py", "tests/test_golden.py",
                 "docs/core/cycle_contract.md", "data/presets/frozen_2026_11_29.json"):
        assert must in files, must


def test_no_cr_outside_legacy_list():
    offenders = [rel for rel in files_with_cr(ROOT, git_known_files()) if rel not in LEGACY]
    assert not offenders, (
        "CR bytes in lane-written files (write with newline='\\n'; "
        ".gitattributes is `* -text`, so git commits them as written):\n  "
        + "\n  ".join(offenders)
    )


def test_legacy_entries_are_in_scope_and_owned_by_their_lane():
    for rel, lane in LEGACY.items():
        assert in_scope(rel), f"{rel} is not in scope; drop it from LEGACY"
        assert not rel.startswith(CORE_PATHS), f"{rel} is in CORE's paths: convert it, do not list it"
        assert rel.startswith(OWNERS[lane]), f"{rel} is not owned by {lane}"


def test_scan_flags_crlf_mixed_and_lone_cr_and_ignores_out_of_scope(tmp_path):
    """The scan used above fails when a file is broken; it is not vacuous."""
    cases = {
        "px2_twin/sims/x/lf.py": b"a\nb\n",
        "px2_twin/sims/x/crlf.py": b"a\r\nb\r\n",
        "tests/mixed.py": b"a\nb\r\n",
        "docs/deep/sub/lone_cr.md": b"a\rb",
        "docs/x/table.json": b"{}\r\n",
        "data/presets/new.json": b"{}\r\n",
        "data/cad_exports/raw.json": b"{}\r\n",  # out of scope
        "docs/x/data.csv": b"a\r\n",  # out of scope
        "tools/t.py": b"a\r\n",  # out of scope
    }
    for rel, content in cases.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_bytes(content)
    assert sorted(files_with_cr(tmp_path, list(cases))) == sorted([
        "px2_twin/sims/x/crlf.py", "tests/mixed.py", "docs/deep/sub/lone_cr.md",
        "docs/x/table.json", "data/presets/new.json",
    ])
