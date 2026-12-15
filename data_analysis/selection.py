"""
Event selection steps shared by compute_channeling.py, compute_edges1.py and compute_edges2.py.
"""
import ROOT


def preliminary_cut_on_deltatheta(df, deflection_peak, sigma_mult=3.0, tag="nominal"):
    """Select (roughly) the channeled particles: Deltatheta_x > mean - sigma_mult * sigma
    of a Gaussian fitted in +-500 urad around the channeling peak."""
    h_defl_before = df.Histo1D((f"h_defl_before_{tag}", "Angular Deflection; #Delta#theta_{x} [#murad]; Counts",
                                500, -2000, deflection_peak + 1000), "Deltatheta_x")
    h_defl_val = h_defl_before.GetValue()

    pre_fit = ROOT.TF1(f"pre_fit_{tag}", "gaus", deflection_peak - 500, deflection_peak + 500)
    h_defl_val.Fit(pre_fit, "RQ0")
    pre_mean = pre_fit.GetParameter(1); pre_sigma = pre_fit.GetParameter(2)
    preliminary_cut = pre_mean - sigma_mult * pre_sigma
    df_cut = df.Filter(f"Deltatheta_x > {preliminary_cut}", "Preliminary cut on Deltatheta_x to select channeled particles")
    return df_cut, preliminary_cut
