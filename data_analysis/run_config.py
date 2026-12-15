"""
Run-dependent parameters of the H8 analysis.

Only the beam momentum and the crystal geometry are typed in by hand. Everything
else is derived:
  - deflection_peak : position of the channeling peak, found in the data of each run
                      (find_deflection_peak)
  - theta_L         : Lindhard critical angle for Si(110), corrected for the crystal
                      curvature, computed from the momentum and the measured bending
                      angle (lindhard_angle_urad)
  - delta_x         : x shift of the channeled particles at the crystal plane,
                      0.5 * L * theta_b (used to compare upstream and downstream footprints)

All angles in urad, lengths in mm, momenta in GeV/c.
"""
import math

import ROOT

# ---- crystal (long Si crystal, CERN production) ----
CRYSTAL_LENGTH_MM = 74.0    # along the beam
CRYSTAL_WIDTH_MM = 12.8     # extent along y (used for the sliding-window cut in y)
CRYSTAL_HEIGHT_MM = 2.0     # extent along x (used for the sliding-window cut in x)

# ---- beam momentum of each run ----
BEAM_MOMENTUM_GEV = {
    8430: 180.0,
    8431: 180.0,
    8650: 150.0,   # taken at 150 GeV/c because of a magnet issue
    8655: 180.0,
    8656: 180.0,
}

# ---- physics constants for Si(110) ----
SI110_TWO_U0_EV = 32.0               # 2 * U0, depth of the planar potential well
CRITICAL_FIELD_GEV_PER_CM = 5.7      # pv / R_c (Tsyganov critical radius)

# upper end of all Delta theta_x histograms
MAX_DELTATHETA_URAD = 8000.0


def lindhard_angle_urad(p_GeV, bending_angle_urad, length_mm=CRYSTAL_LENGTH_MM):
    """Lindhard angle of a bent crystal: theta_c * (1 - R_c / R)."""
    theta_c = math.sqrt(SI110_TWO_U0_EV / (p_GeV * 1e9)) * 1e6           # urad
    r_critical_mm = p_GeV / CRITICAL_FIELD_GEV_PER_CM * 10.0              # cm -> mm
    r_bending_mm = length_mm / (bending_angle_urad * 1e-6)
    return theta_c * (1.0 - r_critical_mm / r_bending_mm)


def find_deflection_peak(df, search_min=1000.0, search_max=MAX_DELTATHETA_URAD, tag="peak"):
    """Position of the channeling peak in Deltatheta_x [urad].

    1. coarse histogram (10 urad bins) above search_min: the highest bin is the
       channeling peak (the amorphous peak at 0 is excluded by search_min)
    2. two Gaussian fits in +-2 sigma around it to refine the position
    """
    n_bins = int((search_max - search_min) / 10.0)
    h = df.Histo1D((f"h_peak_search_{tag}", "", n_bins, search_min, search_max), "Deltatheta_x").GetValue()
    mean = h.GetBinCenter(h.GetMaximumBin())
    sigma = 30.0
    for i in range(2):
        f = ROOT.TF1(f"f_peak_search_{tag}_{i}", "gaus", mean - 2 * sigma, mean + 2 * sigma)
        f.SetParameters(h.GetMaximum(), mean, sigma)
        h.Fit(f, "RQ0")
        mean, sigma = f.GetParameter(1), abs(f.GetParameter(2))
    return mean


def get_run_parameters(run, df):
    """Parameters of one run. `df` must contain the column Deltatheta_x [urad]
    (single-track events)."""
    if run not in BEAM_MOMENTUM_GEV:
        raise ValueError(f"Run {run} not configured: add its momentum to BEAM_MOMENTUM_GEV in run_config.py")

    p_GeV = BEAM_MOMENTUM_GEV[run]
    deflection_peak = find_deflection_peak(df, tag=str(run))
    theta_L = lindhard_angle_urad(p_GeV, deflection_peak)

    parameters = {
        "run": run,
        "p_GeV": p_GeV,
        "deflection_peak": deflection_peak,
        "theta_L": theta_L,
        "width": CRYSTAL_WIDTH_MM,
        "height": CRYSTAL_HEIGHT_MM,
        "delta_x": 0.5 * CRYSTAL_LENGTH_MM * deflection_peak * 1e-6,
        "max_value": MAX_DELTATHETA_URAD,
    }
    print(f"Run {run}: p = {p_GeV:.0f} GeV/c, deflection peak = {deflection_peak:.1f} urad, "
          f"theta_L = {theta_L:.3f} urad, delta_x = {parameters['delta_x']:.4f} mm")
    return parameters
