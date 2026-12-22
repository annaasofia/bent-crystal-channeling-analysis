# simulation — bent crystal simulations (BDSIM / Geant4 and Xsuite / Xcoll)

Simulations of 180 GeV/c protons crossing a bent silicon crystal, with the incoming
beam sampled from the beam measured in the H8 data. Two codes are compared:

- **BDSIM** (Geant4 with the crystal-channelling physics), driven from Xsuite through
  `BDSLinkTrackerInterface` (BDSIM-link);
- **Xcoll** (`EverestCrystal`, Xsuite collimation package).

The simulated deflection distributions are analysed like the data (channelling
efficiency, peak, width, detector smearing) and compared with
`data_analysis/` in `compare/`.

## Folder layout

```
simulation/
├── common/                    shared by every script
│   ├── sim_analysis.py        THE ANALYSIS of one .npz (matching, smearing, cuts, fit, efficiency, plots)
│   ├── beam_model.py          H8 beam: mean vector and covariance of (x, y, theta_x, theta_y)
│   ├── crystals.py            dimensions and bending angle of the four crystals
│   └── trackerInterface.gmad  BDSIM input: beam, physics list (channelling), materials
│
├── bdsim_shortcrystal/        short crystal (TCCS-like, 4 mm, 50 urad), BDSIM run + analysis of both codes
│   └── regions.py             angular scan with the interaction regions (AM/TR/DCH/CH/VC/VR)
├── xcoll_shortcrystal/        same crystal, Xcoll run (its plots/ are written by bdsim_shortcrystal/)
├── bdsim_longcrystal/         long crystal of the H8 data (74 mm, 6 mrad), BDSIM run + analysis of both codes
│   └── eff_vs_sigma/          efficiency vs detector resolution (BDSIM and Xcoll)
├── xcoll_longcrystal/         same crystal, Xcoll run (its plots/ are written by bdsim_longcrystal/)
├── compare/                   BDSIM vs Xcoll (vs data) Delta theta_x, all four crystals
│
├── twocryst_TCCP/             TWOCRYST TCCP crystal (70 mm, 7 mrad)
│   ├── eff_vs_length/         efficiency vs crystal length, bending angles 6..13 mrad, three beams
│   ├── eff_vs_radius/         efficiency vs bending angle (radius) at fixed length 70 / 74 mm
│   └── eff_vs_smear/          efficiency vs detector resolution
├── twocryst_TCCPA/            TWOCRYST TCCPA crystal (70.5 mm, 13.3 mrad)
│
└── bdsim_test_example/        BDSIM-link example (demo.py with its own .gmad), not part of the analysis
```

Every study has two steps:

1. `run_simulation*.py` tracks the particles and writes one `.npz` file;
2. `plot_simulation.py` analyses it. All the `plot_simulation.py` call the same code,
   `common/sim_analysis.py`; each one only fills a `Settings(...)` with what is specific to
   that study (input file, detector resolution, fit window, plot ranges, extra outputs).

The analysis of one sample:

1. matches incoming and outgoing particles by `particle_id` and keeps the survivors;
2. adds the detector resolution to the angles (and to the impact positions for the
   long/short crystal), keeping a smeared and a non-smeared copy;
3. keeps particles hitting the crystal face (BDSIM: minus a strip of L·θb/2 at the right
   edge) and inside the Lindhard window |θx,in| < θL/2;
4. fits the channelling peak with a Gaussian and computes the efficiency in two ways:
   integral of the fit, and count within ±3σ of the peak (the one used in the thesis);
   denominator = all particles inside the cuts, lost ones included;
5. writes plots, `results_<code>.json` (efficiencies, peak, width) and
   `dtheta_x_final_smeared_<code>.npy` (input of `compare/`).

## Requirements

