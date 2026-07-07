"""
fgdc_patterns — helper library for using FGDC geologic map patterns in Python.

Pattern source: FGDC Digital Cartographic Standard for Geologic Map
Symbolization (FGDC-STD-013-2006), vectorized by Daven Quinn
(https://github.com/davenquinn/geologic-patterns). Public domain / CC0.

Core functions
--------------
load_catalog()                     -> pandas.DataFrame of all patterns
find(keyword, variant="K")        -> matching catalog rows
pattern_image(pattern_id)          -> numpy array (RGBA) of the PNG
show(pattern_id)                   -> quick-look a pattern
fill_polygon(ax, xy, pattern_id)   -> tile a pattern inside any polygon
strat_bed(ax, y0, y1, pattern_id)  -> draw one bed of a stratigraphic column
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import PathPatch, Polygon as MplPolygon
from matplotlib.path import Path as MplPath
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CATALOG_CSV = ROOT / "data" / "pattern_catalog.csv"
PNG_DIR = ROOT / "patterns" / "png"

_catalog_cache: pd.DataFrame | None = None


def load_catalog() -> pd.DataFrame:
    """Load the pattern catalog as a DataFrame (cached)."""
    global _catalog_cache
    if _catalog_cache is None:
        _catalog_cache = pd.read_csv(CATALOG_CSV, dtype={"code": str})
    return _catalog_cache


def find(keyword: str = "", variant: str | None = None,
         series: int | None = None) -> pd.DataFrame:
    """
    Search patterns by lithology keyword, variant, and/or series.

    >>> find("limestone")           # all limestone patterns
    >>> find("104", variant="C")    # not typical; lithology patterns (600/700)
    ...                             # have no color variants, map patterns do
    >>> find(series=600)            # all sedimentary lithology patterns
    """
    df = load_catalog()
    if keyword:
        df = df[df["description"].str.contains(keyword, case=False, na=False)]
    if variant is not None:
        df = df[df["variant"] == variant]
    if series is not None:
        df = df[df["series"] == series]
    return df.reset_index(drop=True)


def png_path(pattern_id: str) -> Path:
    """Resolve a pattern id (e.g. '627-K' or '627') to its PNG file."""
    p = PNG_DIR / f"{pattern_id}.png"
    if p.exists():
        return p
    # fall back: strip any variant suffix, then try preferred variants
    base = pattern_id.split("-")[0]
    for suffix in ("", "-K", "-C", "-M", "-DO", "-R", "-B"):
        q = PNG_DIR / f"{base}{suffix}.png"
        if q.exists():
            return q
    raise FileNotFoundError(f"No PNG found for pattern '{pattern_id}'")


def pattern_image(pattern_id: str) -> np.ndarray:
    """Load a pattern PNG as an RGBA numpy array."""
    return np.asarray(Image.open(png_path(pattern_id)).convert("RGBA"))


def description(pattern_id: str) -> str:
    """FGDC lithology description for a pattern id, if defined."""
    code = pattern_id.split("-")[0]
    df = load_catalog()
    hit = df.loc[df["code"] == code, "description"].dropna()
    return hit.iloc[0] if len(hit) and isinstance(hit.iloc[0], str) else ""


def show(pattern_id: str, ax=None):
    """Quick-look plot of a single pattern swatch."""
    img = pattern_image(pattern_id)
    if ax is None:
        _, ax = plt.subplots(figsize=(2.4, 2.4))
    ax.imshow(img)
    ax.set_title(f"{pattern_id}\n{description(pattern_id)}",
                 fontsize=8, wrap=True)
    ax.axis("off")
    return ax


def _tiled(img: np.ndarray, nx: int, ny: int) -> np.ndarray:
    """Tile a pattern image nx times horizontally, ny vertically."""
    return np.tile(img, (max(ny, 1), max(nx, 1), 1))


def fill_polygon(ax, xy, pattern_id: str, scale: float = 1.0,
                 edgecolor: str = "black", linewidth: float = 1.0,
                 facecolor: str = "white"):
    """
    Fill an arbitrary polygon with a tiled FGDC pattern.

    Parameters
    ----------
    ax : matplotlib Axes
    xy : (N, 2) array of polygon vertices in data coordinates
    pattern_id : e.g. "627-K" (limestone, black)
    scale : pattern repeat size in data units per tile (bigger = coarser)
    """
    xy = np.asarray(xy, dtype=float)
    xmin, ymin = xy.min(axis=0)
    xmax, ymax = xy.max(axis=0)
    img = pattern_image(pattern_id)

    nx = int(np.ceil((xmax - xmin) / scale)) + 1
    ny = int(np.ceil((ymax - ymin) / scale)) + 1
    tiled = _tiled(img, nx, ny)

    # optional white backing so patterns stay opaque over other layers
    if facecolor is not None:
        ax.add_patch(MplPolygon(xy, closed=True, facecolor=facecolor,
                                edgecolor="none", zorder=2))

    im = ax.imshow(tiled, extent=(xmin, xmin + nx * scale,
                                  ymin, ymin + ny * scale),
                   origin="lower", zorder=3, interpolation="bilinear")
    clip = PathPatch(MplPath(xy), transform=ax.transData)
    im.set_clip_path(clip)

    ax.add_patch(MplPolygon(xy, closed=True, facecolor="none",
                            edgecolor=edgecolor, linewidth=linewidth,
                            zorder=4))
    return im


def strat_bed(ax, y_bottom: float, y_top: float, pattern_id: str,
              width: float = 1.0, x0: float = 0.0, label: str | None = None,
              scale: float = 0.35, label_fontsize: int = 9):
    """
    Draw one bed of a stratigraphic column between y_bottom and y_top.

    `label` (defaults to the FGDC description) is drawn to the right
    of the column.
    """
    xy = [(x0, y_bottom), (x0 + width, y_bottom),
          (x0 + width, y_top), (x0, y_top)]
    fill_polygon(ax, xy, pattern_id, scale=scale)
    if label is None:
        label = description(pattern_id) or pattern_id
    ax.annotate(label, xy=(x0 + width + 0.08, (y_bottom + y_top) / 2),
                va="center", ha="left", fontsize=label_fontsize)
    return ax
