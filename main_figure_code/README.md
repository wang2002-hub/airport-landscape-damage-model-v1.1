# Main-figure code

Redraws Figures 1–7 of *Report volume, damage-extent coding and comparison basis shape case-mix profiles of airport bird-strike damage*
from the archived result tables, with the code that drew the submitted figures.

## Run

    python make_main_figures.py                          # 600 dpi LZW RGB TIFF in ./output
    python make_main_figures.py --format png --dpi 500   # the 500 dpi PNGs embedded in the manuscript

Arial is required: install it, or pass `--fonts DIR` with the `arial*.ttf` files. Font files are not included because Arial
cannot be redistributed. `--log-inputs FILE` lists the input files the run read. Inside the repository, pass `--out` with a folder
outside it, so that `verify_manifest.py` still passes.

## Contents

- `make_main_figures.py`: driver. It links `modules/` and `inputs/` into the folder layout the modules read, then calls one
  function per figure: `F1new`, `F2r`, `F3new`, `F4r`, `F5new`, `F6r`, `F7new`.
- `modules/`: the drawing code, unchanged from the session that drew the figures. `r11_common.py` (inputs, grid, map),
  `r12_figs_a.py` (further inputs), `r14_setup.py` (checksum guard for two inputs), `r14_figs.py` (palette and style),
  `r15_figs.py` (grid and Fig. 6 panels), `r15_more.py` (Figs 1–5 and 7), `r16_figs.py` (type specification and revised panels).
- `inputs/`: the 28 files the modules read (5.0 MB), with sizes and SHA-256 in `inputs_manifest.csv`. `doc_7.csv` and `doc_9.csv`
  are `Figure_1_plotted_values.csv` and `Figure_S1_plotted_values.csv` of the v1.2 figure assets.
- `../figure_correspondence.csv`: all 19 figure assets of the release with checksums and generating entry points.

## Verification

Run with only `inputs/`, the script reproduces the seven 500 dpi PNGs in `../figure_assets_v1.2` pixel for pixel, and its 600 dpi
output is the TIFF set there.

## Figure specification

183 mm wide. Every text item Arial 8 pt, black; panel letters 10 pt bold; panel titles 8 pt bold. One map (Fig. 1B; US state
outlines from the libpysal `us48` example data, Albers equal-area).

## Environment

Python 3.13.18 with the versions in `requirements-figures.txt`. Other versions can move text by a pixel.

## Licence

Code: MIT. Input tables: CC BY 4.0, as for the release.
