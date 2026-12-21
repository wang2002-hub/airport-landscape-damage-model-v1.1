
exec(open(f"{os.environ['CS_WORKDIR']}/.cache/r14_setup.py").read(), globals())
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap, Normalize
C = dict(navy="#3C5488", red="#E64B35", green="#00A087", cyan="#4DBBD5", salmon="#F39B7F", slate="#8491B4",
         navyL="#B3BFDD", navyXL="#E4E9F4", redL="#F6B9AD", redXL="#FCE7E3", greenL="#A3DACD", greenM="#4CBDA2", greenXL="#DFF3EE",
         cyanL="#C4E9F3", salmonL="#FBDACF", ink="#2B2B2B", mid="#7A7A7A", light="#C8C8C8", grid="#E8E8E8", land="#E3E3E3",
         navyT="#34497A", redT="#C23B27", salmonT="#C8553D", cyanT="#2A86A3", greenT="#007A67")
GROUPS = {1: "#DCE2F0", 2: "#AEBBDA", 3: "#7F92C2", 4: "#5468A3", 5: "#2E3F6E"}
DIV = LinearSegmentedColormap.from_list("div", [C["navy"], "#8FA3CF", "#F7F7F7", "#F2A08F", C["red"]]); DNORM = Normalize(np.log(0.25), np.log(4))
FS = 8
def style():
    mpl.rcdefaults()
    mpl.rcParams.update({"font.family": "Arial", "font.size": FS, "axes.labelsize": FS, "xtick.labelsize": FS, "ytick.labelsize": FS, "legend.fontsize": FS,
        "axes.linewidth": 0.8, "axes.edgecolor": C["ink"], "xtick.color": C["ink"], "ytick.color": C["ink"], "xtick.labelcolor": "black", "ytick.labelcolor": "black",
        "xtick.major.width": 0.8, "ytick.major.width": 0.8, "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.size": 1.8, "ytick.minor.size": 1.8,
        "xtick.major.pad": 2, "ytick.major.pad": 2, "axes.labelpad": 2.5, "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "legend.frameon": False, "legend.handletextpad": 0.4, "legend.borderaxespad": 0.2, "legend.labelspacing": 0.3, "legend.columnspacing": 1.0,
        "legend.handlelength": 1.4, "legend.handleheight": 0.8, "lines.linewidth": 1.6, "lines.markersize": 5.5, "patch.linewidth": 0,
        "savefig.dpi": 600, "savefig.bbox": "standard", "pdf.fonttype": 42, "axes.unicode_minus": True,
        "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic"})
GW = (FW - 6) / 2; GH = 64.0; GY = 4.0; FH = 2 * GH + GY
def newfig(): style(); return mmfig(FH)
def cellxy(i): return (i % 2) * (GW + 6), (i // 2) * (GH + GY)
def head(fig, i, title, xoff=None):
    x, y = cellxy(i)
    fig.text(x / FW, 1 - (y + 4.0) / fig._hmm, "ABCD"[i], fontsize=11, fontweight="bold", ha="left", va="baseline")
    fig.text((x + 5.0) / FW, 1 - (y + 4.0) / fig._hmm, title, fontsize=FS, fontweight="bold", ha="left", va="baseline")
def panel(fig, i, title, ml=14.0, mr=2.5, mt=8.0, mb=10.5, grid="y"):
    x, y = cellxy(i); ax = mmax(fig, x + ml, y + mt, GW - ml - mr, GH - mt - mb); head(fig, i, title, ml)
    if grid in ("x", "y"): ax.grid(axis=grid, color=C["grid"], lw=0.6)
    return ax
def freecell(fig, i, title, ml=1.0, mr=1.0, mt=8.0, mb=0.5):
    x, y = cellxy(i); ax = mmax(fig, x + ml, y + mt, GW - ml - mr, GH - mt - mb); head(fig, i, title, ml); return ax
def box(ax, x, y, w, h, lines, fc, ec):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, lw=0.9, zorder=2))
    lh = 3.6; n = len(lines); y0 = y + h / 2 - (n - 1) * lh / 2
    for k, t in enumerate(lines):
        ax.text(x + w / 2, y0 + k * lh, t, ha="center", va="center", fontweight="bold" if k == 0 else "normal", zorder=3)
def arr(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.8, color=C["ink"], mutation_scale=7, shrinkA=0, shrinkB=0), zorder=1)
def ln(ax, xs, ys): ax.plot(xs, ys, color=C["ink"], lw=0.8, zorder=1, solid_capstyle="butt")
def years(ax): ax.set_xlim(2014.4, 2025.6); ax.set_xticks([2015, 2017, 2019, 2021, 2023, 2025])
def mapax(fig, i, title):
    x, y = cellxy(i); w = GW - 3; h = w * MAP_ASPECT
    ax = mmax(fig, x + 1.5, y + 8.0, w, h); head(fig, i, title, 1.5)
    st.plot(ax=ax, facecolor=C["land"], edgecolor="white", linewidth=0.5, zorder=1)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off(); return ax

