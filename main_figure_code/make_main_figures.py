#!/usr/bin/env python3
"""Redraw main Figures 1-7 from the archived result tables, with the code that drew the submitted figures.

Usage (from this folder):
    python make_main_figures.py                      # 600 dpi LZW RGB TIFF in ./output
    python make_main_figures.py --format png --dpi 500
Options: --inputs DIR (default ./inputs), --fonts DIR (folder with arial*.ttf; omit if Arial is installed),
         --out DIR (default ./output), --log-inputs FILE (write the input files that were read).
The drawing code is in ./modules and is run unchanged; this script only supplies the folder layout it expects.
"""
import argparse, builtins, io, os, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIGURES = [("fig01_study_design", "F1new"), ("fig02_reporting_signals", "F2r"), ("fig03_damage_extent", "F3new"),
           ("fig04_national_profiles", "F4r"), ("fig05_airport_comparisons", "F5new"),
           ("fig06_paired_profiles_and_overlap", "F6r"), ("fig07_review_protocol", "F7new")]


def main():
    ap = argparse.ArgumentParser(description="Redraw main Figures 1-7 from the archived result tables.")
    ap.add_argument("--inputs", default=os.path.join(HERE, "inputs"))
    ap.add_argument("--fonts", default=None)
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    ap.add_argument("--format", choices=("tiff", "png"), default="tiff")
    ap.add_argument("--dpi", type=int, default=600)
    ap.add_argument("--log-inputs", default=None)
    a = ap.parse_args()
    inputs = os.path.realpath(a.inputs)
    os.makedirs(a.out, exist_ok=True)

    # The modules read their inputs from <CS_WORKDIR>/.cache; build that layout with links.
    work = tempfile.mkdtemp(prefix="main_figures_")
    cache = os.path.join(work, ".cache")
    os.makedirs(cache)
    mods = os.path.join(HERE, "modules")
    for name in os.listdir(mods):
        os.symlink(os.path.join(mods, name), os.path.join(cache, name))
    for name in os.listdir(inputs):
        if not os.path.lexists(os.path.join(cache, name)):
            os.symlink(os.path.join(inputs, name), os.path.join(cache, name))
    if a.fonts:
        link = os.path.join(cache, "fonts")
        if os.path.lexists(link):
            os.remove(link)
        os.symlink(os.path.realpath(a.fonts), link)
    os.environ["CS_WORKDIR"] = work
    os.environ.pop("CS_PLUGINS", None)  # layout checks of the drawing session are not needed here

    import matplotlib
    matplotlib.use("Agg")
    import pandas as pd

    read = set()
    _csv, _open = pd.read_csv, builtins.open

    def note(p):
        if isinstance(p, (str, bytes, os.PathLike)):
            r = os.path.realpath(p)
            if r.startswith(inputs + os.sep):
                read.add(os.path.relpath(r, inputs))

    def read_csv(p, *x, **k):
        note(p)
        return _csv(p, *x, **k)

    def opener(p, *x, **k):
        note(p)
        return _open(p, *x, **k)

    pd.read_csv, builtins.open = read_csv, opener
    g = {"__name__": "main_figures", "__builtins__": builtins}
    for m in ("r14_setup.py", "r15_figs.py", "r15_more.py", "r16_figs.py"):
        with _open(os.path.join(cache, m)) as f:
            exec(compile(f.read(), m, "exec"), g)

    from PIL import Image
    import matplotlib.pyplot as plt
    for stem, fn in FIGURES:
        out = g[fn]()
        fig = out[0] if isinstance(out, tuple) else out
        g["unify_text"](fig)
        if a.format == "png":
            path = os.path.join(a.out, stem + ".png")
            fig.savefig(path, dpi=a.dpi)
        else:
            buf = io.BytesIO()
            fig.savefig(buf, format="png", dpi=a.dpi)
            path = os.path.join(a.out, stem + ".tiff")
            Image.open(buf).convert("RGB").save(path, compression="tiff_lzw", dpi=(a.dpi, a.dpi))
        plt.close(fig)
        print("wrote", path)
    if a.log_inputs:
        with _open(a.log_inputs, "w") as f:
            f.write("\n".join(sorted(read)) + "\n")


if __name__ == "__main__":
    main()
