"""
Analysis of one simulation output (.npz), shared by every plot_simulation.py.

    from sim_analysis import Settings, analyse
    res = analyse(Settings(npz_file="runs/cry2_merged6_slim.npz", routine="bdsim",
                           output_folder="plots", ...))

Steps (same for BDSIM and Xcoll):
  1. match incoming and outgoing particles by particle_id; keep the survivors
  2. detector smearing of the angles (and optionally of the impact positions)
  3. geometric cut (impact on the crystal face) and Lindhard cut |theta_x,in| < theta_L/2
  4. Gaussian fit of the channeling peak -> efficiency (fit integral and +-3 sigma count),
     with and without smearing
  5. plots, optional dechanneling length, efficiency maps and profiles

Everything that differs between the studies (input file, smearing, fit window, plot
ranges, which extra outputs) is a field of Settings; each folder's plot_simulation.py
only fills it in. Angles in rad, positions in m, unless written otherwise.
"""
import os
from dataclasses import dataclass, field
from typing import Optional

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from scipy.optimize import curve_fit

plt.rcParams.update({
    'font.size': 16,
    'axes.titlesize': 18,
    'axes.labelsize': 16,
    'xtick.labelsize': 14,
    'ytick.labelsize': 14,
    'legend.fontsize': 14,
    'figure.titlesize': 20,
})
# no creation date inside the PDFs: identical plots give identical files
os.environ.setdefault("SOURCE_DATE_EPOCH", "0")

VIRIDIS_TEAL = "#21918c"
COLORS = {  # (dark, light) per code
    "bdsim": ("#982916", "#DA7762"),
    "xcoll": ("#68238B", "#A76ED1"),
}


@dataclass
class Settings:
    npz_file: str
    routine: str                          # 'bdsim' or 'xcoll'
    output_folder: Optional[str] = None   # None: no plots are made

    # metadata key with the bending angle ('angle' for the TWOCRYST scans)
    angle_key: str = "bending_angle"

    # --- detector smearing ---
    smear_seed: int = 83
    sigma_in: tuple = (9e-6, 9e-6)        # rad, (x, y) angular resolution upstream
    sigma_out: tuple = (9e-6, 9e-6)       # rad, (x, y) downstream
    # 'float32': standard_normal(float32) * sigma, also smears the impact positions
    #            (sigma_position) -- long/short crystal, eff_vs_* scans
    # 'normal' : rng.normal(0, sigma), angles only -- TCCP, TCCPA
    smear_mode: str = "float32"
    sigma_position: float = 1e-4          # m (float32 mode only)
    smear_positions_in_selection: bool = False   # short crystal: smeared x_in, y_in in the smeared sample

    # --- geometric cut ---
    # 'edge': -x/2 < x < x/2 - edge_cut_right (BDSIM only) ; 'box': |x| < x/2
    geometric_cut: str = "edge"
    edge_cut_right: float = 0.0           # m, applied to BDSIM only

    # --- fit of the channeling peak ---
    # 'window'   : histogram of the full range (fit_bins bins), fit from fit_lo_urad to
    #              peak + fit_hi_offset_urad (long crystals)
    # 'symmetric': histogram in fit_hist_range_urad, fit peak +- fit_halfwidth_urad (short crystal)
    fit_mode: str = "window"
    fit_bins: int = 7250
    fit_lo_urad: Optional[float] = None   # None: bending angle - fit_lo_below_urad
    fit_lo_below_urad: float = 50.0
    fit_hi_offset_urad: float = 50.0
    fit_hist_range_urad: tuple = (40.0, 80.0)
    fit_halfwidth_urad: float = 35.0

    # --- optional outputs ---
    edge_dx_plot: bool = False            # x_out - x_in vs distance from the right edge
    bootstrap: bool = False               # bootstrap error of the efficiency (printed)
    dechanneling: bool = False            # dechanneling length fit
    dechanneling_lo: float = 2000e-6      # rad, lower end of the fit
    dechanneling_range_urad: tuple = (-750, 6200)
    maps: bool = True                     # efficiency maps and profiles
    save_npy: bool = True                 # dtheta_x_final_smeared_<routine>.npy (used by compare/)
    smear_plot_eff: bool = False          # write the efficiencies on the smearing plot
    scan_entered_popt: str = "original"   # fit drawn on the 'entered' angular scan: original/smeared

    # --- plot ranges [urad]; None = derived from the bending angle ---
    scan_full: Optional[tuple] = None     # angular scan / Delta theta_x, full range
    scan_full_above_peak_urad: float = 200.0   # default full range: (-750, theta_b + this)
    scan_zoom: Optional[tuple] = None     # zoom on the channeling peak; () = no zoom panel
    scan_bins: int = 200
    scan_logy: bool = True
    scan_ymin: Optional[float] = 500      # lower y limit of the log plots (None: automatic)
    smear_full: Optional[tuple] = None    # smearing comparison (defaults: scan ranges)
    smear_zoom: Optional[tuple] = None
    smear_bins: Optional[int] = None
    smear_zoom_bins: Optional[int] = None


# module state used by the plot helpers (set by analyse())
_S = None
_G = {}


def _save(fig, name, dpi=300, **kw):
    if _S.output_folder is None:
        plt.close(fig)
        return
    fig.savefig(f"{_S.output_folder}/{name}.png", dpi=dpi, **kw)
    fig.savefig(f"{_S.output_folder}/{name}.pdf", **kw)
    plt.close(fig)


def _plots():
    return _S.output_folder is not None


# ======================================================================================
# physics helpers
# ======================================================================================

def highland(p_GeV, x_over_X0, beta=1.0, z=1):
    if x_over_X0 <= 0:
        return 0.0
    return (13.6e-3 / (beta * p_GeV)) * z * np.sqrt(x_over_X0) \
           * (1 + 0.038 * np.log(x_over_X0 * z**2 / beta**2))


def lindhard_angle(bending_angle, crystal_length, p_GeV=180.0):
    """theta_L of a bent Si(110) crystal [rad]."""
    return (1 - p_GeV / 5.7 * bending_angle / (crystal_length * 100)) * np.sqrt(32 / (p_GeV * 10**9))


def gaussian(x, A, mu, sigma):
    return A * np.exp(-0.5 * ((x - mu) / sigma) ** 2)


def apply_selection(data_dict, cut):
    """Same boolean mask on every array of the dictionary."""
    return {k: v[cut] for k, v in data_dict.items()}