# ============ Figure 1
def F1():
    fig = newfig()
    ax = freecell(fig, 0, "Study populations"); Wd, Hd = GW - 2, GH - 10
    ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0); ax.set_axis_off()
    al, na, tg = design.loc["All eligible (national + targets)"], design.loc["National all"], design.loc["Targets"]
    cw = (Wd - 4) / 2; xL, xR = 1.0, 3.0 + cw
    box(ax, 8, 1.5, Wd - 16, 9, ["Eligible reports", f"n = {fmt(al.n)} · O = {fmt(al.damage)} · {fmt(al.airports)} airports"], "#F2F2F2", C["ink"])
    box(ax, xL, 17.5, cw, 12.5, ["National airports", f"n = {fmt(na.n)} · O = {fmt(na.damage)}", f"{fmt(na.airports)} airports"], C["navyXL"], C["navy"])
    box(ax, xR, 17.5, cw, 12.5, ["Held-out airports", f"n = {fmt(tg.n)} · O = {fmt(tg.damage)}", f"{fmt(tg.airports)} airports"], C["redXL"], C["red"])
    box(ax, xL, 38, cw, 12.5, ["National validation", "geographic: 5 outer groups", "temporal: fit, cal., test"], C["navyXL"], C["navy"])
    box(ax, xR, 38, cw, 12.5, ["Frozen reference", "excluded from fitting", "predictions 2015–2025"], C["redXL"], C["red"])
    xc = Wd / 2; m0, m1 = xL + cw / 2, xR + cw / 2
    ln(ax, [xc, xc], [10.5, 14]); ln(ax, [m0, m1], [14, 14]); arr(ax, m0, 14, m0, 17.5); arr(ax, m1, 14, m1, 17.5)
    arr(ax, m0, 30, m0, 38); arr(ax, m1, 30, m1, 38)
    ax = mapax(fig, 1, "Outer groups and held-out airports")
    for k in range(1, 6):
        s_ = g[g.fold == k]; ax.scatter(s_.albers_x_m, s_.albers_y_m, s=4.5, c=GROUPS[k], edgecolors="#4D4D4D", linewidths=0.2, zorder=3)
    ax.scatter(tgt.albers_x_m, tgt.albers_y_m, marker="*", s=75, c=C["red"], edgecolors="white", linewidths=0.5, zorder=5)
    off = {"KBOS": (-5, 3, "right", "bottom"), "KJFK": (4, -2, "left", "top"), "KDEN": (4, 0, "left", "center"), "KMIA": (-4, -1, "right", "center"),
           "KMSP": (4, 1, "left", "center"), "KSAT": (4, -2, "left", "top"), "KSFO": (4, 2, "left", "bottom"), "KSTL": (4, 0, "left", "center")}
    for _, r in tgt.iterrows():
        dx, dy, ha, va = off[r.airport_id]
        ax.annotate(r.airport_id[1:], (r.albers_x_m, r.albers_y_m), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=C["redT"], fontweight="bold", zorder=6, path_effects=HALO)
    hs = [Line2D([], [], ls="", marker="o", ms=4, mfc=GROUPS[k], mec="#4D4D4D", mew=0.3) for k in range(1, 6)] + [Line2D([], [], ls="", marker="*", ms=8, mfc=C["red"], mec="white", mew=0.4)]
    ax.legend(hs, ["1", "2", "3", "4", "5", "Held-out"], title="Outer group", loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=6, handletextpad=0.1,
              columnspacing=0.6, alignment="left", title_fontproperties={"size": FS})
    scalebar(ax, 0.9e6, 3.0e6)
    ax = panel(fig, 2, "Eligible reports by year", ml=13)
    nat_ = ac[ac.population == "National"].set_index("year"); tg_ = ac[ac.population == "Eight targets"].set_index("year"); yrs = nat_.index.values
    rc = [C["greenL"] if y <= 2022 else (C["greenM"] if y == 2023 else C["green"]) for y in yrs]
    ax.bar(yrs, nat_.reports / 1000, color=rc, width=0.72, edgecolor="white", linewidth=0.5, zorder=2)
    ax.bar(yrs, tg_.reports / 1000, bottom=nat_.reports / 1000, color=C["red"], width=0.72, edgecolor="white", linewidth=0.5, zorder=2)
    years(ax); ax.set_ylim(0, 8); ax.set_yticks([0, 2, 4, 6, 8]); ax.set_ylabel("Reports (×1,000)"); ax.set_xlabel("Year")
    ax.legend([Rectangle((0, 0), 1, 1, fc=c) for c in (C["greenL"], C["greenM"], C["green"], C["red"])], ["Fit (national)", "Calibration", "Test", "Held-out"],
              loc="upper left", ncol=2, handlelength=1.0, columnspacing=0.9)
    ax = panel(fig, 3, "Reports per national airport", ml=13)
    rr = coords.loc[~coords.target, "reports"].values; edges = 2.0 ** np.arange(0, 12); cnt, _ = np.histogram(rr, bins=edges)
    ax.bar(edges[:-1], cnt, width=np.diff(edges), align="edge", color=C["navy"], edgecolor="white", linewidth=0.6, zorder=2)
    hv = coords.loc[coords.target, "reports"].values; top = cnt.max() * 1.18
    ax.plot(hv, np.full(len(hv), top * 0.93), ls="", marker="v", ms=5.5, mfc=C["red"], mec="white", mew=0.4, zorder=3)
    ax.text(hv.min() / 1.25, top * 0.93, "Held-out", color=C["redT"], ha="right", va="center")
    ax.set_xscale("log"); ax.set_xlim(0.85, 2400); ax.set_xticks([1, 10, 100, 1000]); ax.set_xticklabels(["1", "10", "100", "1,000"]); ax.minorticks_off()
    ax.set_ylim(0, top); ax.set_ylabel("National airports"); ax.set_xlabel("Eligible reports per airport")
    return fig, cnt

