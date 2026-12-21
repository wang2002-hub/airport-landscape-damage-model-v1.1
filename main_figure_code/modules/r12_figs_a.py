
exec(open(f"{os.environ['CS_WORKDIR']}/.cache/r11_common.py").read(), globals())
S = f"{W}/.cache/fr/components/supplement_figures/inputs_period"; Pd = f"{W}/.cache/psd/pkg/sd_period"; R = f"{W}/.cache/prr"
ac = pd.read_csv(f"{Pd}/annual_composition.csv")
cmb = pd.read_csv(f"{Pd}/coding_model_benchmarks.csv")
loo = pd.read_csv(f"{S}/leave_one_year_out.csv")
lap = pd.read_csv(f"{S}/local_annual_predictions.csv"); lap["E"] = lap.predicted_pct / 100 * lap.reports
lai = pd.read_csv(f"{S}/local_absolute_intervals.csv")
rrc = pd.read_csv(f"{R}/reference_rank_concordance.csv")
npf = pd.read_csv(f"{Pd}/national_performance.csv")
fw = pd.read_csv(f"{S}/national_funnel_width_sensitivity.csv")
natall = pd.read_csv(f"{R}/national_profiles.csv")
P["lavD"] = "#6A6EC6"
YEARS = [2015, 2017, 2019, 2021, 2023, 2025]
REFLAB = {"ordinary_EB": "O-EB", "glmm_EB": "H-EB", "glmm_EBL": "H-EBL", "hgb_EB": "G-EB", "hgb_EBL": "G-EBL"}
def blk(fig, x, y, w, h, ml=10, mr=1, mt=4, mb=8.5):
    return mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb)
def flow_box(ax, x, y, w, h, title, sub=None, accent=None):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=P["mgrey"], lw=0.5, zorder=2))
    if accent: ax.add_patch(Rectangle((x, y), 1.0, h, facecolor=accent, edgecolor="none", zorder=3))
    if sub is None: ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2 - 1.55, title, ha="center", va="center", fontweight="bold", zorder=4)
        ax.text(x + w / 2, y + h / 2 + 1.75, sub, ha="center", va="center", zorder=4)
def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.5, color=P["mgrey"], mutation_scale=5, shrinkA=0, shrinkB=0), zorder=1)
def seg(ax, xs, ys): ax.plot(xs, ys, color=P["mgrey"], lw=0.5, zorder=1, solid_capstyle="butt")
def fmt(n): return f"{int(round(n)):,}"
def yearaxis(ax): ax.set_xlim(2014.4, 2025.6); ax.set_xticks(YEARS); ax.set_xticklabels([str(y) for y in YEARS])
def size_E(E): return 1.5 + 0.9 * np.asarray(E)

