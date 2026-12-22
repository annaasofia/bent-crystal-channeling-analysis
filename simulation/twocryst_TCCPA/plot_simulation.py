"""
TWOCRYST TCCPA crystal (70.5 mm, 13.3 mrad): analysis of the BDSIM or Xcoll sample.

    python plot_simulation.py <bdsim|xcoll>      # long_<routine>.npz -> plots_<routine>/

Detector resolution 4.5 urad (x) and 7.2 urad (y), as in the TWOCRYST H8 setup.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from sim_analysis import Settings, analyse, npz_argument

ROUTINE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "bdsim"

analyse(Settings(
    npz_file=str(npz_argument(HERE / f"long_{ROUTINE}.npz")), routine=ROUTINE,
    output_folder=str(HERE / f"plots_{ROUTINE}"),
    smear_mode="normal", sigma_in=(4.5e-6, 4.5e-6), sigma_out=(7.2e-6, 7.2e-6),   # (x, y): 4.5 urad in, 7.2 urad out, as TCCP
    edge_cut_right=0.458e-3,                   # BDSIM edge cut (L * theta_b / 2 would be 0.469 mm)
    fit_lo_urad=13000, fit_hi_offset_urad=100,
    scan_full=(-750, 13500), scan_zoom=(13250, 13350), scan_bins=150, scan_ymin=None,
    smear_plot_eff=True,
))
