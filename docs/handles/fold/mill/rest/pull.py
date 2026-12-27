"""HANDLE-MILL-REST: largest pull and push along the links, all of option 6's load cases, with option 6's toe and with grip_a's raised toe (the handle as it is now). Statics, hand calc.; the 400 N knock is assumed.
Run: C:/Users/gabri/.venvs/px2-twin/Scripts/python.exe docs/handles/fold/mill/rest/pull.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "grip_a"))
import grip_a  # noqa: E402,F401  first: the raised handle's sizes
import loads as Q  # noqa: E402

RAISED = np.array([-284.2, -162.7])                                # grip_a/fe.py's Q.END


def largest(toe):
    """{load group: {what: (N, case)}}; long: both links together"""
    Q.END, rows = toe, {}
    for k, (s, p, F) in Q.cases().items():
        r = Q.solve(s, p, F)
        ua, ub = Q.unit(Q.A0 - Q.pt_on_bow(Q.A, s)), Q.unit(Q.B0 - Q.pt_on_bow(Q.B, s))
        q = rows.setdefault(k.rsplit(" ", 1)[0], {})
        for n, v in (("short", float(r["A"] @ ua)), ("long, both", float(r["FB0"] @ ub))):
            n += " pull" if v > 0 else " push"
            if abs(v) > q.get(n, (0, ""))[0]:
                q[n] = (round(abs(v)), k)
    return rows


if __name__ == "__main__":
    for name, toe in (("option 6's toe", Q.END), ("raised toe", RAISED)):
        print(name)
        for g, q in largest(toe).items():
            print("  ", g, q)