# ======================= Fig. 1
def fig1():
    mw = 120; mh = mw * MAP_ASPECT; y2 = 32; H = y2 + mh + 2; fig = mmfig(H)
    axA = mmax(fig, 0, 0, FW, 28); axA.set_xlim(0, FW); axA.set_ylim(28, 0); axA.set_axis_off()
    al, na, tg = design.loc["All eligible (national + targets)"], design.loc["National all"], design.loc["Targets"]
    bw_, x1, x2, x3 = 52, 4, 66, 128
    flow_box(axA, x1, 9.5, bw_, 9, "Eligible reports", f"n = {fmt(al.n)}; O = {fmt(al.damage)}; {fmt(al.airports)} airports")
    flow_box(axA, x2, 1.5, bw_, 9, "National airports", f"n = {fmt(na.n)}; O = {fmt(na.damage)}; {fmt(na.airports)} airports", P["blue"])
    flow_box(axA, x2, 17.5, bw_, 9, "Held-out airports", f"n = {fmt(tg.n)}; O = {fmt(tg.damage)}; {fmt(tg.airports)} airports", P["purple"])
    flow_box(axA, x3, 1.0, bw_, 5.2, "Geographic validation (B)", accent=P["blue"])
    flow_box(axA, x3, 7.8, bw_, 5.2, "Temporal validation (C)", accent=P["lav"])
    flow_box(axA, x3, 19.4, bw_, 5.2, "Frozen temporal reference (C)", accent=P["purple"])
    xm1 = (x1 + bw_ + x2) / 2; xm2 = (x2 + bw_ + x3) / 2
    seg(axA, [x1 + bw_, xm1], [14, 14]); seg(axA, [xm1, xm1], [6, 22]); arrow(axA, xm1, 6, x2, 6); arrow(axA, xm1, 22, x2, 22)
    seg(axA, [x2 + bw_, xm2], [6, 6]); seg(axA, [xm2, xm2], [3.6, 10.4]); arrow(axA, xm2, 3.6, x3, 3.6); arrow(axA, xm2, 10.4, x3, 10.4)
    arrow(axA, x2 + bw_, 22, x3, 22)
    axB = mmax(fig, 0, y2, mw, mh); basemap(axB)
    for k in range(1, 6):
        s_ = g[g.fold == k]
        axB.scatter(s_.albers_x_m, s_.albers_y_m, s=2.6, c=GROUP_BLUES[k], edgecolors=P["mgrey"], linewidths=0.15, zorder=3)
    axB.scatter(tgt.albers_x_m, tgt.albers_y_m, marker="*", s=42, c=P["purple"], edgecolors="white", linewidths=0.4, zorder=5)
    off = {"KBOS": (4, 1, "left", "bottom"), "KJFK": (4, -2, "left", "top"), "KDEN": (4, 0, "left", "center"), "KMIA": (-4, -1, "right", "center"),
           "KMSP": (4, 1, "left", "center"), "KSAT": (4, -2, "left", "top"), "KSFO": (4, 2, "left", "bottom"), "KSTL": (4, 0, "left", "center")}
    for _, r in tgt.iterrows():
        dx, dy, ha, va = off[r.airport_id]
        axB.annotate(r.airport_id[1:], (r.albers_x_m, r.albers_y_m), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, color=P["purple"], zorder=6, path_effects=HALO)
    hs = [Line2D([], [], ls="", marker="o", ms=3.4, mfc=GROUP_BLUES[k], mec=P["mgrey"], mew=0.3) for k in range(1, 6)]
    hs.append(Line2D([], [], ls="", marker="*", ms=6.5, mfc=P["purple"], mec="white", mew=0.4))
    axB.legend(hs, ["1", "2", "3", "4", "5", "Held-out"], title="Outer group", loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=6,
               handletextpad=0.15, columnspacing=0.7, borderaxespad=0.3, alignment="left")
    scalebar(axB, 0.25e6, 0.42e6)
    cx = 126; cw = FW - cx; hC = (mh - 2) / 2
    axC = blk(fig, cx, y2 - 2, cw, hC + 2, ml=10, mb=7.5, mt=5.5)
    nat_ = ac[ac.population == "National"].set_index("year"); tg_ = ac[ac.population == "Eight targets"].set_index("year"); yrs = nat_.index.values
    rc = [P["lavL"] if y <= 2022 else (P["lav"] if y == 2023 else P["lavD"]) for y in yrs]
    axC.bar(yrs, nat_.reports / 1000, color=rc, width=0.74, lw=0, zorder=2)
    axC.bar(yrs, tg_.reports / 1000, bottom=nat_.reports / 1000, color=P["purple"], width=0.74, lw=0, zorder=2)
    yearaxis(axC); axC.set_xticks([2015, 2019, 2023]); axC.set_ylim(0, 7.5); axC.set_yticks([0, 2, 4, 6]); axC.set_ylabel("Reports (×1,000)")
    hb = [Rectangle((0, 0), 1, 1, fc=c) for c in (P["lavL"], P["lav"], P["lavD"], P["purple"])]
    axC.legend(hb, ["Fit", "Cal.", "Test", "Held-out"], loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=4, handlelength=0.8, handleheight=0.8,
               columnspacing=0.6, handletextpad=0.25, borderaxespad=0.0)
    axD = blk(fig, cx, y2 + hC + 2, cw, hC, ml=10, mb=8, mt=3)
    rr_ = np.sort(coords.loc[~coords.target, "reports"].values); cum = np.arange(1, len(rr_) + 1) / len(rr_)
    axD.step(np.r_[0.8, rr_], np.r_[0, cum], where="post", color=P["blue"], lw=0.9, zorder=2)
    hv = coords.loc[coords.target, "reports"].values
    axD.plot(hv, np.full(len(hv), 1.07), ls="", marker="v", ms=3.0, mfc=P["purple"], mec="none", clip_on=False, zorder=3)
    axD.set_xscale("log"); axD.set_xlim(0.8, 3000); axD.set_xticks([1, 10, 100, 1000]); axD.set_xticklabels(["1", "10", "100", "1,000"]); axD.minorticks_off()
    axD.set_ylim(0, 1.0); axD.set_yticks([0, 0.5, 1]); axD.set_yticklabels(["0", "0.5", "1"])
    axD.set_xlabel("Eligible reports per airport", labelpad=1); axD.set_ylabel("Cumulative share")
    mmletter(fig, 0, 0.5, "A"); mmletter(fig, 0, y2 - 1.5, "B"); mmletter(fig, cx, y2 - 1.5, "C"); mmletter(fig, cx, y2 + hC + 1.5, "D")
    return fig

