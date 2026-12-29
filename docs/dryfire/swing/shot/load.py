"""SHOT-SWING: from the crowds to the loads and the post's margin. Writes load.json.

    python -m docs.dryfire.swing.shot.load collect      once after the runs: swings.json from the histories in scratch
    python -m docs.dryfire.swing.shot.load

Swing: one pull of the bow between two slack spells; the limb end's load, averaged over 1 ms, has one hump per pull (4 ms apart at least).
Cycles of one shot: rainflow of the string's load at the post, unloaded before and after. Each cycle becomes a 0-to-L pull by Smith-Watson-Topper,
L = sqrt(max x (max - min)), and all of them one pull by Miner with the project's slope b -0.143 (docs/sear_7075c/routes.py): `one_pull`. The post answers in
a straight line to the string's load (px2_twin/effort/rows.json cam_post_neck_fatigue: 338 MPa from 0 to max at 25 000 pulls)."""
from __future__ import annotations

import json
import sys

import numpy as np

from docs.dryfire.count.life import rainflow
from px2_twin.effort.model import utilisation
from docs.dryfire.swing.shot.study import HERE, OUT, REPO, SCR, W, turns

SWINGS = HERE / "swings.json"
KEYS = ("cable", "cable_cam", "string_nock", "string", "axle", "limb_end")
B = 0.143


def one_pull(s: np.ndarray) -> float:
    x = np.r_[0.0, s, 0.0]
    x = x[turns(x, 5.0)]
    x[-1] = 0.0
    return float(sum(n * (x[hi] * (x[hi] - x[lo])) ** (0.5 / B) for lo, hi, n in rainflow(x)) ** B)


def humps(t: np.ndarray, y: np.ndarray) -> list[int]:
    """Borders between the swings, rows of the history."""
    from scipy.signal import find_peaks

    s = np.convolve(y, np.ones(1000) / 1000, "same")
    p = find_peaks(s, distance=4000, prominence=0.15 * s.max())[0]
    p = p[t[p] > 5.0]      # the push on the bolt belongs to the first swing
    return [0] + [int(a + s[a:b].argmin()) for a, b in zip(p, p[1:])] + [len(t)]


def collect() -> None:
    db = json.loads(OUT.read_text(encoding="utf-8"))
    out = {"label": "simulated on assumed inputs; per side; per swing: highest [N, ms]; first swing up to its slack spell"}
    for n, r in db.items():
        if not isinstance(r, dict):
            continue
        h = np.load(SCR / (W.slug(n) + ".npz"))["h"].astype(float)
        t, v = h[:, 0] * 1e3, h[:, 2:]
        cut = humps(t, v[:, 5])
        out[n] = dict(one_pull_N=round(one_pull(v[:, 3]), 1),
                      swings=[{k: [round(float(v[a:b, j].max())), round(float(t[a + v[a:b, j].argmax()]), 1)] for j, k in enumerate(KEYS)} for a, b in zip(cut, cut[1:])])
    SWINGS.write_text(json.dumps(out).replace('}, "', '},\n "').replace("]}]},", "]}]},\n") + "\n", encoding="utf-8", newline="\n")


def spread(v) -> dict:
    v = np.asarray(v, float)
    b = np.percentile(np.random.default_rng(1).choice(v, (4000, len(v))), 90, axis=1)
    return dict(n=len(v), low=round(v.min()), median=round(float(np.median(v))), p90=round(float(np.percentile(v, 90))), high=round(v.max()), p90_known_to=np.percentile(b, (5, 95)).round().tolist())


