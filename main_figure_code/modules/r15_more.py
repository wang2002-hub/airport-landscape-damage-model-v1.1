# R14 figures 1–5 and 7. Load after r15_figs.py (same globals). All plotted values come from cached result tables.
from matplotlib.colors import LogNorm
_CA = f"{W}/.cache"
NEP = pd.read_csv(f"{_CA}/prr/national_extent_profiles.csv")
PMS = pd.read_csv(f"{_CA}/psd/pkg/sd_period/period_model_scores.csv")
EDP = pd.read_csv(f"{_CA}/psd/pkg/sd_period/extent_decomposition_points.csv")
FDF = pd.read_csv(f"{_CA}/fr/components/supplement_figures/inputs_period/funnel_dispersion_factors.csv")
TSR = pd.read_csv(f"{_CA}/prr/target_simultaneous_relative.csv")
TRC = pd.read_csv(f"{_CA}/fr/supporting_data/target_comparisons/target_relative_comparisons.csv")
ROLE_COL = {"fit": C["greenL"], "cal": C["greenM"], "test": C["green"], "held": C["red"]}

def smooth_band(ax, x0, x1, t0, b0, t1, b1, color, alpha=1.0, z=1):
    t = np.linspace(0, 1, 60); s = 3 * t ** 2 - 2 * t ** 3
    ax.fill_between(x0 + (x1 - x0) * t, t0 + (t1 - t0) * s, b0 + (b1 - b0) * s, color=color, alpha=alpha, lw=0, zorder=z)

def wilson(k, n, z=1.959964):
    k = np.asarray(k, float); n = np.asarray(n, float); p = k / n; d = 1 + z ** 2 / n
    c = (p + z ** 2 / (2 * n)) / d; hw = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / d
    return c - hw, c + hw

def role_of(y): return "fit" if y <= 2022 else ("cal" if y == 2023 else "test")

def save500(fig, name):
    fig.savefig(name, dpi=500)
    check_figure(fig, name, final_width_in=FW / 25.4, min_pt=7)
    plt.close(fig)

def role_table():
    a = ac.copy(); a["role"] = np.where(a.population == "National", a.year.map(role_of), "held")
    return a.groupby("role")[["reports", "damage", "documented", "undetermined"]].sum()

# ================================================================ Figure 1
def f1_sankey(fig, x, y, w, h):
    head2(fig, x, y, "A", "Report flow and validation design")
    H = h - 6.0; ax = mmax(fig, x, y + 6.0, w, H); ax.set_xlim(0, w); ax.set_ylim(H, 0); ax.set_axis_off()
    al, na_, tg = design.loc["All eligible (national + targets)"], design.loc["National all"], design.loc["Targets"]
    rt = role_table(); keys = ["fit", "cal", "test", "held"]
    s = 21.0 / al.n; g3 = 1.9; top = 1.2; nw = 2.0
    X1, X2, X3 = 31.0, 62.0, 96.0
    # column 3 nodes
    y3 = {}; yy = top
    for k in keys:
        hh = rt.loc[k, "reports"] * s; y3[k] = (yy, yy + hh); yy += hh + g3
    # column 2 nodes aligned with column 3
    y2n = (y3["fit"][0], y3["fit"][0] + na_.n * s); y2h = y3["held"]
    # column 1 node centred
    tot = al.n * s; c1 = (y2n[0] + y2h[1]) / 2; y1 = (c1 - tot / 2, c1 + tot / 2)
    # flows column 1 -> 2
    smooth_band(ax, X1 + nw, X2, y1[0], y1[0] + na_.n * s, y2n[0], y2n[1], C["navy"], 0.28)
    smooth_band(ax, X1 + nw, X2, y1[0] + na_.n * s, y1[1], y2h[0], y2h[1], C["red"], 0.30)
    # flows column 2 -> 3
    yy = y2n[0]
    for k in ["fit", "cal", "test"]:
        hh = rt.loc[k, "reports"] * s
        smooth_band(ax, X2 + nw, X3, yy, yy + hh, y3[k][0], y3[k][1], ROLE_COL[k], 0.45); yy += hh
    smooth_band(ax, X2 + nw, X3, y2h[0], y2h[1], y3["held"][0], y3["held"][1], C["red"], 0.30)
    # nodes
    ax.add_patch(Rectangle((X1, y1[0]), nw, y1[1] - y1[0], fc=C["ink"], ec="none", zorder=3))
    ax.add_patch(Rectangle((X2, y2n[0]), nw, y2n[1] - y2n[0], fc=C["navy"], ec="none", zorder=3))
    ax.add_patch(Rectangle((X2, y2h[0]), nw, y2h[1] - y2h[0], fc=C["red"], ec="none", zorder=3))
    for k in keys: ax.add_patch(Rectangle((X3, y3[k][0]), nw, y3[k][1] - y3[k][0], fc=ROLE_COL[k], ec="none", zorder=3))
    # labels
    c = (y1[0] + y1[1]) / 2
    ax.text(X1 - 1.2, c - 1.9, "Eligible reports", ha="right", va="center", fontweight="bold")
    ax.text(X1 - 1.2, c + 1.9, f"{fmt(al.n)} · {fmt(al.airports)} airports", ha="right", va="center")
    ax.text(X2 + nw + 1.0, (y2n[0] + y2n[1]) / 2 - 1.9, "National airports", ha="left", va="center", fontweight="bold", zorder=4)
    ax.text(X2 + nw + 1.0, (y2n[0] + y2n[1]) / 2 + 1.9, f"{fmt(na_.n)} reports · {fmt(na_.airports)} airports", ha="left", va="center", zorder=4)
    ax.text(X2 + nw + 1.0, y2h[1] + 0.9, f"Held-out airports: {fmt(tg.n)} reports · {fmt(tg.airports)} airports", ha="left", va="top", color=C["redT"], zorder=4)
    lab = {"fit": "Fit 2015–2022", "cal": "Calibration 2023", "test": "Test 2024–2025", "held": "Held-out 2015–2025"}
    for k in keys:
        cy = (y3[k][0] + y3[k][1]) / 2
        ax.text(X3 + nw + 1.0, cy, lab[k], ha="left", va="center", fontweight="bold", color=C["redT"] if k == "held" else C["greenT"], zorder=4)
        ax.text(X3 + nw + 37.0, cy, fmt(rt.loc[k, "reports"]), ha="right", va="center", zorder=4)
    # damage strips by extent
    XS = 141.0; kk = 20.0 / rt.loc["fit", "damage"]; bh = 1.7
    ax.text(XS, -0.2, "Damage reports by extent", ha="left", va="bottom", fontweight="bold")
    for k in keys:
        cy = (y3[k][0] + y3[k][1]) / 2; d_, u_ = rt.loc[k, "documented"], rt.loc[k, "undetermined"]
        ax.add_patch(Rectangle((XS, cy - bh / 2), d_ * kk, bh, fc=C["cyan"], ec="none", zorder=3))
        ax.add_patch(Rectangle((XS + d_ * kk, cy - bh / 2), u_ * kk, bh, fc=C["salmon"], ec="none", zorder=3))
        ax.text(XS + (d_ + u_) * kk + 1.0, cy, f"{fmt(d_ + u_)} · {100 * u_ / (d_ + u_):.0f}% M?", ha="left", va="center", fontsize=7, zorder=4)
    ax.plot([XS - 3.0, XS - 3.0], [top, yy - g3], color=C["light"], lw=0.6, zorder=1)
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["cyan"]), Rectangle((0, 0), 1, 1, fc=C["salmon"])], ["Documented", "M?"], loc="lower left",
              bbox_to_anchor=((XS - 0.5) / w, 0.0), ncol=2, handlelength=0.9, handleheight=0.7, columnspacing=0.8, handletextpad=0.3, borderaxespad=0.0)
    return rt

def f1_map(fig, x, y, w):
    head2(fig, x, y, "B", "National and held-out airports")
    h = w * MAP_ASPECT; ax = mmax(fig, x, y + 6.0, w, h)
    st.plot(ax=ax, facecolor=C["land"], edgecolor="white", linewidth=0.5, zorder=1)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()
    d = coords[~coords.target].merge(folds, left_on="airport_id", right_on="airport", how="left").sort_values("reports", ascending=False)
    rs = lambda r: 0.6 + 0.055 * np.asarray(r, float)
    ax.scatter(d.albers_x_m, d.albers_y_m, s=rs(d.reports), c=d.fold.map(GROUPS), edgecolors=C["ink"], linewidths=0.25, zorder=3)
    ax.scatter(tgt.albers_x_m, tgt.albers_y_m, marker="*", s=95, c=C["red"], edgecolors="white", linewidths=0.5, zorder=5)
    off = {"KBOS": (-5, 3, "right", "bottom"), "KJFK": (5, -2, "left", "top"), "KDEN": (5, 0, "left", "center"), "KMIA": (5, 0, "left", "center"),
           "KMSP": (5, 1, "left", "center"), "KSAT": (5, -2, "left", "top"), "KSFO": (5, 2, "left", "bottom"), "KSTL": (5, 0, "left", "center")}
    for _, r in tgt.iterrows():
        dx, dy, ha, va = off[r.airport_id]
        ax.annotate(r.airport_id[1:], (r.albers_x_m, r.albers_y_m), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=C["redT"], fontweight="bold", zorder=6, path_effects=HALO)
    hs = [Line2D([], [], ls="", marker="o", ms=4.5, mfc=GROUPS[k], mec=C["ink"], mew=0.3) for k in range(1, 6)] + [Line2D([], [], ls="", marker="*", ms=8.5, mfc=C["red"], mec="white", mew=0.4)]
    lg = ax.legend(hs, ["1", "2", "3", "4", "5", "Held-out"], title="Outer group", loc="lower left", bbox_to_anchor=(0.0, 0.02), ncol=3, handletextpad=0.1,
                   columnspacing=0.7, alignment="left", title_fontproperties={"size": FS})
    ax.add_artist(lg)
    hz = [Line2D([], [], ls="", marker="o", ms=np.sqrt(rs(v)), mfc="#D9D9D9", mec=C["ink"], mew=0.3) for v in (10, 100, 1000)]
    ax.legend(hz, ["10", "100", "1,000"], title="Eligible reports", loc="lower left", bbox_to_anchor=(0.545, 0.015), ncol=3, handletextpad=0.2, columnspacing=0.8,
              alignment="left", title_fontproperties={"size": FS})
    scalebar(ax, 0.9e6, 3.0e6)
    return h

