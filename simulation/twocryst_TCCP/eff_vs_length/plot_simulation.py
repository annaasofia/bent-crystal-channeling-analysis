"""
TCCP efficiency vs crystal length: analysis of one Xcoll sample of the scan.

    python plot_simulation.py xcoll <beam> <length [mm]> <angle [mrad]>

Reads <L>mm_xcoll_<beam>_<A>mrad.npz and appends one row to <A>mrad_xcoll_<beam>.csv.
Called by run_all.sh for every length; no plots (set PLOTS below to make them).
Detector resolution: 4.5 / 7.2 urad for 'beam', 9 urad for 'h8', none for 'pencil'.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "common"))
from sim_analysis import Settings, analyse, append_csv

ROUTINE = sys.argv[1] if len(sys.argv) > 1 else "xcoll"
BEAM = sys.argv[2] if len(sys.argv) > 2 else "pencil"
LENGTH = float(sys.argv[3]) if len(sys.argv) > 3 else 70.0    # mm
ANGLE = float(sys.argv[4]) if len(sys.argv) > 4 else 7.0      # mrad
PLOTS = None            # or f'plots_{ROUTINE}' to save the figures
REMOVE_NPZ = False      # True to delete the .npz after the analysis
if ROUTINE != "xcoll":
    sys.exit("Only Xcoll samples exist for this scan")

SIGMA = {"beam": (4.5, 7.2), "h8": (9.0, 9.0)}.get(BEAM, (0.0, 0.0))
npz_file = HERE / f"{LENGTH:.0f}mm_xcoll_{BEAM}_{ANGLE:.0f}mrad.npz"

res = analyse(Settings(
    npz_file=str(npz_file), routine=ROUTINE, output_folder=PLOTS and str(HERE / PLOTS),
    angle_key="angle",
    sigma_in=(SIGMA[0] * 1e-6,) * 2, sigma_out=(SIGMA[1] * 1e-6,) * 2,
    fit_lo_urad=None, fit_lo_below_urad=50, fit_hi_offset_urad=50,
    scan_full_above_peak_urad=50, scan_entered_popt="smeared",
    maps=False, save_npy=False,
))

thb, L = res["bending_angle"], res["crystal_length"]
append_csv(HERE / f"{ANGLE:.0f}mrad_xcoll_{BEAM}.csv",
           ["efficiency 3σ not smeared", "efficiency_err_3", "efficiency 3σ smeared", "efficiency_err_3",
            "bending_angle [mrad]", "length", "radius [m]"],
           [round(res["eff3"] * 100, 2), round(res["eff3_err"] * 100, 3), round(res["eff3_s"] * 100, 2),
            round(res["eff3_err_s"] * 100, 3), thb * 1e3, L, L / thb])

if REMOVE_NPZ:
    os.remove(npz_file)
    print(f"Removed temporary file {npz_file}")
