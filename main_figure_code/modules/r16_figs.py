# R15 figure round (module r16). Load after r15_more.py, in the same globals.
# Type: every text item Arial 8 pt black, regular weight; panel letters 10 pt bold; panel titles 8 pt bold.
# Maps: only Fig. 1B keeps a map; Fig. 2D, Fig. 4A and Fig. 6A-B are non-map panels.
# All plotted values come unchanged from the cached result tables loaded by r11_common / r12_figs_a / r15_more.
import re
import matplotlib as mpl
from matplotlib.text import Text
from matplotlib.legend import Legend
from matplotlib.ft2font import FT2Font
from matplotlib import font_manager as _fm

LFS = 10; FS = 8; LMAP = {}
_ARIAL = FT2Font(_fm.findfont(_fm.FontProperties(family="Arial"))).get_charmap()
_RC16 = {"font.family": "Arial", "font.size": FS, "axes.labelsize": FS, "axes.titlesize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS,
         "legend.fontsize": FS, "legend.title_fontsize": FS, "figure.titlesize": FS, "text.color": "black", "axes.labelcolor": "black",
         "xtick.labelcolor": "black", "ytick.labelcolor": "black", "legend.labelcolor": "black", "font.weight": "normal",
         "axes.labelweight": "normal", "axes.titleweight": "normal"}
if "_style14" not in globals(): _style14 = style
def style():
    _style14(); mpl.rcParams.update(_RC16)

def head2(fig, x, y, L, title=None):
    """Panel letter (10 pt bold) and title (8 pt bold) on one baseline; (x, y) is the cell's top-left corner in mm."""
    L = LMAP.get(L, L)
    fig.text(x / FW, 1 - (y + 4.0) / fig._hmm, L, fontsize=LFS, fontweight="bold", ha="left", va="baseline", gid="letter")
    if title:
        fig.text((x + 4.4) / FW, 1 - (y + 4.0) / fig._hmm, title, fontsize=FS, fontweight="bold", ha="left", va="baseline", gid="title")

def unify_text(fig):
    """One type spec for every text item: 8 pt regular black Arial; letters 10 pt bold, titles 8 pt bold."""
    for ax in fig.axes:
        ax.tick_params(axis="both", which="both", labelsize=FS, labelcolor="black")
    for lg in fig.findobj(Legend):
        lg._fontsize = FS; lg.prop.set_size(FS)
    for t in fig.findobj(Text):
        g = t.get_gid(); t.set_fontfamily("Arial"); t.set_color("black"); t.set_fontstyle("normal")
        if g == "letter": t.set_fontsize(LFS); t.set_fontweight("bold")
        elif g == "title": t.set_fontsize(FS); t.set_fontweight("bold")
        else: t.set_fontsize(FS); t.set_fontweight("normal")

def _wt(t):
    w = t.get_fontweight()
    return "bold" if w in ("bold", "heavy", "black", "semibold", "demibold") or (isinstance(w, (int, float)) and w >= 600) else "normal"

def type_audit(fig, name=""):
    rows = [(t.get_text(), t.get_fontsize(), _wt(t), mpl.colors.to_hex(t.get_color()), t.get_fontname(), t.get_gid())
            for t in fig.findobj(Text) if t.get_text().strip() and t.get_visible()]
    off = [r for r in rows if (r[1], r[2]) != ((LFS, "bold") if r[5] == "letter" else ((FS, "bold") if r[5] == "title" else (FS, "normal")))
           or r[3] != "#000000" or r[4] != "Arial"]
    miss = sorted({c for r in rows for c in r[0] if c != "\n" and ord(c) not in _ARIAL})
    print(f"{os.path.basename(name)}: {len(rows)} text items; size/weight {sorted({(r[1], r[2]) for r in rows})}; off-spec {len(off)}; glyphs missing {miss}")
    for r in off[:6]: print("   off-spec:", r)
    return rows

def save16(fig, name):
    unify_text(fig)
    fig.savefig(name, dpi=500)
    check_figure(fig, name, final_width_in=FW / 25.4, min_pt=8)
    rows = type_audit(fig, name)
    plt.close(fig)
    return rows

