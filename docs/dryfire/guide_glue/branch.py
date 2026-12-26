"""GUIDE-GLUE: finds GUIDE-HOLD's code. It is on branch run2/GUIDE-HOLD until that merges; then:

    mkdir -p scratch/gh_branch; git archive run2/GUIDE-HOLD docs/dryfire/guide_hold docs/dryfire/hits docs/dryfire/swing | tar -x -C scratch/gh_branch"""
from pathlib import Path

import docs.dryfire

REPO = Path(__file__).resolve().parents[3]
if not (REPO / "docs/dryfire/guide_hold/hold.py").is_file():
    docs.dryfire.__path__.insert(0, str(REPO / "scratch/gh_branch/docs/dryfire"))
