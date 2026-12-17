import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm, colors

ANGLES = np.array([6, 7, 8, 9, 10, 11])                 # bending angles [mrad]
REAL = [(74, 6), (70, 7)]                              # real crystals: (length [mm], angle [mrad])

# (key, file tag, column: 0 = not smeared, 2 = smeared, color, label)
# pencil beam: only not smeared
SERIES = [
    ("pencil",  "pencil", 0, "royalblue",  "pencil beam"),
    ("old",     "beam",   0, "darkgreen",  "old H8 beam"),
    ("old_s",   "beam",   2, "limegreen",  "old H8 beam (smeared σ=4.5 urad)"),
    ("new",     "h8",     0, "darkorange", "new H8 beam"),
    ("new_s",   "h8",     2, "gold",       "new H8 beam (smeared σ=9.0 urad)"),
]
LABEL = {k: lab for k, _, _, _, lab in SERIES}
COLOR = {k: c for k, _, _, c, _ in SERIES}

# ---------------------------------------------------------------- load data
# eff[key], err[key]: arrays of shape (n_angles, n_lengths), rows sorted by angle, columns by length
eff, err = {}, {}
LENGTHS = None
for key, tag, col, _, _ in SERIES:
    e_rows, s_rows = [], []
    for angle in ANGLES:
        d = np.loadtxt(f"{angle}mrad_xcoll_{tag}.csv", delimiter=",", skiprows=1)
        o = np.argsort(d[:, 5])
        L = np.round(d[o, 5] * 1e3, 3)
        if LENGTHS is None:
            LENGTHS = L
        assert np.allclose(L, LENGTHS), f"{angle} mrad {tag}: different length grid"
        e_rows.append(d[o, col])
        s_rows.append(d[o, col + 1])
    eff[key], err[key] = np.array(e_rows), np.array(s_rows)

angle_cmap = plt.get_cmap("viridis")
angle_color = {a: angle_cmap(i / (len(ANGLES) - 1)) for i, a in enumerate(ANGLES)}


def ratio(a, b):
    """a/b with propagated (uncorrelated) error."""
    r = eff[a] / eff[b]
    return r, r * np.hypot(err[a] / eff[a], err[b] / eff[b])


# ---------------------------------------------------------------- 1) efficiency maps (length x angle)
fig, axes = plt.subplots(2, 3, figsize=(22, 11), layout="constrained", sharex=True, sharey=True)
fig.suptitle("Channelling efficiency map - XCOLL", fontsize=20)
vmin = min(eff[k].min() for k in eff)
vmax = max(eff[k].max() for k in eff)
norm = colors.Normalize(vmin, vmax)

dL = np.diff(LENGTHS)[0]
x_edges = np.append(LENGTHS - dL / 2, LENGTHS[-1] + dL / 2)
y_edges = np.append(ANGLES - 0.5, ANGLES[-1] + 0.5)
Lf, Af = np.meshgrid(np.linspace(x_edges[0], x_edges[-1], 300), np.linspace(y_edges[0], y_edges[-1], 300))

for ax, (key, *_ ) in zip(axes.flat, SERIES):
    pm = ax.pcolormesh(x_edges, y_edges, eff[key], cmap="magma", norm=norm)
    # iso-efficiency lines
    cs = ax.contour(LENGTHS, ANGLES, eff[key], levels=np.arange(20, 44, 2), colors="white",
                    linewidths=0.8, alpha=0.7)
    ax.clabel(cs, fmt="%d%%", fontsize=9)
    # iso-radius lines R = L/theta
    cr = ax.contour(Lf, Af, Lf / Af, levels=[6, 7, 8, 9, 10, 12, 14, 16], colors="cyan",
                    linewidths=1, linestyles="--")
    ax.clabel(cr, fmt="R=%g m", fontsize=9)
    for L, a in REAL:
        ax.plot(L, a, marker="*", ms=20, mfc="cyan", mec="black", ls="none")
        j = np.argmin(abs(LENGTHS - L))
        ax.annotate(f"{eff[key][ANGLES == a, j][0]:.1f}%", (L, a), xytext=(10, 6),
                    textcoords="offset points", color="cyan", fontsize=12, fontweight="bold")
    ax.set_title(LABEL[key], fontsize=14, loc="left")
    ax.set_xticks(range(60, 101, 5))
    ax.set_yticks(ANGLES)
    ax.tick_params(labelsize=11, labelleft=True, labelbottom=True)
    ax.set_xlabel("Crystal length [mm]", fontsize=13)
    ax.set_ylabel(r"$\theta_b$ [mrad]", fontsize=13)

axes.flat[-1].axis("off")
fig.colorbar(pm, ax=axes, label="Channelling efficiency [%]", shrink=0.8)
axes.flat[-1].plot([], [], marker="*", ms=20, mfc="cyan", mec="black", ls="none",
                   label="real crystals (74 mm, 6 mrad) and (70 mm, 7 mrad)")
axes.flat[-1].plot([], [], color="white", lw=1.5, label="iso-efficiency")
axes.flat[-1].plot([], [], color="cyan", ls="--", label="iso-radius R = L/θ")
axes.flat[-1].legend(loc="center", fontsize=13, facecolor="gray")
fig.savefig("eff_map.png", dpi=200)
plt.close(fig)
print("saved eff_map.png")


# ---------------------------------------------------------------- 2) vs length or vs radius: which one collapses?
fig, axes = plt.subplots(2, 5, figsize=(30, 12), layout="constrained", sharey=True)
fig.suptitle("Efficiency vs length (top) and vs bending radius (bottom) - one colour per bending angle - XCOLL",
             fontsize=20)