# ============ Figure 2
def F2():
    fig = newfig()
    ax = panel(fig, 0, "Calibration by report volume", ml=13)
    for ev, col, mk, lab in [("geographic", C["navy"], "o", "Geographic"), ("temporal_test", C["green"], "s", "Temporal")]:
        d = f2v[f2v.evaluation == ev].reset_index(drop=True); xx = 100 * d.predicted; yy = 100 * d.observed
        ax.errorbar(xx, yy, yerr=[100 * (d.observed - d.observed_low), 100 * (d.observed_high - d.observed)], fmt="none", ecolor=col, elinewidth=0.9, zorder=2)
        ax.plot(xx, yy, color=col, lw=1.3, zorder=2.5)
        ax.scatter(xx, yy, s=34, marker=mk, c=col, edgecolors=C["ink"], linewidths=0.5, zorder=3, label=lab)
    gA = f2v[f2v.evaluation == "geographic"].reset_index(drop=True)
    ax.text(100 * gA.predicted[0] - 1.6, 100 * gA.observed[0], "1–2 reports", ha="right", va="center", color=C["navyT"])
    ax.plot([0, 30], [0, 30], color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.set_xlim(0, 30); ax.set_ylim(0, 38); ax.set_xticks([0, 10, 20, 30]); ax.set_yticks([0, 10, 20, 30])
    ax.set_xlabel("Predicted damage proportion (%)"); ax.set_ylabel("Observed damage proportion (%)"); ax.legend(loc="lower right")
    ax = panel(fig, 1, "M? share of damage reports", ml=13)
    ax.axvspan(2014.4, 2017, color="#EEF2F2", lw=0, zorder=0)
    ax.fill_between(f2p.year, f2p.national_Mq_share_pct, f2p.target_Mq_share_pct, color=C["red"], alpha=0.12, lw=0, zorder=1)
    ax.plot(f2p.year, f2p.national_Mq_share_pct, color=C["navy"], marker="o", ms=5, mfc=C["navy"], mec=C["ink"], mew=0.5, zorder=3)
    ax.plot(f2p.year, f2p.target_Mq_share_pct, color=C["red"], marker="o", ms=5, mfc=C["red"], mec=C["ink"], mew=0.5, zorder=3)
    ax.text(2025.5, 103, "Held-out", color=C["redT"], ha="right", va="bottom"); ax.text(2025.5, 74, "National", color=C["navyT"], ha="right", va="top")
    years(ax); ax.set_ylim(0, 112); ax.set_yticks([0, 25, 50, 75, 100]); ax.set_xlabel("Year"); ax.set_ylabel("M? among damage reports (%)")
    ax = panel(fig, 2, "National damage by extent", ml=13)
    yr = f2p.year.values; doc = f2p.national_documented_per100.values; und = f2p.national_undetermined_per100.values
    ax.fill_between(yr, 0, doc, color=C["cyan"], lw=0, zorder=2); ax.fill_between(yr, doc, doc + und, color=C["salmon"], lw=0, zorder=2)
    ax.plot(yr, doc, color="white", lw=0.8, zorder=3); ax.plot(yr, doc + und, color=C["salmonT"], lw=1.0, zorder=3)
    ax.text(2016.4, 0.75, "Documented", ha="center", va="center", zorder=4); ax.text(2020.5, 4.3, "Undetermined (M?)", ha="center", va="center", zorder=4)
    years(ax); ax.set_ylim(0, 9); ax.set_yticks([0, 3, 6, 9]); ax.set_xlabel("Year"); ax.set_ylabel("Damage per 100 reports")
    ax = panel(fig, 3, "M? coding models", ml=13)
    mods = ["calibrated_EB", "uncalibrated_EB", "constant_national_2023"]; xl = ["Calibrated EB", "Uncalibrated EB", "2023 constant"]
    x = np.arange(3); w = 0.36
    a_ = [cmb[(cmb.model == m) & (cmb.population == "national_test")].brier.iloc[0] for m in mods]
    b_ = [cmb[(cmb.model == m) & (cmb.population == "target_damaged")].brier.iloc[0] for m in mods]
    ax.bar(x - w / 2, a_, w, color=C["navy"], zorder=2, label="National test"); ax.bar(x + w / 2, b_, w, color=C["red"], zorder=2, label="Held-out")
    ax.set_xticks(x); ax.set_xticklabels(xl); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 2.6)
    ax.set_ylim(0, 0.3); ax.set_yticks([0, 0.1, 0.2, 0.3]); ax.set_yticklabels(["0", "0.1", "0.2", "0.3"]); ax.set_ylabel("Brier loss"); ax.legend(loc="upper right", ncol=2)
    return fig

