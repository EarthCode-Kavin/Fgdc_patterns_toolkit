#!/usr/bin/env python3
"""
Example: a labeled coastal sediment core log drawn with FGDC lithology patterns.

Draws a synthetic Holocene barrier–lagoon core (CB-01) as a classic measured
section: depth scale on the left, bed width scaled to grain size, FGDC
Series 600 patterns as bed fills, facies descriptions on the right, and a
pattern legend at the bottom.

Usage:
    python scripts/example_coastal_log.py
Output:
    gallery/example_coastal_log.png
"""

import sys
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fgdc_patterns as fp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "gallery" / "example_coastal_log.png"

# Grain-size axis (bed width in data units encodes texture, mud -> gravel)
GRAIN_TICKS = [
    (0.8, "clay"),
    (1.2, "silt"),
    (1.6, "vf"),
    (2.0, "f"),
    (2.4, "m"),
    (2.8, "c"),
    (3.4, "gravel"),
]

# (top_m, base_m, pattern, width, facies, description)
BEDS = [
    (0.0, 0.7, "607", 2.0, "Eolian dune",
     "Well-sorted fine sand, massive to faintly\nlaminated; rootlets near top"),
    (0.7, 1.9, "608", 2.2, "Beach foreshore",
     "Planar-laminated fine–medium sand;\nseaward-dipping lamination, heavy-\nmineral streaks"),
    (1.9, 2.6, "611", 1.8, "Tidal sand flat",
     "Ripple cross-laminated very fine–fine\nsand; flaser bedding, burrowed"),
    (2.6, 3.4, "616", 1.2, "Mud flat",
     "Laminated silt with thin sand streaks;\nbioturbated, scattered shell debris"),
    (3.4, 4.6, "620", 0.8, "Lagoon",
     "Soft organic-rich clay; plant fragments,\nbrackish fauna"),
    (4.6, 5.2, "657", 1.0, "Salt marsh",
     "Fibrous peat with in-place rhizomes;\nsharp top, gradational base"),
    (5.2, 5.6, "652", 2.8, "Washover / shell bed",
     "Coarse shelly sand; abraded valves,\nlandward-thinning sheet"),
    (5.6, 6.6, "609", 2.6, "Tidal inlet fill",
     "Cross-bedded medium–coarse sand;\nbidirectional dune foresets, shell lags"),
    (6.6, 7.0, "601", 3.4, "Transgressive lag",
     "Poorly sorted gravel with rounded\npebbles, shell hash; erosional base"),
    (7.0, 7.6, "619", 1.4, "Pleistocene substrate",
     "Stiff, mottled sandy mud; oxidized,\ndesiccation cracks at top (sequence\nboundary)"),
]

DEPTH_MAX = 7.6
X_TEXT = 4.35          # where the description column starts
PATTERN_SCALE = 0.55   # data units per pattern tile


