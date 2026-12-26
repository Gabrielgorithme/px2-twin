"""HOLDER-THREAD: what is read from a thread.py solve. Whole screw forces; stresses in the riser only.

- share: pull and side force each thread ring carries;
- mean: stress averaged over the root of the tooth above each groove (the metal that would have to shear for the thread to strip), per angle: the static
  number, on 460 MPa. bent: the same with the tooth's bending added (edge fibre of the linearised stress), on 1.5 x 460 (the usual limit for
  a solid section in bending: it only yields through at 1.5);
- point: the peak at the groove bottom and the plastic strain there (a notch: it may pass yield, the strain says how much);
- mouth: the riser's face and countersink, the place the glued model could not judge, outside the first groove's own peak;
- fatigue: at every node, load on -> off and off -> on again (times 2-3, 3-4), the worst plane: sqrt(largest pull x amplitude) against 239 MPa, which is the lock's
  338 MPa for a 0 -> max cycle written for any mean (Smith-Watson-Topper, 338 / sqrt 2). The largest pull is capped at 2/sqrt(3) x the yield curve, the most
  a free surface can hold: node values in the yielded skin are extrapolated from inside and overshoot (u_uncapped keeps them)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

from docs.dryfire.clamp_bore.cycle import steps as frd_steps
from tools.fe import ccx

OUT = Path(__file__).resolve().parent / "thread.json"
SY, SAR = 460.0, 338.0 / np.sqrt(2)
NAMES = ("preload", "on", "off", "on again")


def forces(text, n_pairs, times=4):
    """{(time 1-4, thread ring): force} on the riser's flanks: the k-th print of each pair."""
    out, seen, lines = {}, {}, text.splitlines()
    for i, ln in enumerate(lines):
        q = re.search(r"statistics for slave set CS(\d+)", ln)
        if q:
            j = int(q.group(1))
            seen[j] = seen.get(j, 0) + 1
            out[seen[j], j] = np.array([float(x) for x in next(x.split() for x in lines[i + 3:i + 7] if len(x.split()) == 6)])
    if times < 4 and (len(seen) < n_pairs or min(seen.values()) < times):
        return None                                                   # stopped by hand at the peak: the force print was not (wholly) written out
    assert all(seen[j] == times for j in range(n_pairs)), seen
    return out


def planes(n=400):
    i = np.arange(n) + 0.5
    ph, th = np.arccos(1 - i / n), np.pi * (1 + 5**0.5) * i            # half sphere
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)


def normal(S, D):
    d = np.stack([D[:, 0]**2, D[:, 1]**2, D[:, 2]**2, 2 * D[:, 0] * D[:, 1], 2 * D[:, 1] * D[:, 2], 2 * D[:, 2] * D[:, 0]])
    return S @ d


def swt(A, B, cap):
    """Per node: worst plane's sqrt(max x amplitude), with that plane's max and amplitude. cap: largest pull a yielded free surface can hold."""
    D = planes()
    a, b = normal(A, D), normal(B, D)
    hi, am = np.minimum(np.maximum(a, b), cap[:, None]), 0.5 * np.abs(a - b)
    v = np.sqrt(np.maximum(hi, 0) * am)
    k = v.argmax(1)
    i = np.arange(len(v))
    return v[i, k], hi[i, k], am[i, k]


def to_cyl(S, th):
    """Stress in (radial, axial y, tangential): rr, yy, tt, ry, yt, tr."""
    c, s = np.cos(th), np.sin(th)
    M = np.zeros((len(S), 3, 3))
    for k, (i, j) in enumerate(((0, 0), (1, 1), (2, 2), (0, 1), (1, 2), (2, 0))):
        M[:, i, j] = M[:, j, i] = S[:, k]
    Q = np.stack([np.stack([c, 0 * c, s], 1), np.stack([0 * c, 0 * c + 1, 0 * c], 1), np.stack([-s, 0 * c, c], 1)], 1)
    T = Q @ M @ Q.transpose(0, 2, 1)
    return np.stack([T[:, 0, 0], T[:, 1, 1], T[:, 2, 2], T[:, 0, 1], T[:, 1, 2], T[:, 2, 0]], 1)


