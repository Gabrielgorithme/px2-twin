"""ALLOWABLE-7075 (Gabriel 12-21, "pick a realistic value and stick to it for the whole build"): every effort row, field
study and exported field of a 7075-T6 part uses the one value of px2_twin/core/allowables.py. The material of a part is
the CAD record's (data/cad_sync/reference.json), not what the row or the field says."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from px2_twin.core import allowables as A
from px2_twin.effort import load_rows

REPO = Path(__file__).resolve().parents[2]
FIELDS = REPO / "data" / "fe_fields"
# what a 7075 part may be judged at: yield, 25 000-cycle fatigue, shear yield, first yield and shakedown under a line
# contact (all follow 460 / 338), and the pin-bearing guideline (0_rules_and_sources.md row 9)
OK_7075 = {A.SY_7075_MPA, A.FATIGUE_7075_25K_MPA, A.SHEAR_7075_MPA, A.LINE_CONTACT_7075_MPA, A.SHAKEDOWN_7075_MPA, 250.0}
# the two rear limb holders were 6061-T6 until Gabriel chose 7075 on 12-27 (HOLDER-METAL). A solve of the 6061 part keeps
# its own metal's 276 MPa, as history only: superseded in the FE manifest, or in the dated folder of an older mesh set
OLDER_6061 = {"part": ("RearLimbHolder", "FrontLimbHolder"), "allowable": 276.0, "name": "6061-T6 Sy 276 MPa", "variant": "px2_2026-12-14"}
# FrontLimbHolder: 4 mm of 6061 until CAD-RESYNC-BOW, 6 mm of 7075 in the CAD since 12-29; its old fields are superseded, not live
STEEL_VARIANT = ("Sear", "px2_2026-12-14")  # the 12-14 sear was 4140 steel (655 MPa): a dated variant of another part


def is_older_6061(part: str, m: dict) -> bool:
    return (re.split(r"[#_]", part)[0] in OLDER_6061["part"] and m["allowable_MPa"] == OLDER_6061["allowable"]
            and m["allowable_name"].startswith(OLDER_6061["name"]))


def is_7075(product: str) -> bool:
    ref = json.loads((REPO / "data/cad_sync/reference.json").read_text(encoding="utf-8"))["parts"]
    key = re.sub(r"[^a-z0-9]", "", product.split("#")[0].lower())
    names = {re.sub(r"[^a-z0-9]", "", Path(k).stem.lower()): v for k, v in ref.items()}
    for k in (key, re.sub(r"^mirror", "", key), re.sub(r"\d$", "", re.sub(r"^mirror", "", key))):
        if k in names:
            return "7075" in json.dumps(names[k].get("material"))
    return False


def test_the_values():
    assert (A.SY_7075_MPA, A.FATIGUE_7075_25K_MPA) == (460.0, 338.0)
    assert A.FATIGUE_7075_25K_MPA == pytest.approx(369.8 * 460 / 503, abs=0.5)
    assert A.SHEAR_7075_MPA == pytest.approx(0.577 * 460)
    assert A.LINE_CONTACT_7075_MPA == pytest.approx(1.67 * 460, abs=0.5)
    assert A.SHAKEDOWN_7075_MPA == pytest.approx(2.309 * 460, abs=0.5)
    from tools.fe.case import MATERIALS

    assert MATERIALS["7075-T6"]["Sy"] == A.SY_7075_MPA


def test_effort_rows():
    hand = json.loads((REPO / "px2_twin/effort/rows_hand.json").read_text(encoding="utf-8"))["rows"]
    n = 0
    for r in load_rows() + hand:
        if "7075" in str(r.get("material", "")) + str(r.get("allowable_basis", "")) and r["allowable"] is not None:
            n += 1
            assert r["allowable"] in OK_7075, (r["id"], r["allowable"])
    assert n >= 30


def test_field_studies_and_exported_fields():
    from tools.fe import twin

    live = {(e["part"], e["load_case"]) for e in twin.manifest_entries()}
    seen = 0
    for p in [FIELDS / "manifest.json", *sorted((FIELDS / "manifest.d").glob("*.json"))]:
        for e in json.loads(p.read_text(encoding="utf-8")).get("entries", []):
            if e.get("allowable_MPa") is not None and is_7075(e["part"]):
                if (e["part"], e["load_case"]) not in live and is_older_6061(e["part"], e):
                    continue
                seen += 1
                assert e["allowable_MPa"] in OK_7075, (p.name, e["part"], e["load_case"], e["allowable_MPa"])
    assert seen >= 20
    fields = 0
    for p in sorted(FIELDS.glob("*/*.json")) + sorted(FIELDS.glob("*/px2_*/*.json")):
        rel = p.relative_to(FIELDS).parts
        if rel[:2] == STEEL_VARIANT:
            continue
        m = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(m, dict) and m.get("allowable_MPa") is not None and is_7075(m.get("part", rel[0])):
            if rel[1] == OLDER_6061["variant"] and is_older_6061(rel[0], m):
                continue
            fields += 1
            assert m["allowable_MPa"] in OK_7075, (rel, m["allowable_MPa"])
            assert not re.search(r"\b(503|455|276|369\.8|358\.9)\b", m["allowable_name"]), (rel, m["allowable_name"])
    assert fields >= 60
