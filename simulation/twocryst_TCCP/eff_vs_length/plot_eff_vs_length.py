import numpy as np
import matplotlib.pyplot as plt

ANGLES = [6, 7, 8, 9, 10, 11, 12, 13]   # bending angles [mrad]

# real crystals: length [mm] for a given bending angle [mrad]
REAL = {7: 70, 6: 74}

# (file tag, column: 0 = not smeared, 2 = smeared, color, label)
# pencil beam: only not smeared
SERIES = [
    ("pencil", 0, "royalblue",  "pencil beam"),
    ("beam",   0, "darkgreen",  "old H8 beam"),
    ("beam",   2, "limegreen",  "old H8 beam (smeared σ=4.5 urad)"),
    ("h8",     0, "darkorange", "new H8 beam"),
    ("h8",     2, "gold",       "new H8 beam (smeared σ=9.0 urad)"),
]


def plot_angle(ax, angle, legend=True, fs=1.0):
    """Efficiency vs crystal length for one bending angle, all beams on the same axis."""
    for tag, col, color, label in SERIES:
        data = np.loadtxt(f"{angle}mrad_xcoll_{tag}.csv", delimiter=",", skiprows=1)
        length_mm = data[:, 5] * 1e3
        o = np.argsort(length_mm)
        ax.errorbar(length_mm[o], data[o, col], yerr=data[o, col + 1],
                    fmt="o--", color=color, label=label)
        radius = data[o, 6]          # same for every beam, used for the top axis
        lengths = length_mm[o]

    if angle in REAL:
        ax.axvline(REAL[angle], color="black", ls="--", label=f"real crystal ({REAL[angle]} mm)")

    ax.set_title(fr"$\theta_b$ = {angle} mrad", fontsize=16 * fs, pad=10, loc="left")
    ax.set_xlabel("Crystal length [mm]", fontsize=14 * fs)
    ax.set_ylabel("Channelling efficiency [%]", fontsize=14 * fs)
    ax.set_xticks(range(60, 101, 5))
    ax.tick_params(axis="both", labelsize=11 * fs)
    ax.grid(alpha=0.3)
    if legend:
        ax.legend(fontsize=12 * fs)

    # secondary x axis on top: same positions as length, labelled with the radius
    ax_top = ax.twiny()
    ax_top.set_xlim(ax.get_xlim())
    ax_top.set_xticks(lengths[::2])
    ax_top.set_xticklabels([f"{r:.1f}" for r in radius[::2]], fontsize=11 * fs)
    ax_top.set_xlabel(r"$R$ [m]", fontsize=14 * fs)


# individual figures
for angle in ANGLES:
    fig, ax = plt.subplots(figsize=(10, 7), layout="constrained")
    plot_angle(ax, angle)
    ax.set_title(fr"$\theta_b$ = {angle} mrad - XCOLL", fontsize=16, pad=10, loc="left")
    fig.savefig(f"eff_vs_length_{angle}mrad.png", dpi=200)
    plt.close(fig)
    print(f"saved eff_vs_length_{angle}mrad.png")

# all angles in a single image: 2 rows x 4 columns, one common legend below
fig, axes = plt.subplots(2, 4, figsize=(32, 13), layout="constrained", sharey=True)
fig.suptitle("Channelling efficiency vs crystal length - XCOLL", fontsize=20)
for ax, angle in zip(axes.flat, ANGLES):
    plot_angle(ax, angle, legend=False)
    ax.tick_params(axis="y", labelleft=True)   # keep y tick labels on every panel

# common legend: beam series + real-crystal line (style is the same for 6 and 7 mrad)
h, l = axes.flat[0].get_legend_handles_labels()
h = [hh for hh, ll in zip(h, l) if not ll.startswith("real")]
l = [ll for ll in l if not ll.startswith("real")]
h.append(plt.Line2D([], [], color="black", ls="--"))
l.append("real crystals (6 mrad: 74 mm, 7 mrad: 70 mm)")
fig.legend(h, l, loc="outside lower center", ncol=3, fontsize=14)

fig.savefig("eff_vs_length_all.png", dpi=200)
print("saved eff_vs_length_all.png")