def channeling_efficiency(theta_x_in, dtheta_x, bending_angle=None, tol_frac=0.4,
                          angle_unit='urad', weights=None, bins=None, verbose=True):
    """
    Gaussian fit of the channeling peak.
      - Poisson-weighted fit (sigma = sqrt(counts), absolute_sigma=True)
      - pcov scaled by max(1, chi2/ndf)
      - error on N_ch propagated from pcov including the A-sigma correlation
    weights/bins are used by the bootstrap.
    Returns: n_channeled, n_channeled_err, popt, pcov, bin_width
    """
    S = _S
    if bending_angle is None:
        bending_angle = _G["bending_angle"]
    scale = 1e6 if angle_unit == 'urad' else 1.0

    if S.fit_mode == "symmetric":
        if bins is None:
            bins = 160
        if isinstance(bins, int):
            fit_range = (S.fit_hist_range_urad[0] / scale, S.fit_hist_range_urad[1] / scale)
            counts, edges = np.histogram(dtheta_x, bins=bins, range=fit_range, weights=weights)
        else:
            counts, edges = np.histogram(dtheta_x, bins=bins, weights=weights)
    else:
        if bins is None:
            bins = S.fit_bins
        counts, edges = np.histogram(dtheta_x, bins=bins, weights=weights)
    centers = 0.5 * (edges[:-1] + edges[1:])
    bin_width = edges[1] - edges[0]

    search_window = 0.5 * abs(bending_angle)
    search_mask = np.abs(centers - bending_angle) < search_window
    if search_mask.sum() > 0:
        peak_x = centers[search_mask][np.argmax(counts[search_mask])]
    else:
        peak_x = bending_angle

    if S.fit_mode == "symmetric":
        window = S.fit_halfwidth_urad / scale
        mask = (centers >= (peak_x - window)) & (centers < (peak_x + window))
        while mask.sum() < 5 and window < (dtheta_x.max() - dtheta_x.min()):
            window *= 1.5
            mask = (centers >= (peak_x - window)) & (centers < (peak_x + window))
        p0_mu = peak_x
    else:
        fit_lo = S.fit_lo_urad if S.fit_lo_urad is not None else bending_angle * 1e6 - S.fit_lo_below_urad
        window = 0.5 * abs(bending_angle)
        mask = (centers >= (fit_lo / scale)) & (centers < (peak_x + S.fit_hi_offset_urad / scale))
        while mask.sum() < 5 and window < (dtheta_x.max() - dtheta_x.min()):
            window *= 2
            mask = np.abs(centers - bending_angle) < window
        p0_mu = bending_angle

    x_fit, y_fit = centers[mask], counts[mask]
    A0 = y_fit.max() if len(y_fit) else 1.0
    sigma0 = 12e-6  # rad

    sig_y = np.sqrt(np.maximum(y_fit, 1.0))
    popt, pcov = curve_fit(gaussian, x_fit, y_fit, p0=[A0, p0_mu, sigma0],
                           sigma=sig_y, absolute_sigma=True, maxfev=10000)

    chi2 = np.sum(((y_fit - gaussian(x_fit, *popt)) / sig_y) ** 2)
    ndf = len(x_fit) - 3
    chi2_ndf = chi2 / ndf if ndf > 0 else np.nan
    if np.isfinite(chi2_ndf) and chi2_ndf > 1:
        pcov = pcov * chi2_ndf

    A, mu, sigma_signed = popt
    sigma = abs(sigma_signed)
    perr = np.sqrt(np.diag(pcov))
    mu_err, sigma_err = perr[1], perr[2]

    n_channeled = A * sigma * np.sqrt(2 * np.pi) / bin_width
    J = np.array([sigma * np.sqrt(2 * np.pi) / bin_width,
                  np.sign(sigma_signed) * A * np.sqrt(2 * np.pi) / bin_width])
    C = pcov[np.ix_([0, 2], [0, 2])]
    n_channeled_err = np.sqrt(J @ C @ J)

    if verbose:
        print('-' * 50)
        print(f"Channeling peak = {mu * scale:.2f} ± {mu_err * scale:.2f} urad | "
              f"Sigma = {sigma * scale:.2f} ± {sigma_err * scale:.2f} | "
              f"chi2/ndf = {chi2_ndf:.2f} ({len(x_fit)} bins)")
        print(f"N_ch = {n_channeled:.0f} ± {n_channeled_err:.0f} (fit)")

    return n_channeled, n_channeled_err, popt, pcov, bin_width


def eff_3sigma(fd, popt, n_tot, n_sigma=3):
    """Efficiency counting the particles within +-n_sigma of the fitted peak (binomial error)."""
    mu, sig = popt[1], abs(popt[2])
    n = np.sum(np.abs(fd['dtheta_x'] - mu) < n_sigma * sig)
    eff = n / n_tot
    return eff, np.sqrt(eff * (1 - eff) / n_tot)


def efficiency_bootstrap(dtheta_final, n_tot, n_boot=200, seed=1234, verbose=True):
    """
    Poisson bootstrap: each survivor gets weight Poisson(1), the lost particles enter only
    the denominator (Poisson(n_tot - n_surv)). The fit is redone for each replica with the
    same bins as the nominal fit.
    """
    rng = np.random.default_rng(seed)
    if _S.fit_mode == "symmetric":
        _, edges = np.histogram(dtheta_final, bins=160)
    else:
        _, edges = np.histogram(dtheta_final, bins=_S.fit_bins)
    n_surv = len(dtheta_final)
    effs = []
    for _ in range(n_boot):
        w = rng.poisson(1.0, n_surv).astype(float)
        n_tot_b = w.sum() + rng.poisson(max(n_tot - n_surv, 0))
        try:
            n_ch_b = channeling_efficiency(dtheta_final, dtheta_final, weights=w,
                                           bins=edges, verbose=False)[0]
        except RuntimeError:
            continue
        effs.append(n_ch_b / n_tot_b)
    effs = np.array(effs)
    if verbose:
        print(f"bootstrap: {len(effs)}/{n_boot} fit ok | eff = {effs.mean()*100:.2f}% | "
              f"std = {effs.std(ddof=1)*100:.3f}%")
    return effs.std(ddof=1), effs