# ============ Figure 3
def F3():
    fig = newfig()
    ax = panel(fig, 0, "Pooled damage by extent", ml=13)
    pu = ext[ext.airport == "Pooled"].set_index("subtype"); u, dc = pu.loc["undetermined"], pu.loc["documented"]; w = 0.6
    ax.bar(0, dc.expected, w, color=C["cyanL"], zorder=2); ax.bar(0, u.expected, w, bottom=dc.expected, color=C["salmonL"], zorder=2)
    ax.bar(1, dc.observed, w, color=C["cyan"], zorder=2); ax.bar(1, u.observed, w, bottom=dc.observed, color=C["salmon"], zorder=2)
    for xx, dv, uv, f in [(0, dc.expected, u.expected, "{:.1f}"), (1, dc.observed, u.observed, "{:.0f}")]:
        ax.text(xx, dv / 2, f.format(dv), ha="center", va="center", zorder=3); ax.text(xx, dv + uv / 2, f.format(uv), ha="center", va="center", zorder=3)
        ax.text(xx, dv + uv + 6, f.format(dv + uv), ha="center", va="bottom", fontweight="bold", zorder=3)
    ax.text(1.45, dc.observed + u.observed / 2, f"M?\nO/E {u.ratio:.2f} ({u.point_low:.2f}–{u.point_high:.2f})", ha="left", va="center", color=C["salmonT"], linespacing=1.2)
    ax.text(1.45, dc.observed / 2 + 8, f"Documented\nO/E {dc.ratio:.2f} ({dc.point_low:.2f}–{dc.point_high:.2f})", ha="left", va="center", color=C["cyanT"], linespacing=1.2)
    ax.set_xlim(-0.55, 3.3); ax.set_xticks([0, 1]); ax.set_xticklabels(["Expected", "Observed"]); ax.tick_params(axis="x", length=0)
    ax.set_ylim(0, 350); ax.set_yticks([0, 100, 200, 300]); ax.set_ylabel("Damage reports (eight airports)")
    ax = panel(fig, 1, "Subtype O/E by airport", ml=13)
    rows = ORDER8 + ["Pooled"]; xs = list(range(8)) + [8.5]
    for xx, a in zip(xs, rows):
        d = ext[ext.airport == a].set_index("subtype")
        for r, col, dx in [(d.loc["undetermined"], C["salmon"], -0.2), (d.loc["documented"], C["cyan"], 0.2)]:
            lo, hi = (r.point_low, r.point_high) if a == "Pooled" else (r.sim_low, r.sim_high)
            ax.bar(xx + dx, r.ratio, 0.38, color=col, zorder=2)
            ax.errorbar(xx + dx, r.ratio, yerr=[[r.ratio - lo], [hi - r.ratio]], fmt="none", ecolor=C["ink"], elinewidth=0.7, capsize=1.3, capthick=0.7, zorder=3)
    ax.axhline(1, color=C["ink"], lw=0.8, ls=(0, (3, 2)), zorder=2.5)
    ax.set_xticks(xs); ax.set_xticklabels(rows); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 9.1)
    ax.set_ylim(0, 3.0); ax.set_yticks([0, 1, 2, 3]); ax.set_ylabel("Subtype O/E")
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["salmon"]), Rectangle((0, 0), 1, 1, fc=C["cyan"])], ["M?", "Documented"], loc="upper left", ncol=2, handlelength=1.0)
    ax = panel(fig, 2, "Observed vs expected counts", ml=13)
    e8 = ext[ext.airport != "Pooled"]
    for sub, col, lab in [("undetermined", C["salmon"], "M?"), ("documented", C["cyan"], "Documented")]:
        d = e8[e8.subtype == sub]; ax.scatter(d.expected, d.observed, s=38, c=col, edgecolors=C["ink"], linewidths=0.5, zorder=3, label=lab)
    offC = {"JFK": (-6, 0, "right", "center"), "DEN": (-3, 5, "right", "bottom"), "BOS": (-6, 0, "right", "center"), "MSP": (-6, 1, "right", "bottom")}
    for _, r in e8[(e8.subtype == "undetermined") & (e8.count_difference.abs() >= 5)].iterrows():
        dx, dy, ha, va = offC[r.airport]; ax.annotate(r.airport, (r.expected, r.observed), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=C["salmonT"])
    ax.plot([0, 50], [0, 50], color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.set_xlim(0, 50); ax.set_ylim(0, 65); ax.set_xticks([0, 10, 20, 30, 40, 50]); ax.set_yticks([0, 20, 40, 60])
    ax.set_xlabel("Expected damage reports"); ax.set_ylabel("Observed damage reports"); ax.legend(loc="upper left")
    ax = panel(fig, 3, "Held-out damage by year", ml=13)
    tg_ = ac[ac.population == "Eight targets"].set_index("year"); yr = tg_.index.values
    ax.fill_between(yr, 0, tg_.documented, color=C["cyan"], lw=0, zorder=2); ax.fill_between(yr, tg_.documented, tg_.damage, color=C["salmon"], lw=0, zorder=2)
    ax.plot(yr, tg_.documented, color="white", lw=0.8, zorder=3); ax.plot(yr, tg_.damage, color=C["salmonT"], lw=1.0, zorder=3)
    years(ax); ax.set_ylim(0, 50); ax.set_yticks([0, 10, 20, 30, 40, 50]); ax.set_xlabel("Year"); ax.set_ylabel("Damage reports (eight airports)")
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["salmon"]), Rectangle((0, 0), 1, 1, fc=C["cyan"])], ["M?", "Documented"], loc="upper left", ncol=2, handlelength=1.0)
    return fig

