"""python run_block.py visible|hidden PAIRS LABEL: one block of open_loop.py on Winder (GG-SolidWorks-MCP venv python)."""
import os
import sys

os.environ["WINDER_SW_DRAFT"] = "SW-CRASH-2"
sys.path.insert(0, "C:/PX2work/main/run2/coord")
import winder_sw  # noqa: E402

mode, pairs, label = sys.argv[1:4]
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "open_loop.py"), encoding="utf-8") as fh:
    body = fh.read()
print(winder_sw.run_script(f"MODE, PAIRS, LABEL = {mode!r}, {int(pairs)}, {label!r}\n" + body, max_wait=2400))
