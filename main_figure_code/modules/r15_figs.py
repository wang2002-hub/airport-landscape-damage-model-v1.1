# R14 figure system: hero + supporting panels on one 6-column, 183-mm grid (style sample 2).
# All plotted values come unchanged from the cached result tables loaded by r11_common / r12_figs_a.
import os
exec(open(f"{os.environ['CS_WORKDIR']}/.cache/r14_figs.py").read(), globals())
from matplotlib.patches import Rectangle
from scipy.stats import gaussian_kde

GUT = 2.0
CW6 = (FW - 5 * GUT) / 6
def cx(i): return i * (CW6 + GUT)
def cwid(k): return k * CW6 + (k - 1) * GUT
LFS = 11

def head2(fig, x, y, L, title=None):
    """Panel letter (11 pt bold) and title (8 pt bold) on one baseline; (x, y) is the cell's top-left corner in mm."""
    fig.text(x / FW, 1 - (y + 4.0) / fig._hmm, L, fontsize=LFS, fontweight="bold", ha="left", va="baseline")
    if title:
        fig.text((x + 5.2) / FW, 1 - (y + 4.0) / fig._hmm, title, fontsize=FS, fontweight="bold", ha="left", va="baseline")

def logax(ax, axis, lim, ticks):
    lab = ["%g" % t for t in ticks]
    if axis in ("x", "both"):
        ax.set_xscale("log"); ax.set_xlim(*lim); ax.set_xticks(ticks); ax.set_xticklabels(lab)
    if axis in ("y", "both"):
        ax.set_yscale("log"); ax.set_ylim(*lim); ax.set_yticks(ticks); ax.set_yticklabels(lab)
    ax.minorticks_off()

def clean(ax, keep=()):
    for k, s_ in ax.spines.items(): s_.set_visible(k in keep)

REFS = ["ordinary_EB", "glmm_EB", "glmm_EBL", "hgb_EB", "hgb_EBL"]
XY = coords[["airport_id", "albers_x_m", "albers_y_m"]].rename(columns={"airport_id": "airport", "albers_x_m": "x", "albers_y_m": "y"})
EPRIM = natall[natall.model == "glmm_EBL"][["airport", "E"]].rename(columns={"E": "Ep"})
def msize(E): return 1.5 + 0.28 * np.asarray(E, float)
MNORM = Normalize(np.log(0.5), np.log(2.0)); MTICKS = [0.5, 0.7, 1, 1.4, 2]

# ---------------------------------------------------------------- Figure 6 data
def fig6_data():
    s144 = pp.airport.tolist(); k = int(np.ceil(0.1 * len(s144)))
    na = natall[natall.airport.isin(s144)]
    top, flg, rank, cut = {}, {}, {}, {}
    for m in REFS:
        d = na[na.model == m].sort_values("OE", ascending=False).reset_index(drop=True)
        c = d.OE.iloc[k - 1]
        top[m] = set(d.airport[d.OE >= c]); flg[m] = set(d.airport[d.flag_998.astype(bool)])
        rank[m] = dict(zip(d.airport, np.arange(1, len(d) + 1)))
        cut[m] = (d.OE.iloc[k - 1] + d.OE.iloc[k]) / 2
    return s144, k, top, flg, rank, cut

# ---------------------------------------------------------------- Figure 6 panels
def small_map(fig, x, y, w, L, title, m, s144, flags):
    h = w * MAP_ASPECT
    ax = mmax(fig, x, y + 5.6, w, h); head2(fig, x, y, L, title)
    st.plot(ax=ax, facecolor=C["land"], edgecolor="white", linewidth=0.3, zorder=1)
    ax.set_xlim(*XL); ax.set_ylim(*YL); ax.set_aspect("equal"); ax.set_axis_off()
    d = natall[natall.model == m].merge(XY, on="airport", how="left")
    lo = d[~d.airport.isin(s144)]
    hi = d[d.airport.isin(s144)].merge(EPRIM, on="airport").sort_values("Ep", ascending=False)
    ax.scatter(lo.x, lo.y, s=0.25, c="#B0B0B0", linewidths=0, zorder=2)
    nf = hi[~hi.airport.isin(flags)]; f = hi[hi.airport.isin(flags)]
    ax.scatter(nf.x, nf.y, s=msize(nf.Ep), c=np.log(nf.OE.clip(0.5, 2)), cmap=DIV, norm=MNORM, edgecolors=C["ink"], linewidths=0.25, zorder=3)
    ax.scatter(f.x, f.y, s=msize(f.Ep), c=np.log(f.OE.clip(0.5, 2)), cmap=DIV, norm=MNORM, edgecolors=C["ink"], linewidths=0.25, zorder=4)
    ax.scatter(f.x, f.y, s=msize(f.Ep) + 14, facecolors="none", edgecolors="black", linewidths=0.8, zorder=5)
    return ax, h