# ============ Figure 4
def F4():
    fig = newfig()
    ax = mapax(fig, 0, "National O/E, airports with E ≥ 5")
    small = g[g.E < 5]; big = g[g.E >= 5].sort_values("E", ascending=False); fl = g[g.conditional_flag_998]
    ax.scatter(small.albers_x_m, small.albers_y_m, s=0.8, c="#B0B0B0", linewidths=0, zorder=2)
    ax.scatter(big.albers_x_m, big.albers_y_m, s=2.5 + 0.95 * big.E, c=np.log(big.OE.clip(lower=0.25)), cmap=DIV, norm=DNORM, edgecolors=C["ink"], linewidths=0.4, zorder=3)
    ax.scatter(fl.albers_x_m, fl.albers_y_m, s=2.5 + 0.95 * fl.E, facecolors="none", edgecolors="black", linewidths=1.2, zorder=4)
    off = {"KMCO": (4, 2, "left", "bottom"), "KPIE": (-4, -1, "right", "top"), "KSEA": (4, -1, "left", "center"), "KSLC": (4, 0, "left", "center"), "KMEM": (4, 0, "left", "center")}
    for _, r in fl.iterrows():
        dx, dy, ha, va = off[r.airport]; ax.annotate(r.airport[1:], (r.albers_x_m, r.albers_y_m), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontweight="bold", zorder=6, path_effects=HALO)
    cax = ax.inset_axes([0.04, 0.07, 0.30, 0.032]); cb = fig.colorbar(mpl.cm.ScalarMappable(cmap=DIV, norm=DNORM), cax=cax, orientation="horizontal")
    cb.set_ticks(np.log([0.25, 0.5, 1, 2, 4])); cb.set_ticklabels(["0.25", "0.5", "1", "2", "4"]); cb.outline.set_linewidth(0.4)
    cb.ax.tick_params(length=1.5, width=0.4, pad=1); cb.set_label("O/E", labelpad=3); cb.ax.xaxis.set_label_position("top")
    scalebar(ax, 0.9e6, 3.0e6)
    ax = panel(fig, 1, "Funnel plot", ml=13)
    Eg = np.geomspace(4.5, 110, 200); ax.plot(Eg, 1 + 3.09 / np.sqrt(Eg), color=C["mid"], lw=0.8, ls=(0, (3, 2)), zorder=1)
    El = Eg[1 - 3.09 / np.sqrt(Eg) >= 0]; ax.plot(El, 1 - 3.09 / np.sqrt(El), color=C["mid"], lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.axhline(1, color=C["ink"], lw=0.8, zorder=1)
    ax.scatter(big.E, big.OE, s=24, c=np.log(big.OE.clip(lower=0.25)), cmap=DIV, norm=DNORM, edgecolors=C["ink"], linewidths=0.4, zorder=3)
    ax.scatter(fl.E, fl.OE, s=30, c=np.log(fl.OE.clip(lower=0.25)), cmap=DIV, norm=DNORM, edgecolors="black", linewidths=1.2, zorder=4)
    offB = {"KMCO": (3, 1, "left", "bottom"), "KPIE": (0, 4, "center", "bottom"), "KSEA": (3, 1, "left", "bottom"), "KSLC": (3, 1, "left", "bottom"), "KMEM": (3, -1, "left", "top")}
    for _, r in fl.iterrows():
        dx, dy, ha, va = offB[r.airport]; ax.annotate(r.airport[1:], (r.E, r.OE), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontweight="bold", zorder=5)
    ax.set_xscale("log"); ax.set_xlim(4.5, 110); ax.set_xticks([5, 10, 20, 50, 100]); ax.set_xticklabels(["5", "10", "20", "50", "100"]); ax.minorticks_off()
    ax.set_ylim(0, 2.5); ax.set_yticks([0, 0.5, 1, 1.5, 2, 2.5]); ax.set_xlabel("Expected damage, E"); ax.set_ylabel("O/E")
    ax = panel(fig, 2, "Held-out control ranges", ml=13)
    rr = rng.copy(); rr["code"] = rr.airport.str[1:]; rr = rr.set_index("code").loc[ORDER8]
    for i, (_, r) in enumerate(rr.iterrows()):
        ax.bar(i, (r.width_upper_count_998 - r.width_lower_count_998) / r.E, 0.62, bottom=r.width_lower_count_998 / r.E, color=C["redL"], zorder=2)
        ax.bar(i, (r.upper_count_998 - r.lower_count_998) / r.E, 0.30, bottom=r.lower_count_998 / r.E, color=C["red"], zorder=3)
    ax.scatter(range(8), rr.OE, s=30, facecolors="white", edgecolors="black", linewidths=0.9, zorder=4)
    ax.axhline(1, color=C["ink"], lw=0.8, ls=(0, (3, 2)), zorder=2.5)
    ax.set_xticks(range(8)); ax.set_xticklabels(ORDER8); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 7.6)
    ax.set_ylim(0, 2.6); ax.set_yticks([0, 1, 2]); ax.set_ylabel("O/E")
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["red"]), Rectangle((0, 0), 1, 1, fc=C["redL"]), Line2D([], [], ls="", marker="o", ms=5, mfc="white", mec="black", mew=0.9)],
              ["Exact 99.8%", "Widened by φ", "Observed"], loc="upper center", ncol=3, handlelength=1.0, columnspacing=1.0)
    ax = panel(fig, 3, "Flags under widened limits", ml=13)
    f998 = fw[fw.label.astype(str) == "998"].groupby(["model", "estimation_set"]).flag.sum().unstack(); exact = natall.groupby("model").flag_998.sum()
    order = ["ordinary_EB", "glmm_EB", "glmm_EBL", "hgb_EB", "hgb_EBL"]
    vals = {m: [exact[m], f998.loc[m, "all"], f998.loc[m, "expected_ge5"], f998.loc[m, "reports_ge100"]] for m in order}
    ax.bar(range(4), vals["glmm_EBL"], 0.55, color=C["navy"], zorder=2)
    for k in range(4):
        ov = [vals[m][k] for m in order if m != "glmm_EBL"]; jit = np.array([-0.12, -0.04, 0.04, 0.12])
        ax.scatter(k + 0.42 + jit, ov, s=16, c=C["light"], edgecolors=C["ink"], linewidths=0.4, zorder=3)
        ax.text(k, vals["glmm_EBL"][k] + 0.15, str(int(vals["glmm_EBL"][k])), ha="center", va="bottom", fontweight="bold", zorder=3)
    ax.set_xticks(range(4)); ax.set_xticklabels(["None", "All", "E ≥ 5", "n ≥ 100"]); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.55, 3.75)
    ax.set_ylim(0, 6.2); ax.set_yticks(range(0, 7, 2)); ax.set_ylabel("Airports outside 99.8% limits"); ax.set_xlabel("φ estimated from")
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["navy"]), Line2D([], [], ls="", marker="o", ms=4.5, mfc=C["light"], mec=C["ink"], mew=0.4)], ["H-EBL", "Other references"], loc="upper right")
    return fig, vals

