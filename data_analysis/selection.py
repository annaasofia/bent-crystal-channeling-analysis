"""
Data loading and event selection shared by compute_channeling.py, compute_edges1.py
and compute_edges2.py.
"""
import ROOT

from paths import data_file

TREE_NAME = "simpleEvent"


def setup_root():
    """Multithreading for RDataFrame and default ROOT style."""
    ROOT.ROOT.EnableImplicitMT()
    ROOT.gStyle.SetOptStat(0)
    ROOT.gStyle.SetPalette(ROOT.kBird)


def define_columns(df):
    """Angles in urad (raw data are in rad) and deflections Delta theta = theta_out - theta_in."""
    return (df
        .Define("thetaIn_x", "Tracks.thetaIn_x * 1e6")
        .Define("thetaIn_y", "Tracks.thetaIn_y * 1e6")
        .Define("Deltatheta_x", "(Tracks.thetaOut_x - Tracks.thetaIn_x) * 1e6")
        .Define("Deltatheta_y", "(Tracks.thetaOut_y - Tracks.thetaIn_y) * 1e6")
        .Define("DeltathetaErr_x", "sqrt(Tracks.thetaInErr_x * Tracks.thetaInErr_x + Tracks.thetaOutErr_x * Tracks.thetaOutErr_x) * 1e6")
        .Define("DeltathetaErr_y", "sqrt(Tracks.thetaInErr_y * Tracks.thetaInErr_y + Tracks.thetaOutErr_y * Tracks.thetaOutErr_y) * 1e6"))


def filter_single_track(df):
    """Keep only clean events with exactly one reconstructed track."""
    return df.Filter("SingleTrack == 1", "Single track")


def load_run(run):
    """Open the ROOT file of a run.

    Returns (df_all, df_phys):
      df_all  -- every event, with the derived columns of define_columns()
      df_phys -- single-track events only (starting point of every analysis)
    """
    setup_root()
    filename = data_file(run)
    print("=" * 50)
    print(f"Analyzing {filename} ...")
    df_all = define_columns(ROOT.RDataFrame(TREE_NAME, filename))
    return df_all, filter_single_track(df_all)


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
