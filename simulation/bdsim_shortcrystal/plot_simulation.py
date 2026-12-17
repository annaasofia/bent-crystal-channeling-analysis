"""
Short crystal (TCCS-like, 4 mm, 50 urad): analysis of the BDSIM or Xcoll sample.

    python plot_simulation.py bdsim     # cry1_20261104_21.npz                     -> plots/
    python plot_simulation.py xcoll     # ../xcoll_shortcrystal/runs/...npz          -> ../xcoll_shortcrystal/plots/
    python plot_simulation.py xcoll --npz <file.npz>

Besides the common analysis (simulation/common/sim_analysis.py) it draws the angular scan
with the interaction regions (regions.py).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from sim_analysis import Settings, analyse, npz_argument
import regions

ROUTINE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "bdsim"
INPUT = {
    "bdsim": (HERE / "cry1_20261104_21.npz", HERE / "plots"),
    # (sample produced before run_simulation.py switched to the cry1_ prefix)
    "xcoll": (HERE.parent / "xcoll_shortcrystal/runs/cry2_20261112_10.npz", HERE.parent / "xcoll_shortcrystal/plots"),
}
npz_file, output_folder = INPUT[ROUTINE]

res = analyse(Settings(
    npz_file=str(npz_argument(npz_file)), routine=ROUTINE, output_folder=str(output_folder),
    smear_seed=17, smear_positions_in_selection=True,
    geometric_cut="box",
    fit_mode="symmetric", fit_hist_range_urad=(40, 80), fit_halfwidth_urad=35,
    bootstrap=True,
    scan_full=(-100, 120), scan_zoom=(), scan_logy=False,
    smear_full=(-75, 100), smear_bins=150, smear_zoom=(20, 80), smear_zoom_bins=100,
))

# interaction regions (AM / TR / DCH / CH / VC / VR)
regions.output_folder = str(output_folder)
g, popt_s = res["geom_data_s"], res["popt_s"]
regions.angular_scan_regions_plot_old(g['theta_x_in'], g['dtheta_x'], res["theta_L"], res["bending_angle"],
                                      popt_s[1], abs(popt_s[2]), label='1')
regions.angular_scan_regions_plot(g['theta_x_in'], g['dtheta_x'], res["theta_L"], res["bending_angle"],
                                  popt_s[1], abs(popt_s[2]), label='2')
