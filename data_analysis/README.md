# data_analysis — H8 test-beam data (bent Si crystal)

Analysis of the reconstructed tracking data of the long bent silicon crystal
measured at the SPS H8 beam line (runs 8430, 8431, 8650, 8655, 8656).
Main outputs: crystal edges, torsion map, channeling angle and channeling
efficiency with statistical and systematic uncertainties.

## Folder layout

```
data_analysis/
├── paths.py                  input/output locations (data/, plots/) and list of runs
├── channeling_functions.py   library used by compute_channeling.py (filters, torsion map,
│                             efficiency, systematics)
├── plotting_utils.py         matplotlib plotting of ROOT objects (TH1/TH2/TH3, TGraph, TF1)
├── compute_channeling.py     MAIN SCRIPT: channeling efficiency of one run
├── compute_edges1.py         crystal edges from the footprint of channeled particles
├── compute_edges2.py         crystal edges from the multiple-scattering width
│                             (vacuum -> clamp -> crystal -> clamp -> vacuum model)
├── preliminary_analysis/     first checks on the data (file content, rates, alignment)
├── archive/                  old/debug scripts, kept for reference only
├── data/                     ROOT input files (NOT in git, see below)
└── plots/                    outputs, one folder per run and script: plots_<run>_<tag>/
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

The scripts can be launched from any folder; outputs always go to `data_analysis/plots/`.

| Script | Command | Output folder |
|---|---|---|
| Channeling efficiency | `python compute_channeling.py <run>` (default 8430) | `plots/plots_<run>_py/` |
| Edges, channeled footprint | `python compute_edges1.py` (run set inside the script, `file = 8430`) | `plots/plots_<run>_edges1/` |
| Edges, scattering width | `python compute_edges2.py <run>` (default 8430) | `plots/plots_<run>_edges2/` |
| Detector alignment check | `python preliminary_analysis/check_alignment_detectors.py` (run set inside, `file_num`) | `plots/plots_<run>_py/` |
| Event rate / spill statistics | `python preliminary_analysis/count_rate.py <run>` | `plots/plots_event_rate/` |
| List branches of a file | `python preliminary_analysis/open.py <run>` | terminal |
| Event counts with RDataFrame | `python preliminary_analysis/open_as_df.py <run>` | terminal |
| Goniometer / run consistency | `python preliminary_analysis/checkdata1.py` (asks for the run) | terminal |

`compute_channeling.py` also writes, in its plot folder, the events of the final
selection: `dtheta_data.npy` (Δθx only) and `final_selection_raw.npz` (angles,
positions, run and event number). `dtheta_data.npy` of run 8430 is read by
`simulation/compare/compare_crystal.py` for the data-simulation comparison.
These numpy files are not tracked by git: rerun the script to regenerate them.

## Notes

- Run 8650 was taken at 150 GeV/c (magnet issue) and shows an unexplained
  ~73 µrad shift of the deflection peak; run-specific parameters are in
  `channeling_functions.get_run_parameters()`.
- The full history of the analysis choices is in `docs/logbook/`.