Python 3 with numpy, scipy, matplotlib, and
[Xsuite](https://xsuite.readthedocs.io) (`xobjects`, `xtrack`, `xpart`, `xcoll`).
The BDSIM runs also need [BDSIM](http://www.pp.rhul.ac.uk/bdsim/manual/) built with
Python bindings (`import bdsim`). The analysis (`plot_simulation.py`, `compare/`) needs
only numpy, scipy and matplotlib.

## How to run

### Simulations

```bash
# short crystal
python bdsim_shortcrystal/run_simulation.py           # -> cry1_<timestamp>.npz        (1e6 protons)
python xcoll_shortcrystal/run_simulation.py           # -> runs/cry1_<timestamp>.npz   (1e7)

# long crystal (and TCCP / TCCPA with BDSIM)
python bdsim_longcrystal/run_simulation.py <jobid> [long|tccp|tccpa]
                                                      # -> cry2_<jobid>.npz (1e4 protons, seed = jobid);
                                                      #    run as many HTCondor jobs and merged
python xcoll_longcrystal/run_simulation.py            # -> runs/cry2_<timestamp>.npz   (2e7)

# TWOCRYST with Xcoll
python twocryst_TCCP/run_simulation_xcoll.py          # -> long_xcoll.npz (1e7, Gaussian 'beam')
python twocryst_TCCPA/run_simulation_xcoll.py         # -> long_xcoll.npz
```

The run scripts write in the folder they are launched from (`runs/` must exist for the
Xcoll long/short ones). The merged BDSIM files used by the analysis are
`bdsim_longcrystal/runs/cry2_merged6_slim.npz` (long) and `twocryst_TCCP*/long_bdsim.npz`
(TCCP, TCCPA). They were merged on lxplus with `merge_npz.py`
(in the lxplus simulations area, not in this repository; see the logbook, week 14).

### Analysis

```bash
python bdsim_longcrystal/plot_simulation.py bdsim     # long crystal, BDSIM  -> bdsim_longcrystal/plots/
python bdsim_longcrystal/plot_simulation.py xcoll     # long crystal, Xcoll  -> xcoll_longcrystal/plots/
python bdsim_shortcrystal/plot_simulation.py bdsim    # short crystal        -> bdsim_shortcrystal/plots/
python bdsim_shortcrystal/plot_simulation.py xcoll    #                      -> xcoll_shortcrystal/plots/
python twocryst_TCCP/plot_simulation.py <bdsim|xcoll> [sigma_in sigma_out] [--csv]   # -> twocryst_TCCP/plots_<code>/
python twocryst_TCCPA/plot_simulation.py <bdsim|xcoll>                               # -> twocryst_TCCPA/plots_<code>/
# TCCP/TCCPA: default bdsim (long_bdsim.npz), xcoll reads long_xcoll.npz
# any of them: --npz <file.npz> to analyse another sample

python compare/compare_crystal.py long                # long | short | tccp | tccpa
```

The scripts can be launched from any folder. Parameter scans:

```bash
# efficiency vs detector resolution, long crystal: one row of eff_vs_sigma/values_<code>.csv per call
python bdsim_longcrystal/eff_vs_sigma/plot_simulation.py xcoll 9 9
python bdsim_longcrystal/eff_vs_sigma/plot_values.py

# efficiency vs resolution, TCCP: one row of eff_vs_smear/values_diff_xcoll.csv per call
python twocryst_TCCP/plot_simulation.py xcoll 4.5 7.2 --csv
python twocryst_TCCP/eff_vs_smear/plot_values.py

# efficiency vs length: simulation + analysis + delete .npz for every length and beam
cd twocryst_TCCP/eff_vs_length && ./run_all.sh        # parameters at the top of run_all.sh:
                                                      # MIN/MAX/STEP length [mm], ANGLE [mrad] (set to
                                                      # the last scan run, 13), BEAMS; one angle per call
python plot_eff_vs_length.py ; python plot_eff_maps.py

# efficiency vs bending angle at 70 mm
python twocryst_TCCP/eff_vs_radius/run_simulation_xcoll.py <angle_mrad> h8
python twocryst_TCCP/eff_vs_radius/plot_simulation.py xcoll <angle_mrad>
python twocryst_TCCP/eff_vs_radius/plot_values.py
```

### Settings of each study

| study | detector resolution [µrad] (in / out) | fit window of the peak | notes |
|---|---|---|---|
| long crystal | 9 / 9, positions 0.1 mm | 5990 µrad … peak + 50 | BDSIM edge cut 0.22 mm, dechannelling length |
| short crystal | 9 / 9, positions 0.1 mm | peak ± 35 µrad | interaction regions, bootstrap error |
| TCCP | 4.5 / 7.2 | 5990 µrad … peak + 50 (see below) | BDSIM edge cut 0.245 mm |
| TCCPA | 4.5 / 7.2 | 13000 µrad … peak + 100 | BDSIM edge cut 0.458 mm |
| eff_vs_length / radius | pencil 0, beam 4.5 / 7.2, h8 9 / 9 | θb − 50 … peak + 50 µrad | no plots by default |

For the TCCPA, the efficiencies quoted in the thesis and in the logbook (week 20) were
obtained with an earlier setting, 4.5 µrad in x and 7.2 µrad in y for both arms; the code now
uses 4.5 µrad in / 7.2 µrad out in both planes, like the TCCP, and those numbers were not
recomputed.

In every study the detector resolution is the only smearing: the air between the tracker
planes and the crystal is set to zero (`L_up = L_down = 0` in `sim_analysis.py`), so its
Highland term vanishes. This is justified because the air contribution is negligible:
≈0.8 µrad for 74 mm of air (logbook, week 12), added in quadrature to 9 µrad it changes
the resolution by less than 0.04 µrad. To include it, set `L_up` and `L_down` (in m) in
`common/sim_analysis.py`.

The TCCP fit window starts at 5990 µrad, a value copied from the long crystal
(θb = 6 mrad) although the TCCP bends by 7 mrad: it is kept as it was to reproduce the
numbers in the thesis, and it can be changed in `twocryst_TCCP/plot_simulation.py`.

### Long crystal with BDSIM on HTCondor (lxplus)

The BDSIM samples were produced as many small jobs on HTCondor: each job runs
`bdsim_longcrystal/run_simulation.py <jobid>` with `beam_model.py`, `crystals.py` and
`trackerInterface.gmad` copied next to it (the script uses those copies when they are in
its own folder, otherwise the ones in `common/`). The submit file, `run.sh` and the
lxplus paths are described in `docs/logbook/logbook_annasofia.md` (HTCondor section).

## Output files (.npz)

The `.npz` files are not in git because of their size (`.gitignore`).
The run scripts save these keys (not all of them in every script, see below):

| group | keys |
|---|---|
| input (before the crystal) | `x_in`, `px_in`, `y_in`, `py_in`, `zeta_in`, `delta_in`, `ptau_in` |
| output (after the crystal) | `x_out`, `px_out`, `y_out`, `py_out`, `zeta_out`, `delta_out`, `ptau_out` |
| identifiers | `particle_id_in/out`, `state_in/out` (1 = alive), `at_element_out`, `pdg_id_in/out` |
| crystal | `bending_angle` [rad], `crystal_length`, `crystal_x`, `crystal_y` [m], `crystal_material` |
| beam / run | `p0c`, `mass0`, `npart`, `label`, `cov_avg`, `mu_avg`, `sigma_det_deconv` (BDSIM), `angle` (TWOCRYST scans) |

Positions in m, angles (`px`, `py`) in rad. Delta theta_x = `px_out - px_in`.

Differences between scripts: `cov_avg`, `mu_avg` only where the H8 beam model is used (not in
the TCCP/TCCPA Xcoll runs, which use the Gaussian `beam`); `sigma_det_deconv` only in the BDSIM
runs (the Xcoll long/short runs also subtract 9 µrad, but do not save it); the
`eff_vs_radius`/`eff_vs_length` scripts do not save `zeta`, `delta`, `ptau`; `angle` only there.

### Other particle attributes available in Xsuite

Full documentation: [xsuite particles](https://xsuite.readthedocs.io/en/latest/particlesmanip.html).
To list them:

```python
import xtrack as xt
p = xt.Particles(mass0=xt.PROTON_MASS_EV, q0=1, energy0=180e9,
                 x=[0], px=[0], y=[0], py=[0], zeta=[0], delta=[0])
print([a for a in dir(p) if not a.startswith('_')])
p.show()
```

| attribute | what it is | useful here? |
|---|---|---|
| `zeta`, `delta` | relative longitudinal position, relative momentum deviation | yes: energy–channelling correlations |
| `ptau`, `pzeta` | normalised energy / momentum | redundant with `delta` |
| `s` | absolute longitudinal position along the line | no: the line is only drift + crystal |
| `at_element` | element where the particle is / was lost | yes, for lost particles (`state != 1`) |
| `at_turn` | turn number | no: single pass |
| `weight` | statistical weight of the macroparticle | no: unweighted |
| `charge`, `mass`, `pdg_id` | particle properties | no: all protons, already in the metadata |
| `spin_x`, `spin_y`, `spin_z` | spin | no: only for polarisation studies |
| `ax`, `ay` | action–angle variables | no |

`beta0`, `gamma0`, `energy0`, `mass0`, `q0`, `p0c`, `kinetic_energy0`, `rigidity0` are
properties of the reference particle, the same for all particles.

## Crystals

Also in `common/crystals.py`.

| | short crystal | long crystal (H8 data) | TCCP | TCCPA |
|---|---|---|---|---|
| material | Si | Si | Si | Si |
| length along the beam | 4 mm | 74 mm | 70 mm | 70.5 mm |
| x (bending plane) | 2 mm | 2 mm | 2 mm | 2 mm |
| y | 35 mm | 12.8 mm | 8 mm | 22.5 mm |
| bending angle | 50 µrad | 6 mrad | 7 mrad | 13.3 mrad |
| planes (BDSIM) | (110) | (110) | (110) | (110) |
| codes | BDSIM, Xcoll | BDSIM, Xcoll | BDSIM, Xcoll | BDSIM, Xcoll |

The short crystal has the dimensions of a TCCS. In BDSIM the crystal is a
`crystaldeflector` user component inside a large rectangular box (`aper1 = aper2 = 100`,
much larger than the crystal); the box length is kept equal to the crystal thickness. Particles: protons, p = 180 GeV/c (BDSIM: E = 180.0024 GeV,
Bρ = 600.415 T·m), normalised emittances 2.5 µm (x) and 1 µm (y), `zeta = delta = 0`.

## Beam model

`common/beam_model.py` reproduces the incoming H8 beam. For each of the five data runs
(8430, 8431, 8650, 8655, 8656) the mean and covariance of (x, y, θx, θy) in the beam core
come from `data_analysis/channeling_functions.beam_covariance()`; the runs are combined
weighted by their number of events. The particles are sampled with

```python
samples = rng.multivariate_normal(mean=mu_avg, cov=cov_avg, size=npart)
x, y, px, py = samples.T
```

The angular part of the covariance has the detector resolution removed
(`sigma_det = 9 µrad` subtracted in quadrature, `cov_matrix(sigma_det_x, sigma_det_y)`),
and `plot_simulation.py` adds it back as smearing before comparing with the data.

Reference values of run 8430: the Gaussian fits used to select the ±5σ core before computing
the covariance (`BEAM_FIT` in `data_analysis/channeling_functions.py`; all runs in the
logbook, week 10):

| | µ | σ |
|---|---|---|
| θx [µrad] | −0.93 ± 0.01 | 26.97 ± 0.01 |
| θy [µrad] | 6.56 ± 0.01 | 41.09 ± 0.01 |
| x [mm] | −0.21 ± 0.00 | 2.32 ± 0.00 |
| y [mm] | 0.60 ± 0.00 | 2.40 ± 0.00 |

The TWOCRYST studies use three beams (`BEAM` argument): `pencil` (uniform on the crystal
face, no divergence), `beam` (Gaussian, σx = σy = 2 mm, σθ = 60 µrad, as in the TWOCRYST
H8 article) and `h8` (the beam model above).
The TCCP/TCCPA Xcoll samples use `beam`, the BDSIM ones the `h8` beam model: keep this in
mind when comparing the two codes for these crystals.

## Useful commands

```bash
ls -1q <folder>/cry2_* | wc -l          # how many output files in a folder
tree -a -I '.git|node_modules'          # folder structure
```