def dechanneling_length(dtheta_x, popt_ch, mu0=None, sigma0=None, L=None, bins=200,
                        hist_range=None, angle_unit='urad', tag='', min_counts=1,
                        peak0_window=(-150e-6, 150e-6), lo=2000e-6, verbose=True):
    """
    Dechanneling length from a linear fit of ln N vs Delta theta_x between lo and
    mu_ch - 3 sigma_ch:  ln N = a + b x  ->  L_D = -L / (b theta_b).
    """
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    bending_angle = _G["bending_angle"]
    if L is None:
        L = _G["crystal_length"]

    mu_ch, sigma_ch = popt_ch[1], abs(popt_ch[2])

    if mu0 is None or sigma0 is None:
        sel = dtheta_x[(dtheta_x > peak0_window[0]) & (dtheta_x < peak0_window[1])]
        c0, e0 = np.histogram(sel, bins=200)
        x0 = 0.5 * (e0[:-1] + e0[1:])
        p0, _ = curve_fit(gaussian, x0, c0, p0=[c0.max(), np.mean(sel), np.std(sel)],
                          sigma=np.sqrt(np.maximum(c0, 1.0)), absolute_sigma=True, maxfev=10000)
        mu0, sigma0 = p0[1], abs(p0[2])

    hi = mu_ch - 3 * sigma_ch
    if hi <= lo:
        raise ValueError(f"Empty fit range: lo={lo*scale:.1f}, hi={hi*scale:.1f} {angle_unit}")

    if hist_range is None:
        hist_range = (dtheta_x.min(), dtheta_x.max())
    else:
        hist_range = (hist_range[0] / scale, hist_range[1] / scale)
    counts, edges = np.histogram(dtheta_x, bins=bins, range=hist_range)
    centers = 0.5 * (edges[:-1] + edges[1:])

    fit_mask = (centers >= lo) & (centers <= hi) & (counts >= min_counts)
    if fit_mask.sum() < 3:
        raise ValueError(f"Too few bins in the fit ({fit_mask.sum()}): change bins/min_counts")

    xf = centers[fit_mask]
    yf = np.log(counts[fit_mask])
    sig_lnN = 1.0 / np.sqrt(counts[fit_mask])

    line = lambda x, a, b: a + b * x
    popt_l, pcov_l = curve_fit(line, xf, yf, sigma=sig_lnN, absolute_sigma=True)
    a, b = popt_l
    a_err, b_err = np.sqrt(np.diag(pcov_l))

    chi2 = np.sum(((yf - line(xf, *popt_l)) / sig_lnN) ** 2)
    ndf = len(xf) - 2
    chi2_ndf = chi2 / ndf if ndf > 0 else np.nan

    L_D = - L / (b * bending_angle)
    L_D_err = L_D * (b_err / abs(b))

    if verbose:
        print('-' * 50)
        print(f"Dechannelling fit [{tag}]: range = [{lo*scale:.1f}, {hi*scale:.1f}] {angle_unit} "
              f"({fit_mask.sum()} bins)")
        print(f"  peak0: mu0 = {mu0*scale:.2f}, sigma0 = {sigma0*scale:.2f} {angle_unit} | "
              f"peak_ch: mu = {mu_ch*scale:.2f}, sigma = {sigma_ch*scale:.2f} {angle_unit}")
        print(f"  slope b = {b/scale:.4e} ± {b_err/scale:.1e} per {angle_unit} | chi2/ndf = {chi2_ndf:.2f}")
        print(f"  L_D = {L_D*1e2:.2f} ± {L_D_err*1e2:.2f} cm")

    if _plots():
        fig, ax = plt.subplots(figsize=(8, 4.5))
        good = counts > 0
        ax.errorbar(centers[good] * scale, np.log(counts[good]), yerr=1.0 / np.sqrt(counts[good]),
                    fmt='o', ms=3, color='gray', alpha=0.5, label='data (all bins)')
        ax.errorbar(xf * scale, yf, yerr=sig_lnN, fmt='o', ms=3, color=_G["dark"],
                    capsize=2, label='bins used in fit')
        xl = np.linspace(lo, hi, 200)
        ax.plot(xl * scale, line(xl, *popt_l), color='red', lw=2, ls='--', zorder=10,
                label=rf'linear fit: $L_D$ = {L_D*1e2:.1f} ± {L_D_err*1e2:.1f} cm')
        for v in (lo, hi):
            ax.axvline(v * scale, color='k', ls=':', lw=1)
        ax.axvline(mu0 * scale, color='blue', ls='--', lw=0.8, label=r'$\mu_0$')
        ax.axvline(mu_ch * scale, color='green', ls='--', lw=0.8, label=r'$\mu_{ch}$')
        ax.set_xlabel(rf'$\Delta\theta_x$ [${unit_str}$]')
        ax.set_ylabel(r'$\ln N$')
        ax.set_title(rf'Dechannelling length fit - {_S.routine.upper()}')
        ax.grid(alpha=0.3)
        ax.legend(fontsize=11)
        fig.tight_layout()
        _save(fig, f"dechanneling_fit_{tag}")

    return L_D, L_D_err, popt_l, pcov_l, chi2_ndf


# ======================================================================================
# plots
# ======================================================================================

def _grid_edges(crystal_x, crystal_y, nx_bins, ny_bins, distance_unit='mm'):
    ds = 1e3 if distance_unit == 'mm' else 1.0
    xe = np.linspace(-crystal_x / 2, crystal_x / 2 - _G["edge_cut"], nx_bins + 1) * ds
    ye = np.linspace(-crystal_y / 2, crystal_y / 2, ny_bins + 1) * ds
    return xe, ye, ds


def efficiency_maps(x_den, y_den, x_num, y_num, dtheta_num, mu, sigma, crystal_x, crystal_y,
                    nx_bins=6, ny_bins=7, n_sigma=3, min_den=50, min_num=10, tag='smeared',
                    distance_unit='mm', angle_unit='urad'):
    """
    Efficiency and deflection-peak maps on a nx_bins x ny_bins grid on the crystal face.
    den: all 'attempted' particles (geometric + Lindhard, lost ones included);
    num: survivors with |dtheta - mu| < n_sigma * sigma (counting, no per-bin fit).
    """
    xe, ye, ds = _grid_edges(crystal_x, crystal_y, nx_bins, ny_bins, distance_unit)
    ascale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'

    in_win = np.abs(dtheta_num - mu) < n_sigma * sigma
    xc, yc, dc = x_num[in_win] * ds, y_num[in_win] * ds, dtheta_num[in_win]

    den, _, _ = np.histogram2d(x_den * ds, y_den * ds, bins=[xe, ye])
    num, _, _ = np.histogram2d(xc, yc, bins=[xe, ye])
    with np.errstate(divide='ignore', invalid='ignore'):
        eff = np.where(den >= min_den, num / den, np.nan)

    ix = np.digitize(xc, xe) - 1
    iy = np.digitize(yc, ye) - 1
    ok = (ix >= 0) & (ix < nx_bins) & (iy >= 0) & (iy < ny_bins)
    peak = np.full((nx_bins, ny_bins), np.nan)
    for i in range(nx_bins):
        for j in range(ny_bins):
            sel = ok & (ix == i) & (iy == j)
            if sel.sum() >= min_num:
                peak[i, j] = np.median(dc[sel]) * ascale

    if _plots():
        fig, axs = plt.subplots(1, 2, figsize=(13, 6))
        panels = [
            (eff * 100, f'Channelling efficiency [%] - {_S.routine.upper()}', axs[0]),
            (peak, rf'Deflection peak [${unit_str}$]', axs[1]),
        ]
        for M, title, ax in panels:
            pc = ax.pcolormesh(xe, ye, M.T, cmap='viridis')
            fig.colorbar(pc, ax=ax)
            ax.set_xlabel(f'impact x [{distance_unit}]')
            ax.set_ylabel(f'impact y [{distance_unit}]')
            ax.set_title(title)
            for i in range(nx_bins):
                for j in range(ny_bins):
                    if np.isfinite(M[i, j]):
                        txt_color = 'black' if pc.norm(M[i, j]) > 0.5 else 'white'
                        ax.text(0.5 * (xe[i] + xe[i + 1]), 0.5 * (ye[j] + ye[j + 1]),
                                f'{M[i, j]:.1f}', ha='center', va='center',
                                fontsize=14 if nx_bins * ny_bins <= 42 else 8, color=txt_color)
        fig.tight_layout()
        _save(fig, f"efficiency_maps_{tag}", dpi=200)

    print(f"[{tag}] map: {np.isfinite(eff).sum()}/{nx_bins * ny_bins} bins with den >= {min_den}; "
          f"count-based global eff (±{n_sigma}σ) = {num.sum() / den.sum() * 100:.1f}%")
    return eff, peak, den, num


def eff_profile(var_den, var_num_all, dtheta_num, mu, sigma, edges, scale=1.0, n_sigma=3, min_den=50):
    """1D efficiency vs any variable (x, y, theta_x_in...), binomial errors."""
    in_win = np.abs(dtheta_num - mu) < n_sigma * sigma
    den, _ = np.histogram(var_den * scale, bins=edges)
    num, _ = np.histogram(var_num_all[in_win] * scale, bins=edges)
    with np.errstate(divide='ignore', invalid='ignore'):
        eff = np.where(den >= min_den, num / den, np.nan)
        err = np.sqrt(eff * (1 - eff) / den)
    return 0.5 * (edges[1:] + edges[:-1]), eff, err