def f1_ridge(fig, x, y, w, h):
    head2(fig, x, y, "C", "Reports per airport")
    ax = mmax(fig, x + 15.0, y + 8.0, w - 16.5, h - 8.0 - 9.5)
    d = coords[~coords.target].merge(folds, left_on="airport_id", right_on="airport", how="left")
    gx = np.linspace(-0.2, 3.5, 400); step = 1.0; amp = 1.55
    for i, k in enumerate(range(1, 6)):
        v = np.log10(d.loc[d.fold == k, "reports"].values); dens = gaussian_kde(v, bw_method=0.25)(gx)
        base = i * step; yv = base - amp * dens / dens.max() * step * 0.95
        ax.fill_between(gx, base, yv, color=GROUPS[k], lw=0, zorder=10 - i)
        ax.plot(gx, yv, color=C["ink"], lw=0.7, zorder=10 - i + 0.1); ax.plot(gx, np.full_like(gx, base), color=C["ink"], lw=0.5, zorder=10 - i + 0.1)
        md = np.median(v); ax.plot([md, md], [base, base - 0.28], color=C["ink"], lw=1.0, zorder=10 - i + 0.2)
        ax.text(-0.25, base - 0.1, f"{k}", ha="right", va="bottom")
        ax.text(3.5, base - 0.12, f"n = {int((d.fold == k).sum())}", ha="right", va="bottom", fontsize=7, color=C["mid"])
    hv = np.log10(tgt.reports.values); yb = 5 * step
    ax.scatter(hv, np.full(len(hv), yb - 0.32), marker="*", s=34, c=C["red"], edgecolors="white", linewidths=0.4, zorder=12, clip_on=False)
    ax.text(-0.25, yb - 0.1, "Held-out", ha="right", va="bottom", color=C["redT"])
    ax.set_xlim(-0.2, 3.5); ax.set_ylim(yb + 0.15, -1.75)
    ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(["1", "10", "100", "1,000"]); ax.set_yticks([])
    ax.set_xlabel("Eligible reports per airport"); clean(ax, keep=("bottom",))
    fig.text((x + 1.0) / FW, 1 - (y + 8.0 + (h - 17.5) / 2) / fig._hmm, "Outer group", rotation=90, ha="left", va="center")
    return ax

def f1_lorenz(fig, x, y, w, h):
    head2(fig, x, y, "D", "Concentration of damage")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, h - 8.0 - 9.5); ax.grid(axis="both", color=C["grid"], lw=0.6)
    d = NEP[NEP.endpoint == "any_damage"]
    out = {}
    for col, lab, cc, ls in [("O", "Damage reports", C["navy"], "-"), ("n", "All reports", C["slate"], (0, (3, 1.5)))]:
        v = np.sort(d[col].values.astype(float))[::-1]; cy = np.cumsum(v) / v.sum() * 100; cxs = np.arange(1, len(v) + 1) / len(v) * 100
        ax.plot(cxs, cy, color=cc, lw=1.4, ls=ls, zorder=3, label=lab); out[col] = (int(np.searchsorted(cy, 50) + 1), len(v))
    k50, nA = out["O"]; px = 100 * k50 / nA
    ax.plot([px, px], [0, 50], color=C["navy"], lw=0.6, ls=(0, (2, 1.5)), zorder=2); ax.plot([0.06, px], [50, 50], color=C["navy"], lw=0.6, ls=(0, (2, 1.5)), zorder=2)
    ax.scatter([px], [50], s=22, c=C["navy"], edgecolors="white", linewidths=0.5, zorder=4)
    ax.annotate(f"{k50} airports ({100 * k50 / nA:.0f}%)\nhold half of all\ndamage reports", (px, 50), xytext=(95, 20), textcoords="data", ha="right", va="center",
                fontsize=7, color=C["navyT"], arrowprops=dict(arrowstyle="-", lw=0.5, color=C["navyT"], shrinkA=0, shrinkB=2.5))
    ax.set_xscale("log"); ax.set_xlim(0.06, 100); ax.set_xticks([0.1, 1, 10, 100]); ax.set_xticklabels(["0.1", "1", "10", "100"]); ax.minorticks_off()
    ax.set_ylim(0, 102); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Airports ranked by volume (%)"); ax.set_ylabel("Cumulative share (%)")
    ax.legend(loc="upper left", handlelength=1.6, borderaxespad=0.2)
    return out

def f1_hex(fig, x, y, w, h):
    head2(fig, x, y, "E", "Volume and damage proportion")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, h - 8.0 - 9.5)
    d = NEP[NEP.endpoint == "any_damage"]; lx = np.log10(d.n.values); py = 100 * d.O.values / d.n.values
    cm_ = LinearSegmentedColormap.from_list("nv", [C["navyXL"], C["navyL"], C["navy"], "#1E2B4F"])
    hb = ax.hexbin(lx, py, gridsize=(22, 13), extent=(-0.05, 3.2, -4, 104), cmap=cm_, norm=LogNorm(1, 300), mincnt=1, linewidths=0.2, edgecolors="white", zorder=2)
    nat_p = 100 * design.loc["National all", "damage"] / design.loc["National all", "n"]
    ax.axhline(nat_p, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=3)
    ax.text(0.02, nat_p + 2.0, f"National {nat_p:.1f}%", ha="left", va="bottom", fontsize=7)
    cmh = cmpd.set_index("airport")
    ax.scatter(np.log10(cmh.n), 100 * cmh.observed / cmh.n, marker="*", s=40, c=C["red"], edgecolors="white", linewidths=0.4, zorder=4)
    ax.set_xlim(-0.05, 3.3); ax.set_xticks([0, 1, 2, 3]); ax.set_xticklabels(["1", "10", "100", "1,000"])
    ax.set_ylim(-4, 104); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_xlabel("Eligible reports per airport"); ax.set_ylabel("Damage proportion (%)")
    cax = ax.inset_axes([0.55, 0.80, 0.40, 0.05]); cb = fig.colorbar(hb, cax=cax, orientation="horizontal")
    cb.set_ticks([1, 10, 100]); cb.set_ticklabels(["1", "10", "100"]); cb.outline.set_linewidth(0.4); cb.ax.tick_params(length=1.5, width=0.4, pad=1, labelsize=7)
    cb.ax.minorticks_off(); cax.set_title("Airports", fontsize=7, pad=1.5)
    return hb

def f1_trend(fig, x, y, w, h):
    head2(fig, x, y, "F", "Damage per 100 reports")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    out = {}
    for pop, cc, ct, lab in [("National", C["navy"], C["navyT"], "National"), ("Eight targets", C["red"], C["redT"], "Held-out")]:
        d = ac[ac.population == pop].sort_values("year"); lo, hi = wilson(d.damage.values, d.reports.values)
        ax.fill_between(d.year, 100 * lo, 100 * hi, color=cc, alpha=0.16, lw=0, zorder=1)
        ax.plot(d.year, 100 * d.damage / d.reports, color=cc, lw=1.4, marker="o", ms=3.6, mfc=cc, mec=C["ink"], mew=0.4, zorder=3)
        out[pop] = (100 * d.damage / d.reports).round(2).tolist()
    ax.text(2025.5, 7.4, "National", color=C["navyT"], ha="right", va="bottom", fontsize=7)
    ax.text(2025.5, 2.0, "Held-out", color=C["redT"], ha="right", va="top", fontsize=7)
    years(ax); ax.set_xticks([2015, 2019, 2023]); ax.set_ylim(0, 12); ax.set_yticks([0, 4, 8, 12]); ax.set_xlabel("Year"); ax.set_ylabel("Damage per 100 reports")
    return out