def main() -> dict:
    db, sw = (json.loads(f.read_text(encoding="utf-8")) for f in (OUT, SWINGS))
    rows = {r["id"]: r for r in json.loads((REPO / "px2_twin/effort/rows.json").read_text(encoding="utf-8"))["rows"]}
    k, fat, sy = rows["cam_post_neck_fatigue"]["k"], rows["cam_post_neck_fatigue"]["allowable"], rows["cam_post_neck"]["allowable"]
    out = dict(label="simulated on assumed inputs; per side, N; limb E 37 GPa", post=dict(MPa_per_N=k, load_at_margin_1_3=round(fat / 1.3 / k), load_at_u_0_85=round(0.85 * fat / k), load_at_yield=round(sy / k)))
    for g in dict.fromkeys(n.rsplit(" ", 1)[0] for n in sw if n != "label" and "again" not in n):
        ns = [n for n in sw if n.rsplit(" ", 1)[0] == g]
        top = {q: [max(s[q][0] for s in sw[n]["swings"]) for n in ns] for q in KEYS}
        late = {q: [max([s[q][0] for s in sw[n]["swings"][1:]], default=0) for n in ns] for q in KEYS}
        o = out[g] = dict(runs=len(ns), whole_run={q: spread(top[q]) for q in KEYS}, after_the_first_swing={q: spread(late[q]) for q in KEYS},
                          later_swing_higher={q: int(sum(a >= b for a, b in zip(late[q], top[q]))) for q in KEYS},
                          per_swing=[])
        for i in range(6):
            have = [n for n in ns if len(sw[n]["swings"]) > i]
            if len(have) >= 5:
                o["per_swing"].append({q: spread([sw[n]["swings"][i][q][0] for n in have]) for q in ("string", "axle", "limb_end")} | dict(string_at_ms=round(float(np.median([sw[n]["swings"][i]["string"][1] for n in have])), 1)))
        if g == "dry":
            continue
        L = np.array([sw[n]["one_pull_N"] for n in ns])
        mix, p90, hi = float((L ** (1 / B)).mean() ** B), o["whole_run"]["string"]["p90"], o["whole_run"]["string"]["high"]
        ea = np.array([db[n]["inputs"]["ea"] for n in ns])
        o["bolt_mps"] = round(float(np.median([db[n]["bolt_mps"] for n in ns])), 1)
        o["post"] = dict(one_pull_N=spread(L), mix_one_pull_N=round(mix), margin_nine_in_ten_every_shot=round(fat / k / p90, 2), margin_counted_mix=round(fat / k / mix, 2),
                         margin_counted_nine_in_ten_bow=round(fat / k / float(np.percentile(L, 90)), 2), margin_highest_every_shot=round(fat / k / hi, 2), yield_margin_highest=round(sy / k / hi, 2),
                         runs_over_margin_1_3=int(sum(x > fat / 1.3 / k for x in top["string"])))
        same = {}
        for n in sw:
            if " again" in n and n.rsplit(" ", 3)[0] == g:
                same.setdefault(n.split(" again")[0], []).append(sw[n]["one_pull_N"])
        if same:      # one bow's average shot, by Miner; its first, hard shot was picked for being hard and is left out
            m = {n: float((np.array(v) ** (1 / B)).mean() ** B) for n, v in same.items()}
            o["post"]["hardest_sets_shot_again"] = {n: dict(first=sw[n]["one_pull_N"], again=v, average_shot=round(m[n])) for n, v in same.items()}
            o["post"]["margin_hardest_bow_average_shot"] = round(fat / k / max(m.values()), 2)
        if np.ptp(ea) > 1:
            o["string_vs_cord_stiffness_correlation"] = round(float(np.corrcoef(ea, top["string"])[0, 1]), 2)
    out["design"] = dict(what="nine in ten stay under it, to 10 N; string: the higher of the two 190 gr crowds; limb end: dry fire", shot_string_N=round(max(out[g]["whole_run"]["string"]["p90"] for g in ("190", "190stiff") if g in out), -1) * 1.0,
                         dry_limb_end_N=round(out["dry"]["whole_run"]["limb_end"]["p90"], -1) * 1.0)
    # what a dry fire's limb end does to the parts judged at 3920 N: rows of the Effort table, and the stress pictures of CAD-RESYNC-BOW's limb root (its handoff's table),
    # all in proportion to the load. The post's push is partly the latched bow's own, which does not grow, so that reads high.
    le = out["dry"]["whole_run"]["limb_end"]
    dry = {r["id"]: r["u"] for q in utilisation(dict(clamp_N=3920.0)).values() for r in q["rows"] if r["u"] is not None and r["load"] == "clamp_N" and not rows.get(r["id"], {}).get("bolt_only")}
    expo = {i: rows[i]["n"] for i in dry}
    dry |= {"upper limb post, mouth of the pin hole": 0.77, "lower limb post, same": 0.74, "riser half, 10 mm hole": 0.67}
    out["dry_parts_u"] = {i: {"at 3920": round(u, 2), "nine in ten": round(u * (le["p90"] / 3920) ** expo.get(i, 1.0), 2), "highest": round(u * (le["high"] / 3920) ** expo.get(i, 1.0), 2)} for i, u in dry.items()}
    # the front holder feels the cushions, not the limb end: 707 N each latched (limb end 814 N), 741 in a dry fire at 3920; it was solved at 765
    out["front_holder_cushion_N"] = {k: round(707 + (741 - 707) * (le[q] - 814) / (3920 - 814)) for k, q in (("nine in ten", "p90"), ("highest", "high"))} | {"solved at": 765, "u there, two meshes": [0.82, 0.84]}
    (HERE / "load.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    o = main()
    for g, r in o.items():
        if isinstance(r, dict) and "runs" in r:
            print(g, r["runs"], {q: tuple(r["whole_run"][q][x] for x in ("median", "p90", "high")) for q in KEYS}, r.get("post", ""), r.get("string_vs_cord_stiffness_correlation", ""))
            for s in r["per_swing"]:
                print("   ", s["string_at_ms"], {q: tuple(s[q][x] for x in ("n", "median", "p90", "high")) for q in ("string", "axle", "limb_end")})