# ---- explicit find/replace patches of R14 panel functions (each target must occur exactly once)
_SRC = {k: open(f"{W}/.cache/{k}").read() for k in ("r15_more.py", "r15_figs.py")}
def _patch(src, fname, *pairs):
    s = re.search(rf"^def {fname}\(.*?(?:\n(?=\S)|\Z)", _SRC[src], flags=re.S | re.M).group(0)
    for a, b in pairs:
        assert s.count(a) == 1, (fname, a); s = s.replace(a, b)
    exec(s, globals())

_patch("r15_more.py", "f7_workflow", ("bw, bh, gy = 54.0, 13.2, 3.4", "bw, bh, gy = 55.0, 13.2, 3.4"),
       ('"Absolute and subtype intervals span 1;"', '"Absolute, subtype intervals span 1;"'),
       ('"JFK", ha="right"', '"Selected", ha="right"'),
       ('bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.6", fc=C["red"], ec="none")', "bbox=None"))
_patch("r15_more.py", "f7_ladder", ("x + 27.0, y + 8.0, w - 28.5", "x + 30.5, y + 8.0, w - 32.0"))
_patch("r15_more.py", "f1_sankey", ('XS = 141.0; kk = 20.0 / rt.loc["fit", "damage"]', 'XS = 139.0; kk = 17.0 / rt.loc["fit", "damage"]'),
       ('(y2n[0] + y2n[1]) / 2 - 1.9, "National airports", ha="left", va="center", fontweight="bold", zorder=4)',
        '(y2n[0] + y2n[1]) / 2, f"National airports\\n{fmt(na_.n)} reports\\n{fmt(na_.airports)} airports", ha="left", va="center", linespacing=1.25, zorder=4)'),
       ('ax.text(X2 + nw + 1.0, (y2n[0] + y2n[1]) / 2 + 1.9, f"{fmt(na_.n)} reports · {fmt(na_.airports)} airports", ha="left", va="center", zorder=4)', ''),
       ('ax.text(X1 - 1.2, c - 1.9, "Eligible reports", ha="right", va="center", fontweight="bold")',
        'ax.text(X1 - 1.2, c, f"All eligible\\n{fmt(al.n)} reports\\n{fmt(al.airports)} airports", ha="right", va="center", linespacing=1.25)'),
       ('ax.text(X1 - 1.2, c + 1.9, f"{fmt(al.n)} · {fmt(al.airports)} airports", ha="right", va="center")', ''))
_patch("r15_more.py", "F1new", ("hA = 38.0", "hA = 40.0"))
_patch("r15_more.py", "f1_ridge", ("ax = mmax(fig, x + 15.0, y + 8.0, w - 16.5, h - 8.0 - 9.5)", "ax = mmax(fig, x + 15.0, y + 8.0, w - 27.0, h - 8.0 - 9.5)"),
       ('ax.text(3.5, base - 0.12, f"n = {int((d.fold == k).sum())}", ha="right", va="bottom", fontsize=7, color=C["mid"])',
        'ax.text(3.6, base - 0.12, f"n = {int((d.fold == k).sum())}", ha="left", va="bottom", clip_on=False)'))
_patch("r15_more.py", "f1_lorenz", ('ax.plot([px, px], [0, 50], color=C["navy"], lw=0.6, ls=(0, (2, 1.5)), zorder=2); ', ''))
_patch("r15_more.py", "f1_hex", ('ax.text(0.02, nat_p + 2.0, f"National {nat_p:.1f}%", ha="left", va="bottom", fontsize=7)',
                                 'ax.text(3.25, nat_p + 2.5, f"National {nat_p:.1f}%", ha="right", va="bottom", path_effects=HALO)'),
       ('cax.set_title("Airports", fontsize=7, pad=1.5)', 'cax.set_title("Airports", pad=3.0)'))
_patch("r15_more.py", "f2_connected", ('ha="right", va="bottom", fontsize=7, color=C["mid"])', 'ha="right", va="bottom", path_effects=HALO)'),
       ('textcoords="offset points", ha=ha, va=va, fontsize=7)', 'textcoords="offset points", ha=ha, va=va, path_effects=HALO)'))
_patch("r15_more.py", "f3_schemes", ("ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5)", "ax = mmax(fig, x + 12.0, y + 12.5, w - 13.5, h - 12.5 - 9.5)"),
       ("ax.set_ylim(len(rows) - 0.2, -2.1)", "ax.set_ylim(len(rows) - 0.2, -0.6)"),
       ('loc="upper center", ncol=3, handletextpad=0.05, columnspacing=0.6, borderaxespad=0.1, fontsize=7)',
        'loc="lower left", bbox_to_anchor=(-12.0 / (w - 13.5), 1.0), ncol=3, handletextpad=0.1, columnspacing=0.8, handlelength=0.8, borderaxespad=0.15)'))