# ================================================================ Figure 2
MQ_CMAP = LinearSegmentedColormap.from_list("mq", ["#FDF1EC", "#F9C9B8", C["salmon"], "#DE7457", "#B5462E"])
def f2_calib(fig, x, y, w, h):
    head2(fig, x, y, "A", "Calibration by report volume")
    ml, mr, mt, mb, g = 12.0, 2.0, 8.0, 9.5, 1.6
    hh = h - mt - mb - g; h1 = hh * 0.64; h2 = hh - h1
    a1 = mmax(fig, x + ml, y + mt, w - ml - mr, h1); a2 = mmax(fig, x + ml, y + mt + h1 + g, w - ml - mr, h2)
    for a in (a1, a2): a.grid(axis="y", color=C["grid"], lw=0.6)
    for ev, col, mk, lab in [("geographic", C["navy"], "o", "Geographic"), ("temporal_test", C["green"], "s", "Temporal")]:
        d = f2v[f2v.evaluation == ev].reset_index(drop=True); xx = 100 * d.predicted; yy = 100 * d.observed
        a1.errorbar(xx, yy, yerr=[100 * (d.observed - d.observed_low), 100 * (d.observed_high - d.observed)], fmt="none", ecolor=col, elinewidth=0.8, zorder=2)
        a1.plot(xx, yy, color=col, lw=1.0, zorder=2.5)
        a1.scatter(xx, yy, s=16 + 0.03 * d.airports, marker=mk, c=col, edgecolors=C["ink"], linewidths=0.4, zorder=3, label=lab)
        a2.errorbar(xx, 100 * d.gap, yerr=[100 * (d.gap - d.gap_low), 100 * (d.gap_high - d.gap)], fmt="none", ecolor=col, elinewidth=0.8, zorder=2)
        a2.scatter(xx, 100 * d.gap, s=14, marker=mk, c=col, edgecolors=C["ink"], linewidths=0.4, zorder=3)
    a1.plot([0, 36], [0, 36], color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    g0 = f2v[f2v.evaluation == "geographic"].iloc[0]
    a1.annotate("1–2 reports\nper airport", (100 * g0.predicted, 100 * g0.observed), xytext=(-6, 2), textcoords="offset points", ha="right", va="center", fontsize=7, color=C["navyT"])
    a1.set_xlim(0, 36); a1.set_ylim(0, 38); a1.set_yticks([0, 10, 20, 30]); a1.set_xticks([0, 10, 20, 30]); a1.tick_params(labelbottom=False)
    a1.set_ylabel("Observed (%)"); a1.legend(loc="lower right", handletextpad=0.2, markerscale=0.8, borderaxespad=0.1)
    a2.axhline(0, color=C["ink"], lw=0.7, zorder=1)
    a2.set_xlim(0, 36); a2.set_ylim(-4, 15); a2.set_yticks([0, 10]); a2.set_xticks([0, 10, 20, 30])
    a2.set_xlabel("Predicted damage proportion (%)"); a2.set_ylabel("Gap (pp)")
    return a1, a2

def f2_mqshare(fig, x, y, w, h):
    head2(fig, x, y, "B", "M? share of damage reports")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    yr = f2p.year.values; n_ = f2p.national_Mq_share_pct.values; t_ = f2p.target_Mq_share_pct.values
    ax.fill_between(yr, n_, t_, where=t_ >= n_, interpolate=True, color=C["red"], alpha=0.16, lw=0, zorder=1)
    ax.fill_between(yr, n_, t_, where=t_ < n_, interpolate=True, color=C["navy"], alpha=0.16, lw=0, zorder=1)
    ax.plot(yr, n_, color=C["navy"], lw=1.4, marker="o", ms=3.6, mfc=C["navy"], mec=C["ink"], mew=0.4, zorder=3)
    ax.plot(yr, t_, color=C["red"], lw=1.4, marker="o", ms=3.6, mfc=C["red"], mec=C["ink"], mew=0.4, zorder=3)
    ax.text(2025.5, 101, "Held-out", color=C["redT"], ha="right", va="bottom", fontsize=7)
    ax.text(2025.5, 76, "National", color=C["navyT"], ha="right", va="top", fontsize=7)
    years(ax); ax.set_xticks([2015, 2019, 2023]); ax.set_ylim(0, 110); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_xlabel("Year"); ax.set_ylabel("M? among damage reports (%)")
    return ax

def f2_connected(fig, x, y, w, h):
    head2(fig, x, y, "C", "Documented vs M? damage")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, h - 8.0 - 9.5)
    xd = f2p.national_documented_per100.values; yu = f2p.national_undetermined_per100.values; yr = f2p.year.values
    ax.set_xlim(0.5, 4.8); ax.set_ylim(1.4, 7.2)
    for tot in (6, 7, 8):
        xs_ = np.linspace(max(0.5, tot - 7.2), min(4.8, tot - 1.4), 50); ax.plot(xs_, tot - xs_, color="#D6D6D6", lw=0.8, zorder=0)
    p0 = ax.transData.transform((0, 0)); p1 = ax.transData.transform((1, -1)); ang = np.degrees(np.arctan2(p1[1] - p0[1], p1[0] - p0[0]))
    for tot in (7, 8):
        ax.text(4.62, tot - 4.62 + 0.12, f"{tot} per 100", rotation=ang, rotation_mode="anchor", ha="right", va="bottom", fontsize=7, color=C["mid"])
    gc = LinearSegmentedColormap.from_list("gy", [C["greenXL"], C["greenL"], C["green"], "#004D41"])(np.linspace(0.15, 1, len(yr)))
    ax.plot(xd, yu, color=C["mid"], lw=0.7, zorder=1)
    ax.scatter(xd, yu, s=26, c=gc, edgecolors=C["ink"], linewidths=0.4, zorder=3)
    lab = {2015: (-5, 0, "right", "center"), 2016: (-5, 0, "right", "center"), 2017: (5, 1, "left", "bottom"), 2019: (0, 6, "center", "bottom"), 2025: (0, -6, "center", "top")}
    for yv, (dx, dy, ha, va) in lab.items():
        i = list(yr).index(yv); ax.annotate(str(yv), (xd[i], yu[i]), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=7)
    i15, i17 = list(yr).index(2015), list(yr).index(2017)
    off = 100 * (xd[i15] - xd[i17]) / (yu[i17] - yu[i15])
    ax.text(0.62, 1.55, f"Documented fall\n(2015→2017) offsets\n{off:.0f}% of the M? rise", ha="left", va="bottom", fontsize=7, color=C["greenT"], linespacing=1.1)
    ax.set_xticks([1, 2, 3, 4]); ax.set_yticks([2, 4, 6])
    ax.set_xlabel("Documented per 100 reports"); ax.set_ylabel("M? per 100 reports")
    return off

def f2_map(fig, x, y, w):
    head2(fig, x, y, "D", "M? share across airports")
    h = w * MAP_ASPECT; ax = mmax(fig, x, y + 6.0, w, h)
    st.plot(ax=ax, facecolor=C["land"], edgecolor="white", linewidth=0.5, zorder=1)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()
    a = NEP[NEP.endpoint == "any_damage"][["airport", "O"]].rename(columns={"O": "Oall"})
    u = NEP[NEP.endpoint == "undetermined_damage"][["airport", "O"]].rename(columns={"O": "Ou"})
    d = a.merge(u, on="airport").query("Oall > 0").merge(XY, on="airport", how="left")
    d["share"] = 100 * d.Ou / d.Oall; d = d.sort_values("Oall", ascending=False)
    ds = lambda o: 1.2 + 1.1 * np.asarray(o, float)
    ax.scatter(d.x, d.y, s=ds(d.Oall), c=d.share, cmap=MQ_CMAP, vmin=0, vmax=100, edgecolors=C["ink"], linewidths=0.25, zorder=3)
    e8 = ext[ext.airport != "Pooled"].pivot_table(index="airport", columns="subtype", values="observed")
    e8["share"] = 100 * e8.undetermined / (e8.undetermined + e8.documented)
    t8 = tgt.assign(code=tgt.airport_id.str[1:]).merge(e8, left_on="code", right_index=True)
    ax.scatter(t8.albers_x_m, t8.albers_y_m, marker="*", s=110, c=t8.share, cmap=MQ_CMAP, vmin=0, vmax=100, edgecolors=C["redT"], linewidths=0.9, zorder=5)
    off = {"BOS": (-5, 3, "right", "bottom"), "JFK": (5, -2, "left", "top"), "DEN": (5, 0, "left", "center"), "MIA": (5, 0, "left", "center"),
           "MSP": (5, 1, "left", "center"), "SAT": (5, -2, "left", "top"), "SFO": (5, 2, "left", "bottom"), "STL": (5, 0, "left", "center")}
    for _, r in t8.iterrows():
        dx, dy, ha, va = off[r.code]
        ax.annotate(r.code, (r.albers_x_m, r.albers_y_m), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=C["redT"], fontweight="bold", zorder=6, path_effects=HALO)
    hax = ax.inset_axes([0.035, 0.07, 0.25, 0.17])
    bins = np.linspace(0, 100, 11); cnt, _ = np.histogram(d.share, bins=bins)
    hax.bar(bins[:-1], cnt, width=10, align="edge", color=MQ_CMAP((bins[:-1] + 5) / 100), edgecolor="white", linewidth=0.4)
    hax.set_xlim(0, 100); hax.set_xticks([0, 50, 100]); hax.set_yticks([]); clean(hax, keep=("bottom",)); hax.tick_params(labelsize=7, length=1.5, pad=1)
    hax.set_title(f"M? share (%), {len(d)} airports", fontsize=7, pad=2, loc="left")
    hz = [Line2D([], [], ls="", marker="o", ms=np.sqrt(ds(v)), mfc="#D9D9D9", mec=C["ink"], mew=0.3) for v in (1, 10, 50)]
    ax.legend(hz, ["1", "10", "50"], title="Damage reports", loc="lower left", bbox_to_anchor=(0.545, 0.015), ncol=3, handletextpad=0.2, columnspacing=0.8,
              alignment="left", title_fontproperties={"size": FS})
    scalebar(ax, 0.9e6, 3.0e6)
    return h, d, t8

def f2_slope(fig, x, y, w, h):
    head2(fig, x, y, "E", "M? coding loss by period")
    hax = h - 8.0 - 30.0; ax = mmax(fig, x + 12.0, y + 8.0, w - 14.0, hax); ax.grid(axis="y", color=C["grid"], lw=0.6)
    per = ["2015–2022", "2023", "2024–2025"]; mods = [("calibrated_EB", "-", "o", "Calibrated EB"), ("uncalibrated_EB", (0, (3, 1.5)), "s", "Uncalibrated EB"), ("constant_national_2023", (0, (1, 1.2)), "^", "2023 constant")]
    tp = PMS[PMS.population == "target_period"]; nt = PMS[PMS.population == "national_test"].set_index("model").brier
    for j, (m, ls, mk, lab) in enumerate(mods):
        v = tp[tp.model == m].set_index("period").reindex(per).brier.values
        ax.plot(range(3), v, color=C["red"], ls=ls, lw=1.3, marker=mk, ms=4.6, mfc=C["red"], mec=C["ink"], mew=0.4, zorder=3)
        ax.plot(2.22 + 0.09 * (j - 1), nt[m], ls="", marker=mk, ms=4.4, mfc="white", mec=C["navy"], mew=0.9, zorder=4)
    ax.set_xticks(range(3)); ax.set_xticklabels(["2015–2022", "2023", "2024–2025"]); ax.set_xlim(-0.3, 2.45)
    ax.set_ylim(0.06, 0.40); ax.set_yticks([0.1, 0.2, 0.3, 0.4]); ax.set_ylabel("Brier loss")
    hs = [Line2D([], [], color=C["mid"], ls=ls, lw=1.3, marker=mk, ms=4.4, mfc=C["mid"], mec=C["ink"], mew=0.4) for _, ls, mk, _ in mods]
    hs += [Line2D([], [], ls="", marker="o", ms=4.6, mfc=C["red"], mec=C["ink"], mew=0.4), Line2D([], [], ls="", marker="o", ms=4.4, mfc="white", mec=C["navy"], mew=0.9)]
    ax.legend(hs, [l for *_, l in mods] + ["Held-out", "National test"], loc="upper left", bbox_to_anchor=(-0.18, -0.16), ncol=1, handlelength=2.2, borderaxespad=0.0)
    return tp

