# Bent crystal channelling analysis — SPS H8 data and simulations

MSc thesis work of Anna Sofia Moro (University of Padova) at CERN, 2026, in the context of
TWOCRYST: characterisation of a long bent silicon crystal (74 mm, 6 mrad, CERN production,
clamped holder) with 180 GeV/c protons in the SPS H8 beam line, and comparison with
BDSIM/Geant4 and Xsuite/Xcoll simulations.

Main results: channelling efficiency, channelling (deflection) angle and peak width,
crystal torsion, crystal edges and active area, multiple scattering in the crystal and in
the clamps; simulated efficiency vs crystal length, bending angle and detector resolution
for the TWOCRYST crystals (TCCP, TCCPA).

## Repository layout

```
.
├── data_analysis/   analysis of the H8 test-beam data (ROOT/RDataFrame + matplotlib)
│   └── README.md    how to run it, options, where the data are
├── simulation/      BDSIM and Xcoll simulations and their analysis
│   └── README.md    studies, how to run them, crystals, beam model, output format
├── docs/
│   ├── logbook/logbook_annasofia.md   week-by-week logbook: choices, checks, lxplus/HTCondor setup
│   └── references/  papers and bibliography.md
├── old_data/        first look at the SELDOM H8 2023 data (explore.py, plots, beam-time logbook)
└── thesis/          thesis and presentations (PDF)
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

Every script can be launched from any folder. Requirements: Python 3 with numpy, scipy and
matplotlib; ROOT (PyROOT) for `data_analysis/`; Xsuite/Xcoll and BDSIM (Python bindings)
only to run new simulations.

## Where the results are

| what | file |
|---|---|
| efficiency, peak, torsion, edges of each data run | `data_analysis/results/summary.md`, `results_<run>.json` |
| plots of each data run | `data_analysis/plots/plots_<run>_<script>/` |
| efficiencies of each simulation | `simulation/<folder>/plots*/results_<code>.json` |
| BDSIM vs Xcoll vs data | `simulation/compare/<crystal>_comparison_dtheta_x.png` |
| scans (length, bending angle, resolution) | `simulation/twocryst_TCCP/eff_vs_*/*.csv` and plots |

## Data and large files (not in git)

- H8 ROOT files `recoDataSimple_<run>_xtalMerging.root` (runs 8430, 8431, 8650, 8655, 8656):
  see `data_analysis/README.md` for the CERNBox location.
- Simulation outputs `.npz` (up to several GB): on the lxplus/AFS area described in the logbook
  (HTCondor section) and on the author's computer; the file names each analysis expects are in
  `simulation/README.md`.

## Open points

- **Data, runs 8650/8655/8656**: the fitted channelling peak is about 40 µrad wide (18 µrad in
  8430/8431) and its centre is below the start of the fit window: the asymmetric window
  (−20/+100 µrad around the peak) probably does not describe a broader or double peak.
- **Data, crystal edges from the scattering width** (`compute_edges2.py`): for 8650 and 8655
  the four-step fit in y gives a width of 15–19 mm, larger than the crystal (12.8 mm).
- **Data, systematic uncertainties**: switched off by default (`RUN_SYSTEMATICS` in
  `compute_channeling.py`); the summary table shows only statistical errors.
- **Data, fit uncertainty**: the "fit uncertainty" error integrates from µ−3σ to 8000 µrad,
  the nominal efficiency from µ−3σ to µ+3σ.
- **Run 8650** (150 GeV/c): ~73 µrad shift of the deflection peak, not explained (goniometer
  reference or upstream steering suspected).
- **Simulation, TCCP**: the fit window starts at 5990 µrad (value of the 6 mrad crystal; TCCP
  bends 7 mrad); the BDSIM sample uses the H8 beam model, the Xcoll one the Gaussian
  TWOCRYST beam.
- **Simulation, TCCPA**: BDSIM edge cut 0.458 mm, while L·θb/2 = 0.469 mm.

## Contacts

Anna Sofia Moro — annasofia.moro@studenti.unipd.it
