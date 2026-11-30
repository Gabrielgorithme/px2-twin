"""Shared look for the PX2 latch visuals: dark background, one accent per part, thin outlines, small captions."""
from __future__ import annotations

import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

BG = "#0b0e13"
FG = "#e6e9ef"
DIM = "#7d8796"
GRID = "#1c222b"
ACCENT = {"nut": "#f2a541", "sear": "#38c3b0", "trigger": "#9b8cff", "carriage": "#5d6b7d", "midarm": "#3f6e9c",
          "plate": "#2b3440", "string": "#f4f4f4", "steel": "#cfd6df", "fail": "#ff5d5d", "pass": "#58d68d",
          "old": "#c0624b"}
FONT = "DejaVu Sans"


def setup():
    plt.rcParams.update({"font.family": FONT, "text.color": FG, "axes.labelcolor": DIM, "xtick.color": DIM,
                         "ytick.color": DIM, "axes.edgecolor": GRID, "figure.facecolor": BG, "axes.facecolor": BG,
                         "savefig.facecolor": BG})


def figure(w_px: int, h_px: int, dpi: int = 100):
    setup()
    fig = plt.figure(figsize=(w_px / dpi, h_px / dpi), dpi=dpi)
    return fig


def fill_rings(ax, rings, fc, ec, lw=0.8, alpha=1.0, z=2, ls="-"):
    for r in rings:
        ax.fill(r[:, 0], r[:, 1], fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z, ls=ls, joinstyle="round")


def line_rings(ax, rings, c, lw=0.6, alpha=1.0, z=1, ls="-"):
    for r in rings:
        rr = np.vstack([r, r[:1]])
        ax.plot(rr[:, 0], rr[:, 1], c=c, lw=lw, alpha=alpha, zorder=z, ls=ls, solid_joinstyle="round")


def scale_bar(ax, x0, y0, mm=10.0, label=None, c=FG, fs=11):
    ax.plot([x0, x0 + mm], [y0, y0], c=c, lw=2.2, solid_capstyle="butt", zorder=20)
    t = 0.07 * mm
    for x in (x0, x0 + mm):
        ax.plot([x, x], [y0 - t, y0 + t], c=c, lw=1.2, zorder=20)
    ax.text(x0 + mm / 2, y0 + 1.8 * t, label or f"{mm:g} mm", ha="center", va="bottom", fontsize=fs, color=c, zorder=20)


def rgb_frame(fig) -> np.ndarray:
    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba())
    return buf[:, :, :3].copy()


class Mp4Writer:
    """Pipe RGB frames into ffmpeg (from imageio-ffmpeg): H.264, yuv420p, 30 fps."""

    def __init__(self, path, w, h, fps=30, crf=20):
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.p = subprocess.Popen([exe, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                   "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
        self.w, self.h = w, h

    def write(self, rgb):
        assert rgb.shape[0] == self.h and rgb.shape[1] == self.w, (rgb.shape, self.w, self.h)
        self.p.stdin.write(rgb.tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def mp4_to_gif(mp4, gif, width=480, fps=15, colors=96):
    import imageio_ffmpeg
    exe = imageio_ffmpeg.get_ffmpeg_exe()
    flt = (f"fps={fps},scale={width}:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
           f"[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    subprocess.run([exe, "-y", "-loglevel", "error", "-i", str(mp4), "-vf", flt, "-loop", "0", str(gif)], check=True)