def F2new():
    style(); r1 = 56.0; wD = cwid(4); hD = 6.0 + wD * MAP_ASPECT; y2 = r1 + 3.0; fig = mmfig(y2 + hD)
    f2_calib(fig, cx(0), 0, cwid(2), r1)
    f2_mqshare(fig, cx(2), 0, cwid(2), r1)
    off = f2_connected(fig, cx(4), 0, cwid(2), r1)
    _, d, t8 = f2_map(fig, cx(0), y2, wD)
    tp = f2_slope(fig, cx(4), y2, cwid(2), hD)
    return fig, off, d, t8, tp

# ================================================================ Figure 3
def f3_mosaic(fig, x, y, w, h):
    head2(fig, x, y, "A", "Pooled damage by extent")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 12.0 - 34.0, h - 8.0 - 11.0)
    pu = ext[ext.airport == "Pooled"].set_index("subtype"); u, dc = pu.loc["undetermined"], pu.loc["documented"]
    tE, tO = u.expected + dc.expected, u.observed + dc.observed; gap = 0.04 * (tE + tO)
    cols = [(0, tE, dc.expected, u.expected, C["cyanL"], C["salmonL"], "{:.1f}"), (tE + gap, tO, dc.observed, u.observed, C["cyan"], C["salmon"], "{:.0f}")]
    for x0, tot, dv, uv, cd, cu, f in cols:
        hd = 100 * dv / tot
        ax.add_patch(Rectangle((x0, 0), tot, hd, fc=cd, ec="white", lw=1.0, zorder=2))
        ax.add_patch(Rectangle((x0, hd), tot, 100 - hd, fc=cu, ec="white", lw=1.0, zorder=2))
        ax.text(x0 + tot / 2, hd / 2, f.format(dv), ha="center", va="center", zorder=3)
        ax.text(x0 + tot / 2, hd + (100 - hd) / 2, f.format(uv), ha="center", va="center", zorder=3)
    ax.set_xlim(0, tE + gap + tO); ax.set_ylim(0, 100); ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xticks([tE / 2, tE + gap + tO / 2]); ax.set_xticklabels([f"Expected\n{tE:.1f}", f"Observed\n{tO:.0f}"]); ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Share of damage reports (%)"); clean(ax, keep=("left",))
    xr = tE + gap + tO; hdo = 100 * dc.observed / tO
    for (yc, txt, ct) in [(hdo + (100 - hdo) / 2, f"M?\nO/E {u.ratio:.2f}\n({u.point_low:.2f}–{u.point_high:.2f})", C["salmonT"]),
                          (hdo / 2, f"Documented\nO/E {dc.ratio:.2f}\n({dc.point_low:.2f}–{dc.point_high:.2f})", C["cyanT"])]:
        ax.text(xr * 1.04, yc, txt, ha="left", va="center", color=ct, linespacing=1.15, clip_on=False)
    return pu

def f3_butterfly(fig, x, y, w, h):
    head2(fig, x, y, "B", "Subtype O/E by airport")
    rows = ORDER8 + ["Pooled"]; ypos = {a: i for i, a in enumerate(ORDER8)}; ypos["Pooled"] = len(ORDER8) + 0.4
    mid = 11.0; mt, mb = 13.0, 9.5; aw = (w - 2.0 - mid) / 2
    aL = mmax(fig, x + 1.0, y + mt, aw, h - mt - mb); aR = mmax(fig, x + 1.0 + aw + mid, y + mt, aw, h - mt - mb)
    for a_, sub, col, ct, side in [(aL, "documented", C["cyan"], C["cyanT"], "Documented"), (aR, "undetermined", C["salmon"], C["salmonT"], "M?")]:
        a_.grid(axis="x", color=C["grid"], lw=0.6)
        for i in range(0, len(ORDER8), 2): a_.axhspan(i - 0.5, i + 0.5, color="#F5F5F5", lw=0, zorder=0)
        for a in rows:
            r = ext[(ext.airport == a) & (ext.subtype == sub)].iloc[0]; yv = ypos[a]
            lo, hi = (r.point_low, r.point_high) if a == "Pooled" else (r.sim_low, r.sim_high)
            a_.plot([lo, hi], [yv, yv], color=col, lw=4.2, alpha=0.45, solid_capstyle="round", zorder=2)
            a_.scatter(r.ratio, yv, s=26, marker="D" if a == "Pooled" else "o", c=col, edgecolors=C["ink"], linewidths=0.5, zorder=3)
        a_.axvline(1, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=1)
        a_.axhline(len(ORDER8) - 0.3, color=C["mid"], lw=0.5, zorder=1)
        a_.set_ylim(ypos["Pooled"] + 0.6, -0.6); a_.set_yticks([]); a_.set_xticks([0, 1, 2, 3])
        a_.text(0.5 if side == "M?" else 0.5, 1.02, side, transform=a_.transAxes, ha="center", va="bottom", fontweight="bold", color=ct)
    aL.set_xlim(3.2, 0); aR.set_xlim(0, 3.2); clean(aL, keep=("bottom",)); clean(aR, keep=("bottom",))
    aL.set_xlabel("O/E"); aR.set_xlabel("O/E")
    for a in rows:
        yv = ypos[a]; fig.text((x + 1.0 + aw + mid / 2) / FW, 1 - (y + mt + (yv + 0.6) / (ypos["Pooled"] + 1.2) * (h - mt - mb)) / fig._hmm, a,
                               ha="center", va="center", fontweight="bold" if a in ("JFK", "Pooled") else "normal")
    return aL, aR

def f3_waterfall(fig, x, y, w, h):
    head2(fig, x, y, "C", "Contributions to O − E")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 11.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    du = ext[(ext.subtype == "undetermined") & (ext.airport != "Pooled")].set_index("airport").loc[ORDER8, "count_difference"]
    pu = ext[ext.airport == "Pooled"].set_index("subtype")
    cu = pu.loc["undetermined", "observed"] - pu.loc["undetermined", "expected"]; cd = pu.loc["documented", "observed"] - pu.loc["documented", "expected"]
    run = 0.0; xs_ = []
    for i, (a, v) in enumerate(du.items()):
        ax.bar(i, v, 0.7, bottom=run, color=C["salmon"] if v >= 0 else C["salmonL"], edgecolor=C["salmonT"], linewidth=0.5, zorder=2)
        ax.plot([i + 0.35, i + 0.65], [run + v, run + v], color=C["mid"], lw=0.5, zorder=1); run += v; xs_.append(a)
    k = len(du)
    ax.bar(k, cu, 0.7, color=C["salmonT"], zorder=2); ax.text(k, cu + 1.0, f"+{cu:.1f}", ha="center", va="bottom", fontsize=7, color=C["salmonT"])
    ax.plot([k + 0.35, k + 0.65], [cu, cu], color=C["mid"], lw=0.5, zorder=1)
    ax.bar(k + 1, cd, 0.7, bottom=cu, color=C["cyan"], zorder=2); ax.text(k + 1, cu + cd - 1.0, f"{cd:.1f}", ha="center", va="top", fontsize=7, color=C["cyanT"])
    ax.plot([k + 1.35, k + 1.65], [cu + cd, cu + cd], color=C["mid"], lw=0.5, zorder=1)
    ax.bar(k + 2, cu + cd, 0.7, color=C["ink"], zorder=2); ax.text(k + 2, cu + cd + 1.0, f"+{cu + cd:.1f}", ha="center", va="bottom", fontsize=7)
    ax.axhline(0, color=C["ink"], lw=0.7, zorder=1)
    ax.set_xticks(range(k + 3)); ax.set_xticklabels(xs_ + ["M?", "Doc.", "Net"], rotation=90); ax.tick_params(axis="x", length=0, pad=1.5)
    ax.set_xlim(-0.6, k + 2.6); ax.set_ylim(-8, 48); ax.set_yticks([0, 20, 40]); ax.set_ylabel("O − E (damage reports)")
    return du, cu, cd

def f3_schemes(fig, x, y, w, h):
    head2(fig, x, y, "D", "Coding allocation")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="x", color=C["grid"], lw=0.6)
    rows = ORDER8 + ["Pooled"]; sch = [("year", "o", "Year (primary)"), ("year_source", "s", "Year × source"), ("constant", "^", "Constant")]
    e = EDP.copy(); e["code"] = np.where(e.airport == "Pooled", "Pooled", e.airport.str[1:])
    for i, a in enumerate(rows):
        yv = i + (0.4 if a == "Pooled" else 0)
        for col_oe, col, dy in [("OE_undetermined", C["salmon"], -0.17), ("OE_documented", C["cyan"], 0.17)]:
            v = e[e.code == a].set_index("scheme")[col_oe]
            ax.plot([v.min(), v.max()], [yv + dy, yv + dy], color=col, lw=1.0, zorder=2)
            for s_, mk, _ in sch: ax.scatter(v[s_], yv + dy, s=16, marker=mk, c=col, edgecolors=C["ink"], linewidths=0.35, zorder=3)
    ax.axvline(1, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=1)
    logax(ax, "x", (0.4, 2.2), [0.5, 1, 2])
    ax.set_yticks([i + (0.4 if a == "Pooled" else 0) for i, a in enumerate(rows)]); ax.set_yticklabels(rows); ax.tick_params(axis="y", length=0)
    ax.set_ylim(len(rows) - 0.2, -2.1); ax.set_xlabel("O/E")
    hs = [Line2D([], [], ls="", marker=mk, ms=4, mfc=C["light"], mec=C["ink"], mew=0.35) for _, mk, _ in sch]
    ax.legend(hs, ["Annual", "Year × channel", "Constant"], loc="upper center", ncol=3, handletextpad=0.05, columnspacing=0.6, borderaxespad=0.1, fontsize=7)
    return e