_patch("r15_more.py", "f4_funnel", ('fontweight="bold", fontsize=7, zorder=5)', 'zorder=5, path_effects=HALO)'),
       ('color=C["redT"], fontweight="bold", fontsize=7, zorder=7)', 'zorder=7, path_effects=HALO)'))
def f4_caterpillar(fig, x, y, w, h):
    """Ranked O/E with exact 99.8% ranges; airports above their ranges are named in the right margin, the one below under its point."""
    head2(fig, x, y, "C", "Airports with E ≥ 5 ranked by O/E, with exact 99.8% count limits")
    ax = mmax(fig, x + 12.0, y + 7.0, w - 13.5, h - 7.0 - 8.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    b = nat[nat.E >= 5].sort_values("OE").reset_index(drop=True); r_ = np.arange(1, len(b) + 1)
    lo, hi = b.lower_count_998 / b.E, b.upper_count_998 / b.E
    ax.vlines(r_, lo, hi, color="#C9C9C9", lw=1.6, zorder=1)
    ax.hlines(1, 0, len(b) + 1, color=C["ink"], lw=0.7, zorder=2)
    ax.scatter(r_, b.OE, s=12, c=np.log(b.OE.clip(0.5, 2)), cmap=DIV, norm=MNORM, edgecolors=C["ink"], linewidths=0.3, zorder=3)
    fl = b.conditional_flag_998.astype(bool).values
    ax.scatter(r_[fl], b.OE[fl], s=34, facecolors="none", edgecolors="black", linewidths=1.0, zorder=4)
    above = sorted([i for i in np.where(fl)[0] if b.OE[i] > hi[i]], key=lambda i: b.OE[i])
    for i in [i for i in np.where(fl)[0] if b.OE[i] <= hi[i]]:
        ax.annotate(b.airport[i][1:], (r_[i], b.OE[i]), xytext=(0, -6), textcoords="offset points", ha="center", va="top", zorder=5, path_effects=HALO)
    for yl, i in zip(np.geomspace(1.0, 3.0, len(above)), above):
        ax.annotate(b.airport[i][1:], (r_[i], b.OE[i]), xytext=(len(b) + 4, yl), textcoords="data", ha="left", va="center", zorder=5,
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=C["ink"], shrinkA=1.0, shrinkB=2.5))
    logax(ax, "y", (0.13, 3.2), [0.2, 0.5, 1, 2]); ax.set_xlim(0, len(b) + 14); ax.set_xticks([1, 36, 72, 108, 144])
    ax.spines["bottom"].set_bounds(0, len(b) + 1)
    ax.set_xlabel("Rank", labelpad=1); ax.set_ylabel("O/E")
    return b
_patch("r15_more.py", "f4_steps", ('ha=ha, va=va, fontsize=7, color=C["navyT"])', 'ha=ha, va=va, path_effects=HALO)'))
_patch("r15_more.py", "f5_holm", ('ax.text(0.045, len(ORDER8) - 0.45, "Holm p < 0.05", ha="right", va="bottom", fontsize=7, color=C["redT"])',
                                  'ax.text(0.044, len(ORDER8) - 0.55, "Holm p\\n< 0.05", ha="right", va="bottom", linespacing=1.15)'))
_patch("r15_more.py", "f7_annual", ("a1.set_ylim(0, 13); a1.set_yticks([0, 5, 10])", "a1.set_ylim(0, 17); a1.set_yticks([0, 5, 10, 15])"))

