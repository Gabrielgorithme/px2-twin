"""How far a pin can move end to end with both posts lying flat. Hand calculation. python docs/cad/POST-WAY-ROUND/play.py
A pin pushed against its hole's wall is stopped where its straight side meets the start of the floor's R0.5, whatever its end round (up to R0.5):
play = 2 x (hole depth - 0.5) + web - straight side. The web's +-0.05 is assumed."""
import json
from pathlib import Path

FLOOR = 0.5


def play(depth, web, length, end):
    straight = length - 2 * end
    return round(min(2 * (depth - FLOOR) + web - straight, 2 * depth + web - length), 3)


def table(lengths, straights):
    deep, web = (4.55, 4.60), (4.95, 5.05)
    v = [(play(d, w, l, (l - s) / 2), l, s, d, w) for d in deep for w in web for l in lengths for s in straights if (l - s) / 2 <= FLOOR + 1e-9]
    return dict(least=min(v), most=max(v), end_round=[round(f((l - s) / 2 for l in lengths for s in straights), 2) for f in (min, max)])


R = {"before: pin 13.6 to 13.7, straight side 12.6 to 13.1": table((13.6, 13.7), (12.7, 13.1)) | {"note": "12.7 is the shortest a 13.7 pin allows with R0.5"},
     "now: pin 13.5 to 13.6, straight side 12.6 to 12.9": table((13.5, 13.6), (12.6, 12.9))}
print(json.dumps(R, indent=1))
Path(__file__).with_name("play.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8", newline="\n")
