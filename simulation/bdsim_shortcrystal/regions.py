"""
Short crystal (50 urad): angular scan Delta theta_x vs theta_x,in with the interaction
regions (AM amorphous, TR transition, DCH dechanneling, CH channeling, VC volume capture,
VR volume reflection), found by 2D Gaussian fits of the peaks. Used by plot_simulation.py.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm, ListedColormap, BoundaryNorm
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Ellipse
from scipy.optimize import curve_fit

viridis_yellow = "#fde725"
viridis_green = "#5ec962"
viridis_teal = "#21918c"
viridis_purple = "#440154"

output_folder = "plots"   # set by plot_simulation.py

CLASS_NAMES = ['AM', 'TR', 'DCH', 'CH', 'VC', 'VR']
CLASS_CODE = {'AM': 0, 'TR': 1, 'DCH': 2, 'CH': 3, 'VC': 4, 'VR': 5}

def angular_scan_regions_plot_old(theta_x_in, dtheta_x, theta_L, theta_b, mu, sigma,
                              n_sigma=3, ch_frac=0.5, am_edge=1.0, vr_edge=1.0,
                              xlim=(-100, 100), ylim=(-75, 95), nbins_y=170,
                              label='', angle_unit='urad'):
    """
    Finestre in theta_in:  AM: < -am_edge*theta_L | CH: |theta_in| < ch_frac*theta_L | VR: > vr_edge*theta_L
    CH  = nella finestra CH e |dtheta - mu| < n_sigma*sigma
    DCH = nella finestra CH, tra n_sigma*sigma_AM e mu - n_sigma*sigma
    """
    scale = 1e6 if angle_unit == 'urad' else 1.0
    th, dth = theta_x_in * scale, dtheta_x * scale
    thL, thb = theta_L * scale, theta_b * scale
    mu_u, sig_u = mu * scale, sigma * scale

    am_win = th < -am_edge * thL
    ch_win = np.abs(th) < ch_frac * thL
    vr_win = th > vr_edge * thL

    # larghezza dell'AM (MAD) per separare DCH dalla componente non deflessa
    sig_am = 1.4826 * np.median(np.abs(dth[am_win] - np.median(dth[am_win]))) if am_win.any() else 0.0

    is_ch = ch_win & (np.abs(dth - mu_u) < n_sigma * sig_u)
    is_dch = ch_win & (dth < mu_u - n_sigma * sig_u) & (dth > n_sigma * sig_am)

    c_am, c_dch, c_ch, c_vr = viridis_purple, viridis_teal, viridis_green, viridis_yellow
    colors = plt.cm.viridis(np.linspace(0, 1, 6))
    cmap = ListedColormap(colors)
    norm = BoundaryNorm(np.arange(-0.5, 6.5, 1), cmap.N)

    fig = plt.figure(figsize=(15, 6))
    gs = fig.add_gridspec(1, 4, width_ratios=[3.2, 1, 1, 1], wspace=0.08)
    ax0 = fig.add_subplot(gs[0])
    axs = [fig.add_subplot(gs[i], sharey=ax0) for i in (1, 2, 3)]

    # --- sinistra: angular scan ---
    h = ax0.hist2d(th, dth, bins=300, range=[xlim, ylim], cmap='viridis', norm=LogNorm(), rasterized=True)
    # fig.colorbar(h[3], ax=ax0, pad=0.01, label='Counts')
    for (a, b, c) in [(xlim[0], -am_edge * thL, "orange"),
                      (-ch_frac * thL, ch_frac * thL, "red"),
                      (vr_edge * thL, xlim[1], "darkred")]:
        ax0.axvspan(a, b, color=c, alpha=0.12, lw=0)
        ax0.axvline(a, color=c, lw=1.5); ax0.axvline(b, color=c, lw=1.5)
    ax0.axhline(0, color='gray', lw=0.8, ls='--')
    ax0.axhline(thb, color='gray', lw=0.8, ls='--')
    ax0.set_xlim(xlim); ax0.set_ylim(ylim)
    ax0.set_xlabel(r'Impact angle $\theta_{in}$ [$\mu$rad]')
    ax0.set_ylabel(r'Deflection angle $\Delta\theta_x$ [$\mu$rad]')
    ax0.set_title('Angular scan')

    # tick: numerici lontani da 0 + ±1/2 theta_L (etichette spostate verso l'esterno per non sovrapporsi)
    half = 0.5 * thL
    far = [t for t in ax0.get_xticks() if xlim[0] <= t <= xlim[1] and abs(t) > 5 * half]
    ticks = sorted(far + [-half, half])
    ax0.set_xticks(ticks)
    ax0.set_xticklabels([r'$-\frac{1}{2}\theta_L$' if np.isclose(t, -half) else
                         r'$\frac{1}{2}\theta_L$' if np.isclose(t, half) else f'{t:g}' for t in ticks])
    for lbl, t in zip(ax0.get_xticklabels(), ticks):
        if np.isclose(t, -half): lbl.set_ha('right')
        if np.isclose(t, half): lbl.set_ha('left')

    # --- destra: proiezioni ---
    bins = np.linspace(ylim[0], ylim[1], nbins_y + 1)
    axs[0].hist(dth[am_win], bins=bins, orientation='horizontal', color=c_am, rasterized=True)
    axs[1].hist(dth[is_dch], bins=bins, orientation='horizontal', color=c_dch, label='DCH', rasterized=True)
    axs[1].hist(dth[is_ch], bins=bins, orientation='horizontal', color=c_ch, label='CH', rasterized=True)
    axs[2].hist(dth[vr_win], bins=bins, orientation='horizontal', color=c_vr, rasterized=True)
    for ax, name, c in zip(axs, ['AM', 'CH', 'VR'], [c_am, c_ch, c_vr]):
        ax.axhline(0, color='gray', lw=0.8, ls='--')
        ax.axhline(thb, color='gray', lw=0.8, ls='--')
        ax.set_title(name, color=c, loc='left')
        ax.set_xlabel('Counts')
        ax.tick_params(labelleft=False)
        for sp in ax.spines.values():
            sp.set_edgecolor(c); sp.set_linewidth(2)

    # # legenda esterna come nella figura di riferimento: colorbar discreta con i nomi delle classi
    # cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), ax=axs, pad=0.03, fraction=0.06,
    #                   ticks=np.arange(6))
    # cb.ax.set_yticklabels(CLASS_NAMES)

    n_tot = len(th)
    print(f"[{label}] AM: {am_win.sum()} | CH win: {ch_win.sum()} (CH {is_ch.sum()}, DCH {is_dch.sum()}) | VR: {vr_win.sum()}  (tot {n_tot})")

    plt.savefig(f'{output_folder}/angular_scan_regions_{label}.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_folder}/angular_scan_regions_{label}.pdf', bbox_inches='tight')
    plt.close(fig)


def _g2d(xy, A, mx, my, sx, sy):
    x, y = xy
    return A * np.exp(-0.5 * (((x - mx) / sx) ** 2 + ((y - my) / sy) ** 2))

def fit_gauss2d(x, y, box, nbins=50):
    """Fit gaussiano 2D (assi allineati) dell'istogramma 2D di (x, y) dentro box=(x0, x1, y0, y1).
    Fit pesato Poisson, mu vincolati dentro la box. Ritorna [A, mx, my, sx, sy] o None."""
    x0, x1, y0, y1 = box
    m = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    if m.sum() < 100:
        return None
    H, xe, ye = np.histogram2d(x[m], y[m], bins=nbins, range=[[x0, x1], [y0, y1]])
    xc, yc = 0.5 * (xe[1:] + xe[:-1]), 0.5 * (ye[1:] + ye[:-1])
    X, Y = np.meshgrid(xc, yc, indexing='ij')
    p0 = [H.max(), x[m].mean(), y[m].mean(), x[m].std(), y[m].std()]
    lo = [0, x0, y0, 1e-3 * (x1 - x0), 1e-3 * (y1 - y0)]
    hi = [np.inf, x1, y1, 2 * (x1 - x0), 2 * (y1 - y0)]
    popt, _ = curve_fit(_g2d, (X.ravel(), Y.ravel()), H.ravel(), p0=p0,
                        sigma=np.sqrt(np.maximum(H.ravel(), 1.0)), bounds=(lo, hi), maxfev=20000)
    return popt

def fit_region_peaks(th, dth, thL, mu_ch, sig_ch, xlim, ylim, am_dth=40.0, vr_th_min=0.0,
                     ch_fit_frac=1.0, n_seed=5, nbins=50, ch_use_1d=True):
    """Trova i 3 picchi (AM, CH, VR) con un fit gaussiano 2D nella loro regione di partenza
    (il VC non si fitta, vedi classify_peaks). Tutto in µrad. Regioni di partenza:
      AM: theta_in < 0,            dtheta < am_dth
      CH: |theta_in| < ch_fit_frac*theta_L,  |dtheta - mu_ch| < n_seed*sig_ch
      VR: theta_in > vr_th_min,    dtheta < 0
    """
    boxes = {'AM': (xlim[0], 0.0, ylim[0], am_dth),
             'CH': (-ch_fit_frac * thL, ch_fit_frac * thL, mu_ch - n_seed * sig_ch, mu_ch + n_seed * sig_ch),
             'VR': (vr_th_min, xlim[1], ylim[0], 0.0)}
    fits = {}
    for name, box in boxes.items():
        try:
            p = fit_gauss2d(th, dth, box, nbins)
        except (RuntimeError, ValueError) as e:
            print(f"  fit 2D {name}: fallito ({e})"); continue
        if p is None:
            print(f"  fit 2D {name}: statistica insufficiente"); continue
        fits[name] = dict(A=p[0], mx=p[1], my=p[2], sx=p[3], sy=p[4])
        print(f"  {name}: mu = ({p[1]:.1f}, {p[2]:.1f}) urad | sigma = ({p[3]:.1f}, {p[4]:.1f}) urad")
    if ch_use_1d and 'CH' in fits:
        # il fit 2D gonfia sigma_y perché la coda di dechanneling è dentro la regione: per Δθ si usa il picco del fit 1D
        fits['CH']['my'], fits['CH']['sy'] = mu_ch, sig_ch
        print(f"  CH: mu_y, sigma_y sostituiti dal fit 1D -> ({mu_ch:.1f}, {sig_ch:.1f}) urad")
    return fits

# def classify_peaks(th, dth, fits, thL, n_sigma=3, dch_frac=1.0, ch_x_max=None, vc_edge=1.0, vr_frac=0.5):
#     """Tutto in µrad. Ordine di assegnazione (le regole successive sovrascrivono le precedenti):
#     1. AM, CH, VR: entro n_sigma (ellisse) del picco fittato; se in più ellissi vince il picco più vicino (in sigma).
#     2. VR  : anche fuori dall'ellisse, purché theta_in > vr_frac*theta_L e dtheta < 0
#     3. VC  : theta_in > vc_edge*theta_L e dtheta > 0 (nessun fit, taglio semplice)
#     4. DCH : TUTTE le particelle con |theta_in| < dch_frac*theta_L che non sono CH (sovrascrive AM, VR, TR)
#     TR : il resto
#     """
#     cls = np.full(th.shape, CLASS_CODE['TR'], dtype=np.int8)
#     best_r = np.full(th.shape, np.inf)
#     for name in ('AM', 'CH', 'VR'):
#         if name not in fits:
#             continue
#         f = fits[name]
#         r = np.hypot((th - f['mx']) / f['sx'], (dth - f['my']) / f['sy'])
#         upd = (r < n_sigma) & (r < best_r)
#         if name == 'CH' and ch_x_max is not None:      # il canalizzato vive solo nella finestra di Lindhard
#             upd &= np.abs(th) < ch_x_max
#         cls[upd] = CLASS_CODE[name]
#         best_r[upd] = r[upd]
#     cls[(th > vr_frac * thL) & (dth < 0)] = CLASS_CODE['VR']
#     cls[(th > vc_edge * thL) & (dth > 0)] = CLASS_CODE['VC']
#     cls[(cls != CLASS_CODE['CH']) & (np.abs(th) < dch_frac * thL)] = CLASS_CODE['DCH']
#     return cls

