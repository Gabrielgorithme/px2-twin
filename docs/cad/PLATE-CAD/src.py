"""Finds GUIDE-HOLD's and GUIDE-GLUE's code until those branches merge (run from the repository's root):

    mkdir -p scratch/gh_branch
    git archive run2/GUIDE-HOLD docs/dryfire/guide_hold docs/dryfire/hits docs/dryfire/swing | tar -x -C scratch/gh_branch
    git archive run2/GUIDE-GLUE docs/dryfire/guide_glue | tar -x -C scratch/gh_branch"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
import docs.dryfire  # noqa: E402

if not (REPO / "docs/dryfire/guide_glue/loads.py").is_file():
    docs.dryfire.__path__.insert(0, str(REPO / "scratch/gh_branch/docs/dryfire"))
RUNS = next(p for p in (REPO / "scratch/settle/guide_glue", Path("C:/PX2work/wt2/w1/scratch/settle/guide_glue")) if p.is_dir())