def roots(q, info, S):
    """Averaged and linearised stress over each tooth's root, worst angle: the tooth ABOVE groove k (pushed by the screw)."""
    from scipy.interpolate import LinearNDInterpolator
    ris, X2, src, ang, ys = info["riser"], info["X2"], info["src"], info["ang"], info["ys"]
    Sc = to_cyl(S[ris], ang[ris])
    rb = 2.1031 - 1.5 * q["rho"]                                       # where the round starts
    h = np.cos(np.pi / 6) * q["rho"]
    out = []
    for k, y in enumerate(ys[:-1]):
        lo, hi = y + h, (ys[k - 1] - h if k else min(4.0, 4.0 - (q["csk"] - rb)) if q["csk"] else 4.0)
        if q["csk"] and k and hi > 4.0 - (q["csk"] - rb):
            hi = 4.0 - (q["csk"] - rb)
        best = dict(mean=0.0, bent=0.0)
        yy = np.linspace(lo, hi, 31)
        w = np.r_[0.5, np.ones(29), 0.5] / 30
        t = np.linspace(-1, 1, 31)
        for th in np.unique(ang[ris])[::2]:
            j = np.abs(ang[ris] - th) < 1e-9
            f = LinearNDInterpolator(X2[src[ris[j]]], Sc[j])
            v = f(np.full(31, rb), yy)
            ok = np.isfinite(v[:, 0])
            v = np.stack([np.interp(t, t[ok], v[ok, c]) for c in range(6)], 1)
            m = w @ v
            b = 3 * (w * t) @ v
            b[[1, 3, 4]] = 0                                           # bending of the tooth: radial and hoop only
            a, e = float(ccx.von_mises(m[None])[0]), float(max(ccx.von_mises((m + b)[None])[0], ccx.von_mises((m - b)[None])[0]))
            if a > best["mean"]:
                best.update(mean=a, mean_at_deg=float(np.degrees(th)), shear=float(m[3]))
            best["bent"] = max(best["bent"], e)
        best.update(groove=k, width_mm=hi - lo, u_mean=best["mean"] / SY, u_bent=best["bent"] / (1.5 * SY))
        out.append(best)
    return out


