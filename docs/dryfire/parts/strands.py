"""DRYFIRE-PARTS step 3: the cable with more strands, in DRYFIRE-SETTLE's bow model unchanged (cam t5): dry fire at EA 313 kN, and the 190 gr shot.
Strength at the knob's eye: STR-SIZE's 4777 N for today's 14 strands, by strand count (`assumed`: a shop's strand figure times two
assumed factors). Needs numba on PYTHONPATH (settle/README.md).

    python -m docs.dryfire.parts.strands     -> strands.json"""
import json
from pathlib import Path

from docs.dryfire.settle import study as S

HERE = Path(__file__).resolve().parent


def main():
    out = {}
    for n in (14, 16, 18, 20):
        row = {}
        for tag in ("dry", "shot"):
            kw = S.BEST | dict(case="t5", split=(S.S, S.C * n / 14)) | (dict(ea=S.EA_SHOT, bolt_kg=190 * S.GRAIN) if tag == "shot" else {})
            r = S.one(f"dp strands {n} {tag}", kw)[1]
            row[tag] = {k: round(max(v)) for k, v in r["peak"].items()}
            if tag == "shot":
                v = r["bolt_mps"]
                row["bolt_mps"], row["bolt_J"] = round(v, 2), round(0.5 * 190 * S.GRAIN * v * v, 2)
        row["eye_strength_N"] = round(4777 * n / 14)
        row["u_eye"] = round(row["dry"]["Ts_knob"] / row["eye_strength_N"], 3)
        out[n] = row
        print(n, row, flush=True)
        (HERE / "strands.json").write_text(json.dumps(dict(label="simulated on assumed inputs", note=__doc__, strands=out), indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
