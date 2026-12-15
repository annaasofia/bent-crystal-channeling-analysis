"""
Central place for input/output locations of the data analysis.

All paths are built from the location of this file, so every script works
no matter which folder you launch it from.

    data_analysis/
    ├── data/   <- recoDataSimple_<run>_xtalMerging.root (not in git)
    ├── plots/  <- plots_<run>_<tag>/ (created automatically)
    └── results/ <- results_<run>.json, summary table (run_all.py)
"""
from pathlib import Path

ANALYSIS_DIR = Path(__file__).resolve().parent
DATA_DIR = ANALYSIS_DIR / "data"
PLOTS_DIR = ANALYSIS_DIR / "plots"
RESULTS_DIR = ANALYSIS_DIR / "results"

# runs of the H8 test beam analysed in the thesis
RUNS = [8430, 8431, 8650, 8655, 8656]


def data_file(run):
    """Path (as str, ready for ROOT) of the reconstructed ROOT file of a run."""
    return str(DATA_DIR / f"recoDataSimple_{run}_xtalMerging.root")


def plot_dir(run, tag):
    """Output folder plots/plots_<run>_<tag>/, created if missing. Returned as str."""
    d = PLOTS_DIR / f"plots_{run}_{tag}"
    d.mkdir(parents=True, exist_ok=True)
    return str(d)