def f3_units(fig, x, y, w, h):
    head2(fig, x, y, "E", "Held-out damage reports")
    ax = mmax(fig, x + 2.0, y + 8.0, w - 3.0, h - 8.0 - 9.5); ax.set_axis_off()
    wd = 4; gx = 1.3; out = {}
    for j, a in enumerate(ORDER8):
        d = ext[(ext.airport == a)].set_index("subtype"); nd, nu = int(d.loc["documented", "observed"]), int(d.loc["undetermined", "observed"])
        e_tot = d.loc["documented", "expected"] + d.loc["undetermined", "expected"]; x0 = j * (wd + gx)
        for k in range(nd + nu):
            cc = C["cyan"] if k < nd else C["salmon"]; r_, c_ = divmod(k, wd)
            ax.add_patch(Rectangle((x0 + c_ + 0.08, r_ + 0.08), 0.84, 0.84, fc=cc, ec="none", zorder=2))
        ax.plot([x0 - 0.15, x0 + wd + 0.15], [e_tot / wd, e_tot / wd], color=C["ink"], lw=1.0, zorder=3)
        ax.text(x0 + wd / 2, -0.6, a, ha="center", va="top", fontweight="bold" if a == "JFK" else "normal")
        out[a] = (nd, nu, round(e_tot, 1))
    ax.set_xlim(-0.4, 8 * (wd + gx) - gx + 0.4); ax.set_ylim(-3.2, 20.3); ax.set_aspect("equal", adjustable="box", anchor="S")
    hs = [Rectangle((0, 0), 1, 1, fc=C["cyan"]), Rectangle((0, 0), 1, 1, fc=C["salmon"]), Line2D([], [], color=C["ink"], lw=1.0)]
    ax.legend(hs, ["Documented", "M?", "Expected total"], loc="upper left", ncol=3, handlelength=1.0, columnspacing=0.8, borderaxespad=0.0, bbox_to_anchor=(0.0, 1.0))
    return out

def F3new():
    style(); r1 = 62.0; r2 = 54.0; y2 = r1 + 3.0; fig = mmfig(y2 + r2)
    pu = f3_mosaic(fig, cx(0), 0, cwid(3), r1)
    f3_butterfly(fig, cx(3), 0, cwid(3), r1)
    wf = f3_waterfall(fig, cx(0), y2, cwid(2), r2)
    e = f3_schemes(fig, cx(2), y2, cwid(2), r2)
    un = f3_units(fig, cx(4), y2, cwid(2), r2)
    return fig, pu, wf, un

# ================================================================ Figure 4
BIV = {("low", "below"): "#D3DAEA", ("low", "near"): "#E6E6E6", ("low", "above"): "#F6D3CB",
       ("mid", "below"): "#8C9DC8", ("mid", "near"): "#B4B4B4", ("mid", "above"): "#EE8F7B",
       ("high", "below"): C["navy"], ("high", "near"): "#6E6E6E", ("high", "above"): C["red"]}
def eclass(E): return np.where(E < 10, "low", np.where(E < 20, "mid", "high"))
def oclass(oe): return np.where(oe < 0.8, "below", np.where(oe <= 1.25, "near", "above"))
FLAG5 = ["KMCO", "KMEM", "KPIE", "KSEA", "KSLC"]