def map_key(fig, y):
    cax = mmax(fig, 8.0, y + 1.2, 36.0, 1.9)
    cb = fig.colorbar(mpl.cm.ScalarMappable(cmap=DIV, norm=MNORM), cax=cax, orientation="horizontal")
    cb.set_ticks(np.log(MTICKS)); cb.set_ticklabels(["%g" % t for t in MTICKS])
    cb.outline.set_linewidth(0.5); cb.ax.tick_params(length=2, width=0.5, pad=1)
    fig.text(6.8 / FW, 1 - (y + 2.15) / fig._hmm, "O/E", ha="right", va="center", fontsize=FS)
    lax = mmax(fig, 52, y, FW - 52, 6.5); lax.set_xlim(52, FW); lax.set_ylim(6.5, 0); lax.set_axis_off()
    yc = 2.2
    for xx, E in [(54.5, 10), (58.5, 50)]:
        lax.scatter(xx, yc, s=msize(E), c=C["light"], edgecolors=C["ink"], linewidths=0.25)
    lax.text(61.5, yc, "E = 10, 50 (airports with E ≥ 5)", va="center")
    lax.scatter(110.5, yc, s=2.0, c="#B0B0B0", linewidths=0); lax.text(112.5, yc, "E < 5", va="center")
    lax.scatter(128.5, yc, s=msize(20) + 14, facecolors="none", edgecolors="black", linewidths=0.8)
    lax.text(131.5, yc, "Outside exact 99.8% limits", va="center")

def panel_F(fig, x, y, w, h, cut):
    head2(fig, x, y, "F", "O-EB vs H-EBL")
    ml, mr, mt, mb, mg = 12.0, 8.5, 8.0, 9.5, 6.5
    axm = mmax(fig, x + ml, y + mt + mg + 1.0, w - ml - mr, h - mt - mg - 1.0 - mb)
    axt = mmax(fig, x + ml, y + mt, w - ml - mr, mg)
    axr = mmax(fig, x + w - mr + 1.0, y + mt + mg + 1.0, mr - 1.5, h - mt - mg - 1.0 - mb)
    bx, by = pp.ordinary_EB.values, pp.glmm_EBL.values; sw = pp[pp.different_top_membership]
    lim = (0.15, 2.2); cxo, cyo = cut["ordinary_EB"], cut["glmm_EBL"]
    axm.fill_between([cxo, lim[1]], cyo, lim[1], color=C["redXL"], lw=0, zorder=0)
    axm.plot(lim, lim, color="#9A9A9A", lw=0.7, ls=(0, (3, 2)), zorder=1)
    axm.scatter(bx, by, s=11, c=C["navy"], edgecolors="white", linewidths=0.3, zorder=2)
    axm.scatter(sw.ordinary_EB, sw.glmm_EBL, s=20, marker="s", facecolors="none", edgecolors=C["red"], linewidths=0.9, zorder=3)
    logax(axm, "both", lim, [0.2, 0.5, 1, 2])
    axm.set_xlabel("O/E, O-EB"); axm.set_ylabel("O/E, H-EBL")
    rho = pset.loc[pset.label == "O-EB / H-EBL", "spearman"].iloc[0]
    axm.text(0.97, 0.03, f"Spearman ρ = {rho:.2f}", transform=axm.transAxes, ha="right", va="bottom")
    axm.text(cxo / 1.16, lim[1] / 1.02, "Highest decile\nunder both", ha="right", va="top", color=C["redT"], fontsize=7, linespacing=1.1)
    lo_ = sw.loc[sw.glmm_EBL.idxmin()]
    axm.annotate(f"Membership\ndiffers ({len(sw)})", xy=(lo_.ordinary_EB, lo_.glmm_EBL), xytext=(0.97, 0.30), textcoords="axes fraction",
                 ha="right", va="center", color=C["redT"], fontsize=7, linespacing=1.1,
                 arrowprops=dict(arrowstyle="-", lw=0.5, color=C["redT"], shrinkA=1, shrinkB=2.5))
    gr = np.linspace(np.log(lim[0]), np.log(lim[1]), 300)
    kx = gaussian_kde(np.log(bx))(gr); ky = gaussian_kde(np.log(by))(gr)
    axt.fill_between(np.exp(gr), 0, kx, color=C["navyXL"], lw=0); axt.plot(np.exp(gr), kx, color=C["navy"], lw=0.8)
    axt.set_xscale("log"); axt.set_xlim(*lim); axt.set_ylim(0, kx.max() * 1.08); axt.set_axis_off()
    axr.fill_betweenx(np.exp(gr), 0, ky, color=C["navyXL"], lw=0); axr.plot(ky, np.exp(gr), color=C["navy"], lw=0.8)
    axr.set_yscale("log"); axr.set_ylim(*lim); axr.set_xlim(0, ky.max() * 1.08); axr.set_axis_off()
    return axm, kx, ky