def record(name, q, d, inp, info, loads, el2):
    n = len(info["X"])
    ends = [float(x.split()[4]) for x in inp.with_suffix(".sta").read_text(errors="replace").splitlines() if len(x.split()) >= 7 and x.split()[0].isdigit() and "U" not in x.split()[2]]
    whole, frd = int(max(ends) + 1e-6), inp.with_suffix(".frd")       # a solve that stopped while letting go: only the times it finished
    if whole < 4:
        raw, at = frd.read_bytes(), -1
        for _ in range(whole + 1):
            at = raw.find(b" -4  DISP", at + 1)
        frd = frd.with_name("whole.frd")
        frd.write_bytes(raw[:at] if at > 0 else raw)
    S = frd_steps(frd, n)
    cf = forces(inp.with_suffix(".dat").read_text(errors="replace"), len(info["pairs"]), whole)
    ris, r, y, ang, ys = info["riser"], info["r"], info["y"], info["ang"], info["ys"]
    rc = 2.1031 - 2 * q["rho"]
    zone = np.full(n, -1)
    for k, yy in enumerate(ys):
        zone[(np.hypot(r - rc, y - yy) < 1.6 * q["rho"]) & (r > 1.9)] = k
    inner = ris[(r[ris] < 2.8) & (y[ris] > q["tip"] - 0.8)]                      # away from the cut-out's edge
    notch = np.min([np.hypot(r - rc, y - yy) for yy in ys], axis=0)
    mouth = inner[(y[inner] > ys[0]) & ((y[inner] > 3.9) | ((q["csk"] or 0) > 0) & (y[inner] > 4 - ((q["csk"] or 0) - r[inner]) - 1e-4)) & (notch[inner] > 3 * q["rho"])]
    where = lambda i: dict(r=round(float(r[i]), 3), y=round(float(y[i]), 3), deg=round(float(np.degrees(ang[i])), 1))  # noqa: E731
    row = dict(case=q, folder=d.name, nodes=n, solve=json.loads((d / "done.json").read_text()), loads=[{k: v for k, v in x.items() if k != "check"} for x in loads], steps={})
    pk = lambda s: s["PE" if "PE" in s else "PEEQ"][:, 0]  # noqa: E731
    for k, s in enumerate(S):
        vm, pe = ccx.von_mises(s["STRESS"]), np.maximum(pk(s), 0)
        f = np.array([2 * cf[k + 1, j][:3] if cf else [np.nan] * 3 for j in range(len(info["pairs"]))])
        t = dict(pull_N=f[:, 1].round(1).tolist(), side_N=f[:, 0].round(1).tolist(), share=(f[:, 1] / f[:, 1].sum()).round(3).tolist(), root=roots(q, info, s["STRESS"]))
        t["point"] = []
        for g in range(min(4, len(ys))):
            z = inner[zone[inner] == g]
            i, j = z[vm[z].argmax()], z[pe[z].argmax()]
            t["point"].append(dict(groove=g, MPa=float(vm[i]), at=where(i), strain_pct=100 * float(pe[j]), strain_at=where(j)))
        i = mouth[vm[mouth].argmax()]
        t["mouth"] = dict(MPa=float(vm[i]), u=float(vm[i] / SY), at=where(i), strain_pct=100 * float(pe[mouth].max()))
        out_ = inner[(notch[inner] > 3 * q["rho"]) & (r[inner] > 2.06)]
        i = out_[vm[out_].argmax()]
        t["body"] = dict(MPa=float(vm[i]), u=float(vm[i] / SY), at=where(i))
        row["steps"][NAMES[k]] = t
    row["fatigue"] = []
    if len(S) == 4:
        cap = 2 / np.sqrt(3) * (SY + 69.0 / 0.05 * np.maximum(pk(S[3])[inner], 0))
        pairs = [(S[1], S[2]), (S[2], S[3])]                              # on -> off and off -> on again: friction makes them differ a little; the worse one counts
        got = [swt(a["STRESS"][inner], b["STRESS"][inner], cap) for a, b in pairs]
        raw = np.max([swt(a["STRESS"][inner], b["STRESS"][inner], np.full(len(inner), np.inf))[0] for a, b in pairs], axis=0)
        w = np.argmax([g[0] for g in got], axis=0)
        v, hi, am = (np.where(w == 0, got[0][c], got[1][c]) for c in range(3))
        for nm, m in [(f"groove {g}", zone[inner] == g) for g in range(len(ys) - 1)] + [("mouth", np.isin(inner, mouth)), ("anywhere", np.ones(len(inner), bool))]:
            i = np.nonzero(m)[0][v[m].argmax()]
            row["fatigue"].append(dict(where=nm, u=float(v[i] / SAR), u_uncapped=float(raw[m].max() / SAR), max_MPa=float(hi[i]), amplitude_MPa=float(am[i]), at=where(inner[i]),
                                       new_strain_pct=100 * float((pk(S[3]) - pk(S[2]))[inner[m]].max())))
    row["yielded_nodes"] = int((pk(S[-1])[inner] > 1e-4).sum())
    out = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    out[name] = row
    OUT.write_text(json.dumps(out, indent=1, default=lambda v: float(f"{float(v):.5g}")).replace("NaN", "null") + "\n", encoding="utf-8", newline="\n")
    show(name, row)


def show(name, row):
    print("DONE", name, row["folder"], row["nodes"], row["solve"], flush=True)
    for st in row["steps"]:
        t = row["steps"][st]
        print("  ", st, "share", t["share"], "side", t["side_N"])
        print("     mean", [(round(x["mean"]), round(x["u_mean"], 2)) for x in t["root"]], "bent", [(round(x["bent"]), round(x["u_bent"], 2)) for x in t["root"]],
              "point", [(round(x["MPa"]), round(x["strain_pct"], 2), x["at"]["deg"]) for x in t["point"]])
        print("     mouth", round(t["mouth"]["MPa"]), round(t["mouth"]["u"], 2), t["mouth"]["at"], round(t["mouth"]["strain_pct"], 3), "body", round(t["body"]["MPa"]), t["body"]["at"])
    for f in row["fatigue"]:
        print("   fatigue", f["where"], round(f["u"], 2), "uncapped", round(f["u_uncapped"], 2), "max", round(f["max_MPa"]), "amp", round(f["amplitude_MPa"]), f["at"], "new strain", round(f["new_strain_pct"], 4))
    print("", flush=True)


def again(name):
    """Read a finished solve once more (its folder and mesh are in the cache)."""
    from tools.fe.case import settings
    old = json.loads(OUT.read_text(encoding="utf-8"))[name]
    d = settings()["cache"] / old["folder"]
    z = np.load(d / "info.npz")
    record(name, old["case"], d, next(d.glob("*.inp")), {k: z[k] for k in z.files}, old["loads"], None)


if __name__ == "__main__":
    import sys
    for a_ in sys.argv[1:]:
        again(a_)
    for k_, r_ in json.loads(OUT.read_text(encoding="utf-8")).items():
        show(k_, r_)