# ================================================================ Figure 3C: horizontal waterfall (all labels horizontal)
def f3_waterfall(fig, x, y, w, h):
    head2(fig, x, y, "C", "Contributions to O − E")
    ml = 18.5; bh = 0.66
    ax = mmax(fig, x + ml, y + 8.0, w - ml - 1.5, h - 8.0 - 9.5); ax.grid(axis="x", color=C["grid"], lw=0.6)
    du = ext[(ext.subtype == "undetermined") & (ext.airport != "Pooled")].set_index("airport").loc[ORDER8, "count_difference"]
    pu = ext[ext.airport == "Pooled"].set_index("subtype")
    cu = pu.loc["undetermined", "observed"] - pu.loc["undetermined", "expected"]; cd = pu.loc["documented", "observed"] - pu.loc["documented", "expected"]
    run = 0.0
    for i, (a, v) in enumerate(du.items()):
        ax.barh(i, v, bh, left=run, color=C["salmon"] if v >= 0 else C["salmonL"], edgecolor=C["salmonT"], linewidth=0.5, zorder=2)
        run += v; ax.plot([run, run], [i + bh / 2, i + 1 - bh / 2], color=C["mid"], lw=0.5, zorder=1)
    k = len(du)
    ax.barh(k, cu, bh, color=C["salmonT"], zorder=2); ax.text(cu + 1.2, k, f"+{cu:.1f}", ha="left", va="center")
    ax.plot([cu, cu], [k + bh / 2, k + 1 - bh / 2], color=C["mid"], lw=0.5, zorder=1)
    ax.barh(k + 1, cd, bh, left=cu, color=C["cyan"], zorder=2); ax.text(cu + cd - 1.2, k + 1, f"−{abs(cd):.1f}", ha="right", va="center")
    ax.plot([cu + cd, cu + cd], [k + 1 + bh / 2, k + 2 - bh / 2], color=C["mid"], lw=0.5, zorder=1)
    ax.barh(k + 2, cu + cd, bh, color=C["ink"], zorder=2); ax.text(cu + cd + 1.2, k + 2, f"+{cu + cd:.1f}", ha="left", va="center")
    ax.axvline(0, color=C["ink"], lw=0.7, zorder=1)
    ax.set_yticks(range(k + 3)); ax.set_yticklabels(list(du.index) + ["M? total", "Documented", "Net"]); ax.tick_params(axis="y", length=0)
    ax.set_ylim(k + 2.6, -0.6); ax.set_xlim(-6, 56); ax.set_xticks([0, 20, 40]); ax.set_xlabel("O − E (damage reports)")
    clean(ax, keep=("bottom",))
    return du, cu, cd

# ================================================================ Figure 7C: area squares with labels in one column
def f7_glyph(fig, x, y, w, h):
    head2(fig, x, y, "C", "JFK damage by extent")
    aw, ah = w - 2.0, h - 10.0
    ax = mmax(fig, x + 1.0, y + 8.0, aw, ah); ax.set_axis_off(); ax.set_xlim(0, aw); ax.set_ylim(ah, 0)
    ej = ext[ext.airport == "JFK"].set_index("subtype"); k = 2.6; x0 = 2.0
    sides = {s: (k * np.sqrt(ej.loc[s, "observed"]), k * np.sqrt(ej.loc[s, "expected"])) for s in ("undetermined", "documented")}
    xl = x0 + max(sides["undetermined"]) + 3.0; ytop = 6.0
    for sub, cf, lab in [("undetermined", C["salmon"], "M?"), ("documented", C["cyan"], "Documented")]:
        so, se = sides[sub]; sm = max(so, se); base = ytop + sm
        ax.add_patch(Rectangle((x0, base - so), so, so, fc=cf, ec="none", zorder=2))
        ax.add_patch(Rectangle((x0, base - se), se, se, fc="none", ec=C["ink"], lw=0.9, ls=(0, (2.5, 1.5)), zorder=3))
        o, e = ej.loc[sub, "observed"], ej.loc[sub, "expected"]; yc = base - sm / 2
        for dy, s in zip((-3.6, 0.0, 3.6), (lab, f"O {o:.0f}, E {e:.1f}", f"O/E {ej.loc[sub, 'ratio']:.2f} ({ej.loc[sub, 'sim_low']:.2f}–{ej.loc[sub, 'sim_high']:.2f})")):
            ax.text(xl, yc + dy, s, ha="left", va="center")
        ytop = base + 4.0
    ax.legend([Rectangle((0, 0), 1, 1, fc="#BDBDBD", lw=0), Rectangle((0, 0), 1, 1, fc="none", ec=C["ink"], lw=0.9, ls=(0, (2.5, 1.5)))], ["Observed", "Expected"],
              loc="upper left", ncol=2, handlelength=1.0, handleheight=1.0, borderaxespad=0.0, columnspacing=1.2)
    return ej