# ============ Figure 5
def F5():
    fig = newfig(); cm = cmpd.set_index("airport")
    ax = panel(fig, 0, "Absolute and relative O/E", ml=13)
    xs = list(range(8))
    for i, a in enumerate(ORDER8):
        r = cm.loc[a]
        for v, lo, hi, col, dx in [(r.absolute, r.absolute_sim_low, r.absolute_sim_high, C["navy"], -0.2), (r.relative, r.relative_sim_low, r.relative_sim_high, C["red"], 0.2)]:
            ax.bar(i + dx, v - 1, 0.38, bottom=1, color=col, zorder=2)
            ax.errorbar(i + dx, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=C["ink"], elinewidth=0.7, capsize=1.3, capthick=0.7, zorder=3)
        if r.relative_sim_low > 1: ax.text(i + 0.2, r.relative_sim_high * 1.05, "*", ha="center", va="bottom", fontsize=11, fontweight="bold", color=C["redT"])
    ax.bar(8.6, pool.OE - 1, 0.38, bottom=1, color=C["mid"], zorder=2)
    ax.errorbar(8.6, pool.OE, yerr=[[pool.OE - pool.low], [pool.high - pool.OE]], fmt="none", ecolor=C["ink"], elinewidth=0.7, capsize=1.3, capthick=0.7, zorder=3)
    ax.axhline(1, color=C["ink"], lw=0.8, zorder=2.5)
    ax.set_yscale("log"); ax.set_ylim(0.3, 3.6); ax.set_yticks([0.5, 1, 2]); ax.set_yticklabels(["0.5", "1", "2"]); ax.minorticks_off()
    ax.set_xticks(xs + [8.6]); ax.set_xticklabels(ORDER8 + ["Pooled"]); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 9.2); ax.set_ylabel("O/E")
    ax.legend([Rectangle((0, 0), 1, 1, fc=C["navy"]), Rectangle((0, 0), 1, 1, fc=C["red"])], ["Absolute", "Relative to pool"], loc="upper left", ncol=2, handlelength=1.0)
    ax = panel(fig, 1, "Leave-one-year-out O/E", ml=13)
    for i, a in enumerate(ORDER8):
        d = loo[loo.airport == a].sort_values("oe"); k = len(d); xx = i + np.linspace(-0.26, 0.26, k)
        ax.scatter(xx, d.oe, s=16, c=C["navyL"], edgecolors=C["navy"], linewidths=0.5, zorder=2)
        ax.scatter(i, cm.loc[a, "absolute"], s=34, marker="D", c=C["ink"], edgecolors="white", linewidths=0.5, zorder=3)
    ax.axhline(1, color=C["ink"], lw=0.8, ls=(0, (3, 2)), zorder=1)
    ax.set_xticks(range(8)); ax.set_xticklabels(ORDER8); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 7.6)
    ax.set_ylim(0.6, 1.75); ax.set_yticks([0.6, 0.8, 1.0, 1.2, 1.4, 1.6]); ax.set_ylabel("O/E")
    ax.legend([Line2D([], [], ls="", marker="o", ms=4.5, mfc=C["navyL"], mec=C["navy"], mew=0.5), Line2D([], [], ls="", marker="D", ms=5, mfc=C["ink"], mec="white")],
              ["One year omitted", "All years"], loc="upper right", ncol=2, columnspacing=0.8)
    ax = panel(fig, 2, "Interval width by procedure", ml=13)
    scopes = ["development_only", "fixed_iid_year", "fixed_block2", "joint_iid_year", "joint_block2"]
    slab = ["Refit\nonly", "Fixed,\nyears", "Fixed,\nblocks", "Joint,\nyears", "Joint,\nblocks"]
    li = lai[lai.measure == "oe"].copy(); li["width"] = li.high - li.low
    data = [li[li.scope == s].width.values for s in scopes]
    bp = ax.boxplot(data, positions=range(5), widths=0.52, patch_artist=True, showfliers=False, whis=(0, 100),
                    medianprops=dict(color=C["ink"], lw=1.3), whiskerprops=dict(color=C["ink"], lw=0.8), capprops=dict(color=C["ink"], lw=0.8),
                    boxprops=dict(edgecolor=C["ink"], lw=0.8))
    for k, b in enumerate(bp["boxes"]): b.set_facecolor(C["navyL"] if scopes[k] == "joint_iid_year" else "#EDEDED")
    rng_ = np.random.default_rng(7)
    for k, dd in enumerate(data):
        ax.scatter(k + rng_.uniform(-0.13, 0.13, len(dd)), dd, s=14, c=C["navy"] if scopes[k] == "joint_iid_year" else C["mid"], edgecolors="white", linewidths=0.4, zorder=3)
    ax.set_xticks(range(5)); ax.set_xticklabels(slab); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 4.6)
    ax.set_ylim(0, 1.0); ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_ylabel("95% interval width (O/E)")
    ax = panel(fig, 3, "Observed vs expected damage", ml=13)
    ax.plot([10, 68], [10, 68], color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.scatter(cm.expected, cm.observed, s=20 + 0.09 * cm.n, c=np.log(cm.absolute), cmap=DIV, norm=DNORM, edgecolors=C["ink"], linewidths=0.6, zorder=3)
    offD = {"DEN": (9, 0, "left", "center"), "JFK": (-8, 0, "right", "center"), "MIA": (0, -7, "center", "top"), "MSP": (-6, 3, "right", "bottom"),
            "BOS": (-8, 0, "right", "center"), "SFO": (7, 0, "left", "center"), "SAT": (-7, 0, "right", "center"), "STL": (-7, 1, "right", "bottom")}
    for a, r in cm.iterrows():
        dx, dy, ha, va = offD[a]; ax.annotate(a, (r.expected, r.observed), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, zorder=4)
    ax.set_xlim(10, 68); ax.set_ylim(10, 72); ax.set_xticks([20, 40, 60]); ax.set_yticks([20, 40, 60])
    ax.set_xlabel("Expected damage reports"); ax.set_ylabel("Observed damage reports")
    return fig

# ============ Figure 6
def F6():
    fig = newfig()
    ax = panel(fig, 0, "Paired airport O/E", ml=13, grid=None)
    bx = pp.ordinary_EB; by = pp.glmm_EBL; sw = pp[pp.different_top_membership]; lim = (0.15, 2.4)
    ax.plot(lim, lim, color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    ax.scatter(bx, by, s=14, c=C["navy"], edgecolors="white", linewidths=0.3, alpha=0.85, zorder=2)
    ax.scatter(sw.ordinary_EB, sw.glmm_EBL, s=22, marker="s", facecolors="none", edgecolors=C["red"], linewidths=0.9, zorder=3)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(*lim); ax.set_ylim(*lim); ax.minorticks_off()
    ax.set_xticks([0.2, 0.5, 1, 2]); ax.set_xticklabels(["0.2", "0.5", "1", "2"]); ax.set_yticks([0.2, 0.5, 1, 2]); ax.set_yticklabels(["0.2", "0.5", "1", "2"])
    ax.set_xlabel("O/E, ordinary logistic EB"); ax.set_ylabel("O/E, hierarchical EBL")
    rho = pset.loc[pset.label == "O-EB / H-EBL", "spearman"].iloc[0]; ax.text(0.04, 0.95, f"Spearman ρ = {rho:.4f}", transform=ax.transAxes, ha="left", va="top")
    ins = ax.inset_axes([0.55, 0.07, 0.42, 0.42]); X0, X1, Y0, Y1 = 1.40, 1.69, 1.455, 1.522
    m = (bx.between(X0, X1)) & (by.between(Y0, Y1))
    ins.scatter(bx[m], by[m], s=12, c=C["navy"], edgecolors="white", linewidths=0.3, zorder=2)
    ins.scatter(sw.ordinary_EB, sw.glmm_EBL, s=26, marker="s", facecolors="none", edgecolors=C["red"], linewidths=0.9, zorder=3)
    kk = int(pset.loc[pset.label == "O-EB / H-EBL", "top_a"].iloc[0]); sx = np.sort(bx.values)[::-1]; sy = np.sort(by.values)[::-1]
    ins.axvline((sx[kk - 1] + sx[kk]) / 2, color=C["mid"], lw=0.6, ls=(0, (1, 1.2))); ins.axhline((sy[kk - 1] + sy[kk]) / 2, color=C["mid"], lw=0.6, ls=(0, (1, 1.2)))
    ins.set_xlim(X0, X1); ins.set_ylim(Y0, Y1); ins.set_xticks([]); ins.set_yticks([])
    for s_ in ins.spines.values(): s_.set_visible(True); s_.set_linewidth(0.6)
    offs = {"KCMA": (-3, 2, "right", "bottom"), "KIAD": (4, -5, "left", "top"), "KJQF": (4, 3, "left", "bottom"), "KMCO": (0, 3, "center", "bottom"), "KPHF": (6, 2, "left", "bottom"), "KSGR": (-3, -2, "right", "top")}
    for _, r in sw.iterrows():
        dx, dy, ha, va = offs[r.airport]; ins.annotate(r.airport[1:], (r.ordinary_EB, r.glmm_EBL), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=C["redT"], zorder=4, path_effects=HALO)
    from mpl_toolkits.axes_grid1.inset_locator import mark_inset
    mark_inset(ax, ins, loc1=2, loc2=4, fc="none", ec=C["mid"], lw=0.5)
    ax = panel(fig, 1, "Set overlap", ml=22, grid="x")
    ps = pset.sort_values(["top_jaccard", "flag_jaccard"], ascending=True).reset_index(drop=True); yy = np.arange(len(ps))
    ax.barh(yy + 0.19, ps.top_jaccard, 0.36, color=C["navy"], zorder=2, label="Highest decile")
    ax.barh(yy - 0.19, ps.flag_jaccard, 0.36, color=C["salmon"], zorder=2, label="99.8% flags")
    ax.set_yticks(yy); ax.set_yticklabels(ps.label.str.replace(" / ", "/")); ax.tick_params(axis="y", length=0); ax.set_ylim(-0.6, len(ps) - 0.4)
    ax.set_xlim(0, 1.0); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0]); ax.set_xticklabels(["0", "0.25", "0.5", "0.75", "1"]); ax.set_xlabel("Jaccard index (144 airports)")
    ax.legend(loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, handlelength=1.0, columnspacing=0.9)
    ax = panel(fig, 2, "Brier loss by specification", ml=13)
    blocks = ["E", "EL", "EB", "EBL"]
    for ev, col in [("Geographic", C["navy"]), ("Temporal", C["green"])]:
        for fam, ls, mk in [("Hierarchical", "-", "o"), ("Boosting", (0, (3, 1.5)), "s")]:
            d = npf[(npf.Evaluation == ev) & (npf.Family == fam)].set_index("Block").loc[blocks]
            ax.plot(range(4), d.Brier, color=col, ls=ls, lw=1.4, marker=mk, ms=4.5, mfc=col, mec=C["ink"], mew=0.4)
        ax.text(3.12, npf[(npf.Evaluation == ev) & (npf.Block == "EBL")].Brier.mean(), ev, color={"Geographic": C["navyT"], "Temporal": C["greenT"]}[ev], ha="left", va="center")
    ax.set_xticks(range(4)); ax.set_xticklabels(["Ev", "EL", "EB", "EBL"]); ax.set_xlim(-0.3, 3.95); ax.set_xlabel("Information specification")
    ax.set_ylim(0.043, 0.061); ax.set_yticks([0.045, 0.050, 0.055, 0.060]); ax.set_ylabel("Brier loss")
    ax.legend([Line2D([], [], color=C["mid"], lw=1.4, marker="o", ms=4, mec=C["ink"], mew=0.4), Line2D([], [], color=C["mid"], lw=1.4, ls=(0, (3, 1.5)), marker="s", ms=4, mec=C["ink"], mew=0.4)],
              ["Hierarchical", "Boosting"], loc="upper right", handlelength=2.2)
    x0, y0 = cellxy(3); head(fig, 3, "Airports flagged by reference", 22)
    refs = ["glmm_EBL", "glmm_EB", "ordinary_EB", "hgb_EB", "hgb_EBL"]; rlab = [REFLAB[r] for r in refs]
    flm = natall[natall.flag_998].pivot_table(index="airport", columns="model", values="flag_998", aggfunc="first").reindex(columns=refs).fillna(False).astype(bool)
    flm = flm.assign(_n=flm.sum(axis=1)).sort_values(["_n"], ascending=False, kind="stable"); cnt = flm.pop("_n")
    aps = [a[1:] for a in flm.index]; nA = len(aps)
    axT = mmax(fig, x0 + 22, y0 + 8.0, GW - 24.5, 16.5); axT.grid(axis="y", color=C["grid"], lw=0.6)
    axT.bar(range(nA), cnt.values, 0.55, color=C["navy"], zorder=2); axT.set_xlim(-0.6, nA - 0.4); axT.set_xticks([])
    axT.set_ylim(0, 5.5); axT.set_yticks([0, 5]); axT.set_ylabel("References", labelpad=2)
    axB = mmax(fig, x0 + 22, y0 + 27.0, GW - 24.5, 27.0)
    for j in range(nA):
        col_ = flm.iloc[j].values; ys_ = np.where(col_)[0]
        axB.scatter(np.full(5, j), range(5), s=34, c=[C["red"] if f else "#E3E3E3" for f in col_], edgecolors=[C["ink"] if f else "#E3E3E3" for f in col_], linewidths=0.4, zorder=3)
        if len(ys_) > 1: axB.plot([j, j], [ys_.min(), ys_.max()], color=C["ink"], lw=1.0, zorder=2)
    axB.set_xlim(-0.6, nA - 0.4); axB.set_ylim(4.6, -0.6); axB.set_yticks(range(5)); axB.set_yticklabels(rlab); axB.set_xticks(range(nA)); axB.set_xticklabels(aps)
    axB.tick_params(length=0); [s_.set_visible(False) for s_ in axB.spines.values()]
    return fig, flm, cnt

