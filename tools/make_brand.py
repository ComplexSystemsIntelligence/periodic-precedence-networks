"""Banner, logo and favicon of the documentation (docs/_static), drawn with matplotlib.

The motif is a recommended semester plan: shaded semester bands, a prerequisite chain
whose courses carry float (blue) and a zero-float course (vermilion) whose dashed
retake arrow overshoots the last semester."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "_static")
BRAND, NAVY, VERM, BAND = "#285780", "#14304a", "#D55E00", "#EEF2F6"
BLUES = ["#08306B", "#2171B5", "#6BAED6"]


def motif(ax, x0=0.0, w=3.0, h=1.6, lw=2.2, r=0.11):
    bw = w / 4
    for k in range(4):
        if k % 2 == 0:
            ax.add_patch(Rectangle((x0 + k * bw, 0), bw, h, color=BAND, lw=0, zorder=0))
    pts = [(x0 + 0.5 * bw, 0.72 * h), (x0 + 1.5 * bw, 0.72 * h), (x0 + 2.5 * bw, 0.30 * h)]
    side = [(x0 + 1.5 * bw, 0.30 * h), (x0 + 3.5 * bw, 0.72 * h)]
    for (a, b) in [(pts[0], pts[1]), (pts[1], side[1]), (pts[0], side[0]), (side[0], pts[2])]:
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, lw=lw, color=NAVY,
                                     shrinkA=r * 72 * 0.9, shrinkB=r * 72 * 0.9, zorder=2))
    for i, p in enumerate(pts[:2] + [side[1]]):
        ax.add_patch(Circle(p, r * h, fc=BLUES[i], ec=NAVY, lw=lw, zorder=3))
    ax.add_patch(Circle(side[0], r * h, fc=BLUES[2], ec=NAVY, lw=lw, zorder=3))
    ax.add_patch(Circle(pts[2], r * h, fc=VERM, ec=NAVY, lw=lw, zorder=3))
    ax.add_patch(FancyArrowPatch(pts[2], (x0 + w + 0.12 * bw, 0.30 * h), arrowstyle="-|>", mutation_scale=14,
                                 lw=lw, color=VERM, ls=(0, (2.2, 1.6)), connectionstyle="arc3,rad=-0.35",
                                 shrinkA=r * 72 * 0.9, zorder=2))


def banner():
    fig = plt.figure(figsize=(16, 4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 8); ax.set_ylim(0, 2); ax.axis("off"); ax.set_aspect("equal")
    motif(ax, x0=0.25, w=3.1, h=2.0)
    ax.text(3.85, 1.18, "periodnet", fontsize=64, fontweight="bold", color=NAVY, va="center")
    ax.text(3.88, 0.62, "failure tolerance and deadline risk\nin periodic precedence networks",
            fontsize=21, color=BRAND, va="center", linespacing=1.3)
    ax.add_patch(Rectangle((3.88, 0.22), 0.7, 0.04, color=VERM))
    fig.savefig(os.path.join(OUT, "banner.png"), dpi=100)
    plt.close(fig)


def logo(name="logo.png", size=4, dpi=128):
    fig = plt.figure(figsize=(size, size), dpi=dpi)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(-0.05, 3.15); ax.set_ylim(-0.8, 2.4); ax.axis("off"); ax.set_aspect("equal")
    motif(ax, x0=0.0, w=3.0, h=1.6, lw=4.0, r=0.13)
    fig.savefig(os.path.join(OUT, name), dpi=dpi, transparent=True)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    banner()
    logo()
    logo("favicon.png", size=1, dpi=64)
    print("brand written to", os.path.abspath(OUT))
