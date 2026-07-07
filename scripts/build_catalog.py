#!/usr/bin/env python3
"""
Build a machine-readable catalog (CSV + JSON) of all FGDC geologic patterns.

Parses the official FGDC pattern chart text (docs/fgdc-geolsym-patternchart.txt)
for lithology descriptions (Series 600-700) and scans patterns/ for every
SVG/PNG asset, decoding the color-variant suffixes.

Source standard:
    FGDC Digital Cartographic Standard for Geologic Map Symbolization,
    FGDC-STD-013-2006. https://ngmdb.usgs.gov/fgdc_gds/geolsymstd.php

Usage:
    python scripts/build_catalog.py
"""

import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG_DIR = ROOT / "patterns" / "svg"
PNG_DIR = ROOT / "patterns" / "png"
CHART = ROOT / "docs" / "fgdc-geolsym-patternchart.txt"
OUT_CSV = ROOT / "data" / "pattern_catalog.csv"
OUT_JSON = ROOT / "data" / "pattern_catalog.json"

# FGDC color-variant suffix meanings (from the official pattern chart legend)
VARIANTS = {
    "K": "black",
    "C": "cyan",
    "M": "magenta",
    "R": "red",
    "B": "brown",
    "DO": "dropout (white/knockout)",
    "CMYK": "full CMYK color",
    "": "default",
}

SERIES = {
    1: "Surficial patterns (Series 100)",
    2: "Sedimentary patterns (Series 200)",
    3: "Igneous patterns (Series 300)",
    4: "Miscellaneous and metamorphic patterns (Series 400)",
    5: "Glacial and periglacial patterns (Series 500)",
    6: "Sedimentary lithology patterns (Series 600)",
    7: "Metamorphic, igneous, and vein-matter lithology patterns (Series 700)",
}

# Series 600-700 are lithology patterns intended for stratigraphic
# columns/sections; 100-500 are map-unit area patterns.
LITHOLOGY_SERIES = {6, 7}


def parse_descriptions(chart_path: Path) -> dict[str, str]:
    """Extract 'CODE  Description' lines from the FGDC pattern chart text."""
    desc = {}
    for line in chart_path.read_text().splitlines():
        m = re.match(r"^(\d{3})\s+(.+?)\s*$", line.strip())
        if m:
            desc[m.group(1)] = m.group(2)
    return desc


def main() -> None:
    descriptions = parse_descriptions(CHART)
    rows = []
    for svg in sorted(SVG_DIR.glob("*.svg")):
        stem = svg.stem                      # e.g. "627-K" or "101"
        m = re.match(r"^(\d{3})(?:-([A-Z]+))?$", stem)
        if not m:
            continue
        code, variant = m.group(1), (m.group(2) or "")
        series_digit = int(code[0])
        png = PNG_DIR / f"{stem}.png"
        rows.append(
            {
                "pattern_id": stem,
                "code": code,
                "variant": variant or "default",
                "variant_color": VARIANTS.get(variant, "unknown"),
                "series": series_digit * 100,
                "series_name": SERIES.get(series_digit, "Unknown"),
                "usage": "lithology (strat columns/sections)"
                if series_digit in LITHOLOGY_SERIES
                else "map-unit area fill",
                "description": descriptions.get(code, ""),
                "svg": f"patterns/svg/{svg.name}",
                "png": f"patterns/png/{png.name}" if png.exists() else "",
            }
        )

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    OUT_JSON.write_text(json.dumps(rows, indent=1))

    n_codes = len({r["code"] for r in rows})
    n_named = len({r["code"] for r in rows if r["description"]})
    print(f"Wrote {len(rows)} pattern files ({n_codes} unique codes, "
          f"{n_named} with FGDC lithology descriptions)")
    print(f"  -> {OUT_CSV.relative_to(ROOT)}")
    print(f"  -> {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