# ============ Figure 7
def F7():
    fig = newfig(); cm = cmpd.set_index("airport"); r = cm.loc["JFK"]
    ax = freecell(fig, 0, "Review workflow"); Wd, Hd = GW - 2, GH - 10
    ax.set_xlim(0, Wd); ax.set_ylim(Hd, 0); ax.set_axis_off()
    bw_ = 37.5; xL, xR = 0.5, Wd - 0.5 - bw_; hb = 11.5; ys = [2.0, 18.0, 34.0]
    for yb, lines in zip(ys, [["1–2  Define and inspect", "labels, M? extent"], ["3–4  Assess and compare", "calibration, intervals"], ["5  Check changes", "extent, period, reference"]]):
        box(ax, xL, yb, bw_, hb, lines, "#F2F2F2", C["ink"])
    for k in range(2): arr(ax, xL + bw_ / 2, ys[k] + hb, xL + bw_ / 2, ys[k + 1])
    for yb, lines, fc, ec in zip(ys, [["Path A  Hazard", "consistent elevation"], ["Path B  Documentation", "extent unresolved"], ["Path C  Monitoring", "interval includes 1"]],
                                 [C["redXL"], C["salmonL"], C["navyXL"]], [C["red"], C["salmonT"], C["navy"]]):
        box(ax, xR, yb, bw_, hb, lines, fc, ec)
    xb = (xL + bw_ + xR) / 2
    ln(ax, [xL + bw_, xb], [ys[2] + hb / 2] * 2); ln(ax, [xb, xb], [ys[0] + hb / 2, ys[2] + hb / 2])
    for yb in ys: arr(ax, xb, yb + hb / 2, xR, yb + hb / 2)
    ax.text((xL + bw_ + xb) / 2, (ys[0] + ys[2] + hb) / 2, "6  Choose follow-up", rotation=90, ha="center", va="center", fontweight="bold")
    ax.text(xR + bw_ / 2, ys[2] + hb + 4.0, "paths may overlap", ha="center", va="center", color=C["mid"])
    ax = panel(fig, 1, "JFK O/E", ml=13)
    for xx, v, lo, hi, col, txt in [(0, r.absolute, r.absolute_sim_low, r.absolute_sim_high, C["navy"], f"{r.absolute:.2f}\n({r.absolute_sim_low:.2f}–{r.absolute_sim_high:.2f})"),
                                    (1, r.relative, r.relative_sim_low, r.relative_sim_high, C["red"], f"{r.relative:.2f}\n({r.relative_sim_low:.4f}–{r.relative_sim_high:.4f})")]:
        ax.bar(xx, v - 1, 0.5, bottom=1, color=col, zorder=2)
        ax.errorbar(xx, v, yerr=[[v - lo], [hi - v]], fmt="none", ecolor=C["ink"], elinewidth=0.8, capsize=2, capthick=0.8, zorder=3)
        ax.text(xx, hi * 1.04, txt, ha="center", va="bottom", linespacing=1.15)
    ax.axhline(1, color=C["ink"], lw=0.8, zorder=2.5)
    ax.set_yscale("log"); ax.set_ylim(0.8, 3.0); ax.set_yticks([1, 1.5, 2, 2.5]); ax.set_yticklabels(["1", "1.5", "2", "2.5"]); ax.minorticks_off()
    ax.set_xticks([0, 1]); ax.set_xticklabels(["National reference", "Eight-airport pool"]); ax.tick_params(axis="x", length=0); ax.set_xlim(-0.6, 1.6)
    ax.set_ylabel("O/E")
    j = lap[lap.airport == "JFK"].sort_values("year")
    ax = panel(fig, 2, "JFK damage by year", ml=13)
    ax.bar(j.year, j.damage, 0.68, color=C["redL"], zorder=2, label="Observed")
    ax.plot(j.year, j.E, color=C["navy"], lw=1.4, marker="o", ms=4.5, mfc=C["navy"], mec=C["ink"], mew=0.4, zorder=3, label="Expected")
    years(ax); ax.set_ylim(0, 13); ax.set_yticks([0, 4, 8, 12]); ax.set_xlabel("Year"); ax.set_ylabel("Damage reports"); ax.legend(loc="upper left", ncol=2)
    ax = panel(fig, 3, "JFK cumulative excess", ml=13)
    cum = np.cumsum(j.damage.values - j.E.values)
    ax.fill_between(j.year, 0, cum, color=C["red"], alpha=0.18, lw=0, zorder=1)
    ax.plot(j.year, cum, color=C["red"], lw=1.6, marker="o", ms=4.5, mfc=C["red"], mec=C["ink"], mew=0.4, zorder=3)
    ax.axhline(0, color=C["ink"], lw=0.8, zorder=2)
    ax.text(2025.0, cum[-1] + 1.0, f"+{cum[-1]:.1f}", ha="center", va="bottom", color=C["redT"], fontweight="bold")
    years(ax); ax.set_ylim(-3, 24); ax.set_yticks([0, 5, 10, 15, 20]); ax.set_xlabel("Year"); ax.set_ylabel("Cumulative O − E")
    return fig, cum
