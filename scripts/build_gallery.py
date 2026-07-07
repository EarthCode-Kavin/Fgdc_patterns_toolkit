#!/usr/bin/env python3
"""
Generate contact-sheet gallery images (one per FGDC series) plus GALLERY.md
and docs/pattern_index.md.

Usage:
    python scripts/build_gallery.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

CATALOG = pd.read_csv(ROOT / "data" / "pattern_catalog.csv", dtype={"code": str})
GALLERY = ROOT / "gallery"
GALLERY.mkdir(exist_ok=True)

NCOLS = 8
CELL = 1.15  # inches per swatch


def sheet_for_series(series: int, df: pd.DataFrame) -> str:
    """Render one contact sheet; prefer black (K) or default variants."""
    # one representative swatch per code: default > K > first available
    reps = []
    for code, g in df.groupby("code"):
        order = {"default": 0, "K": 1}
        g = g.assign(rank=g["variant"].map(order).fillna(9)).sort_values("rank")
        reps.append(g.iloc[0])
    reps = pd.DataFrame(reps).sort_values("code")

    n = len(reps)
    nrows = -(-n // NCOLS)
    fig, axes = plt.subplots(nrows, NCOLS,
                             figsize=(NCOLS * CELL, nrows * (CELL + 0.32)))
    axes = axes.ravel()
    for ax in axes[n:]:
        ax.axis("off")
    for ax, (_, row) in zip(axes, reps.iterrows()):
        img = Image.open(ROOT / row["png"]).convert("RGB")
        ax.imshow(img)
        title = row["code"]
        desc = row["description"]
        if isinstance(desc, str) and desc:
            desc_short = desc if len(desc) <= 26 else desc[:24] + "…"
            title += f"\n{desc_short}"
        ax.set_title(title, fontsize=5.5)
        ax.axis("off")
    name = f"series-{series}.png"
    fig.suptitle(df["series_name"].iloc[0], fontsize=11, y=1.0)
    fig.tight_layout()
    fig.savefig(GALLERY / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return name


def main() -> None:
    lines = ["# Pattern Gallery",
             "",
             "One representative swatch per pattern code (black/default "
             "variant), grouped by FGDC series. See "
             "`data/pattern_catalog.csv` for every color variant.",
             ""]
    for series, df in CATALOG.groupby("series"):
        fname = sheet_for_series(series, df)
        lines += [f"## {df['series_name'].iloc[0]}", "",
                  f"![Series {series}]({fname})", ""]
        print(f"series {series}: {df['code'].nunique()} codes -> {fname}")
    (GALLERY / "GALLERY.md").write_text("\n".join(lines))

    # full markdown index
    idx = ["# FGDC Pattern Index", "",
           "All 471 pattern files (206 codes) with color variants and FGDC "
           "lithology descriptions where defined by the standard.", "",
           "| Code | Variants | Series | Usage | Description |",
           "|------|----------|--------|-------|-------------|"]
    for code, g in CATALOG.groupby("code"):
        variants = ", ".join(sorted(g["variant"].unique()))
        r = g.iloc[0]
        desc = r["description"] if isinstance(r["description"], str) else ""
        idx.append(f"| {code} | {variants} | {r['series']} | "
                   f"{r['usage']} | {desc} |")
    (ROOT / "docs" / "pattern_index.md").write_text("\n".join(idx))
    print("Wrote gallery/GALLERY.md and docs/pattern_index.md")


if __name__ == "__main__":
    main()