def draw_log(ax):
    # dashed grain-size guide lines behind the column
    for x, _ in GRAIN_TICKS:
        ax.plot([x, x], [0, DEPTH_MAX], ls=(0, (2, 3)), lw=0.6,
                color="0.65", zorder=1)

    # beds
    for top, base, pat, width, facies, desc in BEDS:
        xy = [(0, top), (width, top), (width, base), (0, base)]
        fp.fill_polygon(ax, xy, pat, scale=PATTERN_SCALE, linewidth=0.9)
        # FGDC pattern code tag at the left edge of each bed
        ax.text(-0.12, (top + base) / 2, pat, va="center", ha="right",
                fontsize=7, color="0.45", style="italic")

    # facies labels: greedy top-down layout so text blocks never collide
    HEAD_H, LINE_H, GAP = 0.22, 0.16, 0.12
    prev_bottom = -0.4
    for top, base, pat, width, facies, desc in BEDS:
        y_mid = (top + base) / 2
        n_lines = desc.count("\n") + 1
        block_h = HEAD_H + n_lines * LINE_H
        y0 = max(y_mid - block_h / 2, prev_bottom + GAP)
        prev_bottom = y0 + block_h

        ax.plot([width + 0.06, X_TEXT - 0.5, X_TEXT - 0.15],
                [y_mid, y_mid, y0 + HEAD_H / 2],
                lw=0.6, color="0.45", solid_capstyle="round")
        ax.text(X_TEXT, y0, facies, va="top", ha="left",
                fontsize=10, fontweight="bold")
        ax.text(X_TEXT, y0 + HEAD_H, desc, va="top", ha="left",
                fontsize=8.2, color="0.25", linespacing=1.3)

    # column outline reference line at x=0
    ax.plot([0, 0], [0, DEPTH_MAX], color="black", lw=1.2, zorder=5)

    # grain-size header
    for x, lab in GRAIN_TICKS:
        ax.text(x, -0.18, lab, rotation=45, ha="left", va="bottom",
                fontsize=8, color="0.35")
    ax.text(1.9, -0.62, "grain size →", ha="center", va="bottom",
            fontsize=8.5, color="0.35", style="italic")

    # depth axis
    ax.set_ylim(DEPTH_MAX + 0.55, -0.85)          # depth increases downward
    ax.set_xlim(-0.95, 9.6)
    ax.set_yticks([i * 0.5 for i in range(int(DEPTH_MAX * 2) + 1)], minor=True)
    ax.set_yticks(range(0, int(DEPTH_MAX) + 1))
    ax.set_ylabel("Depth below surface (m)", fontsize=10)
    ax.tick_params(axis="y", which="major", length=6)
    ax.tick_params(axis="y", which="minor", length=3)
    ax.set_xticks([])
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_bounds(0, DEPTH_MAX)


def draw_legend(ax):
    ax.set_axis_off()
    ax.set_title("FGDC Series 600 lithology patterns used (FGDC-STD-013-2006)",
                 fontsize=9, loc="left", pad=8)
    seen, entries = set(), []
    for _, _, pat, *_ in BEDS:
        if pat not in seen:
            seen.add(pat)
            entries.append((pat, fp.description(pat)))

    ncol = 4
    for i, (pat, desc) in enumerate(entries):
        col, row = i % ncol, i // ncol
        x0, y0 = col * 2.6, -row * 1.35
        xy = [(x0, y0), (x0 + 0.55, y0), (x0 + 0.55, y0 + 0.55), (x0, y0 + 0.55)]
        fp.fill_polygon(ax, xy, pat, scale=0.55, linewidth=0.7)
        wrapped = textwrap.fill(desc, 28)
        ax.text(x0 + 0.68, y0 + 0.55, pat, fontsize=8, fontweight="bold",
                va="top")
        ax.text(x0 + 0.68, y0 + 0.28, wrapped, fontsize=6.6, va="top",
                color="0.25", linespacing=1.25)
    ax.set_xlim(-0.1, ncol * 2.6)
    ax.set_ylim(-2 * 1.35 - 0.35, 0.8)
    ax.set_aspect("auto")


def main():
    fig = plt.figure(figsize=(10.5, 12.5))
    gs = fig.add_gridspec(2, 1, height_ratios=[10, 2.8], hspace=0.14,
                          left=0.09, right=0.97, top=0.90, bottom=0.03)
    ax = fig.add_subplot(gs[0])
    ax_leg = fig.add_subplot(gs[1])

    draw_log(ax)
    draw_legend(ax_leg)

    fig.suptitle("Core CB-01 — Holocene coastal barrier–lagoon sequence",
                 fontsize=14, fontweight="bold", x=0.09, ha="left", y=0.965)
    fig.text(0.09, 0.935,
             "Synthetic example log · bed width scaled to grain size · "
             "fills: FGDC Digital Cartographic Standard for Geologic Map "
             "Symbolization",
             fontsize=9, color="0.35")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=250)
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