def profiles_plot(x_den, y_den, th_den, fd, mu, sigma, crystal_x, crystal_y, theta_L, tag='smeared', n_bins=10):
    """fd = final_data (or final_data_s): dict with x_in, y_in, theta_x_in, dtheta_x"""
    if not _plots():
        return
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.5))
    specs = [
        (x_den, fd['x_in'], np.linspace(-crystal_x / 2, crystal_x / 2 - _G["edge_cut"], n_bins + 1) * 1e3, 1e3, 'impact x [mm]'),
        (y_den, fd['y_in'], np.linspace(-crystal_y / 2, crystal_y / 2, n_bins + 1) * 1e3, 1e3, 'impact y [mm]'),
        (th_den, fd['theta_x_in'], np.linspace(-0.5 * theta_L, 0.5 * theta_L, n_bins + 1) * 1e6, 1e6, r'$\theta_{x,in}$ [$\mu$rad]'),
    ]
    for ax, (vd, vn, edges, sc, xl) in zip(axs, specs):
        c, e, er = eff_profile(vd, vn, fd['dtheta_x'], mu, sigma, edges, scale=sc)
        ax.errorbar(c, e * 100, yerr=er * 100, fmt='o', color="black", capsize=3)
        ax.set_xlabel(xl); ax.set_ylabel('Efficiency [%]'); ax.grid(alpha=0.3)
        if vd is th_den:
            ax.axvline(-0.5 * theta_L * 1e6, color='red', lw=1, ls='--', label=r'$\pm 1/2 \theta_L$')
            ax.axvline(0.5 * theta_L * 1e6, color='red', lw=1, ls='--')
            ax.legend()
    fig.suptitle('Efficiency profiles')
    fig.tight_layout()
    _save(fig, f"efficiency_profiles_{tag}", dpi=200)


def beam_distribution_plot(x_in, y_in, theta_x_in, theta_y_in, label=None, distance_unit='mm', angle_unit='urad'):
    if not _plots():
        return
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    ds = 1e3 if distance_unit == 'mm' else 1.0
    x_lim = (x_in.min() * ds, x_in.max() * ds)
    y_lim = (y_in.min() * ds, y_in.max() * ds)
    theta_x_lim = (-150, 150) if angle_unit == 'urad' else (theta_x_in.min() * scale, theta_x_in.max() * scale)
    theta_y_lim = (-200, 200) if angle_unit == 'urad' else (theta_y_in.min() * scale, theta_y_in.max() * scale)

    fig, graph = plt.subplots(1, 4, figsize=(20, 6))
    panels = [
        (x_in * ds, y_in * ds, f'impact x [{distance_unit}]', f'impact y [{distance_unit}]',
         'Beam Impact Position (x, y)', x_lim, y_lim),
        (theta_x_in * scale, theta_y_in * scale, rf'$\theta_x$ [${unit_str}$]', rf'$\theta_y$ [${unit_str}$]',
         'Angular Distribution', theta_x_lim, theta_y_lim),
        (x_in * ds, theta_x_in * scale, f'impact x [{distance_unit}]', rf'$\theta_x$ [${unit_str}$]',
         'Horizontal Phase Space (x, $θ_x$)', x_lim, theta_x_lim),
        (y_in * ds, theta_y_in * scale, f'impact y [{distance_unit}]', rf'$\theta_y$ [${unit_str}$]',
         'Vertical Phase Space (y, $θ_y$)', y_lim, theta_y_lim),
    ]
    for ax, (u, v, xl, yl, title, xlim, ylim) in zip(graph, panels):
        ax.hist2d(u, v, bins=100, cmap='viridis', norm=LogNorm(), rasterized=True)
        ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(title)
        ax.set_xlim(xlim); ax.set_ylim(ylim); ax.grid(alpha=0.3)
    fig.tight_layout()
    _save(fig, f"impact_distribution_{label}")


def angular_scan_plot(theta_x_in, theta_x_out, theta_L, popt=None, fit_bin_width=None, label=None, angle_unit='urad'):
    if not _plots():
        return
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    full, zoom, nb = _G["scan_full"], _G["scan_zoom"], _S.scan_bins
    dtheta_x = theta_x_out - theta_x_in

    n_panels = 3 if zoom else 2
    fig, graph = plt.subplots(1, n_panels, figsize=(18, 5) if zoom else (13, 5))

    x_range = (-7, 7) if label == '' else (-150, 150)
    h = graph[0].hist2d(theta_x_in * scale, dtheta_x * scale, bins=300, range=[x_range, list(full)],
                        cmap='viridis', norm=LogNorm(), rasterized=True)
    cb = fig.colorbar(h[3], ax=graph[0])
    cb.set_label('Counts')
    graph[0].set_ylim(*full)
    graph[0].axvline(-0.5 * theta_L * scale, color='red', lw=0.8, ls='--', label=r'$\pm 1/2 \theta_L$')
    graph[0].axvline(0.5 * theta_L * scale, color='red', lw=0.8, ls='--')
    graph[0].set_xlabel(rf'$\theta_{{in}}$ [${unit_str}$]')
    graph[0].set_ylabel(rf'$\Delta\theta_x = \theta_{{out}} - \theta_{{in}}$ [${unit_str}$]')
    graph[0].set_title('Angular scan')
    graph[0].grid(alpha=0.3)
    graph[0].legend()

    counts, bins, _ = graph[1].hist(dtheta_x * scale, bins=nb, range=full, color=_G["dark"], rasterized=True)
    plot_bin_width = bins[1] - bins[0]
    graph[1].set_xlim(*full)
    if _S.scan_logy:
        graph[1].set_yscale('log')
        if _S.scan_ymin is not None:
            graph[1].set_ylim(_S.scan_ymin, counts.max() * 1.2)
    graph[1].set_xlabel(rf'$\Delta\theta_x$ [${unit_str}$]')
    graph[1].set_ylabel('Counts')
    graph[1].set_title(rf'$\Delta\theta_x$ distribution - {_S.routine.upper()}')
    graph[1].grid(alpha=0.3)

    if zoom:
        counts2, bins2, _ = graph[2].hist(dtheta_x * scale, bins=nb, range=zoom, color=_G["dark"], rasterized=True)
        plot_bin_width2 = bins2[1] - bins2[0]
        graph[2].set_xlim(*zoom)
        graph[2].set_ylim(0, counts2.max() * 1.2)
        graph[2].set_xlabel(rf'$\Delta\theta_x$ [${unit_str}$]')
        graph[2].set_ylabel('Counts')
        graph[2].set_title(r'$\Delta\theta_x$ distribution (Channelled peak zoom)')
        graph[2].grid(alpha=0.3)

    if popt is not None and fit_bin_width is not None:
        A, mu, sigma = popt
        mu_scaled, sigma_scaled = mu * scale, sigma * scale
        if zoom:
            A_scaled2 = A * (plot_bin_width2 / (fit_bin_width * scale))
            x_curve = np.linspace(*zoom, 2000)
            graph[2].plot(x_curve, gaussian(x_curve, A_scaled2, mu_scaled, sigma_scaled), color='red', lw=2)
        else:
            A_scaled = A * (plot_bin_width / (fit_bin_width * scale))
            x_curve = np.linspace(dtheta_x.min() * scale, dtheta_x.max() * scale, 2000)
            graph[1].plot(x_curve, gaussian(x_curve, A_scaled, mu_scaled, sigma_scaled), color='red', lw=2)

    fig.tight_layout()
    if label == '(survived particles)': label = 'survived'
    if label == '': label = 'final'
    _save(fig, f"angular_scan_{label}")


