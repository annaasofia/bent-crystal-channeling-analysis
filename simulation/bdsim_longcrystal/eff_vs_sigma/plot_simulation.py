"""
Long crystal: channeling efficiency vs detector resolution (smearing).

    python plot_simulation.py <bdsim|xcoll> <sigma_in [urad]> <sigma_out [urad]>

Appends one row to values_<routine>.csv (sigma_in, sigma_out, efficiency from the fit and
from the +-3 sigma count, smeared sample). plot_values.py draws the curve.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parents[1]
sys.path.insert(0, str(SIM / "common"))
from sim_analysis import Settings, analyse, append_csv, npz_argument

ROUTINE = sys.argv[1] if len(sys.argv) > 1 else "bdsim"
SIGMA_THETA_IN = sys.argv[2] if len(sys.argv) > 2 else 9
SIGMA_THETA_OUT = sys.argv[3] if len(sys.argv) > 3 else 9
INPUT = {
    "bdsim": SIM / "bdsim_longcrystal/runs/cry2_merged6_slim.npz",
    "xcoll": SIM / "xcoll_longcrystal/runs/cry2_20261112_10.npz",
}

res = analyse(Settings(
    npz_file=str(npz_argument(INPUT[ROUTINE])), routine=ROUTINE, output_folder=str(HERE / "plots"),
    sigma_in=(float(SIGMA_THETA_IN) * 1e-6,) * 2, sigma_out=(float(SIGMA_THETA_OUT) * 1e-6,) * 2,
    edge_cut_right=0.22e-3, fit_lo_urad=5990, fit_hi_offset_urad=50,
    scan_full=(-750, 6200), scan_zoom=(5950, 6050),
    edge_dx_plot=True,
    dechanneling=True, dechanneling_lo=1000e-6, dechanneling_range_urad=(-750, 6200),
    save_npy=False,
))

append_csv(HERE / f"values_{ROUTINE}.csv",
           ["sigma_in", "sigma_out", "efficiency gaus", "efficiency_err", "efficiency 3σ", "efficiency_err_3"],
           [SIGMA_THETA_IN, SIGMA_THETA_OUT, round(res["eff_fit_s"] * 100, 1), round(res["eff_fit_err_s"] * 100, 1),
            round(res["eff3_s"] * 100, 1), round(res["eff3_err_s"] * 100, 1)])
