"""Write docs/core/cycle_contract.schema.json (JSON Schema of the cycle contract) for non-Python readers.

Run: python -m px2_twin.core.cycle_schema_dump
"""

from __future__ import annotations

import json
from pathlib import Path

from px2_twin.core.cycle import CONTRACT_VERSION, CycleSample, CycleTimeline

OUT = Path(__file__).resolve().parents[2] / "docs" / "core" / "cycle_contract.schema.json"


def main() -> int:
    doc = {
        "contract_version": CONTRACT_VERSION,
        "timeline": CycleTimeline.model_json_schema(),
        "sample": CycleSample.model_json_schema(),
    }
    OUT.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