def smear_comparison_plot(dtheta_x, dtheta_x_smeared, label=None, angle_unit='urad', eff=None, eff_s=None):
    if not _plots():
        return
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    full, zoom = _G["smear_full"], _G["smear_zoom"]
    nb, nbz = _G["smear_bins"], _G["smear_zoom_bins"]
    label_ax = label[-1] if label[-1] in ('x', 'y') else 'x'

    fig, graph = plt.subplots(1, 2, figsize=(12, 5))
    counts_s, _, _ = graph[0].hist(dtheta_x_smeared * scale, bins=nb, range=full, color=_G["dark"], label='smeared', rasterized=True)
    counts, _, _ = graph[0].hist(dtheta_x * scale, bins=nb, range=full, color=_G["light"], alpha=0.7, label='original', rasterized=True)
    if label[-1] == 'y':
        graph[0].set_xlim(-250, 250)
    if _S.scan_logy:
        graph[0].set_yscale('log')
        if _S.scan_ymin is not None:
            graph[0].set_ylim(_S.scan_ymin, max(counts.max(), counts_s.max()) * 1.2)
    graph[0].set_xlabel(rf'$\Delta\theta_{label_ax}$ [${unit_str}$]')
    graph[0].set_ylabel('Counts')
    graph[0].set_title(rf'$\Delta\theta_{label_ax}$ distribution - {_S.routine.upper()}')
    graph[0].grid(alpha=0.3)
    graph[0].legend()
    if eff is not None and eff_s is not None:
        txt = (rf'$\epsilon_{{original}}$ = ({eff[0]*100:.1f} ± {eff[1]*100:.1f}) %' '\n'
               rf'$\epsilon_{{smeared}}$ = ({eff_s[0]*100:.1f} ± {eff_s[1]*100:.1f}) %')
        graph[0].text(0.5, 0.95, txt, transform=graph[0].transAxes, ha='center', va='top', fontsize=12,
                      bbox=dict(boxstyle='round', facecolor='white', edgecolor='gray', alpha=0.5))

    graph[1].hist(dtheta_x_smeared * scale, bins=nbz, range=zoom, color=_G["dark"], label='smeared', rasterized=True)
    graph[1].hist(dtheta_x * scale, bins=nbz, range=zoom, color=_G["light"], alpha=0.7, label='original', rasterized=True)
    if label[-1] == 'y':
        graph[1].set_xlim(-60, 60)
    graph[1].set_xlabel(rf'$\Delta\theta_{label_ax}$ [${unit_str}$]')
    graph[1].set_ylabel('Counts')
    graph[1].set_title(rf'$\Delta\theta_{label_ax}$ distribution (zoom)')
    graph[1].grid(alpha=0.3)
    graph[1].legend()
    fig.tight_layout()
    _save(fig, f"smear_comparison_{label}")


def smear_comparison_plot2(x, x_smeared, y, y_smeared, angle_unit='urad'):
    """Incoming theta_x and theta_y with and without smearing."""
    if not _plots():
        return
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    fig, graph = plt.subplots(1, 2, figsize=(12, 5))
    for ax, a, a_s, c in [(graph[0], x, x_smeared, 'x'), (graph[1], y, y_smeared, 'y')]:
        ax.hist(a_s * scale, bins=200, range=(-150, 150), color=_G["dark"], label='smeared')
        ax.hist(a * scale, bins=200, range=(-150, 150), color=_G["light"], alpha=0.7, label='original')
        ax.set_xlabel(rf'$\theta_{{in,{c}}}$ [${unit_str}$]')
        ax.set_ylabel('Counts')
        ax.set_title(rf'Incoming $\theta_{{{c}}}$ distribution')
        ax.grid(alpha=0.3)
        ax.legend()
    fig.tight_layout()
    _save(fig, "smear_comparison_angle")


def ch_footprint_plot(x_in, y_in, x_out, y_out, dtheta_x, crystal_x, crystal_y, tol_frac=0.2,
                      bending_angle=None, label='', distance_unit='mm'):
    """Upstream / downstream footprints of all and of the channeled particles."""
    if not _plots():
        return
    if bending_angle is None:
        bending_angle = _G["bending_angle"]
    ds = 1e3 if distance_unit == 'mm' else 1.0
    ch = np.abs(dtheta_x - bending_angle) < (tol_frac * bending_angle)
    shift = _G["crystal_length"] * bending_angle / 2

    fig = plt.figure(figsize=(20, 11), layout='constrained')
    subfigs = fig.subfigures(2, 1, hspace=0.01)
    configs = [
        (subfigs[0], 'All Particles', [x_in, y_in, x_out, y_out]),
        (subfigs[1], 'Channeled Particles', [x_in[ch], y_in[ch], x_out[ch], y_out[ch]]),
    ]
    edge_x, edge_y = crystal_x / 2 * ds, crystal_y / 2 * ds
    for sf, title, data in configs:
        sf.suptitle(title, fontsize=12, y=1.0)
        axes = sf.subplots(1, 4)
        axes[0].annotate('Upstream', xy=(1.0, 1.05), xycoords='axes fraction', ha='center', va='bottom', fontsize=12)
        axes[2].annotate('Downstream', xy=(1.0, 1.05), xycoords='axes fraction', ha='center', va='bottom', fontsize=12)
        labels = [(f'impact x [{distance_unit}]', edge_x), (f'impact y [{distance_unit}]', edge_y),
                  (f'outgoing x [{distance_unit}]', edge_x), (f'outgoing y [{distance_unit}]', edge_y)]
        for ax, vals, (xlabel, edge) in zip(axes, data, labels):
            ax.hist(vals * ds, bins=100, color=VIRIDIS_TEAL, histtype='stepfilled')
            ax.axvline(-edge, color='red', ls='--', label='crystal edges')
            ax.axvline(edge, color='red', ls='--')
            if title == 'Channeled Particles' and xlabel.startswith('outgoing x'):
                ax.axvline(-edge + shift * ds, color='red', ls='--')
                ax.axvline(edge + shift * ds, color='red', ls='--')
                ax.axvline(-edge, color='orange', ls='--', label='crystal edges no bend')
                ax.axvline(edge, color='orange', ls='--')
            ax.set_xlabel(xlabel)
            ax.set_ylabel('Counts')
            ax.legend(loc='upper right')
    _save(fig, f"ch_footprint_{label}", bbox_inches='tight')