def classify_peaks(th, dth, fits, thL, n_sigma=2.5, vc_th_min=25.0):
    """
    Classificazione particelle (tutto in µrad):
    - VC: solo th > vc_th_min e dth > 0 (sovrascrive tutto il resto in quell'area)
    - AM: th < -1/2 theta_L (tutta l'area a sx) + ellisse a n_sigma
    - VR: (th > 1/2 theta_L e dth < 0) + ellisse a n_sigma
    - CH: ellisse a n_sigma (limitata rigorosamente a |th| <= 1/2 theta_L)
    - DCH: area rimanente in |th| <= 1/2 theta_L che non è CH e non è nelle code (ellissi) di AM/VR
    """
    cls = np.full(th.shape, CLASS_CODE['TR'], dtype=np.int8)
    
    in_am = np.zeros(th.shape, dtype=bool)
    in_ch = np.zeros(th.shape, dtype=bool)
    in_vr = np.zeros(th.shape, dtype=bool)

    cx_vc, cy_vc = 42.5, 20.0
    a_vc = np.hypot(65 - 20, 0 - 40) / 2.0
    b_vc = 15.0  
    theta_vc = np.arctan2(0 - 40, 65 - 20) 
    dx_vc = th - cx_vc
    dy_vc = dth - cy_vc
    x_rot = dx_vc * np.cos(theta_vc) + dy_vc * np.sin(theta_vc)
    y_rot = -dx_vc * np.sin(theta_vc) + dy_vc * np.cos(theta_vc)
    vc_mask = ((x_rot / a_vc)**2 + (y_rot / b_vc)**2 <= 1.0) #& (th > 20) & (dth > 0)
    
    # vc_mask = (th > vc_th_min) & (dth > 0) 
    cls[vc_mask] = CLASS_CODE['VC']
    
    if 'AM' in fits:
        f = fits['AM']
        r_am = np.hypot((th - f['mx']) / f['sx'], (dth - f['my']) / f['sy'])
        # in_am = (np.hypot((th - f['mx']) / f['sx'], (dth - f['my']) / f['sy']) < 2.5)
        in_am = ((th < -0.5 * thL) & (r_am < 3.0)) | ((th >= -0.5 * thL) & (r_am < 2.0))
    if 'CH' in fits:
        f = fits['CH']
        # in_ch = (np.hypot((th - f['mx']) / f['sx'], (dth - f['my']) / f['sy']) < 2.0) #& (np.abs(th) <= 0.5 * thL)
        ch_angle_deg = 25.0  
        alpha = np.radians(ch_angle_deg)
        dx_ch = th - f['mx']
        dy_ch = dth - f['my']
        x_rot_ch = dx_ch * np.cos(alpha) + dy_ch * np.sin(alpha)
        y_rot_ch = -dx_ch * np.sin(alpha) + dy_ch * np.cos(alpha)
        r_ch = np.hypot(x_rot_ch / f['sx'], y_rot_ch / f['sy'])
        in_ch = (r_ch < 2.5) #& (np.abs(th) <= 0.5 * thL)
    if 'VR' in fits:
        f = fits['VR']
        in_vr = (np.hypot((th - f['mx']) / f['sx'], (dth - f['my']) / f['sy']) < 2.0)

    # 2. Assegna AM e VR unendo l'area geometrica "oltre" e la rispettiva ellisse
    is_am = in_am | (th < 0)# & (dth < 40e-6))  # dth < 500 urad per evitare di prendere le code di CH
    is_vr = in_vr | ((th > 0) & (dth < -20))
    
    cls[is_am] = CLASS_CODE['AM']
    cls[is_vr] = CLASS_CODE['VR']
    cls[in_ch] = CLASS_CODE['CH']
    
    # 4. Dechanneling: tutto lo spazio residuo dentro Lindhard che non è stato assegnato
    dch_mask = (np.abs(th) <= thL) & (cls == CLASS_CODE['TR']) & (dth > 0) & (dth < fits['CH']['my'])
    cls[dch_mask] = CLASS_CODE['DCH']
    
    return cls