# ================================================================ Figure 2D: M? share classes by damage-report band
SHARE_CLS = [("0", "0%", C["cyan"]), ("1–49", "1–49%", "#A6DCE9"), ("50–99", "50–99%", "#F9C8B8"), ("100", "100%", C["salmon"])]
BANDS = ["1", "2–4", "5–19", "≥ 20"]
def share_table():
    a = NEP[NEP.endpoint == "any_damage"][["airport", "O"]].rename(columns={"O": "Oall"})
    u = NEP[NEP.endpoint == "undetermined_damage"][["airport", "O"]].rename(columns={"O": "Ou"})
    d = a.merge(u, on="airport").query("Oall > 0").copy(); d["share"] = 100 * d.Ou / d.Oall
    d["band"] = pd.cut(d.Oall, [0, 1, 4, 19, np.inf], labels=BANDS)
    d["cls"] = np.select([d.share == 0, d.share < 50, d.share < 100], ["0", "1–49", "50–99"], "100")
    tab = pd.crosstab(d.band, d.cls).reindex(index=BANDS, columns=[k for k, _, _ in SHARE_CLS]).fillna(0).astype(int)
    return d, tab

def f2_bands(fig, x, y, w, h):
    head2(fig, x, y, "D", "M? share across airports")
    ml, mr, mt, mb = 13.0, 2.0, 8.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb); ax.grid(axis="x", color=C["grid"], lw=0.6)
    d, tab = share_table()
    for i, band in enumerate(BANDS):
        left = 0
        for k, _, col in SHARE_CLS:
            v = int(tab.loc[band, k])
            if v: ax.barh(i, v, left=left, height=0.64, color=col, edgecolor="white", linewidth=0.6, zorder=2)
            left += v
        ax.text(left + 5, i, f"{left}", ha="left", va="center")
    ax.set_yticks(range(len(BANDS))); ax.set_yticklabels(BANDS); ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(BANDS) - 0.45, -0.55); ax.set_xlim(0, 400); ax.set_xticks([0, 100, 200, 300, 400])
    ax.set_xlabel("National airports"); ax.set_ylabel("Damage reports per airport"); clean(ax, keep=("bottom",))
    hs = [Rectangle((0, 0), 1, 1, fc=col) for _, _, col in SHARE_CLS]
    ax.legend(hs, [lab for _, lab, _ in SHARE_CLS], title="M? share", loc="lower right", ncol=2, alignment="left",
              handlelength=0.9, handleheight=0.8, columnspacing=1.0, handletextpad=0.35, borderaxespad=0.2)
    return d, tab

def f2_slope2(fig, x, y, w, h):
    head2(fig, x, y, "E", "M? coding loss by period")
    ml, mr, mt, mb = 12.0, 31.0, 8.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb); ax.grid(axis="y", color=C["grid"], lw=0.6)
    per = ["2015–2022", "2023", "2024–2025"]
    mods = [("calibrated_EB", "-", "o", "Calibrated EB"), ("uncalibrated_EB", (0, (3, 1.5)), "s", "Uncalibrated EB"), ("constant_national_2023", (0, (1, 1.2)), "^", "2023 constant")]
    tp = PMS[PMS.population == "target_period"]; nt = PMS[PMS.population == "national_test"].set_index("model").brier
    for j, (m, ls, mk, lab) in enumerate(mods):
        v = tp[tp.model == m].set_index("period").reindex(per).brier.values
        ax.plot(range(3), v, color=C["red"], ls=ls, lw=1.3, marker=mk, ms=4.6, mfc=C["red"], mec=C["ink"], mew=0.4, zorder=3)
        ax.plot(2.22 + 0.09 * (j - 1), nt[m], ls="", marker=mk, ms=4.4, mfc="white", mec=C["navy"], mew=0.9, zorder=4)
    ax.set_xticks(range(3)); ax.set_xticklabels(per); ax.set_xlim(-0.3, 2.45)
    ax.set_ylim(0.06, 0.40); ax.set_yticks([0.1, 0.2, 0.3, 0.4]); ax.set_ylabel("Brier loss")
    hs = [Line2D([], [], color=C["mid"], ls=ls, lw=1.3, marker=mk, ms=4.4, mfc=C["mid"], mec=C["ink"], mew=0.4) for _, ls, mk, _ in mods]
    hs += [Line2D([], [], ls="", marker="o", ms=4.6, mfc=C["red"], mec=C["ink"], mew=0.4), Line2D([], [], ls="", marker="o", ms=4.4, mfc="white", mec=C["navy"], mew=0.9)]
    ax.legend(hs, [l for *_, l in mods] + ["Held-out", "National test"], loc="upper left", bbox_to_anchor=(1.03, 1.0), handlelength=2.2, borderaxespad=0.0)
    return tp