def panel_G(fig, x, y, w, h, top, rank):
    head2(fig, x, y, "G", "Highest-decile membership")
    ml, mr, mt, mb = 12.5, 1.5, 8.0, 9.5
    ax = mmax(fig, x + ml, y + mt, w - ml - mr, h - mt - mb)
    U = sorted(set().union(*top.values()))
    n = {a: sum(a in top[m] for m in REFS) for a in U}
    mrk = {a: np.mean([rank[m][a] for m in REFS]) for a in U}
    order = sorted(U, key=lambda a: (-n[a], mrk[a]))
    gap = 1.4; pos = {}
    for m in REFS:
        ins = [a for a in order if a in top[m]]; outs = [a for a in order if a not in top[m]]
        pos[m] = {a: i + 0.5 for i, a in enumerate(ins)}
        pos[m].update({a: len(ins) + gap + i + 0.5 for i, a in enumerate(outs)})
    def col(k): return C["red"] if k == 5 else (C["salmon"] if k >= 3 else C["redL"])
    xs = np.arange(5); bw = 0.11; t = np.linspace(0, 1, 50); sm = 3 * t ** 2 - 2 * t ** 3
    for a in order[::-1]:
        for i in range(4):
            y0, y1 = pos[REFS[i]][a], pos[REFS[i + 1]][a]
            xx = xs[i] + bw / 2 + (1 - bw) * t; yy = y0 + (y1 - y0) * sm
            ax.fill_between(xx, yy - 0.36, yy + 0.36, color=col(n[a]), lw=0, zorder=2)
    for i, m in enumerate(REFS):
        nin = len(top[m])
        ax.add_patch(Rectangle((xs[i] - bw / 2, 0), bw, nin, fc=C["ink"], ec="none", zorder=3))
        ax.add_patch(Rectangle((xs[i] - bw / 2, nin + gap), bw, len(U) - nin, fc=C["light"], ec="none", zorder=3))
    n0 = len(top[REFS[0]])
    ax.text(-0.22, n0 / 2, "Highest\ndecile", ha="right", va="center", linespacing=1.1)
    ax.text(-0.22, n0 + gap + (len(U) - n0) / 2, "Other", ha="right", va="center")
    ax.set_xlim(-0.25, 4.25); ax.set_ylim(len(U) + gap + 0.1, -0.3)
    ax.set_xticks(xs); ax.set_xticklabels([REFLAB[m] for m in REFS]); ax.set_yticks([]); ax.tick_params(axis="x", length=0, pad=2.5)
    clean(ax)
    cnt = {k: sum(1 for a in U if (n[a] == 5 if k == "5" else (3 <= n[a] <= 4 if k == "34" else n[a] <= 2))) for k in ("5", "34", "12")}
    hs = [Rectangle((0, 0), 1, 1, fc=c) for c in (C["red"], C["salmon"], C["redL"])]
    ax.legend(hs, [f"All 5 ({cnt['5']})", f"3–4 ({cnt['34']})", f"1–2 ({cnt['12']})"], loc="upper center", bbox_to_anchor=(0.45, -0.115),
              ncol=3, handlelength=0.9, columnspacing=0.8, handletextpad=0.3, borderaxespad=0.0)
    return ax, order, n