def mcs_edge_scan(pos_in, dtheta, crystal_edge, plane_label='x', dtheta_label='x', n_slices=50, distance_unit='mm',
                  angle_unit='urad', fit_window=None, label='', min_per_bin=50, other_pos_in=None, other_edge=None):
    """Width of Delta theta (multiple scattering) in slices of impact position across a crystal edge."""
    scale = 1e6 if angle_unit == 'urad' else 1.0
    unit_str = r'\mu rad' if angle_unit == 'urad' else 'rad'
    ds = 1e3 if distance_unit == 'mm' else 1.0
    pos = pos_in * ds
    dth = dtheta * scale
    if other_pos_in is not None and other_edge is not None:
        within = np.abs(other_pos_in) < (other_edge / 2)
        pos, dth = pos[within], dth[within]
    _, bin_edges = np.histogram(pos, bins=n_slices)
    bin_centers = 0.5 * (bin_edges[:-1] + bin_edges[1:])
    edge_scaled = crystal_edge / 2 * ds
    sigmas, sigma_errs, valid_pos, n_used = [], [], [], []
    for i in range(n_slices):
        s = dth[(pos >= bin_edges[i]) & (pos < bin_edges[i + 1])]
        if fit_window is not None:
            s = s[np.abs(s) < fit_window]
        if len(s) < min_per_bin:
            continue
        counts, edges = np.histogram(s, bins=50)
        centers = 0.5 * (edges[:-1] + edges[1:])
        try:
            popt, pcov = curve_fit(gaussian, centers, counts, p0=[counts.max(), np.mean(s), np.std(s)], maxfev=5000)
            sig, err = abs(popt[2]), np.sqrt(pcov[2, 2])
        except RuntimeError:
            sig, err = np.std(s), 0.0
        sigmas.append(sig); sigma_errs.append(err); valid_pos.append(bin_centers[i]); n_used.append(len(s))
    valid_pos, sigmas, sigma_errs = np.array(valid_pos), np.array(sigmas), np.array(sigma_errs)
    if _plots():
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.errorbar(valid_pos, sigmas, yerr=sigma_errs, fmt='o', color='royalblue', markersize=4, capsize=3,
                    label=rf'$\sigma$ of $\Delta\theta_{dtheta_label}$ (fit)')
        ax.axvline(-edge_scaled, color='red', ls='--', label='Geometrical Crystal Edges')
        ax.axvline(edge_scaled, color='red', ls='--')
        ax.set_xlabel(f'impact {plane_label} [{distance_unit}]')
        ax.set_ylabel(rf'MCS width $\sigma(\Delta\theta_{dtheta_label})$ [${unit_str}$]')
        ax.set_title(f'Material Edge Transition {label}')
        ax.grid(alpha=0.3); ax.legend(); fig.tight_layout()
        _save(fig, f"mcs_edge_scan_{plane_label}")
    return valid_pos, sigmas, sigma_errs, np.array(n_used)


def _edge_dx_plot(survived_data, crystal_x, crystal_y, crystal_length, bending_angle):
    """x_out - x_in vs distance from the right crystal edge (where the edge cut comes from)."""
    if not _plots():
        return
    d = (crystal_x / 2 - survived_data['x_in']) * 1e3
    dx = (survived_data['x_out'] - survived_data['x_in']) * 1e3
    ok = (np.abs(survived_data['y_in']) < crystal_y / 2) & (d > 0) & (d < 0.6)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.hist2d(d[ok], dx[ok], bins=[120, 150], cmap='viridis', norm=LogNorm())
    ax.axhline(crystal_length * bending_angle / 2 * 1e3, color='red', ls='--', label='Δx = θ_b L/2')
    ax.plot([0, 0.6], [0, 0.6], 'w:', label='x_out = +edge')
    ax.set_xlabel('distance from the right edge [mm]')
    ax.set_ylabel('x_out − x_in [mm]')
    ax.legend()
    fig.savefig(f'{_S.output_folder}/edge_dx_test.png', dpi=200)
    plt.close(fig)


# ======================================================================================
# full analysis
# ======================================================================================