def F2r():
    style(); r1 = 56.0; r2 = 54.0; y2 = r1 + 3.0; fig = mmfig(y2 + r2)
    f2_calib(fig, cx(0), 0, cwid(2), r1); f2_mqshare(fig, cx(2), 0, cwid(2), r1); f2_connected(fig, cx(4), 0, cwid(2), r1)
    f2_bands(fig, cx(0), y2, cwid(3), r2); f2_slope2(fig, cx(3), y2, cwid(3), r2)
    return fig

# ================================================================ Figure 4A: largest O - E gaps (dumbbell)
def f4_dumbbell(fig, x, y, w, h, k=16):
    head2(fig, x, y, "A", "Largest gaps between O and E")
    ml, mr, mt, mb = 10.0, 2.0, 8.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb); ax.grid(axis="x", color=C["grid"], lw=0.6)
    b = nat[nat.E >= 5].copy(); b["d"] = b.O - b.E
    t = b.reindex(b.d.abs().sort_values(ascending=False).index).head(k).sort_values("d", ascending=False).reset_index(drop=True)
    for i, r in t.iterrows():
        col = C["red"] if r.d > 0 else C["navy"]
        ax.plot([r.E, r.O], [i, i], color=col, lw=1.8, alpha=0.55, solid_capstyle="butt", zorder=2)
        ax.scatter(r.E, i, s=18, facecolors="white", edgecolors=C["ink"], linewidths=0.8, zorder=3)
        ax.scatter(r.O, i, s=18, c=col, edgecolors=C["ink"], linewidths=0.4, zorder=4)
        if bool(r.conditional_flag_998): ax.scatter(r.O, i, s=52, facecolors="none", edgecolors="black", linewidths=0.9, zorder=5)
    ax.set_yticks(range(len(t))); ax.set_yticklabels(t.airport.str[1:]); ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(t) - 0.4, -0.6); ax.set_xlim(0, 90); ax.set_xticks([0, 20, 40, 60, 80]); ax.set_xlabel("Damage reports")
    hs = [Line2D([], [], ls="", marker="o", ms=4.2, mfc="white", mec=C["ink"], mew=0.8), Line2D([], [], ls="", marker="o", ms=4.2, mfc="#8C8C8C", mec=C["ink"], mew=0.4),
          Line2D([], [], ls="", marker="o", ms=7.2, mfc="none", mec="black", mew=0.9)]
    ax.legend(hs, ["Expected", "Observed", "Flagged"], loc="center right", bbox_to_anchor=(1.0, 0.56), handletextpad=0.2, borderaxespad=0.2)
    return t

def F4r():
    style(); hA = 72.0; hC = 44.0; hR = 50.0
    yC = hA + 3.0; yR = yC + hC + 3.0; fig = mmfig(yR + hR)
    t = f4_dumbbell(fig, cx(0), 0, cwid(2), hA)
    f4_funnel(fig, cx(2), 0, cwid(4), hA)
    f4_caterpillar(fig, 0, yC, FW, hC)
    f4_qq(fig, cx(0), yR, cwid(2), hR); f4_violin(fig, cx(2), yR, cwid(2), hR); f4_steps(fig, cx(4), yR, cwid(2), hR)
    return fig, t