def f4_bimap(fig, x, y, w):
    head2(fig, x, y, "A", "National O/E and its precision")
    h = w * MAP_ASPECT; ax = mmax(fig, x, y + 6.0, w, h)
    st.plot(ax=ax, facecolor=C["land"], edgecolor="white", linewidth=0.5, zorder=1)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()
    d0 = nat.merge(XY, on="airport", how="left").copy()
    sm = d0[d0.E < 5]; ax.scatter(sm.x, sm.y, s=0.5, c="#AFAFAF", linewidths=0, zorder=2)
    d = d0[d0.E >= 5].copy(); d["ec"] = eclass(d.E); d["oc"] = oclass(d.OE)
    d["col"] = [BIV[(a, b)] for a, b in zip(d.ec, d.oc)]; d = d.sort_values("E", ascending=False)
    es = lambda E: 3.0 + 0.62 * np.asarray(E, float)
    fm = d.conditional_flag_998.astype(bool); f = d[fm]; nf = d[~fm]
    ax.scatter(nf.x, nf.y, s=es(nf.E), c=nf.col, edgecolors=C["ink"], linewidths=0.35, zorder=3)
    ax.scatter(f.x, f.y, s=es(f.E), c=f.col, edgecolors=C["ink"], linewidths=0.35, zorder=4)
    ax.scatter(f.x, f.y, s=es(f.E) + 22, facecolors="none", edgecolors="black", linewidths=1.0, zorder=5)
    off = {"KMCO": (7, 5, "left", "bottom"), "KPIE": (-7, -4, "right", "top"), "KSEA": (6, 0, "left", "center"), "KSLC": (6, 0, "left", "center"), "KMEM": (6, 0, "left", "center")}
    for _, r in f.iterrows():
        dx, dy, ha, va = off[r.airport]; ax.annotate(r.airport[1:], (r.x, r.y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontweight="bold", zorder=6, path_effects=HALO)
    kx = ax.inset_axes([0.115, 0.07, 0.12, 0.19]); kx.set_xlim(0, 3); kx.set_ylim(0, 3)
    for i, oc in enumerate(["below", "near", "above"]):
        for j, ec in enumerate(["low", "mid", "high"]):
            kx.add_patch(Rectangle((i + 0.05, j + 0.05), 0.9, 0.9, fc=BIV[(ec, oc)], ec="none"))
    kx.set_xticks([0.5, 1.5, 2.5]); kx.set_xticklabels(["<0.8", "", ">1.25"], fontsize=7); kx.set_yticks([0.5, 1.5, 2.5]); kx.set_yticklabels(["5–10", "10–20", "≥20"], fontsize=7)
    kx.tick_params(length=0, pad=1); clean(kx); kx.set_xlabel("O/E", fontsize=7, labelpad=1); kx.set_ylabel("E", fontsize=7, labelpad=1)
    ax.scatter([], [], s=30, facecolors="none", edgecolors="black", linewidths=1.0, label="Outside exact 99.8% limits")
    ax.scatter([], [], s=2.0, c="#AFAFAF", linewidths=0, label="E < 5")
    ax.legend(loc="lower left", bbox_to_anchor=(0.25, 0.0), handletextpad=0.2, borderaxespad=0.2)
    scalebar(ax, 0.9e6, 3.0e6)
    return h, d

def f4_funnel(fig, x, y, w, h):
    head2(fig, x, y, "B", "Funnel plot")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    b = nat[nat.E >= 5]
    ax.vlines(b.E, b.lower_count_998 / b.E, b.upper_count_998 / b.E, color="#DADADA", lw=0.55, zorder=1)
    ax.axhline(1, color=C["ink"], lw=0.7, zorder=2)
    ax.scatter(b.E, b.OE, s=13, c=np.log(b.OE.clip(0.5, 2)), cmap=DIV, norm=MNORM, edgecolors=C["ink"], linewidths=0.3, zorder=3)
    f = b[b.conditional_flag_998.astype(bool)]
    ax.scatter(f.E, f.OE, s=34, facecolors="none", edgecolors="black", linewidths=1.0, zorder=4)
    offB = {"KMCO": (4, 1, "left", "bottom"), "KPIE": (0, 5, "center", "bottom"), "KSEA": (4, 2, "left", "bottom"), "KSLC": (4, -1, "left", "top"), "KMEM": (4, -1, "left", "top")}
    for _, r in f.iterrows():
        dx, dy, ha, va = offB[r.airport]; ax.annotate(r.airport[1:], (r.E, r.OE), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontweight="bold", fontsize=7, zorder=5)
    rr = rng.copy(); rr["code"] = rr.airport.str[1:]
    ax.vlines(rr.E, rr.width_lower_count_998 / rr.E, rr.width_upper_count_998 / rr.E, color=C["red"], lw=0.8, alpha=0.45, zorder=2)
    ax.vlines(rr.E, rr.lower_count_998 / rr.E, rr.upper_count_998 / rr.E, color=C["red"], lw=2.6, alpha=0.35, zorder=2)
    ax.scatter(rr.E, rr.OE, marker="*", s=60, c=C["red"], edgecolors="white", linewidths=0.4, zorder=6)
    j = rr[rr.code == "JFK"].iloc[0]
    ax.annotate("JFK", (j.E, j.OE), xytext=(-5, 4), textcoords="offset points", ha="right", va="bottom", color=C["redT"], fontweight="bold", fontsize=7, zorder=7)
    logax(ax, "x", (4.6, 125), [5, 10, 20, 50, 100]); ax.set_ylim(0, 2.6); ax.set_yticks([0, 0.5, 1, 1.5, 2, 2.5]); ax.set_yticklabels(["0", "0.5", "1", "1.5", "2", "2.5"])
    ax.set_xlabel("Expected damage, E"); ax.set_ylabel("O/E")
    hs = [Line2D([], [], color="#CFCFCF", lw=2.0), Line2D([], [], color=C["red"], lw=2.6, alpha=0.35), Line2D([], [], color=C["red"], lw=0.8, alpha=0.45),
          Line2D([], [], ls="", marker="*", ms=7, mfc=C["red"], mec="white")]
    ax.legend(hs, ["Exact 99.8% range", "Held-out range", "Widened by φ = 1.67", "Held-out O/E"], loc="upper right", handlelength=1.2, fontsize=7, borderaxespad=0.1)
    return b, rr

def f4_caterpillar(fig, x, y, w, h):
    head2(fig, x, y, "C", "Airports with E ≥ 5 ranked by O/E, with exact 99.8% count limits")
    ax = mmax(fig, x + 12.0, y + 7.0, w - 13.5, h - 7.0 - 8.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    b = nat[nat.E >= 5].sort_values("OE").reset_index(drop=True); r_ = np.arange(1, len(b) + 1)
    lo, hi = b.lower_count_998 / b.E, b.upper_count_998 / b.E
    ax.vlines(r_, lo, hi, color="#C9C9C9", lw=1.6, zorder=1)
    ax.axhline(1, color=C["ink"], lw=0.7, zorder=2)
    ax.scatter(r_, b.OE, s=12, c=np.log(b.OE.clip(0.5, 2)), cmap=DIV, norm=MNORM, edgecolors=C["ink"], linewidths=0.3, zorder=3)
    fl = b.conditional_flag_998.astype(bool)
    ax.scatter(r_[fl], b.OE[fl], s=34, facecolors="none", edgecolors="black", linewidths=1.0, zorder=4)
    hi_lab = [i for i in np.where(fl)[0] if b.OE[i] > hi[i] and r_[i] > len(b) - 12]
    for i in np.where(fl)[0]:
        up = b.OE[i] > hi[i]
        if i in hi_lab: continue
        ax.annotate(b.airport[i][1:], (r_[i], b.OE[i]), xytext=(0, 6 if up else -6), textcoords="offset points", ha="center", va="bottom" if up else "top", fontweight="bold", fontsize=7, zorder=5)
    for k_, i in enumerate(sorted(hi_lab, key=lambda i: r_[i])):
        ax.annotate(b.airport[i][1:], (r_[i], b.OE[i]), xytext=(len(b) - 46 + 9 * k_, 2.75), textcoords="data", ha="center", va="center", fontweight="bold", fontsize=7, zorder=5,
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=C["ink"], shrinkA=1.5, shrinkB=2.5))
    logax(ax, "y", (0.13, 3.2), [0.2, 0.5, 1, 2]); ax.set_xlim(0, len(b) + 1); ax.set_xticks([1, 36, 72, 108, 144])
    ax.set_xlabel("Rank", labelpad=1); ax.set_ylabel("O/E")
    return b

def f4_qq(fig, x, y, w, h):
    head2(fig, x, y, "D", "Overdispersion")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="both", color=C["grid"], lw=0.6)
    from scipy.stats import norm as _n
    b = nat[nat.E >= 5]; z = np.sort(b.z.values); q = _n.ppf((np.arange(1, len(z) + 1) - 0.5) / len(z))
    phi = FDF[(FDF.model == "glmm_EBL")].set_index("estimation_set").phi
    xx = np.array([-3, 3])
    ax.plot(xx, xx, color="#9A9A9A", lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.plot(xx, np.sqrt(phi["expected_ge5"]) * xx, color=C["navy"], lw=0.9, zorder=1)
    ax.scatter(q, z, s=11, c=C["navy"], edgecolors="white", linewidths=0.3, zorder=3)
    ax.text(2.8, 1.2, "Slope 1", ha="right", va="top", fontsize=7, color=C["mid"])
    ax.text(1.0, 3.9, f"Slope √φ, φ = {phi['expected_ge5']:.2f}", ha="right", va="bottom", fontsize=7, color=C["navyT"])
    ax.set_xlim(-3, 3); ax.set_ylim(-5, 7); ax.set_xticks([-2, 0, 2]); ax.set_yticks([-4, 0, 4])
    ax.set_xlabel("Normal quantile"); ax.set_ylabel("Airport z-score")
    return z, phi

def f4_violin(fig, x, y, w, h):
    head2(fig, x, y, "E", "z by damage extent")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    s144 = set(nat.loc[nat.E >= 5, "airport"]); out = {}
    for ep, col, side in [("documented_damage", C["cyan"], -1), ("undetermined_damage", C["salmon"], 1)]:
        v = NEP[(NEP.endpoint == ep) & NEP.airport.isin(s144)].z.values; gy = np.linspace(v.min() - 0.5, v.max() + 0.5, 300)
        dn = gaussian_kde(v, bw_method=0.35)(gy); dn = dn / dn.max() * 0.85
        ax.fill_betweenx(gy, 0, side * dn, color=col, alpha=0.85, lw=0, zorder=2); ax.plot(side * dn, gy, color=C["ink"], lw=0.6, zorder=3)
        qs = np.percentile(v, [25, 50, 75])
        for qq, lw in zip(qs, (0.6, 1.2, 0.6)): ax.plot([0, side * np.interp(qq, gy, dn)], [qq, qq], color=C["ink"], lw=lw, zorder=4)
        out[ep] = (len(v), np.round(qs, 2))
    for t in (-3.09, 3.09): ax.axhline(t, color=C["mid"], lw=0.6, ls=(0, (2, 2)), zorder=1)
    ax.axvline(0, color=C["ink"], lw=0.6, zorder=3)
    ax.set_xlim(-1.0, 1.0); ax.set_xticks([-0.45, 0.45]); ax.set_xticklabels(["Documented", "M?"]); ax.tick_params(axis="x", length=0)
    ax.set_ylim(-5, 7); ax.set_yticks([-4, 0, 4]); ax.set_ylabel("Airport z-score")
    ax.text(0.98, 3.25, "±3.09", ha="right", va="bottom", fontsize=7, color=C["mid"])
    return out

def f4_steps(fig, x, y, w, h):
    head2(fig, x, y, "F", "Flags as limits widen")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    f998 = fw[fw.label.astype(str) == "998"].groupby(["model", "estimation_set"]).flag.sum().unstack(); ex = natall.groupby("model").flag_998.sum()
    ph = FDF.set_index(["model", "estimation_set"]).phi; out = {}
    order = ["ordinary_EB", "glmm_EB", "hgb_EB", "hgb_EBL", "glmm_EBL"]
    for j, m in enumerate(order):
        xs_ = [1.0] + [ph[(m, s)] for s in ("all", "expected_ge5", "reports_ge100")]; ys_ = [ex[m]] + [f998.loc[m, s] for s in ("all", "expected_ge5", "reports_ge100")]
        xs_ = np.r_[xs_, 2.9]; ys_ = np.r_[ys_, ys_[-1]]; prim = m == "glmm_EBL"; dy = 0 if prim else (j - 1.5) * 0.07
        ax.step(xs_, np.asarray(ys_, float) + dy, where="post", color=C["navy"] if prim else "#B9B9B9", lw=1.6 if prim else 0.9, zorder=3 if prim else 2)
        out[REFLAB[m]] = list(zip(np.round(xs_[:-1], 3), ys_[:-1]))
        if prim:
            ax.scatter(xs_[:-1], ys_[:-1], s=16, c=C["navy"], edgecolors="white", linewidths=0.4, zorder=4)
            for xv, yv, t, (dx, dy, ha, va) in zip(xs_[1:-1], ys_[1:-1], ["All airports", "E ≥ 5", "n ≥ 100"],
                                                   [(3, 4, "left", "bottom"), (-2, 5, "right", "bottom"), (-1, -5, "right", "top")]):
                ax.annotate(t, (xv, yv), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=7, color=C["navyT"])
    ax.set_xlim(0.9, 2.9); ax.set_xticks([1, 1.5, 2, 2.5]); ax.set_xticklabels(["1", "1.5", "2", "2.5"]); ax.set_ylim(0, 6); ax.set_yticks([0, 2, 4, 6])
    ax.set_xlabel("Dispersion factor φ"); ax.set_ylabel("Airports flagged")
    ax.legend([Line2D([], [], color=C["navy"], lw=1.6), Line2D([], [], color="#B9B9B9", lw=0.9)], ["H-EBL", "Other references"], loc="upper right", handlelength=1.4, fontsize=7)
    return out

def F4new():
    style(); wA = cwid(4); hA = 6.0 + wA * MAP_ASPECT; hC = 36.0; hR = 48.0
    yC = hA + 3.0; yR = yC + hC + 3.0; fig = mmfig(yR + hR)
    _, dmap = f4_bimap(fig, cx(0), 0, wA)
    b, rr = f4_funnel(fig, cx(4), 0, cwid(2), hA)
    cat = f4_caterpillar(fig, 0, yC, FW, hC)
    z, phi = f4_qq(fig, cx(0), yR, cwid(2), hR)
    vi = f4_violin(fig, cx(2), yR, cwid(2), hR)
    stp = f4_steps(fig, cx(4), yR, cwid(2), hR)
    return fig, dmap, rr, vi, stp

# ================================================================ Figure 5
def holm_tables():
    ab = TSR[TSR.centering == "fitted_estimate"].assign(code=lambda d: d.airport.str[1:]).set_index("code").holm_p
    rl = TRC.assign(p=TRC["Holm p primary / sensitivity"].str.split("/").str[0].astype(float)).set_index("Airport").p
    return ab.reindex(ORDER8), rl.reindex(ORDER8)

def f5_nested(fig, x, y, w, h):
    head2(fig, x, y, "A", "Absolute and relative O/E")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 10.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    cm = cmpd.set_index("airport")
    ax.axvspan(ORDER8.index("JFK") - 0.48, ORDER8.index("JFK") + 0.48, color=C["redXL"], lw=0, zorder=0)
    for i, a in enumerate(ORDER8):
        r = cm.loc[a]
        for v, pl, ph, sl, sh, c1, c2, dx in [(r.absolute, r.absolute_point_low, r.absolute_point_high, r.absolute_sim_low, r.absolute_sim_high, C["navyL"], C["navy"], -0.19),
                                              (r.relative, r.relative_point_low, r.relative_point_high, r.relative_sim_low, r.relative_sim_high, C["redL"], C["red"], 0.19)]:
            ax.add_patch(Rectangle((i + dx - 0.14, sl), 0.28, sh - sl, fc=c1, ec="none", zorder=2))
            ax.add_patch(Rectangle((i + dx - 0.05, pl), 0.10, ph - pl, fc=c2, ec="none", zorder=3))
            ax.plot([i + dx - 0.17, i + dx + 0.17], [v, v], color=C["ink"], lw=1.3, solid_capstyle="butt", zorder=4)
    k = len(ORDER8) + 0.3
    ax.add_patch(Rectangle((k - 0.14, pool.low), 0.28, pool.high - pool.low, fc="#D5D5D5", ec="none", zorder=2))
    ax.plot([k - 0.17, k + 0.17], [pool.OE, pool.OE], color=C["ink"], lw=1.3, solid_capstyle="butt", zorder=4)
    ax.axhline(1, color=C["ink"], lw=0.7, zorder=1)
    rj = cm.loc["JFK"]
    ax.annotate("Relative interval\nexcludes 1", (ORDER8.index("JFK") + 0.19, rj.relative_sim_high), xytext=(ORDER8.index("JFK") + 0.9, 2.55), textcoords="data",
                ha="left", va="center", fontsize=7, color=C["redT"], arrowprops=dict(arrowstyle="-", lw=0.5, color=C["redT"], shrinkA=1, shrinkB=2))
    logax(ax, "y", (0.33, 3.2), [0.5, 1, 2]); ax.set_xlim(-0.6, k + 0.5)
    ax.set_xticks(list(range(len(ORDER8))) + [k]); ax.set_xticklabels(ORDER8 + ["Pool"]); ax.tick_params(axis="x", length=0)
    for t in ax.get_xticklabels():
        if t.get_text() == "JFK": t.set_fontweight("bold")
    ax.set_ylabel("O/E")
    hs = [Rectangle((0, 0), 1, 1, fc=C["navy"]), Rectangle((0, 0), 1, 1, fc=C["red"]), Rectangle((0, 0), 1, 1, fc="#CFCFCF"), Rectangle((0, 0), 0.4, 1, fc="#6E6E6E")]
    ax.legend(hs, ["Absolute", "Relative to pool", "Simultaneous 95%", "Pointwise 95%"], loc="upper center", bbox_to_anchor=(0.5, -0.085), ncol=4,
              handlelength=0.9, handleheight=0.8, columnspacing=1.4, borderaxespad=0.0, fontsize=7)
    return cm

def f5_rain(fig, x, y, w, h):
    head2(fig, x, y, "B", "Leave one year out")
    ax = mmax(fig, x + 10.0, y + 8.0, w - 11.5, h - 8.0 - 10.5); ax.grid(axis="x", color=C["grid"], lw=0.6)
    cm = cmpd.set_index("airport"); gx = np.linspace(0.55, 1.85, 300); rng_ = np.random.default_rng(11); out = {}
    for i, a in enumerate(ORDER8):
        v = loo[loo.airport == a].oe.values; dn = gaussian_kde(v, bw_method=0.6)(gx); dn = dn / dn.max() * 0.42
        col, colL = (C["red"], C["redL"]) if a == "JFK" else (C["navy"], C["navyL"])
        ax.fill_between(gx, i, i - dn, color=colL, lw=0, zorder=2); ax.plot(gx, i - dn, color=col, lw=0.6, zorder=3)
        ax.scatter(v, i + 0.13 + rng_.uniform(-0.05, 0.05, len(v)), s=6, c=col, linewidths=0, zorder=3)
        ax.scatter(cm.loc[a, "absolute"], i, marker="D", s=18, c=C["ink"], edgecolors="white", linewidths=0.4, zorder=4)
        out[a] = (round(v.min(), 3), round(v.max(), 3))
    ax.axvline(1, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.set_yticks(range(len(ORDER8))); ax.set_yticklabels(ORDER8); ax.tick_params(axis="y", length=0); ax.set_ylim(len(ORDER8) - 0.6, -0.65)
    ax.set_xlim(0.55, 1.85); ax.set_xticks([0.6, 1.0, 1.4, 1.8]); ax.set_xticklabels(["0.6", "1", "1.4", "1.8"]); ax.set_xlabel("O/E")
    for t in ax.get_yticklabels():
        if t.get_text() == "JFK": t.set_fontweight("bold")
    return out

def f5_parallel(fig, x, y, w, h):
    head2(fig, x, y, "C", "Interval width by procedure")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 11.5)
    scopes = ["development_only", "fixed_iid_year", "fixed_block2", "joint_iid_year", "joint_block2"]
    slab = ["Refit\nonly", "Fixed\nyears", "Fixed\nblocks", "Joint\nyears", "Joint\nblocks"]
    li = lai[lai.measure == "oe"].copy(); li["width"] = li.high - li.low; li["code"] = li.airport.astype(str).str[-3:]
    wd = li.pivot_table(index="code", columns="scope", values="width").reindex(columns=scopes)
    ax.axvspan(2.75, 3.25, color=C["navyXL"], lw=0, zorder=0)
    for a in ORDER8:
        v = wd.loc[a].values; jf = a == "JFK"
        ax.plot(range(5), v, color=C["red"] if jf else "#A9A9A9", lw=1.5 if jf else 0.8, marker="o", ms=3.2 if jf else 2.4, mec="white", mew=0.3, zorder=3 if jf else 2)
    ax.text(4.1, wd.loc["JFK"].values[-1], "JFK", ha="left", va="center", fontsize=7, color=C["redT"], fontweight="bold")
    for i in range(5): ax.axvline(i, color="#D0D0D0", lw=0.6, zorder=1)
    ax.set_xticks(range(5)); ax.set_xticklabels(slab, fontsize=7); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.3, 4.6)
    ax.set_ylim(0, 1.05); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.set_ylabel("95% interval width (O/E)")
    return wd

