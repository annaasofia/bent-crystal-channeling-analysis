"""
BDSIM vs Xcoll (vs data) comparison of the final smeared Delta theta_x distribution.

    python compare_crystal.py <long|short|tccp|tccpa>      -> <crystal>_comparison_dtheta_x.png/.pdf

Inputs (written by the plot_simulation.py of each folder):
    <plots>/dtheta_x_final_smeared_<code>.npy   final smeared Delta theta_x [rad]
    <plots>/results_<code>.json                 efficiencies (the +-3 sigma ones of the smeared sample are shown)
Data (long crystal only): data_analysis/plots/plots_8430_py/dtheta_data.npy [urad] and
data_analysis/results/results_8430.json.
"""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

plt.rcParams.update({'font.size': 16, 'axes.titlesize': 18, 'axes.labelsize': 16, 'xtick.labelsize': 14,
                     'ytick.labelsize': 14, 'legend.fontsize': 14, 'figure.titlesize': 20})

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
REPO = SIM.parent

CASES = {
    # plots folder of BDSIM and Xcoll, full and zoom range [urad], bins of the zoom panel, colours
    "long":  dict(bdsim=SIM / "bdsim_longcrystal/plots", xcoll=SIM / "xcoll_longcrystal/plots",
                  full=(-750, 6200), zoom=(5950, 6050), zoom_bins=6950, logy=True, ylim=(3e-6, 1e-2),
                  colors=('#FF0000', 'blue'), data_run=8430, figsize=(16, 5)),
    "short": dict(bdsim=SIM / "bdsim_shortcrystal/plots", xcoll=SIM / "xcoll_shortcrystal/plots",
                  full=(-100, 120), zoom=(20, 80), zoom_bins=440, logy=False, ylim=None,
                  colors=("#0072B2", "#228833"), data_run=None, figsize=(16, 5)),
    "tccp":  dict(bdsim=SIM / "twocryst_TCCP/plots_bdsim", xcoll=SIM / "twocryst_TCCP/plots_xcoll",
                  full=(-750, 7500), zoom=(6950, 7050), zoom_bins=8000, logy=True, ylim=None,
                  colors=("#0072B2", "#228833"), data_run=None, figsize=(12, 5)),
    "tccpa": dict(bdsim=SIM / "twocryst_TCCPA/plots_bdsim", xcoll=SIM / "twocryst_TCCPA/plots_xcoll",
                  full=(-500, 13500), zoom=(13250, 13350), zoom_bins=13000, logy=True, ylim=None,
                  colors=("#982916", "#68238B"), data_run=None, figsize=(12, 5)),
}
LABELS = {"bdsim": "Geant4/BDSIM", "xcoll": "Xsuite/XColl"}


def gauss(x, A, mu, s):
    return A * np.exp(-0.5 * ((x - mu) / s) ** 2)


def fit_peak(arr, lo, hi, bins=100):
    """Gaussian fit of the channeling peak; arr in urad. Returns (mu, sigma, error on mu)."""
    h, e = np.histogram(arr, bins=bins, range=(lo, hi))
    c = 0.5 * (e[:-1] + e[1:])
    p, cov = curve_fit(gauss, c, h, p0=[h.max(), c[np.argmax(h)], 5])
    return p[1], abs(p[2]), np.sqrt(cov[1, 1])


def peak_fraction(arr, mu, full, half=40):
    """Fraction of the events in the full range that are within +-half urad of the peak."""
    tot = np.sum((arr > full[0]) & (arr < full[1]))
    return np.sum(np.abs(arr - mu) < half) / tot


def load_sim(folder, code):
    dtheta = np.load(folder / f"dtheta_x_final_smeared_{code}.npy") * 1e6     # urad
    res_file = folder / f"results_{code}.json"
    eff = None
    if res_file.exists():
        r = json.loads(res_file.read_text())
        eff = (r["eff3_s"], r["eff3_err_s"])
    else:
        print(f"Warning: {res_file} not found (rerun plot_simulation.py), efficiency not shown")
    return dtheta, eff


def main():
    crystal = sys.argv[1] if len(sys.argv) > 1 else "long"
    c = CASES[crystal]
    series = []   # (label, dtheta [urad], eff, colour)
    for code, color in zip(("bdsim", "xcoll"), c["colors"]):
        dtheta, eff = load_sim(c[code], code)
        series.append((LABELS[code], dtheta, eff, color))

    data, eff_data = None, None
    if c["data_run"] is not None:
        data = np.load(REPO / f"data_analysis/plots/plots_{c['data_run']}_py/dtheta_data.npy")
        res_file = REPO / f"data_analysis/results/results_{c['data_run']}.json"
        if res_file.exists():
            ch = json.loads(res_file.read_text())["channeling"]
            err = ch["total_error_percent"] if ch.get("total_error_percent") else ch["stat_percent"]
            eff_data = (ch["efficiency_percent"] / 100, err / 100)

    fig, graph = plt.subplots(1, 2, figsize=c["figsize"])
    for ax, bins in ((graph[0], 200), (graph[1], c["zoom_bins"])):
        for i, (label, d, _, color) in enumerate(series):
            ax.hist(d, bins=bins, range=c["full"], color=color, alpha=1 if i == 0 else 0.7,
                    label=label, density=True, rasterized=True)
        if data is not None:
            y, edges = np.histogram(data, bins=bins, range=c["full"], density=True)
            ax.plot(0.5 * (edges[:-1] + edges[1:]), y, 'ok', ms=3, alpha=1 if ax is graph[0] else 0.8, label='Data')
        ax.set_xlabel(r'$\Delta\theta_x$ [$\mu rad$]')
        ax.set_ylabel('Normalized Counts')
        ax.grid(alpha=0.3)

    if c["logy"]:
        graph[0].set_yscale('log')
    if c["ylim"]:
        graph[0].set_ylim(*c["ylim"])
    graph[0].set_title(r'$\Delta\theta_x$ distribution comparison')
    graph[0].legend()
    graph[1].set_xlim(*c["zoom"])
    graph[1].set_title(r'$\Delta\theta_x$ distribution (zoom)')

    lines = [rf'$\epsilon$ ({label[-5:]}) = ({eff[0]*100:.1f} ± {eff[1]*100:.1f}) %'
             for label, _, eff, _ in series if eff is not None]
    if eff_data is not None:
        lines.append(rf'$\epsilon$ (data) = ({eff_data[0]*100:.1f} ± {eff_data[1]*100:.1f}) %')
    if lines:
        graph[1].text(0.97, 0.95, "\n".join(lines), transform=graph[1].transAxes, ha='right', va='top', fontsize=12,
                      bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.85))

    fig.tight_layout()
    out = HERE / f"{crystal}_comparison_dtheta_x"
    fig.savefig(f"{out}.png", dpi=300)
    fig.savefig(f"{out}.pdf")
    plt.close(fig)
    print(f"Plot saved as {out}.png")

    # width of the peak and fraction of events in it
    arrays = [(label, d) for label, d, _, _ in series] + ([("Data", data)] if data is not None else [])
    for name, a in arrays:
        mu, s, _ = fit_peak(a, *c["zoom"])
        print(f"{name}: peak = {mu:.1f} urad, sigma = {s:.2f} urad, fraction in the peak = {peak_fraction(a, mu, c['full']):.3f}")


if __name__ == "__main__":
    main()