def analyse(S: Settings):
    """Run the whole analysis of one .npz file. Returns a dict with the results."""
    global _S, _G
    _S = S
    if S.output_folder is not None:
        os.makedirs(S.output_folder, exist_ok=True)
    dark, light = COLORS[S.routine]

    data = np.load(S.npz_file)
    x_in, theta_x_in, y_in, theta_y_in = data['x_in'], data['px_in'], data['y_in'], data['py_in']
    x_out, theta_x_out, y_out, theta_y_out = data['x_out'], data['px_out'], data['y_out'], data['py_out']
    particle_id_in, particle_id_out = data['particle_id_in'], data['particle_id_out']
    state_out = data['state_out']
    npart = int(data['npart'])

    crystal_length = float(data['crystal_length']); print(f"crystal_length = {crystal_length*1e3:.2f} mm")
    crystal_x = float(data['crystal_x']); print(f"crystal_x = {crystal_x*1e3:.2f} mm")
    crystal_y = float(data['crystal_y']); print(f"crystal_y = {crystal_y*1e3:.2f} mm")
    bending_angle = float(data[S.angle_key]); print(f"bending_angle = {bending_angle*1e3:.2f} mrad")
    p0c = float(data['p0c'])

    theta_L = lindhard_angle(bending_angle, crystal_length)
    print(f"theta_L = {theta_L*1e6:.2f} urad")

    thb = bending_angle * 1e6
    scan_full = S.scan_full or (-750, thb + S.scan_full_above_peak_urad)
    scan_zoom = S.scan_zoom if S.scan_zoom is not None else (thb - 50, thb + 50)
    _G = dict(
        bending_angle=bending_angle, crystal_length=crystal_length,
        edge_cut=S.edge_cut_right if S.routine == 'bdsim' else 0.0,
        dark=dark, light=light, scan_full=scan_full, scan_zoom=scan_zoom,
        smear_full=S.smear_full or scan_full,
        smear_zoom=S.smear_zoom or (scan_zoom if scan_zoom else (thb - 50, thb + 50)),
        smear_bins=S.smear_bins or S.scan_bins, smear_zoom_bins=S.smear_zoom_bins or S.scan_bins,
    )

    # ---- valid incoming particles (BDSIM: state_in == 1) ----
    if S.routine == 'bdsim' and 'state_in' in data.files:
        valid_in = data['state_in'] == 1
        x_in, y_in = x_in[valid_in], y_in[valid_in]
        theta_x_in, theta_y_in = theta_x_in[valid_in], theta_y_in[valid_in]
        particle_id_in = particle_id_in[valid_in]
        print(f"valid in: {valid_in.sum()} / npart = {npart}")

    order_in = np.argsort(particle_id_in)
    sorted_ids = particle_id_in[order_in]
    assert np.unique(particle_id_in).size == particle_id_in.size

    lost_mask = state_out == -333
    idx_lost = particle_id_out[lost_mask]
    src_lost = order_in[np.searchsorted(sorted_ids, idx_lost)]
    assert np.all(particle_id_in[src_lost] == idx_lost)

    # ---- survivors ----
    if S.routine == 'bdsim':
        survived = state_out == 1
    else:
        finite_out = (np.isfinite(x_out) & np.isfinite(y_out) &
                      np.isfinite(theta_x_out) & np.isfinite(theta_y_out))
        survived = (state_out == 1) & finite_out

    idx_out = particle_id_out[survived]
    src = order_in[np.searchsorted(sorted_ids, idx_out)]
    assert np.all(particle_id_in[src] == idx_out)

    x_in_survived, y_in_survived = x_in[src], y_in[src]
    theta_x_in_survived, theta_y_in_survived = theta_x_in[src], theta_y_in[src]
    x_out_survived, y_out_survived = x_out[survived], y_out[survived]
    theta_x_out_survived, theta_y_out_survived = theta_x_out[survived], theta_y_out[survived]
    dtheta_x = theta_x_out_survived - theta_x_in_survived
    dtheta_y = theta_y_out_survived - theta_y_in_survived

    survived_data = {
        'x_in': x_in_survived, 'y_in': y_in_survived,
        'x_out': x_out_survived, 'y_out': y_out_survived,
        'theta_x_in': theta_x_in_survived, 'theta_y_in': theta_y_in_survived,
        'theta_x_out': theta_x_out_survived, 'theta_y_out': theta_y_out_survived,
        'dtheta_x': dtheta_x, 'dtheta_y': dtheta_y,
        'particle_id': idx_out,
    }
    print(f"Total particles: {len(x_in)}")
    surv_in = np.zeros(particle_id_in.size, dtype=bool)
    surv_in[src] = True
    lost_in = ~surv_in
    print("Not survived:", lost_in.sum(), "| state -333:", lost_mask.sum())

    # ---- detector smearing ----
    rng_smear = np.random.default_rng(seed=S.smear_seed)
    X0_air, L_up, L_down = 303.9, 0.0, 0.0   # m, no air between tracker planes and crystal
    p_GeV = p0c / 1e9
    s_in_x = np.hypot(S.sigma_in[0], highland(p_GeV, L_up / X0_air))
    s_in_y = np.hypot(S.sigma_in[1], highland(p_GeV, L_up / X0_air))
    s_out_x = np.hypot(S.sigma_out[0], highland(p_GeV, L_down / X0_air))
    s_out_y = np.hypot(S.sigma_out[1], highland(p_GeV, L_down / X0_air))
    x_in_meas_all, y_in_meas_all = x_in, y_in
    if S.smear_mode == "float32":
        theta_x_in_meas_all = theta_x_in + rng_smear.standard_normal(theta_x_in.size, dtype=np.float32) * s_in_x
        theta_y_in_meas_all = theta_y_in + rng_smear.standard_normal(theta_y_in.size, dtype=np.float32) * s_in_y
        x_in_meas_all = x_in + rng_smear.standard_normal(x_in.size, dtype=np.float32) * S.sigma_position
        y_in_meas_all = y_in + rng_smear.standard_normal(y_in.size, dtype=np.float32) * S.sigma_position
        theta_x_out_meas = theta_x_out_survived + rng_smear.standard_normal(theta_x_out_survived.size, dtype=np.float32) * s_out_x
        theta_y_out_meas = theta_y_out_survived + rng_smear.standard_normal(theta_y_out_survived.size, dtype=np.float32) * s_out_y
    else:
        theta_x_in_meas_all = theta_x_in + rng_smear.normal(0, s_in_x, theta_x_in.size)
        theta_y_in_meas_all = theta_y_in + rng_smear.normal(0, s_in_y, theta_y_in.size)
        theta_x_out_meas = theta_x_out_survived + rng_smear.normal(0, s_out_x, theta_x_out_survived.size)
        theta_y_out_meas = theta_y_out_survived + rng_smear.normal(0, s_out_y, theta_y_out_survived.size)
    print(f"Smear: s_in = ({s_in_x*1e6:.2f}, {s_in_y*1e6:.2f}) urad, s_out = ({s_out_x*1e6:.2f}, {s_out_y*1e6:.2f}) urad")

    survived_data_smeared = dict(survived_data)
    if S.smear_positions_in_selection:
        survived_data_smeared.update({'x_in': x_in_meas_all[src], 'y_in': y_in_meas_all[src]})
    survived_data_smeared.update({
        'theta_x_in': theta_x_in_meas_all[src], 'theta_y_in': theta_y_in_meas_all[src],
        'theta_x_out': theta_x_out_meas, 'theta_y_out': theta_y_out_meas,
        'dtheta_x': theta_x_out_meas - theta_x_in_meas_all[src],
        'dtheta_y': theta_y_out_meas - theta_y_in_meas_all[src],
    })

    if S.edge_dx_plot:
        _edge_dx_plot(survived_data, crystal_x, crystal_y, crystal_length, bending_angle)

    beam_distribution_plot(x_in, y_in, theta_x_in, theta_y_in, label='all')
    ch_footprint_plot(x_in_survived, y_in_survived, x_out_survived, y_out_survived, dtheta_x,
                      crystal_x, crystal_y, 0.2, bending_angle, label='survived')

    # ---- geometric cut ----
    if S.geometric_cut == "box":
        geometric_mask = lambda x, y: (np.abs(x) < crystal_x / 2) & (np.abs(y) < crystal_y / 2)
    else:
        ec = _G["edge_cut"]
        geometric_mask = lambda x, y: ((x > -crystal_x / 2) & (x < crystal_x / 2 - ec) & (np.abs(y) < crystal_y / 2))
    geometric_hit = geometric_mask(survived_data['x_in'], survived_data['y_in'])
    geometric_hit_all = geometric_mask(x_in, y_in)
    geom_data = apply_selection(survived_data, geometric_hit)
    geom_data_s = apply_selection(survived_data_smeared, geometric_hit)
    print('-' * 50)
    n_s = len(survived_data['x_in'])
    print(f"Survivors hitting the crystal: {geometric_hit.sum()} = {geometric_hit.sum()/n_s*100:.1f}%")
    print(f"Survivors missing the crystal: {(~geometric_hit).sum()} = {(~geometric_hit).sum()/n_s*100:.1f}%")
    n_vr = ((dtheta_x < -0.3 * theta_L) & (dtheta_x > -3 * theta_L)).sum()
    print(f"Volume reflection: {n_vr}/{n_s} = {n_vr/n_s*100:.1f}%")

    # ---- Lindhard cut ----
    lindhard_cut = np.abs(geom_data['theta_x_in']) < (0.5 * theta_L)
    lindhard_all = np.abs(theta_x_in) < (0.5 * theta_L)
    lindhard_cut_s = np.abs(geom_data_s['theta_x_in']) < (0.5 * theta_L)
    lindhard_all_s = np.abs(theta_x_in_meas_all) < (0.5 * theta_L)
    final_data = apply_selection(geom_data, lindhard_cut)
    final_data_s = apply_selection(geom_data_s, lindhard_cut_s)

    # denominator: all particles (lost ones included) that hit the crystal inside the window
    attempted_mask = geometric_hit_all & lindhard_all
    attempted_ids = particle_id_in[attempted_mask]
    n_tot_correct = attempted_mask.sum()
    n_lost_attempted = (~np.isin(attempted_ids, idx_out)).sum()
    attempted_mask_s = geometric_hit_all & lindhard_all_s
    n_tot_correct_s = attempted_mask_s.sum()
    print(f"Lost after geometric + Lindhard cuts: {n_lost_attempted}/{n_tot_correct} = {n_lost_attempted/n_tot_correct*100:.1f}%")

    n_geom = geometric_hit_all.sum()
    f = attempted_mask.sum() / n_geom
    print(f"f = {attempted_mask.sum()}/{n_geom} = {f*100:.1f}%")
    out_win = geometric_hit_all & ~lindhard_all
    P_inel_all = lost_in[geometric_hit_all].sum() / n_geom
    P_inel_out = lost_in[out_win].sum() / out_win.sum()
    P_inel_in = lost_in[attempted_mask].sum() / attempted_mask.sum()
    print(f"P_inel (all on the crystal)      = {P_inel_all*100:.1f}%")
    print(f"P_inel (outside Lindhard window) = {P_inel_out*100:.1f}%")
    print(f"P_inel (inside window)           = {P_inel_in*100:.1f}%")

    # ---- channeling efficiency ----
    n_channeled, n_ch_err, popt, pcov, fit_bin_width = channeling_efficiency(final_data['theta_x_in'], final_data['dtheta_x'])
    n_channeled_s, n_ch_err_s, popt_s, pcov_s, fit_bin_width_s = channeling_efficiency(final_data_s['theta_x_in'], final_data_s['dtheta_x'])

    eff_ns, eff_s = n_channeled / n_tot_correct, n_channeled_s / n_tot_correct_s
    stat_ns, stat_s = n_ch_err / n_tot_correct, n_ch_err_s / n_tot_correct_s
    binom_ns, binom_s = np.sqrt(eff_ns * (1 - eff_ns) / n_tot_correct), np.sqrt(eff_s * (1 - eff_s) / n_tot_correct_s)
    print(f"[not smeared] eff = {n_channeled:.0f}/{n_tot_correct} = ({eff_ns*100:.2f} ± {stat_ns*100:.2f} [fit]) %   (binomial: ±{binom_ns*100:.2f})")
    print(f"[smeared]     eff = {n_channeled_s:.0f}/{n_tot_correct_s} = ({eff_s*100:.2f} ± {stat_s*100:.2f} [fit]) %   (binomial: ±{binom_s*100:.2f})")

    eff3_ns, err3_ns = eff_3sigma(final_data, popt, n_tot_correct)
    eff3_s, err3_s = eff_3sigma(final_data_s, popt_s, n_tot_correct_s)
    print(f"[not smeared] eff(3σ) = ({eff3_ns*100:.2f} ± {err3_ns*100:.2f}) %")
    print(f"[smeared]     eff(3σ) = ({eff3_s*100:.2f} ± {err3_s*100:.2f}) %")

    results = dict(
        bending_angle=bending_angle, crystal_length=crystal_length, theta_L=theta_L,
        eff_fit=eff_ns, eff_fit_err=stat_ns, eff_fit_s=eff_s, eff_fit_err_s=stat_s,
        eff3=eff3_ns, eff3_err=err3_ns, eff3_s=eff3_s, eff3_err_s=err3_s,
        popt=popt, popt_s=popt_s, n_tot=n_tot_correct, n_tot_s=n_tot_correct_s,
        final_data=final_data, final_data_s=final_data_s, geom_data_s=geom_data_s,
    )

    if S.bootstrap:
        results["boot_err"], _ = efficiency_bootstrap(final_data['dtheta_x'], n_tot_correct)
        results["boot_err_s"], _ = efficiency_bootstrap(final_data_s['dtheta_x'], n_tot_correct_s)

    if S.dechanneling:
        results["L_D_s"], results["L_D_err_s"], *_ = dechanneling_length(
            final_data_s['dtheta_x'], popt_s, hist_range=S.dechanneling_range_urad,
            lo=S.dechanneling_lo, tag='smeared')

    # ---- plots ----
    popt_entered = popt if S.scan_entered_popt == "original" else popt_s
    angular_scan_plot(geom_data_s['theta_x_in'], geom_data_s['theta_x_out'], theta_L, label='entered',
                      popt=popt_entered, fit_bin_width=fit_bin_width_s)
    angular_scan_plot(final_data_s['theta_x_in'], final_data_s['theta_x_out'], theta_L, label='smeared',
                      popt=popt_s, fit_bin_width=fit_bin_width_s)
    if S.smear_plot_eff:
        smear_comparison_plot(final_data['dtheta_x'], final_data_s['dtheta_x'], label='final_x',
                              eff=(eff3_ns, err3_ns), eff_s=(eff3_s, err3_s))
    else:
        smear_comparison_plot(final_data['dtheta_x'], final_data_s['dtheta_x'], label='final_x')
    smear_comparison_plot2(survived_data['theta_x_in'], survived_data_smeared['theta_x_in'],
                           survived_data['theta_y_in'], survived_data_smeared['theta_y_in'])
    for ax, th, th_m, s in [('x', theta_x_in, theta_x_in_meas_all, s_in_x), ('y', theta_y_in, theta_y_in_meas_all, s_in_y)]:
        print(f"theta_{ax}: sigma original = {th.std()*1e6:.2f} urad, smeared = {th_m.std()*1e6:.2f} urad, "
              f"expected = {np.hypot(th.std(), s)*1e6:.2f} urad")

    if S.maps:
        mu_ns, sig_ns = popt[1], abs(popt[2])
        efficiency_maps(x_in[attempted_mask], y_in[attempted_mask],
                        final_data['x_in'], final_data['y_in'], final_data['dtheta_x'],
                        mu_ns, sig_ns, crystal_x, crystal_y, nx_bins=5, ny_bins=7, tag='original')
        profiles_plot(x_in[attempted_mask], y_in[attempted_mask], theta_x_in[attempted_mask],
                      final_data, mu_ns, sig_ns, crystal_x, crystal_y, theta_L, tag='original')
        mu_s, sig_s = popt_s[1], abs(popt_s[2])
        efficiency_maps(x_in[attempted_mask_s], y_in[attempted_mask_s],
                        final_data_s['x_in'], final_data_s['y_in'], final_data_s['dtheta_x'],
                        mu_s, sig_s, crystal_x, crystal_y, nx_bins=5, ny_bins=7, tag='smeared')
        profiles_plot(x_in[attempted_mask_s], y_in[attempted_mask_s], theta_x_in_meas_all[attempted_mask_s],
                      final_data_s, mu_s, sig_s, crystal_x, crystal_y, theta_L, tag='smeared')

    if S.output_folder is not None:
        _save_results_json(S, results)

    if S.save_npy and S.output_folder is not None:
        np.save(f'{S.output_folder}/dtheta_x_final_smeared_{S.routine}.npy', final_data_s['dtheta_x'])
        print(f"Saved dtheta_x for {S.routine} in {S.output_folder}")

    print('=' * 50)
    if S.output_folder is not None:
        print(f"Plots saved in {S.output_folder}")
    return results