def f5_holm(fig, x, y, w, h):
    head2(fig, x, y, "D", "Multiplicity-adjusted evidence")
    ax = mmax(fig, x + 10.0, y + 8.0, w - 11.5, h - 8.0 - 9.5); ax.grid(axis="x", color=C["grid"], lw=0.6)
    ab, rl = holm_tables()
    ax.axvspan(0.008, 0.05, color=C["redXL"], lw=0, zorder=0)
    for i, a in enumerate(ORDER8):
        for p, col, dy in [(ab[a], C["navy"], -0.17), (rl[a], C["red"], 0.17)]:
            ax.plot([p, 1.0], [i + dy, i + dy], color=col, lw=0.9, zorder=2)
            ax.scatter(p, i + dy, s=20, c=col, edgecolors=C["ink"], linewidths=0.35, zorder=3)
    ax.axvline(0.05, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.text(0.045, len(ORDER8) - 0.45, "Holm p < 0.05", ha="right", va="bottom", fontsize=7, color=C["redT"])
    logax(ax, "x", (0.008, 1.25), [0.01, 0.05, 0.2, 1]); ax.set_xticklabels(["0.01", "0.05", "0.2", "1"])
    ax.set_yticks(range(len(ORDER8))); ax.set_yticklabels(ORDER8); ax.tick_params(axis="y", length=0); ax.set_ylim(len(ORDER8) - 0.4, -0.6)
    for t in ax.get_yticklabels():
        if t.get_text() == "JFK": t.set_fontweight("bold")
    ax.set_xlabel("Holm-adjusted p")
    ax.legend([Line2D([], [], color=C["navy"], lw=0.9, marker="o", ms=4, mec=C["ink"], mew=0.35), Line2D([], [], color=C["red"], lw=0.9, marker="o", ms=4, mec=C["ink"], mew=0.35)],
              ["Absolute family", "Relative family"], loc="center", bbox_to_anchor=(0.52, 0.42), handlelength=1.4, fontsize=7)
    return ab, rl

def f5_vlad(fig, x, y, w, h):
    head2(fig, x, y, "E", "Cumulative O − E")
    ax = mmax(fig, x + 12.0, y + 8.0, w - 13.5, h - 8.0 - 9.5); ax.grid(axis="y", color=C["grid"], lw=0.6)
    out = {}
    for a in ORDER8:
        j = lap[lap.airport == a].sort_values("year"); cu = np.cumsum(j.damage.values - j.E.values); jf = a == "JFK"
        ax.plot(j.year, cu, color=C["red"] if jf else "#A9A9A9", lw=1.6 if jf else 0.8, zorder=3 if jf else 2)
        out[a] = round(cu[-1], 1)
    ax.axhline(0, color=C["ink"], lw=0.7, zorder=1)
    ax.text(2025.3, out["JFK"], f"JFK +{out['JFK']:.1f}", ha="right", va="bottom", fontsize=7, color=C["redT"], fontweight="bold")
    years(ax); ax.set_xticks([2015, 2019, 2023]); ax.set_ylim(-12, 24); ax.set_yticks([-10, 0, 10, 20]); ax.set_xlabel("Year"); ax.set_ylabel("Damage reports")
    return out

def F5new():
    style(); r1 = 64.0; r2 = 52.0; y2 = r1 + 3.0; fig = mmfig(y2 + r2)
    cm = f5_nested(fig, cx(0), 0, cwid(4), r1)
    lo = f5_rain(fig, cx(4), 0, cwid(2), r1)
    wd = f5_parallel(fig, cx(0), y2, cwid(2), r2)
    hp = f5_holm(fig, cx(2), y2, cwid(2), r2)
    vl = f5_vlad(fig, cx(4), y2, cwid(2), r2)
    return fig, lo, wd, hp, vl

# ================================================================ Figure 7
from matplotlib.patches import FancyBboxPatch
def rbox(ax, x, y, w, h, fc, ec, lw=0.7, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=fc, ec=ec, lw=lw, zorder=z))

