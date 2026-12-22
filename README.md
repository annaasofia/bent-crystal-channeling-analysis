# Bent crystal channelling analysis — SPS H8 data and simulations

MSc thesis work of Anna Sofia Moro (University of Padova) at CERN, 2026, in the context of
TWOCRYST: characterisation of two long bent silicon crystals (74 mm, 6 mrad, CERN production, clamp holder) with the SPS H8 beam (180 GeV/c; run 8650 at 150 GeV/c), and comparison with BDSIM/Geant4 and Xsuite/Xcoll simulations.

Main results: channelling efficiency, channelling (deflection) angle and peak width,
crystal torsion, crystal edges and active area, multiple scattering in the crystal and in
the clamps; simulations of the long and short crystals and of the TWOCRYST crystals (TCCP,
TCCPA). The scans of the simulated efficiency vs crystal length, bending angle and detector
resolution (TCCP and the 74 mm crystal) are still in progress.

Key numbers and open points: see [Part A of the logbook](docs/logbook/logbook_annasofia.md#part-a-handover)
(A.3 key results, A.6 open points and known issues).

## Repository layout

```
.
├── data_analysis/   analysis of the H8 test-beam data (ROOT/RDataFrame + matplotlib)
│   └── README.md    how to run it, options, where the data are
├── simulation/      BDSIM and Xcoll simulations and their analysis
│   └── README.md    studies, how to run them, crystals, beam model, output format
├── docs/
│   ├── logbook/logbook_annasofia.md   week-by-week logbook: choices, checks, lxplus/HTCondor setup
│   └── references/  main papers and bibliography.md
├── old_data/        first look at the SELDOM H8 2023 data (explore.py, plots, beam-time logbook)
└── thesis/          thesis and main presentations (PDF)
```

## Quick start

```bash
# data: copy the ROOT files into data_analysis/data/ (see data_analysis/README.md), then
python data_analysis/run_all.py --runs 8430          # efficiency, edges, summary table
cat data_analysis/results/summary.md

# simulations: analysis of an existing sample, then the comparison with the data
python simulation/bdsim_longcrystal/plot_simulation.py xcoll
python simulation/compare/compare_crystal.py long
```

Requirements (`pip install -r requirements.txt`): Python 3 with numpy, scipy and matplotlib; ROOT (PyROOT) for `data_analysis/`; Xsuite/Xcoll and BDSIM (Python bindings) only to run new simulations.

## Where the results are

| what | file |
|---|---|
| efficiency, peak, torsion, edges of each data run | `data_analysis/results/summary.md`, `results_<run>.json` |
| plots of each data run | `data_analysis/plots/plots_<run>_<script>/` |
| efficiencies of each simulation | `simulation/<folder>/plots/results_<code>.json` (long and short crystal); for `twocryst_TCCP`, `twocryst_TCCPA` the file is written in `plots_bdsim/` or `plots_xcoll/` only when `plot_simulation.py` is rerun |
| BDSIM vs Xcoll vs data | `simulation/compare/<crystal>_comparison_dtheta_x.png` |
| scans (length, bending angle, resolution), in progress | `simulation/twocryst_TCCP/eff_vs_{length,radius,smear}/*.csv`, `simulation/bdsim_longcrystal/eff_vs_sigma/values_*.csv`, and plots |

## Data and large files (not in git)

- H8 ROOT files `recoDataSimple_<run>_xtalMerging.root` (runs 8430, 8431, 8650, 8655, 8656):
  see `data_analysis/README.md` for the CERNBox location.
- Simulation outputs `.npz` (up to several GB): on lxplus in
  `/afs/cern.ch/work/a/amoro/public/simulations/` (BDSIM build in `/afs/cern.ch/work/a/amoro/public/bdsim/`,
  setup in the logbook, HTCondor section); the file names each analysis expects are in
  `simulation/README.md`.
  > ⚠ These folders are in Anna Sofia's personal CERN account (`amoro`): copy anything needed
  > before the account is closed.

## Contacts

Anna Sofia Moro — annasofiamoro@gmail.com (permanent), annasofia.moro@studenti.unipd.it
