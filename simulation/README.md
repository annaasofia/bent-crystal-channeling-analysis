# simulation — bent crystal simulations (BDSIM / Geant4 and Xsuite / Xcoll)

Simulations of 180 GeV/c protons crossing a bent silicon crystal, with the incoming
beam sampled from the beam measured in the H8 data. Two codes are compared:

- **BDSIM** (Geant4 with the crystal-channeling physics), driven from Xsuite through
  `BDSLinkTrackerInterface` (BDSIM-link);
- **Xcoll** (`EverestCrystal`, Xsuite collimation package).

The simulated deflection distributions are analysed like the data (channeling
efficiency, peak, width, detector smearing) and compared with
`data_analysis/` in `compare/`.

## Folder layout

```
simulation/
├── common/                   shared by all the run scripts
│   ├── beam_model.py         H8 beam: mean vector and covariance of (x, y, theta_x, theta_y)
│   └── trackerInterface.gmad BDSIM input: beam, physics list (channelling), materials
│
├── bdsim_shortcrystal/       short crystal (TCCS-like, 4 mm, 50 urad), BDSIM
├── xcoll_shortcrystal/       same crystal, Xcoll
├── bdsim_longcrystal/        long crystal of the H8 data (74 mm, 6 mrad), BDSIM
│   └── eff_vs_sigma/         efficiency vs detector smearing (BDSIM and Xcoll)
├── xcoll_longcrystal/        same crystal, Xcoll
├── compare/                  BDSIM vs Xcoll vs data (Delta theta_x), short and long crystal
│
├── twocryst_TCCP/            TWOCRYST TCCP crystal (70 mm, 7 mrad), Xcoll
│   ├── eff_vs_length/        efficiency vs crystal length, for bending angles 6..13 mrad
│   ├── eff_vs_radius/        efficiency vs bending angle (radius) at fixed length 70 / 74 mm
│   └── eff_vs_smear/         efficiency vs detector smearing
├── twocryst_TCCPA/           TWOCRYST TCCPA crystal (70.5 mm, 13.3 mrad), Xcoll
│
└── bdsim_test_example/       BDSIM-link example (demo.py with its own .gmad), not part of the analysis
```

Each simulation folder has the same two steps:

1. `run_simulation*.py` tracks the particles and writes one `.npz` file;
2. `plot_simulation.py` reads the `.npz`, applies the detector smearing, computes the
   channeling efficiency and makes the plots (`plots*/`); it also saves the final
   smeared Delta theta_x as `dtheta_x_final_smeared_<code>.npy`, used by `compare/`.

## Requirements

Python 3 with numpy, scipy, matplotlib, and
[Xsuite](https://xsuite.readthedocs.io) (`xobjects`, `xtrack`, `xpart`, `xcoll`).
The BDSIM folders also need [BDSIM](http://www.pp.rhul.ac.uk/bdsim/manual/) built with
Python bindings (`import bdsim`).

## How to run

```bash
# short crystal
python bdsim_shortcrystal/run_simulation.py           # -> cry1_<timestamp>.npz   (1e6 protons)
python xcoll_shortcrystal/run_simulation.py           # -> runs/cry2_<timestamp>.npz (1e7)

# long crystal
python bdsim_longcrystal/run_simulation.py <jobid>    # -> cry2_<jobid>.npz (1e4 protons per job,
                                                      #    seed = jobid; many jobs are merged
                                                      #    into runs/cry2_merged6_slim.npz)
python xcoll_longcrystal/run_simulation.py            # -> runs/cry2_<timestamp>.npz (2e7)

# analysis (in each folder; ROUTINE = bdsim or xcoll chooses the input file)
python plot_simulation.py bdsim
python plot_simulation.py xcoll

# TWOCRYST TCCP: efficiency vs length (all lengths, beams; deletes each .npz after analysis)
cd twocryst_TCCP/eff_vs_length && ./run_all.sh
python plot_eff_vs_length.py ; python plot_eff_maps.py
```

The `run_simulation.py` scripts write their output in the folder they are launched
from (`runs/` must exist for the Xcoll ones).

### Long crystal with BDSIM on HTCondor (lxplus)

The long-crystal BDSIM sample was produced as many small jobs on HTCondor: each job
runs `bdsim_longcrystal/run_simulation.py <jobid>` with `beam_model.py` and
`trackerInterface.gmad` copied next to it (the script uses those copies when they are in
its own folder, otherwise the ones in `common/`). The submit file, `run.sh` and the
lxplus paths are described in `docs/logbook/logbook_annasofia.md` (HTCondor section).

## Output files (.npz)

The `.npz` files are not in git because of their size (`.gitignore`).
Every run script saves the same keys:

| group | keys |
|---|---|
| input (before the crystal) | `x_in`, `px_in`, `y_in`, `py_in`, `zeta_in`, `delta_in`, `ptau_in` |
| output (after the crystal) | `x_out`, `px_out`, `y_out`, `py_out`, `zeta_out`, `delta_out`, `ptau_out` |
| identifiers | `particle_id_in/out`, `state_in/out` (1 = alive), `at_element_out`, `pdg_id_in/out` |
| crystal | `bending_angle` [rad], `crystal_length`, `crystal_x`, `crystal_y` [m], `crystal_material` |
| beam / run | `p0c`, `mass0`, `npart`, `label`, `cov_avg`, `mu_avg`, `sigma_det_deconv` (BDSIM) |

Positions in m, angles (`px`, `py`) in rad. Delta theta_x = `px_out - px_in`.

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
| `zeta`, `delta` | relative longitudinal position, relative momentum deviation | yes: energy–channeling correlations |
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

| | short crystal | long crystal (H8 data) | TCCP | TCCPA |
|---|---|---|---|---|
| material | Si | Si | Si | Si |
| length along the beam | 4 mm | 74 mm | 70 mm | 70.5 mm |
| x (bending plane) | 2 mm | 2 mm | 2 mm | 2 mm |
| y | 35 mm | 12.8 mm | 8 mm | 22.5 mm |
| bending angle | 50 µrad | 6 mrad | 7 mrad | 13.3 mrad |
| planes (BDSIM) | (110) | (110) | – | – |
| codes | BDSIM, Xcoll | BDSIM, Xcoll | Xcoll | Xcoll |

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

Reference values of run 8430 (Gaussian fits, before the 5σ core selection):

| | µ | σ |
|---|---|---|
| θx [µrad] | −0.93 ± 0.01 | 26.92 ± 0.01 |
| θy [µrad] | 6.79 ± 0.01 | 40.22 ± 0.02 |
| x [mm] | −0.21 ± 0.00 | 2.30 ± 0.00 |
| y [mm] | 0.60 ± 0.00 | 2.40 ± 0.00 |

The TWOCRYST studies use three beams (`BEAM` argument): `pencil` (uniform on the crystal
face, no divergence), `beam` (Gaussian, σx = σy = 2 mm, σθ = 60 µrad, as in the TWOCRYST
H8 article) and `h8` (the beam model above).

## Useful commands

```bash
ls -1q <folder>/cry2_* | wc -l          # how many output files in a folder
tree -a -I '.git|node_modules'          # folder structure
```