def f7_workflow(fig, x, y, w, h):
    head2(fig, x, y, "A", "Review protocol applied to JFK")
    H = h - 6.5; ax = mmax(fig, x, y + 6.5, w, H); ax.set_xlim(0, w); ax.set_ylim(H, 0); ax.set_axis_off()
    cm = cmpd.set_index("airport").loc["JFK"]; ej = ext[ext.airport == "JFK"].set_index("subtype")
    tasks = [("1  Define the collection", "810 known-label reports;", "271 with unresolved labels"),
             ("2  Inspect extent", f"{int(ej.loc['undetermined', 'observed'] + ej.loc['documented', 'observed'])} damage outcomes:", f"{int(ej.loc['undetermined', 'observed'])} M?, {int(ej.loc['documented', 'observed'])} documented"),
             ("3  Quantify the local discrepancy", f"O/E {cm.absolute:.2f} (simultaneous", f"{cm.absolute_sim_low:.2f}–{cm.absolute_sim_high:.2f}); O − E = {cm.observed - cm.expected:.2f}"),
             ("4  Compare group position", f"Relative O/E {cm.relative:.2f}", f"(simultaneous {cm.relative_sim_low:.4f}–{cm.relative_sim_high:.4f})"),
             ("5  Partition the same reports", f"M? O/E {ej.loc['undetermined', 'ratio']:.2f} ({ej.loc['undetermined', 'sim_low']:.2f}–{ej.loc['undetermined', 'sim_high']:.2f})",
              f"documented {ej.loc['documented', 'ratio']:.2f} ({ej.loc['documented', 'sim_low']:.2f}–{ej.loc['documented', 'sim_high']:.2f})"),
             ("6  Choose and document follow-up", "Absolute and subtype intervals span 1;", "the relative interval does not")]
    bw, bh, gy = 54.0, 13.2, 3.4; xs_ = [1.0, 61.0]; y0 = 2.0
    pos = {}
    for k, (t, l1, l2) in enumerate(tasks):
        c_, r_ = divmod(k, 3); bx, by = xs_[c_], y0 + r_ * (bh + gy); pos[k] = (bx, by)
        rbox(ax, bx, by, bw, bh, "#F4F4F4", C["ink"])
        ax.text(bx + 2.0, by + 3.4, t, ha="left", va="center", fontweight="bold", zorder=3)
        ax.text(bx + 2.0, by + 7.5, l1, ha="left", va="center", fontsize=7, color=C["redT"], zorder=3)
        ax.text(bx + 2.0, by + 10.9, l2, ha="left", va="center", fontsize=7, color=C["redT"], zorder=3)
    for k in (0, 1, 3, 4):
        bx, by = pos[k]; arr(ax, bx + bw / 2, by + bh, bx + bw / 2, by + bh + gy)
    b2x, b2y = pos[2]; b3x, b3y = pos[3]; xg = (b2x + bw + b3x) / 2
    ln(ax, [b2x + bw, xg], [b2y + bh / 2] * 2); ln(ax, [xg, xg], [b2y + bh / 2, b3y + bh / 2]); arr(ax, xg, b3y + bh / 2, b3x, b3y + bh / 2)
    paths = [("A  Hazard investigation", "needs corroborating evidence", C["redXL"], "#C9C9C9", False),
             ("B  Documentation audit", "extent undetermined in 58 reports", C["salmonL"], C["salmonT"], True),
             ("C  Continued monitoring", "absolute interval includes 1", C["navyXL"], C["navy"], True)]
    px, pw = 126.0, w - 127.0; ph = bh; b5x, b5y = pos[5]; xm = (b5x + bw + px) / 2
    ln(ax, [b5x + bw, xm], [b5y + bh / 2] * 2)
    pys = [y0 + i * (ph + gy) for i in range(3)]
    ln(ax, [xm, xm], [pys[0] + ph / 2, pys[2] + ph / 2])
    for (t, s, fc, ec, chosen), py in zip(paths, pys):
        rbox(ax, px, py, pw, ph, fc if chosen else "white", ec, lw=1.1 if chosen else 0.7)
        ax.text(px + 2.0, py + 4.0, t, ha="left", va="center", fontweight="bold", color=C["ink"] if chosen else C["mid"], zorder=3)
        ax.text(px + 2.0, py + 9.0, s, ha="left", va="center", fontsize=7, color=C["ink"] if chosen else C["mid"], zorder=3)
        arr(ax, xm, py + ph / 2, px, py + ph / 2)
        if chosen: ax.text(px + pw - 2.0, py + 4.0, "JFK", ha="right", va="center", fontsize=7, fontweight="bold", color="white", zorder=4,
                           bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.6", fc=C["red"], ec="none"))
    return tasks

def f7_ladder(fig, x, y, w, h):
    head2(fig, x, y, "B", "JFK intervals")
    ax = mmax(fig, x + 27.0, y + 8.0, w - 28.5, h - 8.0 - 9.5); ax.grid(axis="x", color=C["grid"], lw=0.6)
    r = cmpd.set_index("airport").loc["JFK"]; q = rng.set_index("airport").loc["KJFK"]
    rows = [("Absolute, pointwise", r.absolute, r.absolute_point_low, r.absolute_point_high, C["navy"]),
            ("Absolute, simult.", r.absolute, r.absolute_sim_low, r.absolute_sim_high, C["navy"]),
            ("Relative, pointwise", r.relative, r.relative_point_low, r.relative_point_high, C["red"]),
            ("Relative, simult.", r.relative, r.relative_sim_low, r.relative_sim_high, C["red"]),
            ("99.8% count limits", q.OE, q.lower_count_998 / q.E, q.upper_count_998 / q.E, "#9A9A9A")]
    for i, (lab, v, lo, hi, col) in enumerate(rows):
        ax.plot([lo, hi], [i, i], color=col, lw=4.0, alpha=0.35 if "simult" in lab or "count" in lab else 0.85, solid_capstyle="butt", zorder=2)
        ax.scatter(v, i, s=24, c=col if col != "#9A9A9A" else C["ink"], edgecolors="white", linewidths=0.5, zorder=3)
    ax.axvline(1, color=C["ink"], lw=0.7, ls=(0, (3, 2)), zorder=1)
    logax(ax, "x", (0.5, 2.4), [0.5, 1, 2]); ax.set_yticks(range(len(rows))); ax.set_yticklabels([r_[0] for r_ in rows], fontsize=7)
    ax.tick_params(axis="y", length=0); ax.set_ylim(len(rows) - 0.4, -0.6); ax.set_xlabel("O/E"); clean(ax, keep=("bottom",))
    return rows

def f7_glyph(fig, x, y, w, h):
    head2(fig, x, y, "C", "JFK damage by extent")
    ax = mmax(fig, x + 1.0, y + 8.0, w - 2.0, h - 8.0 - 2.0); ax.set_axis_off()
    ej = ext[ext.airport == "JFK"].set_index("subtype"); aw = w - 2.0; ah = h - 10.0
    ax.set_xlim(0, aw); ax.set_ylim(0, ah); ax.set_aspect("equal")
    k = 2.6; base = 9.0; x0s = [4.0, 34.0]
    for (sub, cf, ct, lab), x0 in zip([("undetermined", C["salmon"], C["salmonT"], "M?"), ("documented", C["cyan"], C["cyanT"], "Documented")], x0s):
        o, e = ej.loc[sub, "observed"], ej.loc[sub, "expected"]; so, se = k * np.sqrt(o), k * np.sqrt(e)
        ax.add_patch(Rectangle((x0, base), so, so, fc=cf, ec="none", zorder=2))
        ax.add_patch(Rectangle((x0, base), se, se, fc="none", ec=C["ink"], lw=0.9, ls=(0, (2.5, 1.5)), zorder=3))
        ax.text(x0, base - 1.5, f"{lab}: O {o:.0f}, E {e:.1f}", ha="left", va="top", fontsize=7, color=ct, fontweight="bold")
        ax.text(x0, base - 5.0, f"O/E {ej.loc[sub, 'ratio']:.2f} ({ej.loc[sub, 'sim_low']:.2f}–{ej.loc[sub, 'sim_high']:.2f})", ha="left", va="top", fontsize=7, color=ct)
    ax.legend([Rectangle((0, 0), 1, 1, fc="#BDBDBD"), Rectangle((0, 0), 1, 1, fc="none", ec=C["ink"], ls=(0, (2.5, 1.5)))], ["Observed", "Expected"],
              loc="upper right", handlelength=1.0, handleheight=1.0, fontsize=7, borderaxespad=0.0)
    return ej

def f7_annual(fig, x, y, w, h):
    head2(fig, x, y, "D", "JFK by year")
    ml, mr, mt, mb, g = 12.0, 1.5, 8.0, 9.5, 2.0
    hh = h - mt - mb - g; h1 = hh * 0.56; h2 = hh - h1
    a1 = mmax(fig, x + ml, y + mt, w - ml - mr, h1); a2 = mmax(fig, x + ml, y + mt + h1 + g, w - ml - mr, h2)
    j = lap[lap.airport == "JFK"].sort_values("year"); cu = np.cumsum(j.damage.values - j.E.values)
    a1.grid(axis="y", color=C["grid"], lw=0.6); a2.grid(axis="y", color=C["grid"], lw=0.6)
    a1.bar(j.year, j.damage, 0.7, color=C["redL"], zorder=2, label="Observed")
    a1.plot(j.year, j.E, color=C["navy"], lw=1.2, marker="o", ms=3.2, mfc=C["navy"], mec="white", mew=0.4, zorder=3, label="Expected")
    a1.set_ylim(0, 13); a1.set_yticks([0, 5, 10]); a1.set_ylabel("Reports"); a1.legend(loc="upper left", ncol=2, fontsize=7, handlelength=1.2, borderaxespad=0.1)
    years(a1); a1.tick_params(labelbottom=False)
    a2.fill_between(j.year, 0, cu, color=C["red"], alpha=0.18, lw=0, zorder=1); a2.plot(j.year, cu, color=C["red"], lw=1.4, zorder=2)
    a2.axhline(0, color=C["ink"], lw=0.6, zorder=1)
    a2.text(2025.3, cu[-1], f"+{cu[-1]:.1f}", ha="right", va="bottom", fontsize=7, color=C["redT"], fontweight="bold")
    years(a2); a2.set_xticks([2015, 2019, 2023]); a1.set_xticks([2015, 2019, 2023]); a2.set_ylim(-3, 24); a2.set_yticks([0, 20]); a2.set_ylabel("Cum. O − E"); a2.set_xlabel("Year")
    return cu

def F7new():
    style(); r1 = 58.0; r2 = 52.0; y2 = r1 + 3.0; fig = mmfig(y2 + r2)
    tk = f7_workflow(fig, 0, 0, FW, r1)
    rows = f7_ladder(fig, cx(0), y2, cwid(2), r2)
    ej = f7_glyph(fig, cx(2), y2, cwid(2), r2)
    cu = f7_annual(fig, cx(4), y2, cwid(2), r2)
    return fig, tk, rows, cu

def F1new():
    style(); wA = FW; hA = 38.0; wB = cwid(4); hB = 6.0 + wB * MAP_ASPECT; hR = 46.0
    yB = hA + 2.0; yR = yB + hB + 3.0; fig = mmfig(yR + hR)
    rt = f1_sankey(fig, 0, 0, wA, hA)
    f1_map(fig, cx(0), yB, wB)
    f1_ridge(fig, cx(4), yB, cwid(2), hB)
    lz = f1_lorenz(fig, cx(0), yR, cwid(2), hR)
    f1_hex(fig, cx(2), yR, cwid(2), hR)
    tr = f1_trend(fig, cx(4), yR, cwid(2), hR)
    return fig, rt, lz, tr