def angular_scan_regions_plot(theta_x_in, dtheta_x, theta_L, theta_b, mu, sigma,
                              n_sigma=2.5, vc_th_min=25.0, am_dth=40e-6, vr_th_min=0.0, ch_fit_frac=1.0,
                              xlim=(-100, 100), ylim=(-75, 95), nbins_y=170,
                              show_ellipses=False, max_points=300000, label='', angle_unit='urad'):
    
    scale = 1e6 if angle_unit == 'urad' else 1.0
    th, dth = theta_x_in * scale, dtheta_x * scale
    thL, thb = theta_L * scale, theta_b * scale

    print(f"[{label}] fit gaussiani 2D dei picchi:")
    fits = fit_region_peaks(th, dth, thL, mu * scale, sigma * scale, xlim, ylim,
                            am_dth * scale, vr_th_min * scale, ch_fit_frac)
                            
    # Chiamata alla nuova funzione di classificazione
    cls = classify_peaks(th, dth, fits, thL, n_sigma=n_sigma, vc_th_min=vc_th_min)

    colors = plt.cm.viridis(np.linspace(0, 1, 6))
    cmap = ListedColormap(colors)
    norm = BoundaryNorm(np.arange(-0.5, 6.5, 1), cmap.N)

    # Finestre per gli istogrammi 1D sulla destra
    win = {'AM': th < -0.5 * thL,
           'CH': np.abs(th) <= 0.5 * thL,
           'VR': th > 0.5 * thL}
    win_color = {'AM': 'orange', 'CH': 'red', 'VR': '#800020'}

    fig = plt.figure(figsize=(15, 6))
    gs = fig.add_gridspec(1, 4, width_ratios=[3.2, 1, 1, 1], wspace=0.08)
    ax0 = fig.add_subplot(gs[0])
    axs = [fig.add_subplot(gs[i], sharey=ax0) for i in (1, 2, 3)]

    # --- Scatter ---
    rng = np.random.default_rng(0)
    sel = np.arange(len(th)) if len(th) <= max_points else rng.choice(len(th), max_points, replace=False)
    counts = np.bincount(cls, minlength=6)
    
    for k in np.argsort(-counts):
        m = sel[cls[sel] == k]
        ax0.scatter(th[m], dth[m], s=1, color=colors[k], rasterized=True, linewidths=0)
        
    if show_ellipses:
        for name, f in fits.items():
            ax0.add_patch(Ellipse((f['mx'], f['my']), 2 * n_sigma * f['sx'], 2 * n_sigma * f['sy'],
                                  fill=False, ec='white', lw=2.5, zorder=4))
            ax0.add_patch(Ellipse((f['mx'], f['my']), 2 * n_sigma * f['sx'], 2 * n_sigma * f['sy'],
                                  fill=False, ec=colors[CLASS_CODE[name]], lw=1.2, ls='--', zorder=5))
                                  
    # for edge, c in [(-0.5 * thL, win_color['AM']), (-0.5 * thL, win_color['CH']),
    #                 (0.5 * thL, win_color['CH']), (0.5 * thL, win_color['VR'])]:
    #     ax0.axvline(edge, color=c, lw=1.5)
        
        
    ax0.axhline(0, color='gray', lw=0.8, ls='--')
    ax0.axhline(thb, color='gray', lw=0.8, ls='--')
    ax0.set_xlim(xlim); ax0.set_ylim(ylim)
    ax0.set_xlabel(r'Impact angle $\theta_{in}$ [$\mu$rad]')
    ax0.set_ylabel(r'Deflection angle $\Delta\theta_x$ [$\mu$rad]')
    ax0.set_title('Angular scan')

    half = 0.5 * thL
    far = [t for t in ax0.get_xticks() if xlim[0] <= t <= xlim[1] and abs(t) > 5 * half]
    ticks = sorted(far + [-half, half])
    ax0.set_xticks(ticks)
    ax0.set_xticklabels([r'$-\frac{1}{2}\theta_L$' if np.isclose(t, -half) else
                         r'$\frac{1}{2}\theta_L$' if np.isclose(t, half) else f'{t:g}' for t in ticks])
    for lbl, t in zip(ax0.get_xticklabels(), ticks):
        if np.isclose(t, -half): lbl.set_ha('right')
        if np.isclose(t, half): lbl.set_ha('left')

    cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), ax=axs, pad=0.03, fraction=0.06,
                      ticks=np.arange(6))
    cb.ax.set_yticklabels(CLASS_NAMES)

    # --- Istogrammi a barre a destra ---
    bins = np.linspace(ylim[0], ylim[1], nbins_y + 1)
    for ax, name in zip(axs, ['AM', 'CH', 'VR']):
        w = win[name]
        for k in np.argsort(-np.bincount(cls[w], minlength=6)):
            v = dth[w & (cls == k)]
            if len(v):
                ax.hist(v, bins=bins, orientation='horizontal', color=colors[k], rasterized=True,)
        ax.axhline(0, color='gray', lw=0.8, ls='--')
        ax.axhline(thb, color='gray', lw=0.8, ls='--')
        ax.set_title(name, color=win_color[name], loc='left')
        ax.set_xlabel('Counts')
        ax.tick_params(labelleft=False)
        for sp in ax.spines.values():
            sp.set_edgecolor(win_color[name]); sp.set_linewidth(2)

    print(f"[{label}] classi: " + ', '.join(f"{n} {c}" for n, c in zip(CLASS_NAMES, counts)) +
          f" | finestre: AM {win['AM'].sum()}, CH {win['CH'].sum()}, VR {win['VR'].sum()}")

    plt.savefig(f'{output_folder}/angular_scan_regions_{label}.png', dpi=300, bbox_inches='tight')
    plt.savefig(f'{output_folder}/angular_scan_regions_{label}.pdf', bbox_inches='tight')
    plt.close(fig)
    return fits
