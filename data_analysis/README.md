# data_analysis — H8 test-beam data (bent Si crystal)

Analysis of the reconstructed tracking data of the two long bent silicon crystals
measured at the SPS H8 beam line (crystal 1: runs 8430, 8431, 8650; crystal 2: runs 8655, 8656).
Main outputs: crystal edges, torsion map, channeling angle and channeling
efficiency with its statistical uncertainty. The systematic uncertainties are computed
only on request (`RUN_SYSTEMATICS = True`, see below); otherwise the `syst` column of the
summary shows "–". The final numbers are those in `results/summary.md`.

## Folder layout

```
data_analysis/
├── run_all.py                runs the three scripts on all runs and writes the summary table
├── compute_channeling.py     MAIN SCRIPT: channeling efficiency of one run
├── compute_edges1.py         crystal edges from the footprint of channeled particles
├── compute_edges2.py         crystal edges from the multiple-scattering width
│                             (vacuum -> clamp -> crystal -> clamp -> vacuum model)
│
├── run_config.py             beam momentum per run, crystal geometry, Lindhard angle,
│                             automatic search of the deflection peak
├── selection.py              data loading (angles in urad, single-track filter),
│                             preliminary cut on the channeled particles
├── channeling_functions.py   library of compute_channeling.py (spatial cut, torsion map,
│                             efficiency, systematics, plots)
├── plotting_utils.py         plot style + matplotlib plotting of ROOT objects
├── results.py                writes/reads results/results_<run>.json
├── paths.py                  input/output locations (data/, plots/, results/) and list of runs
│
├── preliminary_analysis/     first checks on the data (file content, rates, alignment);
│                             rate_stats.py: spill statistics used by count_rate.py
├── data/                     ROOT input files (NOT in git, see below)
├── plots/                    plots, one folder per run and script: plots_<run>_<tag>/
└── results/                  numbers: results_<run>.json, summary.csv, summary.md
```

## Input data

The scripts expect the files

```
data_analysis/data/recoDataSimple_<run>_xtalMerging.root
```

They are not in the repository because of their size. The original files are on
[CERNBox (P. Hermes)](https://cernbox.cern.ch/files/spaces/eos/user/p/pahermes/018_crystals/260701_Anna_Background_Infos/).
Copy them into
`data_analysis/data/` (or create a symlink to the folder where they are stored).
The location is defined in `paths.py`, which is the only file to change if
the data live somewhere else.

## Requirements

Python 3 with ROOT (PyROOT, RDataFrame), numpy, scipy and matplotlib.

## How to run

Everything, on all runs:

```bash
python run_all.py                        # ~ a few minutes per run
python run_all.py --runs 8430 8431       # only some runs
python run_all.py --scripts channeling   # only some scripts: channeling, edges1, edges2
python run_all.py --summary-only         # rebuild the table from the existing results
```

It writes `results/summary.md` (one row per run: efficiency, errors, peak, torsion,
edges, multiple scattering), `results/summary.csv`, and the terminal output of every
script in `results/logs/`.

Single scripts (they can be launched from any folder; plots always go to `data_analysis/plots/`):

| Script | Command | Output folder |
|---|---|---|
| Channeling efficiency | `python compute_channeling.py <run>` (default 8430) | `plots/plots_<run>_py/` |
| Edges, channeled footprint | `python compute_edges1.py <run>` (default 8430) | `plots/plots_<run>_edges1/` |
| Edges, scattering width | `python compute_edges2.py <run>` (default 8430) | `plots/plots_<run>_edges2/` |
| Detector alignment check | `python preliminary_analysis/check_alignment_detectors.py` (run set inside, `file_num`; crystal box per run in `CRYSTAL_BOX`) | `plots/plots_<run>_py/` |
| Event rate / spill statistics | `python preliminary_analysis/count_rate.py <run>` | `plots/plots_event_rate/` |
| (same, as ROOT macro) | `root -l data/recoDataSimple_<run>_xtalMerging.root`, then `.L preliminary_analysis/count_rate.C` and `count_rate(simpleEvent)` | canvas |
| List branches of a file | `python preliminary_analysis/open.py <run>` | terminal |
| Event counts with RDataFrame | `python preliminary_analysis/open_as_df.py <run>` | terminal |
| Goniometer / run consistency | `python preliminary_analysis/checkdata.py` (asks for the run) | terminal |

`compute_channeling.py` also writes, in its plot folder, the events of the final
selection: `dtheta_data.npy` (Δθx only) and `final_selection_raw.npz` (angles,
positions, run and event number). `dtheta_data.npy` of run 8430 is read by
`simulation/compare/compare_crystal.py` for the data-simulation comparison, together
with the efficiency in `results/results_8430.json`.
These numpy files are not tracked by git: rerun the script to regenerate them.

## Run parameters

Nothing is typed per run except the beam momentum (`run_config.BEAM_MOMENTUM_GEV`).
For every run the scripts:

1. find the channeling peak in the Δθx distribution (`run_config.find_deflection_peak`);
2. compute the Lindhard angle of the bent crystal,
   θ_L = sqrt(2U₀/pv) · (1 − R_c/R), with 2U₀ = 32 eV for Si(110),
   R_c = pv / (5.7 GeV/cm) and R = L/θ_b (θ_b = measured peak, L = 74 mm). Because θ_b is
   the measured peak and not the nominal 6 mrad, θ_L changes slightly from run to run
   (12.99 µrad for 8430/8431, 12.98 µrad for 8655/8656; the difference is negligible);
3. take δx = L·θ_b/2, the x shift of the channeled particles between the upstream and
   downstream footprint.

The values used are printed at the start of each script and saved in `results/results_<run>.json`.
To add a run: put its momentum in `BEAM_MOMENTUM_GEV` and its number in `paths.RUNS`
(and, for the alignment check only, its crystal box in `CRYSTAL_BOX` of
`preliminary_analysis/check_alignment_detectors.py`).

The summary table follows the rounding rule of the logbook (week 12): positions in mm with
2 decimals; angles in µrad without decimals, except for values with a statistical fit
uncertainty, written as `value ± error` with the decimals set by the first significant
digit of the error.

## Options of compute_channeling.py

At the top of the script (`OPTIONS` block):

| Switch | Default | What it does |
|---|---|---|
| `MAKE_EXTRA_PLOTS` | False | impact distributions, d0 vs angle/deflection, efficiency curve before torsion correction, Δθx coloured by region |
| `BEAM_DISTRIBUTION` | False | covariance of the incoming beam (beam model of the simulations) |
| `BLOCK_STABILITY_CHECK` | False | efficiency in 10 consecutive blocks of events vs binomial error |
| `SAVE_FINAL_HISTO` | False | final Δθx histogram as a ROOT file |
| `RUN_SYSTEMATICS` | False | systematic uncertainties; `SYSTEMATICS` selects the sources (the torsion-refit ones are slow) |

`TORSION_MODEL`, `NX_SLICES`, `NY_SLICES` and the cut margins are set in the same block.

## Plot style

`plotting_utils.py` sets the style of every figure (font sizes) on import and defines the
palettes: viridis for `compute_channeling.py`, plasma for `compute_edges1/2.py`
(`white_bg_cmap()` gives the colormap with white empty bins). PDFs are written without
a creation date, so rerunning a script only changes the plots that really changed.

## Notes

- Run 8650 was taken at 150 GeV/c (magnet issue) and shows an unexplained
  ≈42 µrad shift of the deflection peak (6053 vs 6011 µrad for the crystal-1 runs at
  180 GeV/c).
- The full history of the analysis choices is in `docs/logbook/`.
