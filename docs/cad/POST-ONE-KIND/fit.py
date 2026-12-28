"""Equal pin holes at s +-7.5: which posts go on, and how far the hole spacing of post and riser may differ. Hand calculation (rigid parts), with
POST-WAY-ROUND's fit.py. Prints and writes fit.json. python docs/cad/POST-ONE-KIND/fit.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "POST-WAY-ROUND"))
from fit import FREE, N, PIN, best, post  # noqa: E402


def spacing(snug, loose):
    """Largest difference in hole spacing at which the post still goes on, both ways, thickest pin."""
    out = []
    for sign in (1, -1):
        e = 0.0
        while best([(7.5, N), (-7.5 - sign * (e + 0.001), N)], post(7.5, snug, loose), PIN[1], 0.0)[0] <= 1e-5:
            e += 0.001
        out.append(round(e, 3))
    return min(out)


R = {"spacing error accepted, mm": {f"{a} and {b}": spacing(a, b) for a, b in ((5.02, 5.05), (5.02, 5.02), (5.03, 5.03), (5.035, 5.035), (5.04, 5.04), (5.05, 5.05))}}
seat, easy = [(7.5, N), (-7.5, N)], dict(pin=PIN[0] - 0.008, gap=2 * FREE)
for name, args in {"post of the other hand or place": (post(7.5, 5.03, 5.03, True), dict(pin=PIN[1], gap=-2 * FREE)),
                   "turned half a turn on its axis, easiest sizes": (post(7.5, 5.04, 5.04, False, True), dict(spun=True, **easy))}.items():
    v = best(seat, args[0], **args[1])[0]
    R[name] = f"overlap {v:.3f} mm: " + ("goes on" if v <= 1e-5 else "blocked")
print(json.dumps(R, indent=1))
Path(__file__).with_name("fit.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
