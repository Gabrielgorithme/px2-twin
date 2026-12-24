"""Runs on Winder (subprocess of a sw_run_script): a simulated internal fault in a script of the NEW server code, on a copy.
argv: job folder, data folder. The fault is a com_error with the real code raised by the script, not a damaged SolidWorks."""
import io
import json
import os
import sys

JOB, DATA = sys.argv[1:3]
os.makedirs(DATA, exist_ok=True)
os.environ["SWMCP_DATA_DIR"] = DATA
sys.path.insert(0, JOB + "/mcp")
import pythoncom  # noqa: E402
import server  # noqa: E402

pythoncom.CoInitialize()


def run(code):
    r = server._run_script(code, True, True, "<fault>", io.StringIO())
    return {k: r.get(k) for k in ("ok", "data", "error", "notes")}


out = {"fault": run(f"import pythoncom\nd = open_doc({JOB!r} + '/Components/Sear.SLDPRT', readonly=True)\n"
                    "try:\n    raise pythoncom.com_error(-2147417851, 'The server threw an exception.', None, None)\n"
                    "except Exception:\n    pass\nresult = 'went on'"),
       "next": run("result = 1")}
with open(DATA + "/restart_needed.json", encoding="utf-8") as fh:
    out["record"] = json.load(fh)
print(json.dumps(out))