# ======================= Fig. 2
def fig2():
    cw = (FW - 6) / 2; rh = 48; H = 2 * rh + 3; fig = mmfig(H)
    axA = blk(fig, 0, 0, cw, rh, ml=11); axB = blk(fig, cw + 6, 0, cw, rh, ml=11)
    axC = blk(fig, 0, rh + 3, cw, rh, ml=11); axD = blk(fig, cw + 6, rh + 3, cw, rh, ml=27)
    for ev, col, mk, lab in [("geographic", P["blue"], "o", "Geographic"), ("temporal_test", P["lav"], "s", "Temporal")]:
        d = f2v[f2v.evaluation == ev].reset_index(drop=True); x = 100 * d.predicted; y = 100 * d.observed
        axA.errorbar(x, y, xerr=[100 * (d.predicted - d.predicted_low), 100 * (d.predicted_high - d.predicted)],
                     yerr=[100 * (d.observed - d.observed_low), 100 * (d.observed_high - d.observed)], fmt="none", ecolor=col, elinewidth=0.6, zorder=2)
        axA.scatter(x, y, s=6 + 0.045 * d.airports, marker=mk, c=col, edgecolors="white", linewidths=0.4, zorder=3, label=lab)
        if ev == "geographic":
            for i, (xi, yi) in enumerate(zip(x, y)): axA.annotate(str(i + 1), (xi, yi), xytext=(-4, 3), textcoords="offset points", ha="right", va="bottom", color=P["blue"])
    axA.plot([0, 36], [0, 36], color=P["dgrey"], lw=0.5, ls=(0, (2, 1.5)), zorder=1)
    axA.set_xlim(0, 36); axA.set_ylim(0, 36); axA.set_xticks([0, 10, 20, 30]); axA.set_yticks([0, 10, 20, 30])
    axA.set_xlabel("Predicted damage proportion (%)"); axA.set_ylabel("Observed damage proportion (%)")
    axA.legend(loc="lower right", handletextpad=0.2, markerscale=0.8)
    axB.axvspan(2014.4, 2017, color="#F0F0F0", lw=0, zorder=0)
    axB.plot(f2p.year, f2p.national_Mq_share_pct, color=P["blue"], marker="o", ms=2.8, mew=0, lw=0.8, zorder=3)
    axB.plot(f2p.year, f2p.target_Mq_share_pct, color=P["purple"], marker="s", ms=2.6, mew=0, lw=0.8, zorder=3)
    axB.text(2017.5, 99, "Held-out", color=P["purple"], ha="left", va="center"); axB.text(2017.6, 62, "National", color=P["blue"], ha="left", va="center")
    yearaxis(axB); axB.set_ylim(0, 105); axB.set_yticks([0, 25, 50, 75, 100]); axB.set_xlabel("Year"); axB.set_ylabel("M? among damage reports (%)")
    yr = f2p.year.values; doc = f2p.national_documented_per100.values; und = f2p.national_undetermined_per100.values
    axC.fill_between(yr, 0, doc, color=P["teal"], lw=0, zorder=2); axC.fill_between(yr, doc, doc + und, color=P["orange"], lw=0, zorder=2)
    axC.text(2016.6, 0.62, "Documented", ha="center", va="center", zorder=3); axC.text(2020.5, 4.1, "Undetermined (M?)", ha="center", va="center", zorder=3)
    yearaxis(axC); axC.set_ylim(0, 9); axC.set_yticks([0, 3, 6, 9]); axC.set_xlabel("Year"); axC.set_ylabel("Damage per 100 reports")
    mods = list(cmb.model.unique()); names = {"calibrated_EB": "Calibrated EB", "uncalibrated_EB": "Uncalibrated EB"}
    lab = [names.get(m, "Constant (national)") for m in mods]
    for i, m in enumerate(mods):
        a_ = cmb[(cmb.model == m) & (cmb.population == "national_test")].brier.iloc[0]; b_ = cmb[(cmb.model == m) & (cmb.population == "target_damaged")].brier.iloc[0]
        axD.plot([a_, b_], [i, i], color=P["grey"], lw=0.8, zorder=1)
        axD.plot(a_, i, ls="", marker="o", ms=4.2, mfc=P["blue"], mec="white", mew=0.4, zorder=2)
        axD.plot(b_, i, ls="", marker="s", ms=4.0, mfc=P["purple"], mec="white", mew=0.4, zorder=2)
    axD.set_yticks(range(len(mods))); axD.set_yticklabels(lab); axD.set_ylim(len(mods) - 0.4, -0.8); axD.tick_params(axis="y", length=0)
    axD.set_xlim(0.1, 0.3); axD.set_xticks([0.1, 0.15, 0.2, 0.25, 0.3]); axD.set_xlabel("Brier score for M? coding")
    axD.legend([Line2D([], [], ls="", marker="o", ms=4.2, mfc=P["blue"], mec="white"), Line2D([], [], ls="", marker="s", ms=4.0, mfc=P["purple"], mec="white")],
               ["National test", "Held-out"], loc="upper right", ncol=2, handletextpad=0.2, columnspacing=0.8, bbox_to_anchor=(1.0, 1.04))
    for (x0, y0), L in zip([(0, 0), (cw + 6, 0), (0, rh + 3), (cw + 6, rh + 3)], "ABCD"): mmletter(fig, x0, y0 + 0.5, L)
    return fig

