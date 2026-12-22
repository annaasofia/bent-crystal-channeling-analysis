# Analysis of 74 mm, 6 mrad bent crystals (TWOCRYST, SPS H8)

Logbook of Anna Sofia Moro, Jul–Dec 2026.

**How to read this file:** start with [Part A: Handover](#part-a-handover). It covers what was done, the main numbers, where everything is, and what is still open. [Part B: Weekly logbook](#part-b-weekly-logbook) is the chronological record, with the details, derivations and reasoning behind each step. Later weeks sometimes revise earlier ones. When this happens a note (`> Superseded` / `> Note`) points to the newer entry.

---

# Part A: Handover

## A.1 Project in one paragraph

Two 74 mm long, 6 mrad bent Si (110) crystals were tested on the SPS H8 beam (runs 8430, 8431, 8650, 8655, 8656). The telescope reconstructs each track before and after the crystal. The analysis measures the **single-pass channelling efficiency** $\epsilon_{ch}=N_{ch}/N_{tot}$. It does this after (1) checking the detector alignment, (2) finding the crystal footprint on the beam, (3) correcting for the crystal **torsion**, and (4) selecting particles within $\pm\theta_L/2$. Separately, **multiple Coulomb scattering (MCS)** is used to locate the crystal and clamp edges without relying on channelling. The measurement is then compared with **simulations** (BDSIM + Geant4 and Xsuite/Xcoll) of the short and long crystals and of the TWOCRYST TCCP/TCCPA crystals. The simulations use the measured beam distribution and the detector smearing.

## A.2 Status at handover

| Topic | Status | Where |
|---|---|---|
| Data structure and first look | done | [Week 1](#week-1), [Week 2](#week-2) |
| Detector alignment check | done | [Week 4](#calibrate-the-detectors-and-alignment-check) |
| Crystal footprint, channelling method | done (first version, see corrections in week 5) | [Week 4](#crystal-edges-found-for-each-run), [Week 5](#open-points-and-checks) |
| Torsion map and channelling efficiency | done, all 5 runs | [Week 3](#measure-the-torsion-correction), [Week 4](#mapping-the-torsion) |
| Statistical errors and systematics | method defined and applied; see the warning in A.6 | [Week 6](#week-6) |
| MCS and edges, scattering method | done | [Week 8](#find-the-crystal-edges-scattering-method), [Week 13](#mcs-final-results) |
| Beam distribution for the simulation | done | [Week 10](#study-the-beam-distribution), [Week 11](#study-the-beam-distribution-part-2) |
| BDSIM and Xcoll simulations, short and long crystal | done | [Week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal) |
| TWOCRYST TCCP/TCCPA with the H8 beam | done | [Week 20](#twocryst-h8-beam-setup) |
| Efficiency vs detector resolution / radius / length | **in progress** | [Week 20](#efficiency-vs-detector-resolution), [Week 22](#tccp-simulations) |
| Old H8 2023 data (`old_data/`) | **first look only** | [Week 22](#old-data) |

## A.3 Key results

**Channelling efficiency, data** (parabolic torsion model, [week 4](#mapping-the-torsion); final values from [`data_analysis/results/summary.md`](../../data_analysis/results/summary.md)):

| run | crystal | $p$ [GeV/c] | $\tau_y$ [µrad/mm] | $\epsilon_{ch}$ | peak $\Delta\theta_x$ [µrad] | peak $\sigma$ [µrad] | discarded data |
|---|---|---|---|---|---|---|---|
| 8430 | 1 | 180 | 7.82 ± 0.05 | (19.35 ± 0.06 stat)% | 6010.9 ± 0.1 | 18.5 ± 0.1 | 98% |
| 8431 | 1 | 180 | 7.98 ± 0.05 | (19.02 ± 0.07 stat)% | 6010.3 ± 0.1 | 18.7 ± 0.1 | 98% |
| 8650 | 1 | 150 | 3.95 ± 0.02 | (17.13 ± 0.05 stat)% | 6053 ± 1 | 40.8 ± 0.4 | 96% |
| 8655 | 2 | 180 | 3.99 ± 0.02 | (18.09 ± 0.06 stat)% | 6106.5 ± 0.8 | 39.5 ± 0.4 | 97% |
| 8656 | 2 | 180 | 3.98 ± 0.02 | (18.08 ± 0.06 stat)% | 6102.5 ± 0.9 | 40.8 ± 0.4 | 97% |

**Other results:**
- **Lindhard angle**, (110) Si, bent: $\theta_L = 12.99$ µrad at 180 GeV/c (12.98 µrad for 8655/8656, where the measured $\theta_b$ is larger) and $14.29$ µrad at 150 GeV/c ([week 4](#crystal-edges-found-for-each-run)).
- **Detector alignment:** in/out offsets ≤ 0.015 mm and slopes 0.995–0.999. The telescope is aligned ([week 4](#calibrate-the-detectors-and-alignment-check)).
- **MCS in the crystal**, measured along $y$: $\theta_{MCS}=62.9\pm0.2$ µrad (8430, 8431), $67.3\pm0.5$ (8655), $69.5\pm0.4$ (8656) at 180 GeV/c, against 66.5 µrad from the Highland formula; $74.0\pm0.1$ µrad for 8650 (150 GeV/c). Clamps: ≈100–101 µrad (8430/8431) and 99 ± 1 µrad (8655); the values for 8650 and 8656 are not reliable (see [week 13](#mcs-final-results)). The $x$ direction is not suitable for this measurement because of VR, channelling and dechannelling ([week 13](#mcs-final-results)).
- **Crystal footprint from MCS:** width along $x$ = 2.11 mm for 8430/8431 (fit error < 0.01 mm), 2.13–2.30 mm for the other runs ([week 13](#mcs-final-results)).
- **Simulations**, channelling efficiency with tracker smearing ([week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal)):

| | BDSIM | Xcoll |
|---|---|---|
| long crystal (74 mm) | 22.4 ± 0.1 % | 27.6 ± 0.1 % |
| short crystal (4 mm) | 63.3 ± 0.5 % | 63.5 ± 0.2 % |

## A.4 Where things are

Paths are relative to the repository root, a git repository on Anna Sofia's personal GitHub: [github.com/annaasofia/bent-crystal-channeling-analysis](https://github.com/annaasofia/bent-crystal-channeling-analysis). Each folder has its own README with the details.

| Path | Content |
|---|---|
| [README.md](../../README.md) | overview of the repository, where the results are, open points |
| `data_analysis/data/` | the 5 reconstructed ROOT files `recoDataSimple_<run>_xtalMerging.root` (not in git; original source: [CERNBox, P. Hermes](https://cernbox.cern.ch/files/spaces/eos/user/p/pahermes/018_crystals/260701_Anna_Background_Infos/)) |
| [data_analysis/README.md](../../data_analysis/README.md) | how to run the data analysis, options, run parameters |
| [data_analysis/run_all.py](../../data_analysis/run_all.py) | runs the three scripts on all (or some) runs and writes `results/summary.md` |
| [data_analysis/compute_channeling.py](../../data_analysis/compute_channeling.py) | torsion map, Lindhard cut, efficiency and (optional) systematics (`python compute_channeling.py <run>`) |
| [data_analysis/compute_edges1.py](../../data_analysis/compute_edges1.py) | crystal edges from the channeled particles (sliding window) (`python compute_edges1.py <run>`) |
| [data_analysis/compute_edges2.py](../../data_analysis/compute_edges2.py) | edges and MCS from the scattering method (`python compute_edges2.py <run>`) |
| [run_config.py](../../data_analysis/run_config.py), [selection.py](../../data_analysis/selection.py), [channeling_functions.py](../../data_analysis/channeling_functions.py), [plotting_utils.py](../../data_analysis/plotting_utils.py) | run parameters (momentum per run, deflection peak found in the data, θ_L), data loading, shared functions, plot style |
| `data_analysis/preliminary_analysis/` | first-look scripts: `open.py`, `open_as_df.py`, `checkdata.py`, `check_alignment_detectors.py`, `count_rate.py` / `count_rate.C` |
| `data_analysis/plots/plots_<run>_{py,edges1,edges2}/` | output plots |
| `data_analysis/results/` | `results_<run>.json` and `summary.md` / `summary.csv` (all numbers of all runs) |
| [simulation/README.md](../../simulation/README.md) | simulation studies, how to run, `.npz` content, crystal and beam parameters |
| [simulation/common/](../../simulation/common/) | `sim_analysis.py` (analysis of every simulated sample), `beam_model.py` (H8 beam), `crystals.py`, `trackerInterface.gmad` (BDSIM input) |
| `simulation/bdsim_shortcrystal/`, `bdsim_longcrystal/` | BDSIM runs and `plot_simulation.py` (analysis of both BDSIM and Xcoll samples) |
| `simulation/xcoll_shortcrystal/`, `xcoll_longcrystal/` | Xcoll runs and their plots |
| `simulation/twocryst_TCCP/`, `twocryst_TCCPA/` | TWOCRYST crystals: `eff_vs_radius/`, `eff_vs_length/`, `eff_vs_smear/` |
| `simulation/compare/` | BDSIM vs Xcoll (vs data) $\Delta\theta_x$ comparison (`python compare_crystal.py <long|short|tccp|tccpa>`) |
| `old_data/` | H8 2023 data: `explore.py`, first-look plots, beam-time logbook PDF |
| [docs/references/bibliography.md](../references/bibliography.md) | bibliography |
| `thesis/` | thesis and presentations (PDF) |

**lxplus (long-crystal simulations):** `/afs/cern.ch/work/a/amoro/public/simulations/` and the BDSIM build in `/afs/cern.ch/work/a/amoro/public/bdsim/`. The mamba installation is in `/eos/home-a/amoro/miniforge3`.
> ⚠ These folders are in Anna Sofia's personal CERN account (`amoro`). Copy anything **before the account is closed**.

## A.5 How to rerun

```bash
# data analysis: everything for all runs (or --runs 8430 ...), table in data_analysis/results/summary.md
python data_analysis/run_all.py
# single scripts
python data_analysis/compute_channeling.py <run>
python data_analysis/compute_edges1.py <run>
python data_analysis/compute_edges2.py <run>

# simulations: analysis of the existing samples and comparison (details in simulation/README.md)
python simulation/bdsim_longcrystal/plot_simulation.py <bdsim|xcoll>
python simulation/compare/compare_crystal.py <long|short|tccp|tccpa>
```
- Local BDSIM simulation: see [week 7](#simulation).
- BDSIM build and condor submission on lxplus: see [week 12](#simulation-for-the-long-crystal-bdsim-on-lxplus) and [submit jobs](#submit-the-jobs-on-the-cluster).

**Conventions:**
- angles in µrad (raw data are in rad, $\times 10^6$)
- positions in mm, on the crystal plane $z=0$
- seeds: beam generation `seed=82`, smearing `seed=83` (random chosen)
- rounding rule: see [week 12, digits](#to-do-about-mcs)

## A.6 Open points and known issues

1. **BDSIM vs Xcoll, long crystal:** 22.4 % vs 27.6 % efficiency ([week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal)). The measured data give $\approx$ 19.4 % (8430).
2. **Run 8650:** the channelling peak is shifted by ≈42 µrad (6053 vs 6011 µrad; $\approx$ 70 µrad in the first estimate of week 5, ≈64 µrad in an intermediate version) compared with crystal-1 runs at 180 GeV/c. The tracker calibration is excluded as the cause, and the shift is still unexplained ([week 5](#open-points-and-checks)).
3. **Systematic error on $\epsilon_{ch}$:** the tables give only the statistical error. The method is in [week 6](#systematics); the systematics are switched off by default: set `RUN_SYSTEMATICS = True` (and choose the sources in `SYSTEMATICS`) at the top of `compute_channeling.py`.
4. **Efficiency vs detector resolution and vs bending radius / length (TCCP):** in progress ([week 20](#efficiency-vs-detector-resolution), [week 22](#tccp-simulations)). The folders `eff_vs_sigma/`, `eff_vs_smear/`, `eff_vs_radius/` and `eff_vs_length/` exist.
5. **Measured efficiency overestimated**: the measured $\epsilon_{ch}$ is certainly an overestimate. The data analysis uses only complete tracks (particles reconstructed both before and after the crystal), so $N_{tot}$ is underestimated: it should also include the particles that could have been channelled (inside the crystal and within $\pm\theta_L/2$) but were absorbed or lost in the crystal. In the simulation these particles are counted in $N_{tot}$ ([week 14](#analysis-and-plots-for-the-long-crystal-simulations)).
6. **Runs 8650/8655/8656:** the fitted channelling peak is ≈40 µrad wide (≈18 µrad in 8430/8431) and its centre lies below the start of the fit window (peak − 20 µrad): the asymmetric window probably does not describe a broader or double peak.
7. **Edges from the scattering width (`compute_edges2.py`):** for 8650 and 8655 the four-step fit in y gives 15–19 mm, wider than the crystal (12.8 mm). For 8656 the lower $y$ edge has an uncertainty of 12.5 mm and the clamp value has an error of $\sim10^{-6}$ µrad: the fit did not converge properly. The clamp value of 8650 (59 µrad) is smaller than the crystal value, which is unphysical. These clamp values are not reliable ([week 13](#mcs-final-results)).
8. **Fit uncertainty on $\epsilon_{ch}$:** integrated from µ−3σ to 8000 µrad, while the nominal efficiency uses µ±3σ.
9. **TCCP simulation:** the fit window starts at 5990 µrad (value of the 6 mrad crystal, TCCP bends 7 mrad); the BDSIM sample uses the H8 beam model, the Xcoll one the Gaussian TWOCRYST beam. **TCCPA:** BDSIM edge cut 0.458 mm vs L·θ_b/2 = 0.469 mm.

---

# Part B: Weekly logbook

1. [WEEK 1 (JUL 01)](#week-1)
    - [Some bibliography](#some-bibliography)
    - [Data structure](#looking-at-data-structure)
    - [Opening the data and computing the angles](#opening-the-data-and-computing-the-angles)
    - [Studying the experimental setup](#studying-the-experimental-setup)
2. [WEEK 2 (JUL 06)](#week-2)
    - [Runs](#runs)
    - [Measuring the channelling efficiency (steps to do)](#measure-the-channelling-efficiency)
3. [WEEK 3 (JUL 13)](#week-3)
    - [Measuring the torsion correction](#measure-the-torsion-correction)
4. [WEEK 4 (JUL 20)](#week-4)
    - [Calibrate the detectors and alignment check](#calibrate-the-detectors-and-alignment-check)
    - [Crystal edges](#crystal-edges-found-for-each-run)
    - [Mapping the torsion](#mapping-the-torsion)
5. [WEEK 5 (JUL 27)](#week-5)
    - [Open points and checks (edges, 8650, spikes)](#open-points-and-checks)
    - [Multiple Coulomb Scattering](#multiple-coulomb-scattering)
    - [Measuring multiple coulomb scattering](#measuring-multiple-coulomb-scattering)
6. [WEEK 6 (AUG 10)](#week-6)
    - [Taking into account d and theta errors](#taking-into-account-d-and-theta-errors)
    - [Computing efficiency errors](#computing-efficiency-errors)
    - [Systematics](#systematics)
7. [WEEK 7 (AUG 17)](#week-7)
    - [Setting up the simulation](#simulation)
8. [WEEK 8 (AUG 24)](#week-8)
    - [Find the crystal edges: scattering method](#find-the-crystal-edges-scattering-method)
9. [WEEK 9 (AUG 31)](#week-9)
10. [WEEK 10 (SEP 07)](#week-10)
    - [Study the beam distribution](#study-the-beam-distribution)
11. [WEEK 11 (SEP 14)](#week-11)
    - [Study the beam distribution (part 2)](#study-the-beam-distribution-part-2)
    - [Channelling Analysis on the simulated short crystal](#channelling-analysis-on-the-simulated-short-crystal)
    - [Simulation results - short crystal](#simulation-results---short-crystal)
12. [WEEK 12 (SEP 21)](#week-12)
    - [Completing the MCS analysis](#to-do-about-mcs)
    - [Simulating the long crystal: BDSIM on lxplus](#simulation-for-the-long-crystal-bdsim-on-lxplus)
    - [Submit the jobs on the cluster](#submit-the-jobs-on-the-cluster)
13. [WEEK 13 (SEP 28)](#week-13)
    - [About MCS - adding different contributions](#about-mcs-adding-different-contributions)
    - [MCS final results](#mcs-final-results)
14. [WEEK 14 (OCT 05)](#week-14)
    - [Analysis and plots for the long crystal simulations](#analysis-and-plots-for-the-long-crystal-simulations)
15. [WEEK 15 (OCT 12)](#week-15)
    - [MCS in simulations](#mcs-in-simulations)
16. [WEEK 16 (OCT 19)](#week-16)
    - [Plotting long crystal final simulation](#plotting-long-crystal-final-simulation)
    - [Xcoll](#xcoll)
17. [WEEK 17 (OCT 26)](#week-17)
    - [Chapters 3 & 4 of the thesis](#chapters-3--4-of-the-thesis)
18. [WEEK 18 (NOV 02)](#week-18)
    - [Simulation results: BDSIM vs Xcoll, short and long crystal](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal)
19. [WEEK 19 (NOV 09)](#week-19)
20. [WEEK 20 (NOV 16)](#week-20)
    - [TWOCRYST H8 beam setup](#twocryst-h8-beam-setup)
    - [Efficiency vs detector resolution](#efficiency-vs-detector-resolution)
21. [WEEK 21 (NOV 23)](#week-21)
22. [WEEK 22 (DEC 07)](#week-22)
    - [Old data](#old-data)
    - [TCCP simulations](#tccp-simulations)

## WEEK 1

### Some bibliography
Full list in [bibliography.md](../references/bibliography.md).
- [_Crystal channelling and its application at high-energy accelerators_](../references/CrystalChanneling_Biryukov.pdf) by Biryukov, Chesnokov, Kotov
- [_Performance of short and long bent crystals for the TWOCRYST experiment at the Large Hadron Collider_](../references/s10052-025-15092-y.pdf), The European Physical Journal C (2025)
- [_New directions for bent crystals_](https://cerncourier.com/new-directions-for-bent-crystals/), CERN Courier, P. Hermes, I. Meinke, S. Redaelli (2026)

### Looking at data structure
Data to look at:
[recoDataSimple_8430_xtalMerging.root](https://cernbox.cern.ch/files/spaces/eos/user/p/pahermes/018_crystals/260701_Anna_Background_Infos/recoDataSimple_8430_xtalMerging.root) (local copies of all runs in `data_analysis/data/`):
- 1 tree (`simpleEvent`), 1 entry = 1 event (1 particle crossing the telescope)
- 9 branches (`/I` = integer, `/D` = double):

| branch | leaves | unit | meaning |
|---|---|---|---|
| `Time`, `Date` | `Char_t` strings | – | time and date of the event (to read them: `simpleEvent->Scan("Time:Date")` in the ROOT terminal) |
| `Event` | `run`, `evtnum`, `nuclear`, `nuclearRaw` (`/I`) | – | run number, event number, nuclear interaction flags |
| `GonioPos` | `x`, `y`, `z` (`/D`) | raw goniometer readout (unit not given in the file) | goniometer position, constant within a run (checked with [checkdata.py](../../data_analysis/preliminary_analysis/checkdata.py)) |
| `MultiHits` | `p_nHits[6]` (`/I`) | – | number of hits on each of the 6 tracking planes |
| | `thetaIn_x`, `thetaIn_y`, `thetaInErr_x`, `thetaInErr_y` (`/D`) | rad | incoming angle and its error |
| | `d0_x`, `d0_y`, `d0Err_x`, `d0Err_y` (`/D`) | mm | incoming impact position and its error |
| `Tracks` | `thetaIn_x`, `thetaIn_y`, `thetaOut_x`, `thetaOut_y` (`/D`) | rad | angle of the incoming (upstream arm) and outgoing (downstream arm) track |
| | `thetaInErr_*`, `thetaOutErr_*` (`/D`) | rad | angular errors (constant within a run: $\sim 8.9\,\mu\text{rad}$ for 8430/8431) |
| | `d0_x`, `d0_y`, `d0Out_x`, `d0Out_y` (`/D`) | mm | incoming and outgoing track extrapolated to the crystal plane |
| | `d0Err_*`, `d0OutErr_*` (`/D`) | mm | position errors (constant within a run: $\sim 0.105$ mm in, $\sim 0.093$ mm out for 8430/8431) |
| | `chi2_x`, `chi2_y`, `chi2Out_x`, `chi2Out_y` (`/D`) | – | $\chi^2$ of the track fits |
| `MultiTracks` | `d0In1_*` … `d0Out3_*` (`/D`) | mm | impact positions of up to 3 tracks in multi-track events |
| | `thetaIn1_*` … `thetaOut3_*` (`/D`) | rad | angles of up to 3 tracks in multi-track events |
| `SingleTrack` | `singleTrackEvent` (`/I`) | – | 1 if the event has exactly one track (clean event) |
| `MultiHit` | `multiHitEvent` (`/I`) | – | 0/1 flag, always equal to `SingleTrack` in every run |

Notes:
- the angles are stored in **rad**: in the analysis I always multiply them by $10^6$ to work in $\mu$rad;
- the positions are stored in **mm** and refer to the crystal plane ($z=0$), so `d0` is the entry point and `d0Out` the exit point of the particle on the crystal;
- the $\chi^2$ values are $\sim 10^{-24}$, i.e. numerically zero: with only two planes per arm the straight line passes exactly through both hits, so the $\chi^2$ cannot be used as a quality cut.

$\to$ code to open them: [open.py](../../data_analysis/preliminary_analysis/open.py) (lists branches and leaves) or [open_as_df.py](../../data_analysis/preliminary_analysis/open_as_df.py) (`RDataFrame`), both run as `python open.py <run>` from `preliminary_analysis/`

or from the ROOT terminal:
```
root -l file.root

root [0] TFile file0 = TFile::Open(file.root)
root [1] file0->ls()
root [2] name_tree->GetListOfLeaves()->Print()
root [3] name_tree->Print()
root [4] new TTreeViewer(name_tree)
root [5] name_tree->Draw("name_variable")
```
or also the command:
```
root [0] new TBrowser
```

### Opening the data and computing the angles

**Opening the file with `RDataFrame` (Python):**
```python
import ROOT

df = ROOT.RDataFrame("simpleEvent", "../data/recoDataSimple_8430_xtalMerging.root")
print(df.Count().GetValue())                  # number of events
df_clean = df.Filter("SingleTrack == 1")      # keep only single-track (clean) events
```
The leaves are accessed as `branch.leaf`, e.g. `Tracks.thetaIn_x`, `Tracks.d0_y`, `GonioPos.x`. To look at the first rows:
```python
df.Display(["Tracks.d0_x", "Tracks.d0Err_x", "Tracks.thetaIn_x"], 10).Print()
```
To get numpy arrays (e.g. for matplotlib):
```python
arr = df_clean.AsNumpy(["Tracks.d0_x", "Tracks.d0_y", "Tracks.thetaIn_x"])
x = arr["Tracks.d0_x"]
```

**Computing the angles** (converted from rad to $\mu$rad):
```python
df = df.Define("thetaIn_x",  "Tracks.thetaIn_x  * 1e6") \
       .Define("thetaOut_x", "Tracks.thetaOut_x * 1e6") \
       .Define("Deltatheta_x", "(Tracks.thetaOut_x - Tracks.thetaIn_x) * 1e6") \
       .Define("DeltathetaErr_x",
               "sqrt(Tracks.thetaInErr_x*Tracks.thetaInErr_x + Tracks.thetaOutErr_x*Tracks.thetaOutErr_x) * 1e6")
```
- $\theta_{in}$ is the angle of the track reconstructed by the upstream arm (before the crystal), $\theta_{out}$ by the downstream arm (after the crystal);
- the deflection given by the crystal is $\Delta\theta_x=\theta_{out,x}-\theta_{in,x}$: unchanneled particles are around 0, channeled particles around the bending angle $\theta_b\sim 6000 \mu\text{rad}$;
- the two arms are independent, so the error on the deflection is $\sigma_{\Delta\theta}=\sqrt{\sigma_{\theta,in}^2+\sigma_{\theta,out}^2}$;
- each angle comes from two hits on two planes at distance $L$: $\theta=\frac{x_2-x_1}{L}$, so $\sigma_\theta=\frac{\sqrt{2}\,\sigma_x}{L}$ (this is why the downstream arm, with a shorter $L$, gives a coarser position, see [week 5](#open-points-and-checks));
- the same is done along $y$ (`thetaIn_y`, `thetaOut_y`), where there is no channelling deflection.

**Typical plots**:
```python
h = df.Histo1D(("h_dtheta", ";#Delta#theta_{x} [#murad];events", 1000, -200, 6500), "Deltatheta_x")
h2 = df.Histo2D(("h_acc", ";#theta_{in,x} [#murad];#Delta#theta_{x} [#murad]",
                 200, -100, 100, 500, -200, 6500), "thetaIn_x", "Deltatheta_x")   # crystal acceptance
hxy = df.Histo2D(("h_xy", ";d_{0,x} [mm];d_{0,y} [mm]", 200, -10, 10, 200, -10, 10),
                 "Tracks.d0_x", "Tracks.d0_y")                                      # beam spot
```

### Studying the experimental setup

- distances of the tracking planes from the crystal: [-12434.0, -10356.0, 487.0, 4714.0, ~~11004.0~~, ~~19533.0~~] (units not written down, presumably mm);
- for the long crystals only the first four planes were used: two for the incoming track and two for the outgoing track;

## WEEK 2

### Runs

| run | crystal | momentum | date (DD/MM/YY) | start time (HH:MM:SS) |
|---|---|---|---|---|
| 8430 | long crystal 1 | 180 GeV/c | 15/10/24 | 18:47:45 |
| 8431 | long crystal 1 | 180 GeV/c | 15/10/24 | 20:19:23 |
| 8650 | long crystal 1 | 150 GeV/c ⚠ (see [week 5](#open-points-and-checks)) | 27/10/24 | 18:16:15 |
| 8655 | long crystal 2 | 180 GeV/c | 28/10/24 | 01:27:16 |
| 8656 | long crystal 2 | 180 GeV/c | 28/10/24 | 02:17:40 |

First checks:
- isolate clean events (`singleTrackEvent == 1`), which removes "pile-up" events, and check $\chi^2$ (`chi2_x`, `chi2_y`) (useless as a cut, see [week 1](#looking-at-data-structure))
- beam divergence profile, i.e. how the beam arrives at the detector: `thetaIn_y` vs `thetaIn_x`, `d0_y` vs `d0_x` and phase spaces
- $\Delta\theta_x=\theta_{out}-\theta_{in}$ of `singleTrackEvent` (peaks expected at 0 and at $\theta_b$)
- crystal acceptance: $\Delta\theta_x$ vs $\theta_{in,x}$

Preliminary plot:
![Preliminary data checks](image.png)

Next checks (all done):
- check with [checkdata.py](../../data_analysis/preliminary_analysis/checkdata.py) that the goniometer position ($x,y,z$) does not change within a run $\to$ confirmed
- check `SingleTrack` and `MultiHit` $\to$ both are 0 or 1 and match in every run
- compare the crystal parameters in the [article](../references/s10052-025-15092-y.pdf) with mine:

    | | | TCCP | TCCPA | new long crystals |
    |-|-|-----|-------|-------|
    |length|[mm]|70|70.5|74|
    |width|[mm]|8|22.5|12.8|
    |height|[mm]|2|2|2|
    |bend radius $\rho$ | [m]|10|5.3|12|
    |bend angle $\theta_b$ | [mrad]|7.0|13.3|6.0|
    |$\theta_L$ @ 180 GeV/c | [$\mu$ rad]|12.9|12.5|12.99|

$$\theta_L=\bigg(1-\frac{\rho_c}{\rho}\bigg)\sqrt{\frac{2U_0}{E}}$$
where:
- $\rho_c=\frac{E}{U'(x_c)}$ is the critical radius
- $E = p\beta c = 180\, \text{GeV}$ or $150\, \text{GeV}$
- $U'(x_c)=5.7\text{ GeV/cm}$ for the (110) plane in silicon
- $U_0=16\text{ eV}$ for silicon
- $\rho=\frac{L}{\theta_b}$

So for the $L=74\text{ mm}$ long crystals, with $\theta_b=6\text{ mrad}$:
$\big(1-\frac{180\cdot 10\cdot 6 \cdot 10^{-3}}{74\cdot5.7}\big)\sqrt{\frac{2\cdot 16}{180\cdot 10^9}}=12.992\,\mu\text{rad}$ (180 GeV/c), or
$\big(1-\frac{150\cdot 10\cdot 6 \cdot 10^{-3}}{74\cdot5.7}\big)\sqrt{\frac{2\cdot 16}{150\cdot 10^9}}=14.294\,\mu\text{rad}$ (150 GeV/c)

### Measure the channelling efficiency

$$\epsilon_{ch}=\frac{N_{ch}}{N_{tot}}\cdot 100$$

Planned steps (implemented in weeks 3–4):
- **Center the angle and choose $\theta_0$ for the torsion correction $\tau_y$.** $\tau_y$ is the variation of the crystal plane orientation along the direction perpendicular to the bending plane ($y$, while bending is along $x$), and it must be accounted for. The crystallographic planes have different orientations across the crystal front surface, and this changes the angular range in which particles can be channeled. So the cut at $\pm \theta_L/2$ may not be centred on zero: it needs a correction parameter $\theta_0 = \theta_0 (y)$.
    - [compute_edges1.py](../../data_analysis/compute_edges1.py) treats the crystal as ideal and finds a single global $\theta_{optimal}$ from the peak of the angular scan, i.e. the $\theta_0$ that maximizes the efficiency.
    - The article instead divides the beam spot (`d0_x` vs `d0_y`) into a checkerboard grid. In each square it performs an angular scan and finds the local peak angle $\theta_0$, then corrects each particle by subtracting the local $\theta_0$. $\to$ this is the method adopted ([week 3](#measure-the-torsion-correction)).
- **$N_{tot}$:** keep the events that have a single track, that actually entered the crystal, and that have an angle within $\pm\frac{1}{2}\theta_L$, i.e. $|\theta_{in,x}-\theta_0|\leq\frac{1}{2}\theta_L$.
    - Spatial filter (did the particle enter the crystal, width $\times$ length?): look at `d0` and `d0Out` in $x$ and $y$, both for all events and for the channeled ones ($\Delta\theta_x\gtrsim 5850\,\mu$rad, i.e. $\mu-4\sigma$ from a preliminary fit). The `d0Out` of the channeled events forms an almost perfect rectangle. A sliding window that maximizes the integral gives the crystal position with respect to the beam.
    - Angular filter: needs $\theta_0$ first (torsion map) to apply $|\theta_{in,x}-\theta_0|\leq\frac{1}{2}\theta_L$.
- **$N_{ch}$:** on the filtered $\Delta\theta_x$ histogram, fit a Gaussian to the channelling peak using only the right side of the peak, then integrate around the peak.
- **$\epsilon_{ch}$ and its error:** binomial error.

## WEEK 3

### Measure the torsion correction
Checkerboard grid search for the torsion correction (see [week 2](#measure-the-channelling-efficiency)) $\to$ [compute_channeling.py](../../data_analysis/compute_channeling.py):
- in every small square of the $xy$ beam distribution, find the $\theta_{x,in}$ that maximizes the efficiency with the $\frac{1}{2}\theta_L$ cut
- build a 2D torsion map ($x$, $y$, angle shift). Fit these values over the whole crystal surface to get a continuous map: $z=p_0+p_1 x + p_2 y + p_3 y^2$, where $p_0$ is $\theta_{baseline}$, $p_1$ is $\tau_x$ and $p_2$ is $\tau_y$. The fit gives an average torsion along $y$, while the torsion along $x$ is negligible ($\tau_x\sim 0$).
- the cut becomes $|\theta_{in,x}-(\theta_{0,center}+\tau_y\cdot d0_y)|\leq\frac{1}{2}\theta_L$. It accepts only the particles whose entry angle $\theta_{in}$ is at most $\theta_L/2$ away from the optimal local angle of the crystal plane at height $y$ ($\theta_{off} + \tau_y \cdot y$). This way the cut accounts for both the goniometer offset ($\theta_{off}$) and the twist ($\tau_y$) at the same time.
- compute the final $\epsilon_{ch}$ after shifting the incoming direction of each particle by the value of the torsion map at its impact position on the crystal surface
    $\to$ this gives a global efficiency curve

## WEEK 4

### Calibrate the detectors and alignment check
Detectors checked with [check_alignment_detectors.py](../../data_analysis/preliminary_analysis/check_alignment_detectors.py):
1. histograms in $x$ and $y$ of $d0_{out} - d0_{in}$: if the offset is smaller than $\sim 1–2\,\sigma$ of its own fit error, treat it as statistically consistent with zero;
2. linear fit of $d0_{in}$ vs $d0_{out}$: the slope should be $\sim 1$, which confirms that there is no rotation and no scale mismatch between the two detector planes;
3. skewness of the distribution (asymmetry around its mean), to rule out an asymmetric tail or a contaminating subpopulation.

Results:
|  | **x** |  |  |  |  |  | **y** |  |  |  |  |  |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|  | **offset** | **sigma** | **X2/ndf** | **skewness** | **slope** | **intercept** | **offset** | **sigma** | **X2/ndf** | **skewness** | **slope** | **intercept** |
| **8430** | 0.0028 +/- 0.0001 mm | 0.0911 mm | 1.521 | -0.0074 | 0.9954 | 0.0065 mm | 0.0046 +/- 0.0001 mm | 0.0915 mm | 1.527 | -0.0058 | 0.9987 | 0.0056 mm |
| **8431** | 0.0021 +/- 0.0001 mm | 0.0912 mm | 1.548 | -0.0014 | 0.9957 | 0.0051 mm | -0.0049 +/- 0.0001 mm | 0.0918 mm | 1.574 | 0.0160 | 0.9988 | -0.0043 mm |
| **8650** | 0.0092 +/- 0.0001 mm | 0.0989 mm | 1.145 | -0.0173 | 0.9966 | 0.0102 mm | 0.0040 +/- 0.0001 mm | 0.0997 mm | 1.172 | -0.0110 | 0.9989 | 0.0044 mm |
| **8655** | 0.0109 +/- 0.0001 mm | 0.0987 mm | 1.335 | -0.0202 | 0.9965 | 0.0111 mm | 0.0148 +/- 0.0001 mm | 0.0993 mm | 1.422 | -0.0403 | 0.9985 | 0.0151 mm |
| **8656** | 0.0080 +/- 0.0001 mm | 0.0988 mm | 1.348 | -0.0132 | 0.9965 | 0.0078 mm | 0.0109 +/- 0.0001 mm | 0.0996 mm | 1.368 | -0.0296 | 0.9987 | 0.0110 mm |

> Note: the digits here are finer than the tracker resolution, see the rounding rule in [week 12](#to-do-about-mcs).

### Crystal edges found for each run

Since the detectors are aligned, the shift we see between `d0` and `d0Out` has only physical causes.
If only the channelled particles are selected, their footprint in the $(x,y)$ plane reveals the position of the crystal with respect to the beam: a particle deflected by about $\theta_b$ has certainly been channelled, and a channelled particle has certainly entered the crystal.
To find the precise position, a fixed window of 2 mm $\times$ 12.8 mm (the crystal face) is moved across the $(x,y)$ plane, and the position that maximizes the integral (the number of particles inside the window) is kept. The search is done on the map of the exit face, which is cleaner. To project the position back to the entry face, the drift of the channelled particles along $x$ must be taken into account.

We can compute the $x$ shift of channeled particles precisely:
- curvature radius $R=\frac{L}{\theta}\sim 12$ m
- the lateral displacement at the end of an arc is $\Delta x = R (1 - \cos\theta)$
- with $\cos\theta=1-\theta^2/2$ (small angles)
- we obtain $\Delta x = \frac{L\cdot\theta}{2} = 0.222$ mm

Edges from [compute_edges1.py](../../data_analysis/compute_edges1.py) (channelling method):

| **run** | **$x_{min}$** | **$x_{max}$** | **$y_{min}$** | **$y_{max}$** |
|-|-|-|-|-|
|**8430**|-1.10 ± 0.11 mm | 0.90 ± 0.09 mm|-5.20 ± 0.11 mm | 7.60 ± 0.10 mm|
|**8431**|-1.10 ± 0.11 mm | 0.90 ± 0.09 mm|-5.15 ± 0.11 mm | 7.65 ± 0.10 mm|
|**8650**|-0.28 ± 0.12 mm | 1.72 ± 0.11 mm|-5.75 ± 0.12 mm | 7.05 ± 0.12 mm|
|**8655**|0.55 ± 0.12 mm | 2.55 ± 0.11 mm|-6.90 ± 0.12 mm | 5.90 ± 0.12 mm|
|**8656**|0.55 ± 0.12 mm | 2.55 ± 0.11 mm|-7.00 ± 0.12 mm | 5.80 ± 0.12 mm|

(final values, from [`summary.md`](../../data_analysis/results/summary.md))


### Mapping the torsion
I chose a parabolic fit function, i.e. the simplest model that describes the data accurately without hiding the physics:
$\theta(x,y) = \theta_{baseline} + \tau_x \cdot x + \tau_y \cdot y + p_3\cdot y^2$
- the `full_quadratic` function, with 6 parameters, can overfit the data and its noise, while `pure_parabolic_y` forces $\tau_x=0$, which is too risky
$\to$ first I check with `full_quadratic` that the curvature along $x$ is negligible, then I use `parabolic_y` for the final fit because it is more robust
- plot how uniform $\tau_y$ is across $(x,y)$: plot the residuals of the fit
- plot how uniform $\epsilon_{ch}$ is across $(x,y)$
- the global efficiency curve shows how well aligned the crystal is after the torsion correction: the efficiency peak should be centered at zero. The curve is obtained from all the data with a scan along $\theta_{in}$.

Final results:
|crystal| run | $\tau_y$        | $\tau_x$         | $\epsilon_{ch}$                     | angle               | sigma             | events discarded |
|---|-------------------|-----------------|------------------|-------------------------------------|---------------------|-------------------|------------------|
| 1 | 8430              | 7.82 ± 0.05 urad/mm | -1.06 ± 0.09 urad/mm | (19.35 ± 0.06 [stat])%   | (6010.9 ± 0.1) urad | (18.5 ± 0.1) urad | 98%              |
| 1 | 8431              | 7.98 ± 0.05 urad/mm | -1.43 ± 0.09 urad/mm | (19.02 ± 0.07 [stat])%   | (6010.3 ± 0.1) urad | (18.7 ± 0.1) urad | 98%              |
| 1 | 8650              | 3.95 ± 0.02 urad/mm | -0.83 ± 0.08 urad/mm | (17.13 ± 0.05 [stat])%   | (6053 ± 1) urad | (40.8 ± 0.4) urad | 96%              |
| 2 | 8655              | 3.99 ± 0.02 urad/mm | -0.40 ± 0.10 urad/mm | (18.09 ± 0.06 [stat])%   | (6106.5 ± 0.8) urad | (39.5 ± 0.4) urad | 97%              |
| 2 | 8656              | 3.98 ± 0.02 urad/mm | -0.60 ± 0.09 urad/mm | (18.08 ± 0.06 [stat])%   | (6102.5 ± 0.9) urad | (40.8 ± 0.4) urad | 97%              |

"angle" and "sigma" are the mean and width of the Gaussian fit to the channelling peak in $\Delta\theta_x$. Final values, from [`summary.md`](../../data_analysis/results/summary.md) (the efficiency, angle and sigma are the same as in [A.3](#a3-key-results)). $\tau_x$ is not compatible with zero within its statistical error ($-0.4$ to $-1.4$ µrad/mm), but it is small compared with $\tau_y$ for crystal 1.

## WEEK 5

### Open points and checks

**Exclude the edges from the torsion analysis.** A local torsion angle cannot be measured where there is no beam, so only the beam-illuminated window is used:
- `filter2_spatial_cut` and the fit need a different treatment of the edges: crop to where the data are
- torsion-map grid range: along $y$, use $\mu\pm 3 \sigma$ of the beam or the quantiles (which do not assume Gaussian tails). It should be a separate, narrower range that follows where the beam actually has statistics
- restricting the spatial-cut window too loses statistics. The data outside it are still used for the efficiency calculation, even if not for the fit

**Run 8650.**
- Luigi and Melanie reported problems during data taking, including with one magnet. The run was taken at 150 GeV/c, and because of a beamline hardware constraint the current was also lowered (otherwise the particles would not follow the intended trajectory)
- wider critical angle
- wider channelling peak, because lower-momentum particles get kicked around more (MCS scales as $1/p$)
- lower efficiency, because the dechannelling probability increases at lower energy (the trajectory is perturbed out of the channel more easily)
- **open:** why is the channelling peak shifted by $\sim70\,\mu\text{rad}$ (first estimate; final value ≈42 µrad, 6053 vs 6011 µrad, see [A.6](#a6-open-points-and-known-issues))? The tracker calibration is not the cause (see the [offset results](#calibrate-the-detectors-and-alignment-check))

### Multiple Coulomb Scattering
![Multiple Coulomb scattering](image-3.png)

The question to ask is: on average, how much is a particle deflected at the end of its path? Most particles are deflected by an angle near zero (the center of the Gaussian distribution).
The width of this curve is the key value, because it tells how much a particle is deflected on average. This value is the root-mean-square (RMS) angle, denoted $\theta_0$, and it can be computed with the Highland formula, which is derived from the Rutherford scattering cross section.
In the formula, $\theta_0\propto 1/p$ and $\propto 1/\beta c$ (the faster and more massive the particle, the less it is deflected), and $\propto z$. Then there are the material properties: the thickness $x$ and the radiation length $X_0$ (which depends on the density).

$\to$ from [PDG: Passage of Particles Through Matter](https://pdg.lbl.gov/2023/reviews/rpp2023-rev-passage-particles-matter.pdf#section.34.3)

A charged particle traversing a medium is deflected by many small-angle scatters. Most of this deflection is due to Coulomb scattering from nuclei as described by the Rutherford cross section. (However, for hadronic projectiles, the strong interactions also contribute to multiple scattering.)
For many small-angle scatters the net scattering and displacement distributions are Gaussian via the central limit theorem. Less frequent “hard” scatters produce non-Gaussian tails *(= particles that get a large kick because they hit a nucleus head-on)*. These Coulomb scattering distributions are well-represented by the theory of Molière (relativistic pions, kaons, and protons). If we define

$\theta_0=\theta_{plane}^{rms}=\frac{1}{\sqrt{2}}\theta_{space}^{rms}$

then it is sufficient for many applications to use a Gaussian approximation for the central 98% of the projected angular distribution, with an rms width given by Lynch & Dahl:

$\theta_0=\frac{13.6\text{ MeV}}{\beta c p}z\sqrt{\frac{x}{X_0}}\big[1+0.088\log_{10}\big(\frac{x z^2}{X_0 \beta^2}\big)\big]$
$=\frac{13.6\text{ MeV}}{\beta c p}z\sqrt{\frac{x}{X_0}}\big[1+0.038\ln\big(\frac{x z^2}{X_0 \beta^2}\big)\big]$

Here $p$, $βc$, and $z$ are the momentum, speed, and charge number of the incident particle, and $x/X_0$ is the thickness of the scattering medium in radiation lengths. This takes into account the $p$ and $z$ dependence quite well at small $Z$, but for large $Z$ and small $x$ the $β$-dependence is not well represented. This equation describes scattering from a single material, while the usual problem involves the multiple scattering of a particle traversing many different layers and mixtures. Since it is from a fit to a Molière distribution, it is incorrect to add the individual $θ_0$ contributions in quadrature *(= the air + silicon + copper etc. contributions cannot simply be summed in quadrature)*; the result is systematically too small. It is much more accurate to apply this equation once, after finding $x$ and $X_0$ for the combined scatterer. *(see [week 13](#about-mcs-adding-different-contributions) for the discussion)*

The nonprojected (space) and projected (plane) angular distributions are given approximately by

$\frac{1}{2\pi\theta_0^2}\exp\big(-\frac{\theta^2_{space}}{2\theta_0^2}\big)d\Omega$
$\frac{1}{\sqrt{2\pi}\theta_0}\exp\big(-\frac{\theta^2_{plane}}{2\theta_0^2}\big)d\theta_{plane}$

where $θ$ is the deflection angle. In this approximation, $\theta^2_{space} ≈ (θ_{plane,x}^2 + θ_{plane,y}^2)$, where the $x$ and $y$ axes are orthogonal to the direction of motion, and $dΩ ≈ dθ_{plane,x} dθ_{plane,y}$. Deflections into $θ_{plane,x}$ and $θ_{plane,y}$ are independent and identically distributed. Fig. 34.10 shows these and other quantities sometimes used to describe multiple Coulomb scattering. They are

$\psi^{rms}_{plane}=\frac{1}{\sqrt{3}}\theta_{plane}^{rms}=\frac{1}{\sqrt{3}}\theta_0$
$y^{rms}_{plane}=\frac{1}{\sqrt{3}}x\theta_{plane}^{rms}=\frac{1}{\sqrt{3}}x\theta_0$
$s^{rms}_{plane}=\frac{1}{4\sqrt{3}}x\theta_{plane}^{rms}=\frac{1}{4\sqrt{3}}x\theta_0$

All the quantitative estimates in this section apply only in the limit of small $θ^{rms}_{plane}$ and in the absence of large-angle scatters. The random variables $s$, $ψ$, $y$, and $θ$ in a given plane are correlated. Obviously, $y ≈ xψ$. In addition, $y$ and $θ$ have the correlation coefficient $ρ_{yθ} = \sqrt{3}/2 ≈ 0.87$ *(1 would be perfect correlation)*.

For Monte Carlo generation of a joint ($y_{plane}$, $θ_{plane}$) distribution, or for other calculations, it may be most convenient to work with independent Gaussian random variables ($z_1$, $z_2$) with mean zero and variance one, and then set

$y_{plane}=z_1\, x\, \theta_0(1-\rho^2_{y\theta})^{1/2}/\sqrt{3}+z_2\,\rho_{y\theta}\, x\, \theta_0/\sqrt{3}=z_1\, x\, \theta_0/\sqrt{12}+z_2\, x\, \theta_0/2$
$\theta_{plane}=z_2\,\theta_0$

*(This way the code gets an exit angle and a final position directly, already correlated, without simulating every small scatter inside.)*
Note that the second term for $y_{plane}$ equals $x\,θ_{plane}/2$ and represents the displacement that would have occurred had the deflection $θ_{plane}$ all occurred at the single point $x/2$.

$\to$ **MCS RMS for protons ($z=1$) at 180 GeV/c in the $L=74\text{ mm}$ silicon crystals ($X_0\sim9.37\text{ cm}$):**
$\theta_0=66.5 \,\mu\text{rad}$

### Measuring multiple coulomb scattering

$\to$ implemented in [compute_edges2.py](../../data_analysis/compute_edges2.py). This method is independent of the channelling efficiency and of the torsion.

The current method ([compute_edges1.py](../../data_analysis/compute_edges1.py)) finds the crystal edges by isolating the channeled particles and using their impact positions: the densest region is taken as the crystal footprint. But this uses only the channeled fraction, ~20% of the particles that actually crossed the crystal. Luigi suggested a method that does not rely on channelling at all: every particle that physically traverses the crystal picks up extra multiple Coulomb scattering that a particle passing beside the crystal does not.

- in small $(x,y)$ bins across the beam spot, compute the width (Gaussian sigma or RMS) of the outgoing angular distribution $\Delta\theta_x$ (or $\theta_{out}$), instead of the position of the channeled peak
- $\Delta\theta_x$ is taken only in a range of $\pm 150\,\mu\text{rad}$, to exclude channeled particles. MCS is a purely statistical process, described by a Gaussian around zero.
- map the local width as a function of impact position. Outside the crystal the width stays at the baseline. Inside the crystal it should jump to $\theta_0\sim66.5\,\mu\text{rad}$, so the edges are where there is a sharp, well-defined transition, which can be fitted with a step function

1. in reality $\sigma_{measured}$ also contains the detector resolution (usually measured in a run without target), added in quadrature: $\sigma_{meas}=\sqrt{\sigma_{mcs}^2+\sigma_{track,in}^2+\sigma_{track,out}^2}$
2. why is the width outside the crystal $\sim12\,\mu\text{rad}$ and not zero? Even without the crystal, particles do not travel on a perfectly straight track (detector resolution, plus a little air; see [week 12](#to-do-about-mcs))

RESULTS (first version):
- along $x$ the width is exactly $\sim2\text{ mm}$
- along $x$ outside the crystal $\sigma\sim12\,\mu\text{rad}$, which corresponds to the detector resolution, and inside the crystal the width increases to the MCS value (final numbers in [week 13](#mcs-final-results))

[results continued in week 8](#find-the-crystal-edges-scattering-method)

## WEEK 6

### Taking into account d and theta errors

- angle errors:
    - $\theta_{in,x}$ and $\theta_{in,y}$: $\sim8.89\,\mu\text{rad}$ for 8430/8431 and $\sim9.67\,\mu\text{rad}$ for 8650/8655/8656
    - then $\Delta\theta$ has an error of $\sim12.57\,\mu\text{rad}$ (8430/8431) or $\sim13.68\,\mu\text{rad}$ (8650/8655/8656)
from Melanie documentation: $9.0\mu\text{rad}$ in $\theta_{in}$ and $9.1\mu\text{rad}$ in $\theta_{out}$

- `d0` errors:
    - $d_{in,x}$ and $d_{in,y}$: $\sim0.105473\text{ mm}$ for 8430/8431 and $\sim0.115547\text{ mm}$ for 8650/8655/8656
    - $d_{out,x}$ and $d_{out,y}$: $\sim0.093297\text{ mm}$ for 8430/8431 and $\sim0.111709\text{ mm}$ for 8650/8655/8656
we can use 0.1 mm

In [`compute_edges1.py`](../../data_analysis/compute_edges1.py):
- add in quadrature the `d0` errors (tracker resolution on the coordinates) and the uncertainty due to the binning choice
- no error from fitting

In [`compute_edges2.py`](../../data_analysis/compute_edges2.py):
- resolution subtraction: the MCS width is a convolution of physics and tracker resolution, and the resolution adds in quadrature to a Gaussian width, not linearly
- the transition parameter (parameter 4 of the erf fit) is where the d0 resolution shows up in the edge finding. It is already fitted from the data, but it can be cross-checked: if the fitted transition is clearly larger than the mean resolution, there is real edge roughness beyond pure detector blur.
    - the fitted transition along x is $\sim 0.092$ mm and the resolution is $0.105$ mm, so the edge is as sharp as the tracker resolution allows (good sign)

### Computing efficiency errors

- torsion error (from the fit):
    - every square bin has a local $\theta_0\pm\sigma$ and a local $\epsilon_{ch}\pm\sigma$
    - `h2_torsion_map` carries real per-bin errors (from the local Gaussian fit above) instead of ROOT's default sqrt(content). This makes the surface fit a proper inverse-variance-weighted $\chi^2$ fit. Bins near the edges of the acceptance get a large `local_theta_0_err` and are automatically down-weighted, instead of weighing as much as the clean core bins.
    - `eff_err_stat` is the binomial (statistical) error on eff_ch, as before. A systematic term is added for the uncertainty of the torsion-map baseline, `theta_0_baseline_err`: rerun the Lindhard cut and the efficiency with theta_0 shifted by ±1 sigma, and take half the resulting spread in eff_ch.
    - this is deliberately a re-evaluation rather than an analytic slope propagation, because the sensitivity of the acceptance is NOT uniform. It is large where the local efficiency is still near its ~25% core value, and it vanishes towards the edges, where the local efficiency drops to ~0%. Rerunning the actual cut captures that shape automatically instead of assuming one fixed slope.

- computing the efficiency per bin and then combining the bins (a std dev that accounts for the 15–25% spread) would be wrong. It would come before the torsion correction and the Lindhard cut, and the bins have different statistics. The correct approach is to recompute the efficiency over the full dataset.
    - `h2_eff_map` is a validation of spatial uniformity across the crystal surface. If it is made after the correction, it shows whether the polynomial is right, whether it is missing a term, or whether a region of the crystal channels differently (edges/miscuts)
    - `plot_global_efficiency_curve` is also a diagnostic: if the efficiency peak is centered at $\theta=0$ after the correction, the torsion fit is correct, i.e. the correction surface recenters the whole angular distribution. A mean of $\sim 0.56 \pm 0.02$ is not compatible with zero, but it is negligible compared to the width of the Gaussian.

- the uncertainty of the Gaussian fits gives <0.001%, probably because of the high statistics
(I shifted mean and sigma by their fit errors and redid the efficiency computation: the errors are so small that nothing changes)

- time correlation, checked by block splitting: divide the run into 10 blocks and recompute the efficiency in each. A ratio >1 would point to non-homogeneous behaviour during the run.
```
RMS across blocks     = 0.238 %
Mean binomial error   = 0.200 %
Ratio (RMS/stat_err)  = 1.19  (consistent with binomial)
```

### Systematics

*The systematic errors are propagated to the final result, not to the intermediate fit parameters.*

How (shift-and-rerun):
1. recompute `filter3_Lindhard_cut()` with the varied parameter
2. recompute `channelling_efficiency()`
3. systematic error = half the difference between the two efficiencies, $|\epsilon_{up}-\epsilon_{down}|/2$
4. total error: add the errors in quadrature, assuming independence. Two of them are not obviously independent: the spatial-box shift changes which particles enter the torsion-map fit, which slightly changes `fit_params`. But the nominal `fit_params` are reused for the box variation, which assumes independence by construction. *Wording for the thesis: "systematics treated as uncorrelated; box and torsion-map re-fit not jointly propagated."*

Main sources:
- *fit model choice* ($\tau_x,\,\tau_y,\,c_y$ dependence):
`parabolic_y` and `full_quadratic` give different $\tau_y$; rerun the whole efficiency chain and take the difference in efficiency (one-sided)
- *torsion map grid binning* (`nx_slices`, `ny_slices`):
rerun `torsion_map` with a coarser (`nx_slices=5`) or finer x-binning and check the stability of $\tau_x$ (if $\tau_x$ shifts by more than its statistical error, it is a systematic worth quoting)
- *n-sigma integration window for $N_{ch}$* (bin min / bin max):
vary the lower bound (e.g. $2.5σ$ vs $3.5σ$) and take half the spread in efficiency. This is cheap: it needs only the final `channelling_efficiency` integration step, not the spatial/torsion/Lindhard chain.
- *preliminary channelling selection cut* $\mu-3\sigma$:
this threshold (`preliminary_cut_on_deltatheta`) decides which events count as "channeled" when building the torsion map and the spatial box, so it sits upstream of everything. Varying it (e.g. $μ − 2.5σ$ vs $μ − 3.5σ$) and checking how much $τ_x$, $τ_y$ and the final edges shift tests whether the downstream chain is sensitive to this somewhat arbitrary choice.

## WEEK 7

### Simulation

**Geant4** is a Monte Carlo toolkit for simulating particles passing through matter. Given a geometry, a set of materials, and a physics list (which processes are switched on: multiple scattering, ionization, hadronic interactions, etc.), it steps particles through space and simulates their interactions stochastically. `g4FTFP_BERT` is a standard hadronic physics list (Fritiof model at high energy, Bertini cascade at low energy): general-purpose, no crystal physics.

**BDSIM** is a Geant4-based application built for accelerator beamlines. It turns an accelerator lattice description into Geant4 geometry and tracks the beam through it, including realistic material interactions in collimators, targets and, through an extension, bent-crystal channelling. Its input language, *gmad*, looks like MAD-X syntax but describes beamline elements, materials, beam parameters and physics options.

**BDSIM-Link** (used by both scripts) is a hybrid tracking mode. An external code (here xtrack/xsuite) does the fast, analytic tracking through the magnets, and hands particles to Geant4/BDSIM only at the few elements where detailed matter interaction matters (a collimator jaw, a target, a crystal). This is much cheaper than tracking the whole ring in Geant4.

To run the scripts (paths on the CERN office PC):
```
conda activate bdsim_test
cd /home/amoro/Desktop/bdsim/.install/lib/python
export PYTHONPATH="$PWD:$PYTHONPATH"
cd /home/amoro/Desktop/tesi/simulation/bdsim_shortcrystal
ipython
```
and then run blocks of code one at a time in `ipython`.
OR
```
python run_simulation.py &
```
to run the simulation in the background (it keeps going if the terminal is closed). The data are saved to a file with a timestamp for the analysis (see [simulation/README.md](../../simulation/README.md)).
To check the progress (`USER PID %CPU %MEM VSZ RSS TTY STAT START TIME`):
```
ps aux | grep run_simulation
```

The folder [simulation/bdsim_test_example](../../simulation/bdsim_test_example/) contains [demo.py](../../simulation/bdsim_test_example/demo.py), a script that:
- tracks protons in a ring accelerator
- with 2 objects: a helium target (generates a halo) and a tungsten jaw collimator (absorbs the halo)
- runs 100 turns. Each turn the particles are sent through coll1 and the emittances are recorded, then xtrack propagates the surviving particles through the arc to coll2 and back to the start $\to$ the counts and coordinates of the surviving particles at both elements are logged each turn
- needs the file [trackerInterface.gmad](../../simulation/bdsim_test_example/trackerInterface.gmad) for the specifics

The folder [simulation/bdsim_shortcrystal](../../simulation/bdsim_shortcrystal/) contains [demo_crystal.py](../../simulation/bdsim_shortcrystal/demo_crystal.py), a script that:
- tracks 180 GeV protons through the short/long crystal
- needs the file `trackerInterface.gmad` for the specifics

## WEEK 8

### Find the crystal edges: scattering method

Results from [compute_edges2.py](../../data_analysis/compute_edges2.py) (final numbers in [week 13](#mcs-final-results)):

$\theta_{MCS} = \sqrt{\sigma_{high}^2-\sigma_{bsl}^2} = \sqrt{(\sigma_{bsl} + \sigma_{jump})^2-\sigma_{bsl}^2}$
*but the jump $(\sigma_{high} - \sigma_{bsl})$ looks more compatible with $\theta_{mcs}^{th}$*

**Considerations:**
- compare the impact position resolution with the width of the erf transition (how blurred the edge is), as a quality check. The gradient should not be arbitrary: it should be explained by the tracker's spatial resolution (`d0Err_x/y`, the uncertainty on the impact position). If the two numbers are comparable, the blurred edge in the fit is just the known instrumental resolution, not a physically gradual edge of the crystal (not edge damage or extensive mechanical damage). If the fitted transition were much wider than d0Err, something else would be going on.
- **material of the clamps:** in the Highland formula $p, \beta, z$ depend on the beam, while $x, X_0$ depend on the material traversed. Assuming $x$ (thickness along $z$) equal to the crystal or slightly more ($\sim 80\,\text{mm}$), I can solve for $X_0$:
    - stainless steel (Fe based) $X_0\sim 1.76\,\text{cm}$ $\to$ $\theta_{MCS} = 191.99$ µrad (for $l=100\,\text{mm}$)
    - titanium $X_0\sim 3.56\,\text{cm}$ $\to$ $\theta_{MCS} = 131.60$ µrad (for $l=100\,\text{mm}$)
    - brass/copper $X_0\sim 1.4-1.5\,\text{cm}$ $\to$ $\theta_{MCS} = 209.90/213.77$ µrad (for $l=100\,\text{mm}$)
    - aluminum $X_0\sim 8.9\,\text{cm}$ $\to$ $\theta_{MCS} = 80.44$ µrad (for $l=100\,\text{mm}$)
    - tungsten $X_0\sim 0.35\,\text{cm}$ $\to$ $\theta_{MCS} = 455.32$ µrad (for $l=100\,\text{mm}$)

    (measured clamp value: ≈100 µrad, [week 13](#mcs-final-results))

## WEEK 9

## WEEK 10

### Study the beam distribution

I studied the beam distribution of the real-data runs: the impact distributions in $(x,y)$ and $(\theta_x, \theta_y)$. Three of the four are clean Gaussians. The $x$ position looks uniform, but it is also a normal distribution, just over a wider range. Can these fitted distributions simply be sampled and used in the simulation?
$\to$ in principle yes, but with care.
Fitting the 1D marginal distributions and sampling them independently is correct only if the variables are uncorrelated. If there is a correlation (e.g. $x-\theta_x$, very common in a real beam because of the upstream optics), sampling $x$ and $\theta$ from two separate `np.random.normal()` destroys it, even if each marginal looks perfect.

I computed the covariance and correlation matrices not on all the data but within $\pm 5 \sigma$ of the Gaussian fit (98% of the data). Otherwise the widths of the angular distributions would be too large.

Units: positions in mm, angles in µrad.

|                  | $\mu_x$      | $\sigma_x$  | $\mu_y$      | $\sigma_y$  | $\mu_{\theta,x}$ | $\sigma_{\theta,x}$ | $\mu_{\theta,y}$ | $\sigma_{\theta,y}$ |
|------------------|--------------|-------------|--------------|-------------|------------------|---------------------|------------------|---------------------|
| 8430             | -0.21 ± 0.00 | 2.32 ± 0.00 | 0.60 ± 0.00  | 2.40 ± 0.00 | -0.93 ± 0.01     | 26.97 ± 0.01        | 6.56 ± 0.01      | 41.09 ± 0.01        |
| 8431             | -0.35 ± 0.00 | 2.37 ± 0.00 | 0.66 ± 0.00  | 2.40 ± 0.00 | -1.60 ± 0.01     | 27.08 ± 0.01        | 7.95 ± 0.01      | 41.02 ± 0.01        |
| 8650             | -0.60 ± 0.00 | 2.51 ± 0.00 | 0.55 ± 0.00  | 2.62 ± 0.00 | -2.79 ± 0.01     | 29.82 ± 0.01        | 5.64 ± 0.02      | 44.30 ± 0.01        |
| 8655             | -0.42 ± 0.00 | 2.22 ± 0.00 | -0.02 ± 0.00 | 2.53 ± 0.00 | -1.73 ± 0.01     | 29.63 ± 0.01        | -1.51 ± 0.01     | 43.59 ± 0.01        |
| 8656             | -0.38 ± 0.00 | 2.23 ± 0.00 | -0.04 ± 0.00 | 2.53 ± 0.00 | -1.37 ± 0.01     | 29.66 ± 0.01        | -1.24 ± 0.01     | 43.58 ± 0.01        |
| combined (simulation input) | -0.38 | 2.01 | 0.36 | 2.81 | -1.62 | 30.89 | 3.65 | 45.73 |

The "combined" row is **not** a weighted average of the fitted values above. The means are averaged with weights $w_i=n_i/n_{tot}$, but the widths are the square roots of the diagonal of the combined covariance matrix used in the simulation ([beam_model.py](../../simulation/common/beam_model.py)), $C_{tot}=\sum_i w_i\,[C_i+(\mu_i-\mu)(\mu_i-\mu)^T]$. Two things make them differ from the fitted $\sigma$: each $C_i$ is computed from the data within $\pm5\sigma$, not from the Gaussian fit (along $x$ the distribution is not really Gaussian, so the two differ), and the second term adds the spread of the means between runs. This is why some combined widths lie outside the range of the single runs. The detector resolution (9 µrad) is still included in the angular widths here; it is subtracted before generating the beam ([week 15](#how-to-apply-the-smear)).

Variable order in the matrices: $(x, y, \theta_x, \theta_y)$.

|**used** *8430 correlation matrix after cut:*  ||||
|--|--|--|--|
|[ 1.         |  0.01347898 |  0.51028308 | 0.02852061]|
|[ 0.01347898 |  1.         | -0.0796839  | 0.23902702]|
|[ 0.51028308 | -0.0796839  |  1.         | 0.05384073]|
|[ 0.02852061 |  0.23902702 |  0.05384073 | 1.        ]|

|*8430 correlation matrix before cut:*  ||||
|--|--|--|--|
|[ 1.         | 0.00249682  | 0.56065383  | 0.04752554]  |
|[ 0.00249682 |  1.         | -0.04600791 |  0.34909413] |
|[ 0.56065383 | -0.04600791 |  1.         |  0.07679966] |
|[ 0.04752554 |  0.34909413 |  0.07679966 |  1.        ] |

|**used** *8430 covariance matrix after cut:*||||
|--|--|--|--|
|[ 3.82592775e+00 |  7.08532402e-02 |  2.94087313e+01 | 2.44291188e+00]|
|[ 7.08532402e-02 |  7.22218856e+00 | -6.30959887e+00 | 2.81295028e+01]|
|[ 2.94087313e+01 | -6.30959887e+00 |  8.68147418e+02 | 6.94685664e+01]|
|[ 2.44291188e+00 |  2.81295028e+01 |  6.94685664e+01 | 1.91761445e+03]|

|*8430 covariance matrix before cut:*||||
|--|--|--|--|
|[   4.74346824 |   0.01606491 |   89.41765855 |    7.18923536]|
|[   0.01606491 |   8.72738918 |   -9.9530266  |   71.62957414]|
|[  89.41765855 |  -9.9530266  | 5362.42227158 |  390.61366706]|
|[   7.18923536 |  71.62957414 |  390.61366706 | 4824.08887831]|

Correlations (values from the matrix *before* the cut; after the cut: 0.013, 0.51, 0.24, 0.054):
- $x-y$: 0.0025 $\to$ negligible
- $x-\theta_x$: 0.56 $\to$ NOT negligible
- $y-\theta_y$: 0.35 $\to$ NOT negligible
- $\theta_x-\theta_y$: 0.076 $\to$ small, can be statistical noise

A positive correlation is expected: a larger angle corresponds to a larger incoming position.

## WEEK 11

### Study the beam distribution (part 2)

How to include the correlation?
1. Paired resampling from real data (the simplest and most robust method, with no assumption on the functional form of the correlation):
```python
idx = np.random.choice(len(x_meas), npart, replace=True)
x_impact  = x_meas[idx]
thetax_impact = thetax[idx]
# y and theta_y can stay as independent fit+sampling, or also be paired for consistency
y_impact  = y_meas[idx]
thetay_impact = thetay[idx]
```
Using the same idx for all four variables preserves all the actual correlations automatically (even the small ones), without deciding case by case which ones to model.

2. **Actually used:** I combined the 5 covariance matrices (one per run) into one by a weighted average, weighted by the number of entries $w=n/n_{tot}$, and did the same for the Gaussian means and sigmas. Then I sampled a multivariate normal distribution:
```python
rng = np.random.default_rng(seed=82)
samples = rng.multivariate_normal(mean=mu_avg, cov=cov_avg, size=npart)
```

### Channelling Analysis on the simulated short crystal

(The variables `delta` (momentum deviation), `zeta` (longitudinal coordinate), `ptau` (energy deviation), `pdg_id` and `weight` are currently not saved.)

- no single-track selection or detector alignment checks are needed.
- select the surviving particles (`state_out == 1`), i.e. those that made it through without being absorbed. `state_in == 1` only confirms that a slot is a real, active particle at the start.
- aperture: it describes the surrounding vacuum pipe/housing, the mechanical structure around the crystal. `cry1.aper1 = cry1.aper2 = 100` m, much larger than the crystal, so many particles do not pass through the crystal and survive with $\Delta\theta=0$; they are removed by the spatial cut below. Keeping it larger than the crystal also keeps the `state_out` filter physically meaningful, because it separates "survived the aperture" from "hit the crystal".
- *spatial cut* (only the particles that actually enter the crystal), on the impact position: $|x_{in}| < x_{size}/2$ and $|y_{in}| < y_{size}/2$.
- *Lindhard cut:* $|\theta_{in}| < \theta_L/2$, which selects the particles that can potentially be channeled.
- the channelling efficiency is then computed on this subset (entered the crystal and within the angular acceptance)

### Simulation results - short crystal

> Superseded: the numbers from this first test run (200k particles) are outdated. The final simulated values are in [week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal). The two checks below still apply, with the final numbers.

Two sanity checks on the simulation pipeline:
- **Inelastic losses** ($P_{inel}$): particles are absorbed by inelastic nuclear interactions, with probability $P_{inel}=1-e^{-L/\lambda}$, where $\lambda$ is the nuclear interaction length in silicon ($\sim 46.2\,\text{cm}$):
    - short crystal ($L=4\,\text{mm}$): $1-e^{-4/462}=0.9\%$
    - long crystal ($L=74\,\text{mm}$): $1-e^{-74/462}=14.8\%$
    - in the simulation, $P_{inel}$ is the fraction of particles with `state_out != 1`
- **Fraction within the Lindhard window** ($f_L$): for a Gaussian angular distribution of width $\sigma_x$, the fraction of particles inside a symmetric window $\pm\theta_L/2$ around the mean is $f_L=\mathrm{erf}\big(\frac{\theta_L/2}{\sqrt{2}\,\sigma_x}\big)$. The relevant $\sigma_x$ is the angular width of the particles that hit the crystal, not the width of the whole beam. Because of the $x-\theta_x$ correlation ($\rho=0.54$ in the combined covariance, [week 10](#study-the-beam-distribution)), at a fixed $x$ the width is $\sigma_x=\sigma_{\theta_x}\sqrt{1-\rho^2}$. With the beam width without detector resolution, $\sigma_{\theta_x}=\sqrt{30.9^2-9^2}=29.6$ µrad, this gives $\sigma_x=24.9$ µrad and $f_L=20.6\%$. (With the detector smearing added, $\sigma_x=\sqrt{24.9^2+9^2}=26.4$ µrad and $f_L=19.4\%$.)
    - only about 1 particle in 5 falls inside the acceptance: the beam is simply more divergent than the crystal's angular acceptance.

Final results ([week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal)):

| | $P_{inel}$ | $f_L$ |
|---|---|---|
| theory, short | 0.9% | 20.6% |
| BDSIM short | 0.1% | 21.0% |
| Xcoll short | 0.8% | 21.1% |
| theory, long | 14.8% | 20.6% |
| BDSIM long | 10.9% | 20.7% |
| Xcoll long | 13.8% | 20.6% |

$\to$ the $f_L$ values agree with theory for both codes. $P_{inel}$ agrees for Xcoll, while BDSIM is lower than the theoretical value (0.1% vs 0.9% short, 10.9% vs 14.8% long).

## WEEK 12

### To do about MCS

**Amorphous scattering**
- the distribution in each slice should always be centered at zero; at the moment several effects are summed up
- take only amorphous scattering, to be sure of selecting particles that never came close to alignment with any plane at any depth. They never channel, volume-reflect or dechannel, so they undergo pure random multiple Coulomb scattering all the way through
- should the contributions be added in quadrature? $\to$ answered in [week 13](#about-mcs-adding-different-contributions)
- check the RMS in air (not exactly zero)
- use fewer slices along $y$

$$\theta_{RMS} = \frac{13.6 \text{ MeV}}{180000 \text{ MeV/c}} \sqrt{T_{tot}} [1 + 0.038 \ln(T_{tot})]$$
and with $T_{tot}\approx T_{cryst}$ we get $\theta_{RMS} \approx 66 \,\mu\text{rad}$.

$$\theta_{MCS,air}=\frac{13.6\,\text{MeV}}{180\,\text{GeV}} \sqrt{\frac{x}{X_0}} \bigg[1+0.038\ln\Big(\frac{x}{X_0}\Big)\bigg]$$
With $X_0\sim300\,\text{m}$ and $x=74\,\text{mm}$ (it does not change much even if it is more) we get $\theta_{MCS,air}=0.812\,\mu\text{rad}$, so the tracker angular resolution remains the dominant term.

$$\sigma_{bsl}=\sqrt{\sigma^2_{tracker,res} + \sigma^2_{MCS, air}}$$
and with the known $\sigma_{tracker}=12.57-13.68\,\mu\text{rad}$ we get
$\sigma_{bsl}=12.6-13.7\,\mu\text{rad}$, to be compared with the value from the fit.

NB: $\sigma_{div,x}=25.4\,\mu\text{rad}$ and $\sigma_{div,y}=39.2\,\mu\text{rad}$ come from $\sigma_{\theta}=\sqrt{\sigma_{divergence}^2+\sigma_{tracker,res}^2}$, where $\sigma_{\theta}$ is the width of the Gaussian fit to the data. They do not enter the calculation, because for a straight track the angular divergence of the beam is common to $\theta_{in}$ and $\theta_{out}$, so it cancels in the difference $\Delta\theta$.

For the crystal material:
$$\sigma_{crystal}=\sqrt{\sigma^2_{MCS} + \sigma^2_{bsl} +(- \sigma^2_{74mm, air})}$$
even though the $\sigma^2_{74mm, air}$ contribution is really small (well below the angular resolution):
$$\Delta\theta=\frac{\sigma^2_{74mm, air}}{2\theta_{cryst}}=\frac{0.812^2}{2\cdot70}\sim0.005\,\mu\text{rad}$$

To compare inside and outside in the same way (the processes are independent, so the pure crystal scattering is obtained by inverting the sum of squares), compute:
- $\theta_{MCS,air}=\sqrt{\sigma^2_{fit,bsl} - \sigma^2_{tracker}}$, to compare with $\theta_{MCS,air}^{th}=0.8\,\mu\text{rad}$ *(not possible in practice: the fitted $\sigma_{bsl}$ is smaller than $\sigma_{tracker}$, see [MCS final results](#mcs-final-results))*
- $\theta_{MCS,cryst}=\sqrt{\sigma^2_{fit,high} - \sigma^2_{fit,bsl}}$, to compare with $\theta_{MCS,cryst}^{th}=66.5\,\mu\text{rad}$

**Beam distribution:**
- the correlation is physically expected.
In beam optics, position and angle at a given location are correlated whenever the beam is not exactly at a **waist** (a point where the beta function has a local minimum and the Twiss `alpha` parameter is zero). The phase-space ellipse (x vs px) is tilted according to `alpha`: $\langle x·p_x\rangle = -\alpha \cdot \text{emittance}$.
If $\alpha ≠ 0$ at the crystal (the general case: the optics would have to be designed specifically to put a waist there), x and px are correlated by construction. This is not an artifact or noise: it is a direct consequence of how the beam was transported (focusing, drifts) upstream of the measurement point. A correlation of this size is plausible for a real beamline where the crystal is not exactly at a waist.

Possible cross-check (**open**): compare the measured correlation with the Twiss parameters of the beamline at the crystal (from the MAD-X/xsuite optics model, if available). The expected relation is $corr(x, p_x) = -\alpha / \sqrt{1 + \alpha^2}$. If it roughly agrees with the measured value, the correlation comes from the beam optics and not from a reconstruction/tracking artifact of the telescope.

**Digits:**
The rule of metrology (ISO/GUM) is that the decimal places of the central value align with the first significant digit of its total uncertainty.
Check the detector precision and round the uncertainties accordingly; 0.1 µm precision is not possible:
- the trackers have a resolution of $7\,\mu\text{m}=0.007\,\text{mm}$
- writing $0.0001\,\text{mm}$ claims a sensitivity 70 times finer than the real one
- it is better to round to $0.01\,\text{mm}=10\,\mu\text{m}$, which is safe compared to the $7\,\mu\text{m}$ resolution

**$\to$ round everything in mm to 2 decimal digits**

The angular uncertainty comes from the position uncertainty: the angular resolution is the detector spatial resolution (the $7\,\mu\text{m}$) divided by the distance between the tracker planes:
$$\theta=\frac{x_2-x_1}{L}\iff\sigma_\theta=\frac{\sqrt{2}\,\sigma_x}{L}\sim5-10\,\mu\text{rad}$$
$\to$ **round everything in µrad to 0 decimal digits** (exception: statistical fit uncertainties, see [week 13](#mcs-final-results))

*(Significant figures are not a mathematical formality: they represent the physical limit of what the instrument can measure. Writing more of them claims information on a scale that the detector cannot measure.)*

### Simulation for the long crystal: BDSIM on lxplus

```bash
ssh lxplus.cern.ch
cd /afs/cern.ch/work/a/amoro/public/simulations
```
```bash
### set up BDSIM environment
mamba create --name bdsim python=3.12
mamba activate bdsim
mamba install -c conda-forge bdsim-g4
mamba install cmake
mamba install bison
mamba remove bdsim-g4 --force
pip install pybind11 rpyc xsuite ipython matplotlib xplot pint
git clone https://github.com/bjlindst/bdsim.git
cd bdsim
git checkout sboogert-pybind11
mkdir .install
mkdir .build
cd .build

rm -rf CMakeCache.txt CMakeFiles
cmake .. \
  -DCMAKE_C_COMPILER="$CONDA_PREFIX/bin/x86_64-conda-linux-gnu-gcc" \
  -DCMAKE_CXX_COMPILER="$CONDA_PREFIX/bin/x86_64-conda-linux-gnu-g++" \
  -DCMAKE_EXE_LINKER_FLAGS="-Wl,--allow-shlib-undefined" \
  -DCMAKE_SHARED_LINKER_FLAGS="-Wl,--allow-shlib-undefined" \
  -DCMAKE_MODULE_LINKER_FLAGS="-Wl,--allow-shlib-undefined" \
  -DGeant4_PREFIX="$CONDA_PREFIX" \
  -DCMAKE_PREFIX_PATH="$CONDA_PREFIX" \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_INSTALL_PREFIX="$(cd .. && pwd)/.install" \
  -Dpybind11_DIR="$(python -c 'import pybind11; print(pybind11.get_cmake_dir())')" \
  -DUSE_PYTHON_BINDINGS=ON -DUSE_GDML=ON -DUSE_GZSTREAM=ON -DBUILD_TESTING=ON \
  -DBDSIM_BUILD_STATIC_LIBS=OFF -DBDSIM_BUILD_TEST_PROGRAMS=OFF \
  -DUSE_AWAKE=OFF -DUSE_BOOST=OFF -DUSE_CUSTOM_CHANNELLING=OFF -DUSE_DICOM=OFF \
  -DUSE_EVENT_DISPLAY=OFF -DUSE_GEANT4_EMD_ID=OFF -DUSE_HEPMC3=OFF \
  -DUSE_HEPMC3_ROOTIO=OFF -DUSE_ROOT_DOUBLE_OUTPUT=OFF -DUSE_SIXTRACKLINK=OFF

make -j3
make install
cd ../.install/lib/python
export PYTHONPATH="$PWD:$PYTHONPATH"
```

### Submit the jobs on the cluster

```bash
cd /afs/cern.ch/work/a/amoro/public/simulations/condor/
condor_submit htcondor.sub
```
```bash
condor_q        # check the status
watch condor_q  # status updated automatically
```

The `htcondor.sub` file holds the specifics (what to run, how many jobs, where to save):
```
Executable = run.sh
Arguments = $(ProcId) #job number

Output = logs/job_$(ProcId).out
Error = logs/job_$(ProcId).err
Log = logs/job_$(ProcId).log

ShouldTransferFiles = YES
WhenToTransferOutput = ON_EXIT

transfer_output_files = cry2_$(ProcId).npz # how to save the file
transfer_output_remaps = "cry2_$(ProcId).npz=output/cry2_$(ProcId).npz"

# Request job resources
RequestMemory = 2 GB
RequestCpus = 1

+JobFlavour = "tomorrow" # limit time 24 hours

accounting_group = group_u_ATS.all

max_materialize = 250
max_idle = 250
Queue 2000 # how many jobs!!
```
`run.sh` calls the actual simulation:
```sh
#!/bin/bash
echo "Starting job with ID: $1"

cp /afs/cern.ch/work/a/amoro/public/simulations/condor/job.py . # where to take the sim
cp /afs/cern.ch/work/a/amoro/public/simulations/condor/beam_model.py .   # copy of simulation/common/beam_model.py
cp /afs/cern.ch/work/a/amoro/public/simulations/condor/crystals.py .     # copy of simulation/common/crystals.py
cp /afs/cern.ch/work/a/amoro/public/simulations/condor/trackerInterface.gmad .   # copy of simulation/common/trackerInterface.gmad

export MAMBA_ROOT_PREFIX="/eos/home-a/amoro/miniforge3"
source "/eos/home-a/amoro/miniforge3/etc/profile.d/conda.sh"
source "/eos/home-a/amoro/miniforge3/etc/profile.d/mamba.sh"

mamba activate bdsim
export PYTHONPATH="/afs/cern.ch/work/a/amoro/public/bdsim/.install/lib/python:$PYTHONPATH"

python job.py $1 # actual running the simulation (python job.py $1 tccp for the TCCP crystal)
```

To log into a running job:
```bash
condor_ssh_to_job <CLUSTERID>.<jobnum>
```

To remove jobs:
```bash
condor_rm amoro         # all jobs of the user
condor_rm <CLUSTERID>   # one cluster
```

The output is a `logs` folder with the .log, .err and .out files of each job, and an `output` folder with the .npz data files.

**$\to$ To plot**
```bash
startmamba
mamba activate bdsim
cd /afs/cern.ch/work/a/amoro/public/simulations/plot
python plot_simulation.py
```
**$\to$ To copy to the local computer** (run on the local machine):
```bash
scp -r amoro@lxplus.cern.ch:/afs/cern.ch/work/a/amoro/public/simulations/plot/<folder> ./ #folder
scp amoro@lxplus.cern.ch:/afs/cern.ch/work/a/amoro/public/simulations/plot/<folder>/<file.png> ./ #file
```

To **synchronize** instead (if only some plots were redone, only the changed ones are copied):
```bash
rsync -avz amoro@lxplus.cern.ch:/afs/cern.ch/work/a/amoro/public/simulations/plot/<folder>/ ./<folder>/
```

## WEEK 13

(continues [week 12: to do about MCS](#to-do-about-mcs))
### About MCS: adding different contributions

We look at the distribution of the angular deflection, whose mean is always zero, and measure its spread, i.e. its variance. When independent random variables are combined, their variances add. What we measure is the convolution of two Gaussians: the widths add in quadrature and the means add linearly.
The RMS angle ($\theta$) is the standard deviation (the square root of the variance), so the contributions combine as the square root of the sum of their squares. This is what adding in quadrature means. Summing the RMS contributions linearly ($\theta_{total} = \theta_1 + \theta_2$) would assume perfect positive correlation. Physically, that would mean that a particle scattered $1^\circ$ to the left in the first material "remembers" it and preferentially scatters to the left again in the next material, as if it were actively steered along a continuous curve.
$$\sigma_{total}^2 = \sigma_1^2 + \sigma_2^2 + 2 \rho \sigma_1 \sigma_2$$
$$\rho=0\,\,\text{(independent)}: \sigma_{total}^2 = \sigma_1^2 + \sigma_2^2$$
$$\rho=1\,\,\text{(correlated)}: \sigma_{total}^2 = (\sigma_1 + \sigma_2)^2$$
Adding in quadrature is technically an approximation because of the Highland logarithmic correction, but summing the RMS angles linearly is physically and statistically incorrect.

Adding in quadrature assumes that the angular deflections follow a Gaussian distribution exactly. If multiple Coulomb scattering were purely Gaussian, adding the variances would be exact. However, the scattering distribution is not purely Gaussian.

Most scatters are tiny "glancing" interactions that build up a Gaussian core, but occasionally a particle undergoes a single hard collision with a nucleus. This is Rutherford scattering, and it creates heavy tails in the distribution.

Because of these large-angle Rutherford scatters, the overall shape of the distribution (described by Molière theory) depends on the thickness of the material. To define a useful "width" (RMS) for the central 98% of this non-Gaussian distribution, the Highland formula introduces a logarithmic correction for the thickness:
$$\theta_0 = \frac{13.6 \text{ MeV}}{\beta c p} z \sqrt{\frac{x}{X_0}} \left[ 1 + 0.038 \ln\left(\frac{x}{X_0}\right) \right]$$
Because of the $\ln(x/X_0)$ term, quadrature no longer holds exactly. Computing the Highland $\theta_0$ of two layers separately and adding them in quadrature makes the logarithmic terms combine incorrectly.
> The PDG text quoted in [week 5](#multiple-coulomb-scattering) says that the sum in quadrature is incorrect and systematically *too small*. The conclusion is not quite the same: the logarithmic contribution was computed explicitly for our setup and the difference is very small. With 74 mm of silicon ($T_{cryst}=0.79$) and even 100 cm of air ($T_{air}=0.003$, values below), applying the Highland formula once to $T_{cryst}+T_{air}$ gives $\theta_0=66.69$ µrad, while adding the two Highland angles in quadrature gives $66.63$ µrad: a difference of 0.06 µrad, about 0.1%, well below the statistical uncertainty of the measured $\theta_{mcs}$ (0.2–0.5 µrad). So it can be neglected. The difference is largest for two equal layers, where the logarithmic factor changes by $0.038\cdot\ln 2 \approx 2.6\%$ ([week 15](#mcs-in-simulations)); here the air layer is negligible compared with the crystal.

Adding in quadrature is still widely used as a practical approximation. It is good enough for first-order estimates, highly uniform materials and macroscopic vacuum gaps.

**Correct formula:** for a particle crossing several layers of different materials, the PDG does not obtain the RMS scattering angle from the individual angles. Instead, sum the fractional radiation lengths of the materials first, then apply the Highland formula once.
1) Total material thickness in radiation lengths ($T$): $$T = \sum_{i} \frac{x_i}{X_{0,i}}$$
2) Plug the total $T$ into the Highland formula: $$\theta_{total} = \frac{13.6 \text{ MeV}}{\beta c p} z \sqrt{T} \left[ 1 + 0.038 \ln(T) \right]$$
Summing the radiation lengths first makes the logarithmic correction scale correctly with the total material traversed, so it reflects how the Gaussian core and the Rutherford tails actually behave.

*For the crystal:*
$$T_{tot} = \frac{x_{air,1}}{X_{0,air}} + \frac{x_{crystal}}{X_{0,crystal}} + \frac{x_{air,2}}{X_{0,air}}$$
with $X_0^{air} \approx 30420 \text{ cm}$ and $X_0^{Si} \approx 9.37 \text{ cm}$.
Contributions: for $74 \text{ mm}$ of crystal, $T_{cryst} = \frac{7.4}{9.37} \approx 0.79$; even assuming $100 \text{ cm}$ of air, $T_{air} = \frac{100}{30420} \approx 0.003$.

Along $y$ the measurement should be cleaner, because channelling, volume reflection and dechannelling all happen along the bending direction, $x$, while along $y$ there is pure MCS.

(calculations in [week 12: to do about MCS](#to-do-about-mcs))

#### My analysis

Analyze the track deflections across the transverse coordinates to measure MCS.
When the local angular spread $\sigma(\Delta\theta)$ is mapped as a function of the transverse track position ($x$, $y$), material transitions appear as sharp steps convolved with the spatial resolution of the telescope, and are modeled with error functions.

Channelling, volume reflection and dechannelling depend on the orientation of the crystal planes, which in our crystal are bent to deflect in the $x$ direction (this is why the channelling peak appears in $Δθ_x$ and not in $Δθ_y$). The $y$ direction is transverse to the bending plane, so it is not affected by these effects. It is sensitive only to isotropic MCS (a projection of the same multiple Coulomb scattering) and to the instrumental resolution.

1. make 2D distributions of track position vs deflection angle, to check whether a cut on the incoming angle is needed (VR or channeled particles must be excluded).
2. filtering out channeled particles is easy ($\Delta\theta \ll \theta_b$). But unlike the short crystals, there is no way to isolate single regions (VR, channeled, dechanneled, amorphous) along $\Delta\theta_x$. Indeed, the analysis on $\Delta\theta_x$ gives unreliable results (distributions not Gaussian, not centered at zero, and too wide compared with the theory). This is consistent with the expectation that no filtering of $θ_{in}$ can remove the VR.
3. use $\Delta\theta_y$ instead: it is not the channelling axis, so the interactions should be pure MCS (isotropic) plus detector resolution.
4. iterative Gaussian slices: project each spatial bin of the crystal onto the deflection axis ($\Delta\theta_y$), do an initial Gaussian fit within $\pm 2.5\times RMS$, then automatically refine the fit range to $\mu\pm2.5\sigma$ with the fitted parameters (rejecting unstable fits).
5. record the resulting profile: bin centers ($x$ or $y$) vs fitted width $\sigma$.
6. erf fit along $x$ (air $\to$ crystal $\to$ air) and along $y$ (air $\to$ clamp $\to$ crystal $\to$ clamp $\to$ air).
7. the $y$ slice depends on the $x$ boundaries of the crystal and vice versa, so the function iterates until convergence (alternating loop):
$$\text{Slice } y \in [y_{e2}^{(k)}, y_{e3}^{(k)}] \longrightarrow \text{Fit } x\text{-edges} \longrightarrow \text{Slice } x \in [x_{\text{lo}}^{(k+1)}, x_{\text{hi}}^{(k+1)}] \longrightarrow \text{Fit } y\text{-edges}$$
(checking physical consistency at every step and monitoring the maximum shift of the edge coordinates)
8. from the converged fits, extract $\theta_{MCS, crystal}$, $\theta_{MCS, air}$ and $\theta_{MCS, clamp}$
9. check the telescope tracking performance: compare the fitted transition parameter with the uncertainty on the track impact position

$\to$ conclusion: $x$ is structurally unsuitable for this measurement. $y$ was expected to be clean, and the agreement with the theoretical value confirms it.

### MCS final results

```
for v in 8430 8431 8650 8655 8656; do python compute_edges2.py "$v"; done
```

> All values below are the final ones, from `data_analysis/results/results_<run>.json` / [`summary.md`](../../data_analysis/results/summary.md), except the "fitted transition" table, which is from an earlier version and is not saved in the results (its 8650/8655/8656 rows are kept as HTML comments in the source of this file: older values, not re-validated).
>
> The clamp values of 8650 and 8656 and the lower $y$ edge of 8656 are not reliable: for 8650 $\theta_{clamp}$ (59 µrad) is smaller than $\theta_{mcs}$ in the crystal, which is unphysical; for 8656 the fit did not converge properly ($y_{min}$ uncertainty 12.5 mm, clamp error $\sim10^{-6}$ µrad). For 8650 and 8655 the $y$ width is also larger than the crystal (12.8 mm), see [A.6](#a6-open-points-and-known-issues).
>
> 8650 is at 150 GeV/c, so its larger $\theta_{mcs}$ is expected (MCS $\propto 1/p$).

run [mm] | fitted transition $x$ | fitted transition $y$ | mean position error $d_0$
-------- | --------------------- | --------------------- | -------------------------
8430     |  0.09 ± 0.01      |  0.29 ± 0.01      | 0.1055
8431     |  0.08 ± 0.01      |  0.28 ± 0.01      | 0.1055
<!-- 8650     |  0.0068 ± 0.0001      |  0.1375 ± 0.0062      | 0.1055
8655     |  0.0740 ± 0.0005      |  2.6090 ± 0.0784      | 0.1155
8656     |  0.0731 ± 0.0005      | 2.6705 ± 0.0557       | 0.1155  -->

run [urad] | resolution | **x:** $\sigma_{bsl}$ |  $\sqrt{\sigma_{high}^2-\sigma_{bsl}^2}$ | **y:** $\sigma_{bsl}$ | $\theta_{mcs}=\sqrt{\sigma_{high}^2-\sigma_{bsl}^2}$ | $\theta_{clamp}=\sqrt{\sigma_{clamp}^2-\sigma_{bsl}^2}$
--         | --         | --                    |   --             | --                    | --             | --
8430       | 8.9        | 12.4 ± 0.1          | 65.1 ± 0.4     | 11.5 ± 0.1          | 62.9 ± 0.2     | 100.5 ± 0.7
8431       | 8.9        | 12.4 ± 0.1          | 65.1 ± 0.4     | 11.5 ± 0.1          | 62.9 ± 0.2     | 101.1 ± 0.7
8650       | 9.7        | 14.3 ± 0.1          | 77.6 ± 0.6     | 13.0 ± 0.1          | 74.0 ± 0.1     | 58.9 ± 0.7 ⚠
8655       | 9.7        | 14.3 ± 0.1          | 57 ± 2         | 13.7 ± 0.2          | 67.3 ± 0.5     | 99 ± 1
8656       | 9.7        | 14.3 ± 0.1          | 72.0 ± 0.7     | 13.4 ± 0.1          | 69.5 ± 0.4     | 90.8 ⚠
The $x$ column is shown for completeness only: $x$ is not suitable for this measurement (see [above](#my-analysis)). Theory: $\theta_{MCS}^{th}=66.5$ µrad.

> Note on $\sigma_{bsl}$: the "resolution" column is the angular error of one arm. The expected baseline on $\Delta\theta$ is $\sqrt{2}\times$ that, i.e. 12.6 µrad (8430/8431) and 13.7 µrad (8650/8655/8656), plus 0.8 µrad of air in quadrature. The fitted $\sigma_{bsl}$ is instead *smaller* in most cases (along $y$: 11.5 µrad for 8430/8431, 13.0 and 13.4 µrad for 8650 and 8656; only 8655 reaches the expected 13.7 µrad). So the track errors stored in the files (`thetaInErr`, `thetaOutErr`) probably overestimate the real resolution slightly, and $\theta_{MCS,air}=\sqrt{\sigma_{bsl}^2-\sigma_{tracker}^2}$ cannot be extracted (the argument of the square root is negative). $\theta_{mcs}$ and $\theta_{clamp}$ are not affected, because they subtract the *fitted* $\sigma_{bsl}$, not the nominal resolution.

Even with a resolution of $\sim 7$ µm, decimal digits are justified here, because they refer to the statistical uncertainty of the fit: the statistics are large enough to support that precision on the parameter.
$\delta\sigma \approx \frac{\sigma}{\sqrt{2N}}$: for $N \approx 10^6$ events and $\sigma \approx 12$, $\delta\sigma \approx 12 / \sqrt{2 \cdot 10^6} \approx 0.01$.

Crystal edges and widths from the MCS method:

| **run**         | **$x$ width [mm]**    | $x_{min}$        | $x_{max}$       | **$y$ width [mm]**     | $y_{clamp}$       | $y_{min}$        | $y_{max}$       |
|-----------------|-----------------|------------------|-----------------|------------------|-------------------|------------------|-----------------|
| **8430**        | 2.11 ± <0.01 | -1.07 ± <0.01 | 1.04 ± <0.01 | 14.09 ± 0.04 | -11.07 ± 0.01 | -5.43 ± 0.01 | 8.66 ± 0.03 |
| **8431**        | 2.11 ± <0.01 | -1.07 ± <0.01 | 1.04 ± <0.01 | 14.03 ± 0.04 | -11.08 ± 0.01 | -5.41 ± 0.01 | 8.62 ± 0.03 |
| **8650**        | 2.13 ± <0.01 | -0.23 ± <0.01 | 1.90 ± <0.01 | 19.08 ± 0.28 ⚠ | -12.10 ± <0.01 | -11.78 ± 0.05 | 7.30 ± 0.28 |
| **8655**        | 2.30 ± <0.01 | 0.57 ± <0.01 | 2.87 ± <0.01 | 14.97 ± 0.15 ⚠ | -13.32 ± 0.01 | -9.16 ± 0.15 | 5.82 ± 0.01 |
| **8656**        | 2.14 ± <0.01 | 0.60 ± <0.01 | 2.74 ± <0.01 | 12.38 ± 12.53 ⚠ | -13.68 ± <0.01 | -6.56 ± 12.53 | 5.81 ± <0.01 |

## WEEK 14

### Analysis and plots for the long crystal simulations

`merge_npz.py` merges all the runs of the three condor submissions (on lxplus):
- condor: 242 runs $\to$ 2'400'400 particles
- condor2: 1927 runs $\to$ 19'270'000 particles
- condor3: 1600 runs $\to$ 16'000'000 particles

**Key points of the analysis:**
1. keep surviving particles: `state_out == 1`
2. geometrical cut: the simulation script centers the crystal at zero, so the cut is a box, $(|x_{in}|<cry_x/2, |y_{in}|<cry_y/2)$
3. critical angle selection: within $\pm \theta_L/2$
4. channelling analysis: Gaussian fit around the channeled peak and integral. Include in $N_{tot}$ also the particles that could have been channeled but did not survive.

Also studied:
- multiple Coulomb scattering
- volume reflection fraction: near $\Delta\theta \approx -θ_L$ $\to$ $14\%$
- dechannelling: histogram of $\Delta\theta_x$ between 0 and the peak, on the attempted population
- energy lost in the crystal

## WEEK 15

### MCS in simulations

In the simulation, MCS in silicon is already included, and so are nuclear interactions (for dechanneled and volume-reflected particles; for channeled particles their effect comes from the channelling model).
What has to be added by hand is the **tracker uncertainty**.

#### How to apply the smear
$\to$ Question: is this effect not already included in the beam distribution taken from real data?
Yes, but the individual angles in the simulation carry no error, so the smearing is still needed.
To avoid counting the tracker resolution twice, $\sigma_{track}$ is subtracted from the incoming beam distribution and then reapplied as smearing in the analysis. **This is done in all the simulations:** every `run_simulation*.py` calls `beam_model.cov_matrix(sigma_det_x=SIGMA_DET, sigma_det_y=SIGMA_DET)` with `SIGMA_DET = 9e-6` rad. The size of the effect is:
- $θ_x: \sqrt{27^2 − 9^2} ≈ 25.5$ µrad vs $27$, $\sim 5\%$ less
- $θ_y: \sqrt{40^2 − 9^2} ≈ 39$ µrad vs $40$, $\sim 2.5\%$ less

`cov_matrix()` subtracts $9^2 \,\mu\text{rad}^2$ from the angular diagonal of the covariance matrix before the beam is generated, equivalent to:
```python
cov_true = cov_avg.copy()
cov_true[2, 2] -= (9e-6)**2     # theta_x
cov_true[3, 3] -= (9e-6)**2     # theta_y
```

The two measurements are independent:
$\theta_{in} = \theta_{in} + N(0,\sigma_{in})$ with $\sigma_{in}^2=\sigma_{track}^2+\sigma^2_{air, up}$
$\to$ for each particle a random number is drawn from a Gaussian (`rng.normal(0, s_in, theta_x_in.size)`)
$\theta_{out} = \theta_{out} + N(0,\sigma_{out})$ with $\sigma_{out}^2=\sigma_{track}^2+\sigma^2_{air, down}$
$\Delta\theta = \theta_{out}^{new} - \theta_{in}^{new}$, so $\sigma(\Delta\theta)\approx\sqrt{\sigma_{in}^2+\sigma_{out}^2}$

The Lindhard cut is then applied to $\theta_{in}^{new}$, since $\sigma_{track}$ is comparable to $\theta_L$.

About the air contribution:
the factor $\sqrt{x/X_0}$ adds exactly in quadrature (variances are linear in $x/X_0$), but the logarithmic correction does not. For two equal segments of length $x$, adding the two $θ_0$ in quadrature instead of using one $θ_0$ for $2x$ changes the logarithmic factor by $0.038\cdot\ln 2 ≈ 2.6\%$.

**Settings used:**
- $\sigma_{\theta,in} = \sigma_{\theta,out} = 9\,\mu\text{rad}$
- $L_{air}=0$
- seed $=83$

## WEEK 16

### Plotting long crystal final simulation

With [plot_simulation.py](../../simulation/bdsim_longcrystal/plot_simulation.py) (`python plot_simulation.py <bdsim|xcoll>`):
- incoming beam features
- added smearing from data, $\sigma_{tracker}=9\,\mu\text{rad}$
- efficiency (the denominator also includes the particles that could have been channeled but were absorbed or lost)
- both datasets are kept, for comparison with and without smearing

### Xcoll

Simulation with Xsuite and the Xcoll routine, designed for short collimation crystals.
Example: [https://github.com/xsuite/xcoll/blob/main/examples/everest_crystal.py](https://github.com/xsuite/xcoll/blob/main/examples/everest_crystal.py), adapted for this use.

- simulate the short crystal
- simulate the long crystal
- with my beam distribution
- adding the smearing

(code in `simulation/xcoll_shortcrystal/` and `simulation/xcoll_longcrystal/`; results in [week 18](#simulation-results-bdsim-vs-xcoll-short-and-long-crystal))

## WEEK 17

### Chapters 3 & 4 of the thesis

| Topic | Chapter 3 (method) | Chapter 4 (results) |
|---|---|---|
| Detector alignment | The three tests and the acceptance criteria. One example plot (the distribution of $d_0^{\mathrm{out}}-d_0^{\mathrm{in}}$ with its fit) is optional. | The table for all runs, the comments, and the remark that the tracker does not explain the shift in run 8650. It can be the first section, as data-quality validation. |
| Crystal footprint | The sliding window, the shift Δx, and the figure with the in/out projections (it illustrates the process). | The table of edges per run, and the comparison with the MCS edges. |
| Torsion | The grid, the models, the local cut, and optionally one example map. | τ_y per run, the residual maps, the efficiency maps, and the comparison between runs. |
| Efficiency | Definitions of $N_{tot}$ and $N_{ch}$, and the choice of window. | Final efficiencies, peak position and width. |
| MCS | The Highland formula, the measurement method, and why $y$ is used. | The $\theta_{\mathrm{MCS}}$ and clamp tables, and the discussion of the clamp material. |
| Systematics | The sources and the shift-and-rerun procedure. | The table of contributions per run and the total. |
| Block stability | The procedure. | The RMS/error ratio. |

**Preliminary analysis**
- **$\Delta\theta_x$ spectrum:** the first section of chapter 4 can present it with the peaks identified (unchanneled, volume reflection, channeled, dechannelling plateau).
- **Beam profile and divergence:** if it is already in chapter 2 (`tab:beamdivergence`), leave it there. Otherwise it goes in chapter 4 as beam characterisation, because it is also the input to the simulation in chapter 5.
- **8650 exploration:** this is a result, so it goes in chapter 4.
- **Strip spikes:** keep a short paragraph in chapter 3, because it is an instrumental effect that explains a feature of the footprint figure.

**Link with the simulation**
The shared parts go in chapter 3: the efficiency definition, $N_{tot}$, $N_{ch}$, the fit and the window. The chapter 3 introduction states that they are used for both data and simulation. Chapter 5 then refers back to them ("the same procedure of \cref{sec:3.x} is applied") and describes only what is specific to the simulation: survival, aperture, spatial cut and smearing.

## WEEK 18

### Simulation results: BDSIM vs Xcoll, short and long crystal

Notes per simulation:
- BDSIM long: among the channeled particles, those that enter within $\Delta x\sim0.222\,\text{mm}$ of the right edge exit through the side face before reaching the end. They lose channelling or exit with a reduced $\Delta\theta$, and so are rejected. The cutoff is not entirely sharp: particles that exit the side within the last 20% of the length are not rejected, so there is a blurred band of $0.08\,\text{mm}$
- BDSIM short: smearing added
- Xcoll long: same analysis as BDSIM
- Xcoll short

| sim         | particles  | $P_{inel}$ | $f_L$ | $\theta_b$ [urad] | $\sigma$ smeared [urad] | $\sigma$ not smeared [urad] | $\varepsilon$ smeared | $\varepsilon$ not smeared |
|-------------|------------|------------|-------|-------------------|-------------------------|-----------------------------|-----------------------|---------------------------|
|bdsim long  |19 050 000 | 10.9% | 20.7% | 5999.3 ± 0.1 | 11.1 ± 0.1 | 6.0 ± 0.1 | (22.4 ± 0.1) % | (34.4 ± 0.6) % |
|xcoll long  |20 000 000 | 13.8% | 20.6% | 5999.5 ± 0.1 | 11.5 ± 0.1 | 6.1 ± 0.2 | (27.6 ± 0.1) % | (36.1 ± 0.1) % |
|*theory, long*  | | *14.8%* | *20.6%* | | | | | |
|bdsim short |1 000 000  | 0.1%  | 21.0% | 49.7 ± 0.1   | 11.9 ± 0.1 | 6.9 ± 0.1 | (63.3 ± 0.5) % | (79.3 ± 0.6) % |
|xcoll short |10 000 000 | 0.8%  | 21.1% | 49.8 ± 0.1   | 11.8 ± 0.1 | 6.5 ± 0.1 | (63.5 ± 0.2) % | (74 ± 1) % |
|*theory, short* | | *0.9%* | *20.6%* | | | | | |

- $P_{inel}$: fraction of particles lost by inelastic nuclear interaction. In the simulation it is the fraction with `state_out != 1`; in theory $P_{inel}=1-e^{-L/\lambda}$ ([week 11](#simulation-results---short-crystal)).
- $f_L$: fraction of particles within the Lindhard acceptance, in theory $f_L=\mathrm{erf}\big(\frac{\theta_L/2}{\sqrt{2}\,\sigma_x}\big)$ with $\sigma_x=\sigma_{\theta_x}\sqrt{1-\rho^2}=24.9$ µrad, the angular width at fixed $x$ without detector smearing ([week 11](#simulation-results---short-crystal)).
- $\theta_b$, $\sigma$: mean and width of the Gaussian fit to the channelling peak.

Comparison plots: `simulation/compare/{long,short}_comparison_dtheta_x.{png,pdf}` (`python compare_crystal.py <long|short>`).
Final values (smeared efficiency: same as [A.3](#a3-key-results)).

Long crystal: BDSIM 22.4 % vs Xcoll 27.6 %; the measurement gives ≈19.4 % (8430).

## WEEK 19

Topics for backup slides of the presentation:
- how spin precession is measured
- pixel detectors
- whether crystals are baked out after radiation
- clamps along $y$

## WEEK 20

### TWOCRYST H8 beam setup

From the published article ([EPJC 2025](../references/s10052-025-15092-y.pdf)):

beam:
$\sigma_{x,y} = 2$ mm
$\sigma_{\theta x,\theta y} = 60$ µrad

detector resolution:
incoming $\sigma_{\theta} = 4.5$ µrad
outgoing $\sigma_{\theta} = 7.2$ µrad

(code: `simulation/twocryst_TCCP/` and `simulation/twocryst_TCCPA/`, `python plot_simulation.py <bdsim|xcoll> <σ_in> <σ_out>`)

| crystal | simulation | efficiency without smear | efficiency with smear | (-3% mixed beam) | published in the 2025 article (-3% mixed beam) |
|---------|------------|--------------------------|-----------------------|------------------|------------------------------------|
| TCCP    | BDSIM      | 35.4%                    | 30.1%                 | 27.1%            |                                    |
|         | Xcoll      | 37.1%                    | 34.1%                 | 31.1%            | 36.6%                              |
| TCCPA   | BDSIM      | 31.9%                    | 26.9%                 | 23.9%            |                                    |
|         | Xcoll      | 33.1%                    | 30.5%                 | 27.5%            | 29.2%                              |

"(-3% mixed beam)": the simulations use a beam of 100% protons (Xsuite does not simulate positive pions), while the real H8 beam is about 70% protons and 30% $\pi^+$. Following the [2025 article](../references/s10052-025-15092-y.pdf) (Bandiera et al.), 3 percentage points are subtracted from the simulated efficiency; this should correspond to the effect of a mixed beam compared with a pure proton beam.

The last column is the value published in the [2025 article](../references/s10052-025-15092-y.pdf) (Bandiera et al.), to compare with the "(-3% mixed beam)" column. It is given only for Xcoll.

> Note: the TCCPA smeared efficiencies above were computed with 4.5 µrad in $x$ and 7.2 µrad in $y$ for both arms. The code (`twocryst_TCCPA/plot_simulation.py`) now uses 4.5 µrad in / 7.2 µrad out in both planes, like the TCCP; the numbers were not recomputed.

### Efficiency vs detector resolution

Analyze how the efficiency changes with the detector uncertainty $\sigma$. (**In progress**: `simulation/bdsim_longcrystal/eff_vs_sigma/` and `simulation/twocryst_TCCP/eff_vs_smear/`)

## WEEK 21

(no entry)

## WEEK 22

### Old data

Older H8 data (August 2023, logbook in `old_data/LOGBOOK SELDOM H8 2023 08 .pdf`), first look with `old_data/explore.py` (`python explore.py <file.root> [--det4 C4|C5] [--outdir DIR]`; plots in `old_data/plots/`). Structure of a file:

```
(myroot) [amoro@pcbe16774 ROOT]$ root run720214.ROOT
root [0]
Attaching file run720214.ROOT as _file0...
(TFile *) 0x55b2a9c3e160
root [1] .ls
TFile**		run720214.ROOT
 TFile*		run720214.ROOT
  KEY: TTree	t;1
root [2] t->Print()
******************************************************************************
*Tree    :t         :                                                        *
*Entries :    78292 : Total =        15090723 bytes  File  Size =    3123233 *
*        :          : Tree compression factor =   4.84                       *
******************************************************************************
*Br    0 :xpos      : xpos[8]/D                                              *
*Entries :    78292 : Total  Size=    5022091 bytes  File Size  =    2456576 *
*Baskets :      126 : Basket Size=      32000 bytes  Compression=   2.04     *
*............................................................................*
*Br    1 :nstrip    : nstrip[8]/L                                            *
*Entries :    78292 : Total  Size=    5022351 bytes  File Size  =     419105 *
*Baskets :      126 : Basket Size=      32000 bytes  Compression=  11.98     *
*............................................................................*
*Br    2 :xinfo     : xinfo[5]/D                                             *
*Entries :    78292 : Total  Size=    3143213 bytes  File Size  =      44346 *
*Baskets :      126 : Basket Size=      32000 bytes  Compression=  70.82     *
*............................................................................*
*Br    3 :info_plus : info_plus[2]/L                                         *
*Entries :    78292 : Total  Size=    1264725 bytes  File Size  =      25235 *
*Baskets :      126 : Basket Size=      32000 bytes  Compression=  50.00     *
*............................................................................*
*Br    4 :ievent    : ievent/L                                               *
*Entries :    78292 : Total  Size=     637993 bytes  File Size  =     172789 *
*Baskets :      126 : Basket Size=      32000 bytes  Compression=   3.68     *
*............................................................................*
root [3]
```

### TCCP simulations

$\to$ channelling efficiency vs bending radius:
- pencil beam
- TWOCRYST H8 beam (with and without smearing)
- my H8 beam (with and without smearing)

for both Xcoll and BDSIM. (**In progress**: `simulation/twocryst_TCCP/eff_vs_radius/`; also `eff_vs_length/` for efficiency vs crystal length. Usage: `python run_simulation_xcoll.py <angle_mrad> <pencil|beam|h8>`, then `python plot_simulation.py <bdsim|xcoll> <angle>`)