for c, (key, *_ ) in enumerate(SERIES):
    for i, a in enumerate(ANGLES):
        R = LENGTHS / a
        kw = dict(fmt="o--", ms=4, color=angle_color[a], label=fr"$\theta_b$ = {a} mrad")
        axes[0, c].errorbar(LENGTHS, eff[key][i], yerr=err[key][i], **kw)
        axes[1, c].errorbar(R, eff[key][i], yerr=err[key][i], **kw)
    axes[0, c].set_title(LABEL[key], fontsize=14, loc="left")
    axes[0, c].set_xlabel("Crystal length [mm]", fontsize=13)
    axes[1, c].set_xlabel(r"$R$ [m]", fontsize=13)
    for ax in axes[:, c]:
        ax.grid(alpha=0.3)
        ax.tick_params(labelsize=11, labelleft=True)
        ax.set_ylabel("Channelling efficiency [%]", fontsize=13)
h, l = axes[0, 0].get_legend_handles_labels()
fig.legend(h, l, loc="outside lower center", ncol=len(ANGLES), fontsize=14)
fig.savefig("eff_L_vs_R.png", dpi=200)
plt.close(fig)
print("saved eff_L_vs_R.png")


# ---------------------------------------------------------------- 4) ratios: beam divergence and smearing
fig, axes = plt.subplots(2, 2, figsize=(18, 12), layout="constrained", sharex=True)
fig.suptitle("Effect of beam divergence and of smearing - XCOLL", fontsize=20)
panels = [
    (axes[0, 0], "old",   "pencil", "old H8 beam / pencil beam"),
    (axes[0, 1], "new",   "pencil", "new H8 beam / pencil beam"),
    (axes[1, 0], "old_s", "old",    "old H8 beam: smeared (σ=4.5 urad) / not smeared"),
    (axes[1, 1], "new_s", "new",    "new H8 beam: smeared (σ=9.0 urad) / not smeared"),
]
for ax, a, b, title in panels:
    r, re = ratio(a, b)
    for i, ang in enumerate(ANGLES):
        ax.errorbar(LENGTHS, r[i], yerr=re[i], fmt="o--", ms=4, color=angle_color[ang],
                    label=fr"$\theta_b$ = {ang} mrad")
    for L, ang in REAL:
        j = np.argmin(abs(LENGTHS - L))
        ax.plot(L, r[ANGLES == ang, j], marker="o", ms=14, mfc="none", mec="black", mew=2, ls="none")
    ax.set_title(title, fontsize=14, loc="left")
    ax.set_ylabel("Efficiency ratio", fontsize=13)
    ax.set_xticks(range(60, 101, 5))
    ax.tick_params(labelsize=11, labelbottom=True)
    ax.grid(alpha=0.3)
for ax in axes[1]:
    ax.set_xlabel("Crystal length [mm]", fontsize=13)
# same y range in the top row, so old and new H8 beams can be compared directly
# (bottom row keeps its own ranges: the two ratios are too far apart, ~0.92 vs ~0.76)
lo = min(ax.get_ylim()[0] for ax in axes[0])
hi = max(ax.get_ylim()[1] for ax in axes[0])
for ax in axes[0]:
    ax.set_ylim(lo, hi)
h, l = axes[0, 0].get_legend_handles_labels()
h.append(plt.Line2D([], [], marker="o", ms=14, mfc="none", mec="black", mew=2, ls="none"))
l.append("real crystals (74 mm at 6 mrad, 70 mm at 7 mrad)")
fig.legend(h, l, loc="outside lower center", ncol=len(ANGLES) + 1, fontsize=13)
fig.savefig("eff_ratios.png", dpi=200)
plt.close(fig)
print("saved eff_ratios.png")


# ---------------------------------------------------------------- 5) efficiency vs bending angle at fixed lengths
FIXED_L = [60, 70, 74, 80, 90, 100]
fig, axes = plt.subplots(2, 3, figsize=(24, 13), layout="constrained", sharey=True)
fig.suptitle("Channelling efficiency vs bending angle at fixed crystal length - XCOLL", fontsize=20)
ring = dict(marker="o", ms=17, mfc="none", mec="black", mew=2, ls="none", zorder=5)
for ax, L in zip(axes.flat, FIXED_L):
    j = np.argmin(abs(LENGTHS - L))
    for key, *_ in SERIES:
        ax.errorbar(ANGLES, eff[key][:, j], yerr=err[key][:, j], fmt="o--",
                    color=COLOR[key], label=LABEL[key])
        for Lr, ar in REAL:
            if Lr == L:
                ax.plot(ar, eff[key][ANGLES == ar, j], **ring)
    ax.set_title(f"L = {L} mm", fontsize=16, pad=10, loc="left")
    ax.set_xlabel(r"$\theta_b$ [mrad]", fontsize=14)
    ax.set_ylabel("Channelling efficiency [%]", fontsize=14)
    ax.set_xticks(ANGLES)
    ax.tick_params(labelsize=11, labelleft=True)
    ax.grid(alpha=0.3)
    # top axis with the radius
    ax_top = ax.twiny()
    ax_top.set_xlim(ax.get_xlim())
    ax_top.set_xticks(ANGLES)
    ax_top.set_xticklabels([f"{L / a:.1f}" for a in ANGLES], fontsize=11)
    ax_top.set_xlabel(r"$R$ [m]", fontsize=14)
h, l = axes.flat[0].get_legend_handles_labels()
h.append(plt.Line2D([], [], **ring))
l.append("real crystals (70 mm: 7 mrad, 74 mm: 6 mrad)")
fig.legend(h, l, loc="outside lower center", ncol=3, fontsize=14)
fig.savefig("eff_vs_angle_fixed_length.png", dpi=200)
plt.close(fig)
print("saved eff_vs_angle_fixed_length.png")
