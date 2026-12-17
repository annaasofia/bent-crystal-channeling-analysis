"""
TWOCRYST TCCP crystal (70 mm, 7 mrad): analysis of the BDSIM or Xcoll sample.

    python plot_simulation.py <bdsim|xcoll> [sigma_in] [sigma_out] [--csv]

sigma_in / sigma_out: detector angular resolution [urad] (default 4.5 and 7.2, as in the
TWOCRYST H8 setup). With --csv one row (sigma_in, sigma_out, efficiencies) is appended to
eff_vs_smear/values_diff_xcoll.csv, the efficiency map of eff_vs_smear/plot_values.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from sim_analysis import Settings, analyse, append_csv, npz_argument

args = [a for a in sys.argv[1:] if not a.startswith("--")]
ROUTINE = args[0] if len(args) > 0 else "bdsim"
SIGMA_THETA_IN = args[1] if len(args) > 1 else 4.5
SIGMA_THETA_OUT = args[2] if len(args) > 2 else 7.2

res = analyse(Settings(
    npz_file=str(npz_argument(HERE / f"long_{ROUTINE}.npz")), routine=ROUTINE,
    output_folder=str(HERE / f"plots_{ROUTINE}"),
    smear_mode="normal",
    sigma_in=(float(SIGMA_THETA_IN) * 1e-6,) * 2, sigma_out=(float(SIGMA_THETA_OUT) * 1e-6,) * 2,
    edge_cut_right=0.245e-3,                   # BDSIM: L * theta_b / 2
    # NOTE: lower end copied from the long crystal (theta_b = 6 mrad); here theta_b = 7 mrad,
    # so the fit window starts ~1 mrad below the peak. Kept to reproduce the thesis numbers.
    fit_lo_urad=5990, fit_hi_offset_urad=50,
    scan_full=(-750, 7500), scan_zoom=(6950, 7050), scan_bins=150, scan_ymin=None,
    smear_plot_eff=True,
))

if "--csv" in sys.argv:
    append_csv(HERE / "eff_vs_smear/values_diff_xcoll.csv", None,
               [SIGMA_THETA_IN, SIGMA_THETA_OUT, round(res["eff_fit_s"] * 100, 1), round(res["eff_fit_err_s"] * 100, 1),
                round(res["eff3_s"] * 100, 1), round(res["eff3_err_s"] * 100, 1)])