# ======================= Fig. 3
def fig3():
    cw = (FW - 6) / 2; rh = 50; H = 2 * rh + 3; fig = mmfig(H)
    axA = blk(fig, 0, 0, cw, rh, ml=11, mr=14); axB = blk(fig, cw + 6, 0, cw, rh, ml=10)
    axC = blk(fig, 0, rh + 3, cw, rh, ml=11); axD = blk(fig, cw + 6, rh + 3, cw, rh, ml=10)
    pu = ext[ext.airport == "Pooled"].set_index("subtype")
    for sub, col in [("undetermined", P["orange"]), ("documented", P["teal"])]:
        r = pu.loc[sub]
        axA.plot([0, 1], [r.expected, r.observed], color=col, lw=1.2, marker="o", ms=4.5, mfc=col, mec="white", mew=0.5, zorder=3)
        axA.text(-0.06, r.expected, f"{r.expected:.1f}", ha="right", va="center", color=col)
        axA.text(1.06, r.observed, f"{r.observed:.0f}", ha="left", va="center", color=col)
        axA.text(1.06, r.observed + (24 if sub == "undetermined" else -24), ("M? " if sub == "undetermined" else "Documented ") + f"O/E {r.ratio:.2f}", ha="left", va="center", color=col, clip_on=False)
    axA.set_xlim(-0.35, 1.35); axA.set_xticks([0, 1]); axA.set_xticklabels(["Expected", "Observed"]); axA.tick_params(axis="x", length=0)
    axA.set_ylim(0, 300); axA.set_yticks([0, 100, 200, 300]); axA.set_ylabel("Damage reports (eight airports)")
    rows = ORDER8 + ["Pooled"]; ypos = {a: i for i, a in enumerate(rows)}
    for a in rows:
        d = ext[ext.airport == a].set_index("subtype"); y = ypos[a] + (0.6 if a == "Pooled" else 0)
        u, dc = d.loc["undetermined"], d.loc["documented"]
        axB.plot([u.ratio, dc.ratio], [y - 0.16, y + 0.16], color=P["grey"], lw=0.6, zorder=1)
        for r, col, dy in [(u, P["orange"], -0.16), (dc, P["teal"], 0.16)]:
            lo, hi = (r.point_low, r.point_high) if a == "Pooled" else (r.sim_low, r.sim_high)
            axB.plot([lo, hi], [y + dy, y + dy], color=col, lw=0.8, solid_capstyle="butt", zorder=2)
            axB.plot(r.ratio, y + dy, marker="D" if a == "Pooled" else "o", ms=3.4, mfc=col, mec="white", mew=0.4, ls="", zorder=3)
    axB.axvline(1, color=INK, lw=0.5, ls=(0, (2, 1.5)), zorder=0); axB.axhline(len(ORDER8) - 0.2, color=P["grey"], lw=0.4, zorder=0)
    axB.set_yticks([ypos[a] + (0.6 if a == "Pooled" else 0) for a in rows]); axB.set_yticklabels(rows)
    axB.set_ylim(len(rows) + 0.2, -0.7); axB.set_xlim(0, 3); axB.set_xticks([0, 1, 2, 3]); axB.set_xlabel("Subtype O/E"); axB.tick_params(axis="y", length=0)
    for a in ORDER8:
        d = ext[ext.airport == a].set_index("subtype"); y = ypos[a]
        for sub, col, dy in [("undetermined", P["orange"], -0.17), ("documented", P["teal"], 0.17)]:
            v = d.loc[sub, "count_difference"]
            axC.plot([0, v], [y + dy, y + dy], color=col, lw=0.8, solid_capstyle="butt", zorder=2)
            axC.plot(v, y + dy, ls="", marker="o", ms=3.4, mfc=col, mec="white", mew=0.4, zorder=3)
    axC.axvline(0, color=INK, lw=0.5, zorder=1); axC.set_yticks(range(len(ORDER8))); axC.set_yticklabels(ORDER8); axC.set_ylim(len(ORDER8) - 0.4, -0.6)
    axC.tick_params(axis="y", length=0); axC.set_xlim(-8, 26); axC.set_xticks([-5, 0, 5, 10, 15, 20, 25]); axC.set_xlabel("Observed − expected damage reports")
    axC.legend([Line2D([], [], color=P["orange"], marker="o", ms=3.4, mec="white", lw=0.8), Line2D([], [], color=P["teal"], marker="o", ms=3.4, mec="white", lw=0.8)],
               ["Undetermined (M?)", "Documented"], loc="lower right")
    tg_ = ac[ac.population == "Eight targets"].set_index("year")
    axD.bar(tg_.index, tg_.documented, color=P["teal"], width=0.74, lw=0, zorder=2)
    axD.bar(tg_.index, tg_.undetermined, bottom=tg_.documented, color=P["orange"], width=0.74, lw=0, zorder=2)
    yearaxis(axD); axD.set_ylim(0, 50); axD.set_yticks([0, 10, 20, 30, 40, 50]); axD.set_xlabel("Year"); axD.set_ylabel("Damage reports (eight airports)")
    for (x0, y0), L in zip([(0, 0), (cw + 6, 0), (0, rh + 3), (cw + 6, rh + 3)], "ABCD"): mmletter(fig, x0, y0 + 0.5, L)
    return fig
