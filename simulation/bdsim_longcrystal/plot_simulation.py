"""
Long crystal of the H8 data (74 mm, 6 mrad): analysis of the BDSIM or Xcoll sample.

    python plot_simulation.py bdsim        # runs/cry2_merged6_slim.npz        -> plots/
    python plot_simulation.py xcoll        # ../xcoll_longcrystal/runs/...npz  -> ../xcoll_longcrystal/plots/
    python plot_simulation.py xcoll --npz <file.npz>     # another input file

The analysis itself is in simulation/common/sim_analysis.py.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "common"))
from sim_analysis import Settings, analyse, npz_argument

ROUTINE = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "bdsim"
INPUT = {
    "bdsim": (HERE / "runs/cry2_merged6_slim.npz", HERE / "plots"),
    "xcoll": (HERE.parent / "xcoll_longcrystal/runs/cry2_20261112_10.npz", HERE.parent / "xcoll_longcrystal/plots"),
}
npz_file, output_folder = INPUT[ROUTINE]

analyse(Settings(
    npz_file=str(npz_argument(npz_file)), routine=ROUTINE, output_folder=str(output_folder),
    edge_cut_right=0.22e-3,                    # BDSIM: L * theta_b / 2
    fit_lo_urad=5990, fit_hi_offset_urad=50,   # fit of the channeling peak: 5990 urad .. peak + 50 urad
    scan_full=(-750, 6200), scan_zoom=(5950, 6050),
    edge_dx_plot=True,
    dechanneling=True, dechanneling_lo=2000e-6, dechanneling_range_urad=(-750, 6200),
))
