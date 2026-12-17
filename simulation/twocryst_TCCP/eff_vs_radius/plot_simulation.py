"""
TCCP efficiency vs bending angle (bending radius) at fixed length 70 mm, H8 beam.

    python plot_simulation.py xcoll <angle [mrad]>

Reads 70mm_xcoll_h8_<A>mrad.npz and appends one row to 70mm_xcoll_h8.csv; plots in plots/.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
from sim_analysis import Settings, analyse, append_csv

ROUTINE = sys.argv[1] if len(sys.argv) > 1 else "xcoll"
ANGLE = sys.argv[2] if len(sys.argv) > 2 else 7
if ROUTINE != "xcoll":
    sys.exit("Only Xcoll samples exist for this scan")

res = analyse(Settings(
    npz_file=str(HERE / f"70mm_xcoll_h8_{ANGLE}mrad.npz"), routine=ROUTINE, output_folder=str(HERE / "plots"),
    angle_key="angle",
    fit_lo_urad=None, fit_lo_below_urad=50, fit_hi_offset_urad=50,
    scan_full_above_peak_urad=50, scan_entered_popt="smeared",
    maps=False, save_npy=False,
))

thb, L = res["bending_angle"], res["crystal_length"]
append_csv(HERE / "70mm_xcoll_h8.csv",
           ["efficiency 3σ not smeared", "efficiency_err_3", "efficiency 3σ smeared", "efficiency_err_3",
            "bending_angle [mrad]", "radius [m]"],
           [round(res["eff3"] * 100, 2), round(res["eff3_err"] * 100, 3), round(res["eff3_s"] * 100, 2),
            round(res["eff3_err_s"] * 100, 3), thb * 1e3, L / thb])
