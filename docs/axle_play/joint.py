"""AXLE-PLAY: the limb's end in the clamp's pocket, as the couple it carries for a given turn (curves.json), for docs/axle_bend/dyn.py run(play=...)."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S_JOINT = 9.0                         # the pocket's middle (part x 11), from the limb's section at the mouth (s 212), along the limb
I_GRIP = 4e-4                         # t mm2, limb's end in the clamp (dyn.py), for the joint's damping only
ARM_MU = 0.344 * 13.7                 # friction couple per N of axle force and per unit of friction, mm: press.contact's own rule (0.344 F on the floor, 13.7 to the wall's centre)


class Pocket:
    """shape: a key of curves.json, or None for a joint without play (stiff springs only: the check against AXLE-BEND)."""

    def __init__(self, shape, mu=0.0, dirs="brace", side_play=0.05, kx=8e6, kz=1e5, x_play=0.0, damp=0.1, wider=1.0):
        self.mu, self.pz, self.kx, self.kz, self.px, self.damp, self.wider = mu, side_play if shape else 0.0, kx, kz, x_play, damp, wider
        self.tab = None
        if shape:
            c = json.loads((HERE / "curves.json").read_text(encoding="utf-8"))["turn_mrad"][shape][dirs]
            self.F, self.r = np.array(c["F"]), np.array(c["ratio_y"])
            self.tab = 1e-3 * np.array(c["turn_y"])
            assert (np.diff(self.tab, axis=1) > 0).all()

    def start(self, t, nn):
        self.t, self.nn = t[:2], nn[:2]
        p = S_JOINT * t
        self.row = np.array([1.0, p[1], -p[0]])
        self.slip = 0.0
        self.seen = [0.0] * 5                                 # largest turns (y, x), couples per N of force (y, x), couple about y

    def couple(self, th, F):
        """Couple about the limb's flat normal that goes with the turn th under axle force F (one side), no friction."""
        if self.tab is None:
            return 3e7 * th
        f = max(F, self.F[0])
        j = min(max(int(np.searchsorted(self.F, f)) - 1, 0), max(len(self.F) - 2, 0))
        row = self.tab[j] * self.wider
        if len(self.F) > 1:
            w = min((f - self.F[j]) / (self.F[j + 1] - self.F[j]), 1.0)
            row = (1 - w) * row + w * self.tab[j + 1] * self.wider
        k = min(max(int(np.searchsorted(row, th)) - 1, 0), len(row) - 2)     # past the table's ends: its last slope
        return f * (self.r[k] + (th - row[k]) * (self.r[k + 1] - self.r[k]) / (row[k + 1] - row[k]))

    def forces(self, x, v, F):
        """[z force, couples about frame B x and y] on the limb's end; x, v: all motions, the limb's end then the clamp last."""
        d, dv = x[-3:] - x[-6:-3], v[-3:] - v[-6:-3]
        th, tw = d[1:] @ self.nn, d[1:] @ self.t
        cy = self.couple(th, F)
        kk = 1e7
        if self.mu:                                          # rubbing holds the turn, up to its limit
            lim = self.mu * ARM_MU * max(F, 0.0)
            e = th - self.slip
            m = min(max(kk * e, -lim), lim)
            self.slip = th - m / kk
            cy += m
        cx = self.kx * math.copysign(max(abs(tw) - self.px, 0.0), tw)
        z = self.row @ d
        fz = self.kz * math.copysign(max(abs(z) - self.pz, 0.0), z)
        s = self.seen
        self.seen = [max(s[0], abs(th)), max(s[1], abs(tw)), max(s[2], abs(cy) / max(F, 300.0)), max(s[3], abs(cx) / max(F, 300.0)), max(s[4], abs(cy))]
        c = self.damp * math.sqrt(kk * I_GRIP)
        cy += c * (dv[1:] @ self.nn)
        cx += c * (dv[1:] @ self.t)
        fz += self.damp * 0.75 * (self.row @ dv)              # sqrt(kz x grip's mass)
        q = fz * self.row
        q[1:] += cy * self.nn + cx * self.t
        return q