def panel_H(fig, x, y, w, h, flg):
    head2(fig, x, y, "H", "Airports flagged at 99.8%")
    ml, mr, mt, mb, hb, gm = 12.5, 1.5, 8.0, 9.5, 16.0, 1.2
    axb = mmax(fig, x + ml, y + mt, w - ml - mr, hb)
    axm = mmax(fig, x + ml, y + mt + hb + gm, w - ml - mr, h - mt - hb - gm - mb)
    allf = sorted(set().union(*flg.values())); combos = {}
    for a in allf: combos.setdefault(tuple(a in flg[m] for m in REFS), []).append(a)
    cols = sorted(combos.items(), key=lambda kv: (-len(kv[1]), -sum(kv[0])))
    nC = len(cols)
    axb.grid(axis="y", color=C["grid"], lw=0.6)
    axb.bar(range(nC), [len(v) for _, v in cols], 0.70, color=C["red"], zorder=2)
    axb.set_xlim(-0.6, nC - 0.4); axb.set_xticks([]); axb.set_ylim(0, 3.4); axb.set_yticks([0, 1, 2, 3]); axb.set_ylabel("Airports")
    for j, (_, v) in enumerate(cols):
        names = sorted(a[1:] for a in v)
        if len(v) > 1: axb.text(j, len(v) / 2, "\n".join(names), ha="center", va="center", color="white", fontsize=7, linespacing=1.1, zorder=3)
        else: axb.text(j, len(v) + 0.12, names[0], ha="center", va="bottom", fontsize=7, zorder=3)
    for i in range(0, 5, 2): axm.axhspan(i - 0.5, i + 0.5, color="#F3F3F3", lw=0, zorder=0)
    for j, (key, v) in enumerate(cols):
        ys = [i for i, f in enumerate(key) if f]
        if len(ys) > 1: axm.plot([j, j], [min(ys), max(ys)], color=C["red"], lw=1.3, zorder=2)
        axm.scatter([j] * 5, range(5), s=24, c=[C["red"] if f else "#DADADA" for f in key],
                    edgecolors=[C["ink"] if f else "none" for f in key], linewidths=0.4, zorder=3)
    axm.set_xlim(-0.6, nC - 0.4); axm.set_ylim(4.5, -0.5); axm.set_yticks(range(5)); axm.set_yticklabels([REFLAB[m] for m in REFS])
    axm.set_xticks([]); axm.tick_params(axis="y", length=0); clean(axm)
    return axb, axm, cols

def F6new():
    s144, k, top, flg, rank, cut = fig6_data()
    mw = (FW - 4 * GUT) / 5; mh = mw * MAP_ASPECT; y_key = 5.6 + mh + 0.6; y2 = y_key + 6.5 + 2.0; h2 = 62.0
    style(); fig = mmfig(y2 + h2)
    titles = {"ordinary_EB": "O-EB", "glmm_EB": "H-EB", "glmm_EBL": "H-EBL (primary)", "hgb_EB": "G-EB", "hgb_EBL": "G-EBL"}
    for i, m in enumerate(REFS): small_map(fig, i * (mw + GUT), 0, mw, "ABCDE"[i], titles[m], m, s144, flg[m])
    map_key(fig, y_key)
    panel_F(fig, cx(0), y2, cwid(2), h2, cut)
    panel_G(fig, cx(2), y2, cwid(2), h2, top, rank)
    panel_H(fig, cx(4), y2, cwid(2), h2, flg)
    return fig