def _save_results_json(S, res):
    """Numbers of the run in <output_folder>/results_<routine>.json (read by compare/)."""
    import json
    keys = ["bending_angle", "crystal_length", "theta_L", "eff_fit", "eff_fit_err", "eff_fit_s", "eff_fit_err_s",
            "eff3", "eff3_err", "eff3_s", "eff3_err_s", "n_tot", "n_tot_s", "boot_err", "boot_err_s", "L_D_s", "L_D_err_s"]
    out = {k: float(res[k]) for k in keys if k in res}
    out["peak_urad"] = float(res["popt"][1] * 1e6); out["sigma_urad"] = float(abs(res["popt"][2]) * 1e6)
    out["peak_urad_s"] = float(res["popt_s"][1] * 1e6); out["sigma_urad_s"] = float(abs(res["popt_s"][2]) * 1e6)
    out["npz_file"] = os.path.basename(str(S.npz_file))
    path = f"{S.output_folder}/results_{S.routine}.json"
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Results saved in {path}")


def append_csv(csv_file, header, row):
    """Append one row to a CSV, writing the header (if any) when the file is new."""
    import csv
    new = not os.path.exists(csv_file)
    with open(csv_file, "a", newline="") as f:
        w = csv.writer(f)
        if new and header:
            w.writerow(header)
        w.writerow(row)
    print(f"Row appended to {csv_file}")


def npz_argument(default):
    """Input file: the value after --npz on the command line, otherwise `default`."""
    import sys
    if "--npz" in sys.argv:
        return sys.argv[sys.argv.index("--npz") + 1]
    return default
