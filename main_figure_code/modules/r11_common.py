
import os, glob, numpy as np, pandas as pd
import matplotlib as mpl, matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import matplotlib.patheffects as pe
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle, Polygon
W = os.environ["CS_WORKDIR"]; C = f"{W}/.cache"
for _f in sorted(glob.glob(f"{C}/fonts/arial*.ttf")): fm.fontManager.addfont(_f)
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(font="Arial", sizes=(7, 7, 7))
INK = "#222222"
mpl.rcParams.update({
 "font.family": "Arial", "font.size": 7, "axes.labelsize": 7, "axes.titlesize": 7, "xtick.labelsize": 7, "ytick.labelsize": 7,
 "legend.fontsize": 7, "legend.title_fontsize": 7, "axes.linewidth": 0.5, "axes.edgecolor": INK, "axes.labelcolor": "black",
 "text.color": "black", "xtick.color": INK, "ytick.color": INK, "xtick.labelcolor": "black", "ytick.labelcolor": "black",
 "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
 "xtick.major.size": 2.0, "ytick.major.size": 2.0, "xtick.minor.size": 1.2, "ytick.minor.size": 1.2,
 "xtick.major.pad": 1.5, "ytick.major.pad": 1.5, "axes.labelpad": 2.0, "xtick.direction": "out", "ytick.direction": "out",
 "lines.linewidth": 0.8, "lines.markersize": 3, "patch.linewidth": 0.5, "errorbar.capsize": 0,
 "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
 "legend.frameon": False, "legend.handlelength": 1.2, "legend.handleheight": 0.7, "legend.handletextpad": 0.4,
 "legend.borderaxespad": 0.2, "legend.borderpad": 0.2, "legend.labelspacing": 0.3, "legend.columnspacing": 1.0,
 "savefig.dpi": 600, "savefig.bbox": "standard", "savefig.pad_inches": 0.0,
 "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
 "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
 "axes.unicode_minus": True})
P = dict(blue="#3182BD", orange="#D95F02", purple="#984EA3", teal="#4DAFAF", green="#8DC63F", yellow="#FEE066",
         red="#E84A48", lav="#9C9EDE", grey="#BDBDBD", dgrey="#737373", mgrey="#4D4D4D", ink=INK,
         blueL="#C6DBEF", blueXL="#DEEBF7", purpL="#DCC6E6", purpXL="#F0E6F4", orangeL="#F7C7A3", tealL="#C3E6E6",
         lavL="#C3C4EC", lavXL="#E2E2F5", land="#EBEBEB")
GROUP_BLUES = {1: "#D0E1F2", 2: "#94C4DF", 3: "#4A98C9", 4: "#1764AB", 5: "#08306B"}
OE_CMAP = LinearSegmentedColormap.from_list("oe", ["#2166AC", "#67A9CF", "#F7F7F7", "#EF8A62", "#B2182B"])
OE_NORM = Normalize(np.log(0.25), np.log(4))
HALO = [pe.withStroke(linewidth=1.6, foreground="white")]
FW = 183.0
def mmfig(h):
    fig = plt.figure(figsize=(FW / 25.4, h / 25.4)); fig._hmm = h; return fig
def mmax(fig, x, y, w, h, **kw):
    H = fig._hmm; return fig.add_axes([x / FW, 1 - (y + h) / H, w / FW, h / H], **kw)
def mmletter(fig, x, y, s):
    fig.text(x / FW, 1 - y / fig._hmm, s, fontsize=8, fontweight="bold", ha="left", va="top")
def save_check(fig, name):
    fig.savefig(name, dpi=600)
    check_figure(fig, name, final_width_in=FW / 25.4, min_pt=7)
    plt.close(fig)

# ---- data (all plotted values come from these files unchanged)
design = pd.read_csv(f"{C}/doc_7.csv").set_index("population")
f2p = pd.read_csv(f"{C}/fr/out2/fig02/fig02_plotted_values.csv")
f2v = pd.read_csv(f"{C}/fr/out2/fig02/fig02_report_volume_values.csv")
ext = pd.read_csv(f"{C}/fr/components/airport_review_figures/inputs_period/damage_extent.csv")
nat = pd.read_csv(f"{C}/psd/pkg/sd_period/national_profiles.csv")
rng = pd.read_csv(f"{C}/fr/components/national_profile_figures/inputs_period/target_control_ranges.csv")
cmpd = pd.read_csv(f"{C}/fr/components/airport_review_figures/inputs_period/airport_comparisons.csv")
pool = pd.read_csv(f"{C}/fr/components/airport_review_figures/inputs_period/pooled_comparison.csv").iloc[0]
pp = pd.read_csv(f"{C}/fr/components/reference_comparison/inputs_period/paired_profiles.csv")
pset = pd.read_csv(f"{C}/fr/components/reference_comparison/inputs_period/paired_set_comparisons.csv")
coords = pd.read_csv(f"{C}/doc_9.csv")
_fo = pd.read_csv(f"{C}/prr/national_extent_profiles.csv")
folds = _fo[_fo.endpoint == "any_damage"][["airport", "fold"]]
g = nat.merge(coords, left_on="airport", right_on="airport_id", how="left").merge(folds, on="airport", how="left")
tgt = coords[coords.target].copy()
ORDER8 = ["DEN", "JFK", "MIA", "MSP", "BOS", "SFO", "SAT", "STL"]

# ---- base map (CONUS Albers, EPSG:5070, as in Fig. S1)
import geopandas as gpd
from libpysal import examples
st = gpd.read_file(examples.get_path("us48.shp")).set_crs("EPSG:4269").to_crs("EPSG:5070")
nation = st.dissolve()
_x0, _y0, _x1, _y1 = st.total_bounds
XL = (_x0 - 0.02e6, _x1 + 0.02e6); YL = (_y0 - 0.06e6, _y1 + 0.02e6)
MAP_ASPECT = (YL[1] - YL[0]) / (XL[1] - XL[0])
def basemap(ax):
    st.plot(ax=ax, facecolor=P["land"], edgecolor="white", linewidth=0.4, zorder=1)
    nation.boundary.plot(ax=ax, color="#C8C8C8", linewidth=0.3, zorder=1.5)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()
def scalebar(ax, x0, y0, km=500):
    ax.plot([x0, x0 + km * 1e3], [y0, y0], color=INK, lw=0.6, solid_capstyle="butt", zorder=7)
    ax.text(x0 + km * 5e2, y0 + 0.04e6, f"{km} km", ha="center", va="bottom", fontsize=7, zorder=7)