# ================================================================ Figure 6A-B: heatmap across references; pairwise agreement
def f6_heat(fig, x, y, w, h, s144, flg):
    head2(fig, x, y, "A", "O/E under five references")
    ml, mr, mt, mb = 13.0, 12.0, 8.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb)
    na = natall[natall.airport.isin(s144)]
    order = na[na.model == "glmm_EBL"].sort_values("OE").airport.tolist(); n = len(order)
    M = np.vstack([na[na.model == m].set_index("airport").loc[order, "OE"].values for m in REFS])
    ax.imshow(np.log(np.clip(M, 0.5, 2.0)), aspect="auto", cmap=DIV, norm=MNORM, interpolation="nearest", extent=(0.5, n + 0.5, len(REFS) - 0.5, -0.5), zorder=1)
    for i in range(1, len(REFS)): ax.axhline(i - 0.5, color="white", lw=1.0, zorder=2)
    for i, m in enumerate(REFS):
        js = [j + 1 for j, a in enumerate(order) if a in flg[m]]
        ax.scatter(js, [i] * len(js), s=6, c="black", linewidths=0, zorder=3)
    ax.set_yticks(range(len(REFS))); ax.set_yticklabels([REFLAB[m] for m in REFS]); ax.tick_params(axis="y", length=0)
    ax.set_xlim(0.5, n + 0.5); ax.set_xticks([1, 36, 72, 108, 144]); ax.set_xlabel("Airports ranked by O/E under H-EBL")
    for s_ in ax.spines.values(): s_.set_visible(False)
    cax = mmax(fig, x + w - mr + 2.0, y + mt, 1.8, h - mt - mb)
    cb = fig.colorbar(mpl.cm.ScalarMappable(cmap=DIV, norm=MNORM), cax=cax)
    cb.set_ticks(np.log([0.5, 1, 2])); cb.set_ticklabels(["0.5", "1", "2"]); cb.outline.set_linewidth(0.5); cb.ax.tick_params(length=2, width=0.5, pad=1)
    cax.set_title("O/E", pad=6.0, loc="left")
    ax.legend([Line2D([], [], ls="", marker="o", ms=2.6, mfc="black", mec="none")], ["Outside exact 99.8% limits"], loc="lower right",
              bbox_to_anchor=(1.0, 1.0), borderaxespad=0.15, handletextpad=0.2, handlelength=0.8)
    return order, M

def f6_agree(fig, x, y, w, h):
    head2(fig, x, y, "B", "Agreement between references")
    ml, mr, mt, mb = 22.5, 2.0, 16.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb); ax.grid(axis="x", color=C["grid"], lw=0.6)
    p = pset.sort_values("spearman", ascending=False).reset_index(drop=True)
    mk = [("spearman", "o", C["navy"], 16, "Spearman ρ"), ("flag_jaccard", "^", C["red"], 20, "Flag Jaccard"), ("top_jaccard", "s", C["salmon"], 14, "Decile Jaccard")]
    for i, r in p.iterrows():
        v = [r[c] for c, *_ in mk]
        ax.plot([min(v), max(v)], [i, i], color="#CFCFCF", lw=0.9, zorder=1)
        for c, m_, col, s_, _ in mk: ax.scatter(r[c], i, marker=m_, s=s_, c=col, edgecolors=C["ink"], linewidths=0.35, zorder=3)
    ax.set_yticks(range(len(p))); ax.set_yticklabels(p.label); ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(p) - 0.5, -0.6); ax.set_xlim(0.38, 1.04); ax.set_xticks([0.4, 0.6, 0.8, 1.0]); ax.set_xticklabels(["0.4", "0.6", "0.8", "1"])
    ax.set_xlabel("Agreement")
    hs = [Line2D([], [], ls="", marker=m_, ms=np.sqrt(s_), mfc=col, mec=C["ink"], mew=0.35) for _, m_, col, s_, _ in mk]
    aw = w - ml - mr
    ax.legend(hs, [l for *_, l in mk], loc="lower left", bbox_to_anchor=(-ml / aw, 1.03), ncol=2, handlelength=0.8, handletextpad=0.3,
              columnspacing=1.2, borderaxespad=0.0)
    return p

def F6r():
    s144, k, top, flg, rank, cut = fig6_data()
    style(); h1 = 58.0; h2 = 62.0; y2 = h1 + 3.0; fig = mmfig(y2 + h2)
    order, M = f6_heat(fig, cx(0), 0, cwid(4), h1, s144, flg)
    p = f6_agree(fig, cx(4), 0, cwid(2), h1)
    LMAP.update({"F": "C", "G": "D", "H": "E"})
    try:
        panel_F(fig, cx(0), y2, cwid(2), h2, cut); panel_G(fig, cx(2), y2, cwid(2), h2, top, rank); panel_H(fig, cx(4), y2, cwid(2), h2, flg)
    finally:
        LMAP.clear()
    return fig, order, M, flg
