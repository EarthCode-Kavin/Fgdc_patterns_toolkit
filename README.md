# FGDC Geologic Patterns Toolkit

**A ready-to-use Python toolkit for the complete FGDC geologic map pattern library — 472 SVG + PNG patterns, a machine-readable catalog, plotting utilities, gallery contact sheets, and worked Jupyter notebooks.**

![Example stratigraphic column](gallery/example_strat_column.png)

## What's inside

| Path | Contents |
|------|----------|
| `patterns/svg/` | All **472** patterns as SVG (web maps, Inkscape/Illustrator, D3/Leaflet `<pattern>` fills) |
| `patterns/png/` | The same 472 patterns as PNG (matplotlib, QGIS, GIMP, reports) |
| `data/pattern_catalog.csv` / `.json` | Machine-readable catalog: code, series, color variant, usage class, FGDC lithology description, file paths |
| `scripts/fgdc_patterns.py` | Python helper library — search patterns, fill polygons, draw strat columns |
| `scripts/build_catalog.py` | Regenerates the catalog from the pattern files + FGDC chart |
| `scripts/build_gallery.py` | Regenerates contact sheets + `docs/pattern_index.md` |
| `scripts/example_coastal_log.py` | Worked example: a fully labeled coastal sediment core log |
| `notebooks/` | Three executed Jupyter notebooks (explorer, strat column, map fills) |
| `gallery/` | Contact-sheet previews of every series + example figures |
| `docs/pattern_index.md` | Full markdown table of all 207 codes, variants, and descriptions |
| `docs/fgdc-geolsym-patternchart.txt` | Original FGDC pattern-chart text (code → lithology names) |

## Quick start

```bash
pip install -r requirements.txt
jupyter lab notebooks/
```

```python
import sys; sys.path.insert(0, "scripts")
import fgdc_patterns as fp

fp.find("limestone")            # search patterns by lithology keyword
fp.show("627")                  # quick-look pattern 627 (Limestone)

# One-line stratigraphic column bed:
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4, 8))
fp.strat_bed(ax, 0, 10, "607")   # massive sandstone
fp.strat_bed(ax, 10, 16, "620")  # clay shale
fp.strat_bed(ax, 16, 24, "627")  # limestone
ax.set_xlim(-0.5, 4); ax.set_ylim(-1, 26)

# Fill any polygon with a map-unit pattern:
fp.fill_polygon(ax, polygon_xy, "101-K", scale=1.0)
```

## Pattern organization

The FGDC standard groups patterns into numbered series:

| Series | Theme | Intended use |
|--------|-------|--------------|
| 100 | Surficial deposits | Map-unit area fill |
| 200 | Sedimentary rocks | Map-unit area fill |
| 300 | Igneous rocks | Map-unit area fill |
| 400 | Miscellaneous & metamorphic | Map-unit area fill |
| 500 | Glacial & periglacial | Map-unit area fill |
| 600 | Sedimentary lithology | Stratigraphic columns / sections |
| 700 | Metamorphic, igneous & vein-matter lithology | Stratigraphic columns / sections |

Map-unit patterns (100–500) come in color variants encoded in the filename suffix:
**`-K`** black · **`-C`** cyan · **`-M`** magenta · **`-R`** red · **`-B`** brown · **`-DO`** dropout (white/knockout, for overprinting colored units). Lithology patterns (600–700) ship in a single default styling.

Browse everything visually in [`gallery/GALLERY.md`](gallery/GALLERY.md) or as a table in [`docs/pattern_index.md`](docs/pattern_index.md).

![Mock geologic map with FGDC area patterns](gallery/example_map_fills.png)

## Worked example: coastal sediment core log

`scripts/example_coastal_log.py` draws a fully labeled measured-section log of a
synthetic Holocene coastal barrier–lagoon core: depth scale, bed width scaled to
grain size (clay → gravel), FGDC Series 600 pattern fills, facies descriptions
with leader lines, and a pattern legend keyed to FGDC-STD-013-2006.

```bash
python scripts/example_coastal_log.py   # -> gallery/example_coastal_log.png
```

![Labeled coastal sediment core log](gallery/example_coastal_log.png)

## Notebooks

1. **`01_pattern_explorer.ipynb`** — load the catalog, search by lithology keyword, compare color variants, browse series grids.
2. **`02_stratigraphic_column.ipynb`** — build publication-style stratigraphic columns (including a weathering-profile variant) with Series 600/700 lithology patterns.
3. **`03_map_unit_fills.ipynb`** — tile Series 100–500 patterns into arbitrary polygons; dropout/color variants over unit colors; recipe for GeoPandas/cartopy and SVG web maps.

## Using the SVGs on the web

```html
<svg>
  <defs>
    <pattern id="limestone" patternUnits="userSpaceOnUse" width="60" height="60">
      <image href="patterns/svg/627.svg" width="60" height="60"/>
    </pattern>
  </defs>
  <path d="..." fill="url(#limestone)"/>
</svg>
```

## Citation

If you use these patterns, please cite the official standard:

> Federal Geographic Data Committee [prepared for the FGDC by the U.S. Geological Survey], 2006, **FGDC Digital Cartographic Standard for Geologic Map Symbolization**: Reston, Va., Federal Geographic Data Committee Document Number **FGDC-STD-013-2006**, 290 p., 2 plates. Available at <https://ngmdb.usgs.gov/fgdc_gds/geolsymstd.php> and <https://pubs.usgs.gov/tm/2006/11A02/>.

The SVG/PNG extraction of the pattern library was performed by **Daven Quinn**:

> Quinn, D.P., *geologic-patterns: The entire FGDC pattern library extracted to SVG and PNG for use on the modern web*, GitHub repository, <https://github.com/davenquinn/geologic-patterns>.

Pattern **718 (Granite, 1st option)** is absent from that extraction; this
toolkit recovers it directly from the official FGDC Pattern Chart PDF
(USGS Techniques and Methods 11-A2), verified against the printed chart.

A `CITATION.cff` file is included for citation managers.

## License

The FGDC symbology is a **U.S. federal government work in the public domain**. Daven Quinn's repackaging and this toolkit's added code, catalog, and documentation are released under **CC0 1.0** (public domain dedication) — see `LICENSE`. Use freely, including commercially; citation of the FGDC standard is good scholarly practice.

## Regenerating derived products

```bash
python scripts/build_catalog.py   # data/pattern_catalog.{csv,json}
python scripts/build_gallery.py   # gallery/*.png, docs/pattern_index.md
```

## Acknowledgments

- **Federal Geographic Data Committee / U.S. Geological Survey** — the original standard and pattern designs (FGDC-STD-013-2006).
- **Daven Quinn** — vector extraction of the full pattern library.
