"""
Channeling efficiency of one run of the H8 data.

    python compute_channeling.py <run>        (default 8430)

Steps: single-track selection -> spatial cut on the crystal footprint -> torsion map
and torsion-corrected Lindhard cut -> fit of the channeling peak -> efficiency with
statistical (and optionally systematic) uncertainty. Plots in plots/plots_<run>_py/.
"""
import math
import sys

import channeling_functions as chfun
from paths import plot_dir
import run_config
from selection import load_run
from results import save_results

# ===================== OPTIONS =====================
MAKE_EXTRA_PLOTS = False        # impact distributions, d0 vs angle / deflection, efficiency curve
                                # before torsion correction, deflection coloured by region
BEAM_DISTRIBUTION = False       # covariance of the incoming beam (input of the simulations)
BLOCK_STABILITY_CHECK = False   # efficiency in 10 time blocks vs binomial error
SAVE_FINAL_HISTO = False        # final Delta theta_x histogram in plots/.../final_histo_run_<run>.root

# systematic uncertainties: RUN_SYSTEMATICS switches the whole block on,
# the dictionary chooses which sources are included
RUN_SYSTEMATICS = False
SYSTEMATICS = {
    # light: re-evaluate the efficiency with shifted cuts
    "n_sigma_window": True,      # integration window 2.5 vs 3.5 sigma
    "theta0_shift": False,       # torsion baseline theta_0 +- its fit error
    "theta_resolution": False,   # Lindhard window +- angular resolution
    "spatial_box": False,        # spatial cut +- d0 resolution (x and y)
    # heavy: each one refits the torsion map (slow)
    "fit_model": False,          # parabolic_y vs full_quadratic torsion surface
    "grid_binning": False,       # torsion grid 2x5 vs 10x20
    "torsion_margins": False,    # margins of the torsion fit region
    "preliminary_cut": False,    # preliminary Delta theta_x cut at 2.5 vs 3.5 sigma
}

# names of the torsion-surface parameters of each model (order of fit_params)
TORSION_PARAM_NAMES = {
    "linear": ["theta_0", "tau_x", "tau_y"],
    "parabolic_y": ["theta_0", "tau_x", "tau_y", "c_yy"],
    "pure_parabolic_y": ["theta_0", "tau_y", "c_yy"],
    "full_quadratic": ["theta_0", "tau_x", "tau_y", "c_xx", "c_yy", "c_xy"],
}

# torsion map settings
X_CUT_MARGIN, Y_CUT_MARGIN = 0.25, 0   # mm removed from the x edges of the spatial cut for the torsion grid
NX_SLICES, NY_SLICES = 5, 10           # torsion grid
TORSION_MODEL = "parabolic_y"          # linear, parabolic_y, pure_parabolic_y, full_quadratic


def main():

    file = int(sys.argv[1]) if len(sys.argv) > 1 else 8430

    PLOT_DIR = plot_dir(file, "py")
    chfun.PLOT_DIR = PLOT_DIR
    chfun.MAKE_EXTRA_PLOTS = MAKE_EXTRA_PLOTS

    # ===================== FILTERS ===================================
    # FILTER 1: single tracks ==========================================
    df, df_phys = load_run(file)
    count_0 = df.Count()
    count_1 = df_phys.Count()
    df_singletrack = df_phys  # kept for systematic variants (pre-spatial-cut)

    # run parameters: deflection peak found in the data, theta_L computed from it
    parameters = run_config.get_run_parameters(file, df_phys)

    if BEAM_DISTRIBUTION:
        chfun.beam_covariance(df_singletrack, file)
    if MAKE_EXTRA_PLOTS:
        chfun.plot_impact(df_singletrack, parameters, variable="angles", tag="nominal", tag2="all")
        chfun.plot_impact(df_singletrack, parameters, variable="positions", tag="nominal", tag2="all")

    # FILTER 2: nominal spatial cut ==========================================
    x_cut_margin, y_cut_margin = X_CUT_MARGIN, Y_CUT_MARGIN
    x_min, x_max, y_min, y_max = chfun.compute_spatial_cut_bounds(df_phys, parameters, tag="nominal")
    df_phys = chfun.filter2_spatial_cut(df_phys, x_min, x_max, y_min, y_max,
                                   x_cut_margin, y_cut_margin, restricted=False)
    if MAKE_EXTRA_PLOTS:
        chfun.plot_global_efficiency_curve(df_phys, parameters, fit_params=None, rdf_surface_expr=None, tag="before", label="before")
    count_2 = df_phys.Count()

    # FILTER 3: torsion map + dynamic Lindhard cut ==========================================
    y_min_grid, y_max_grid = chfun.compute_torsion_grid_bounds(df_phys, parameters, sigma_mult=2, tag="nominal")
    nx_slices, ny_slices = NX_SLICES, NY_SLICES
    fit_params, fit_errors, h2_torsion_map, h2_eff_map, rdf_surface_expr = chfun.torsion_map(
        df_phys, parameters, x_min+x_cut_margin, x_max-x_cut_margin, y_min_grid, y_max_grid,
        x_cut_margin, y_cut_margin, nx_slices=nx_slices, ny_slices=ny_slices,
        restricted=False, linear=False, chosen_model=TORSION_MODEL, tag="nominal")

    chfun.plot_global_efficiency_curve(df_phys, parameters, fit_params, rdf_surface_expr, tag="nominal")
    if MAKE_EXTRA_PLOTS:
        chfun.plot_impact_vs_angle(df_phys, parameters, axis="x", tag="nominal", xlim=(x_min, x_max))
        chfun.plot_impact_vs_angle(df_phys, parameters, axis="y", tag="nominal", xlim=(y_min, y_max))
        chfun.plot_impact(df_phys, parameters, variable="angles", tag="nominal")
        chfun.plot_impact(df_phys, parameters, variable="positions", tag="nominal", xlim=(x_min, x_max), ylim=(y_min, y_max))
        chfun.plot_impact_vs_deltatheta(df_phys, parameters, axis="x", tag="nominal", xlim=(x_min, x_max))
        chfun.plot_impact_vs_deltatheta(df_phys, parameters, axis="y", tag="nominal", xlim=(y_min, y_max))
    chfun.plot_deflection_map(df_phys, parameters, x_min, x_max, y_min_grid, y_max_grid, nx_slices=5, ny_slices=7, tag="nominal")
    chfun.plot_angularscan(df_phys, parameters)

    df_phys = chfun.filter3_Lindhard_cut(df_phys, parameters, fit_params, rdf_surface_expr)
    count_3 = df_phys.Count()

    # NOMINAL CHANNELING EFFICIENCY ==========================================
    eff_ch, eff_err_stat_binomial, fit_efficiency, histo_final = chfun.channeling_efficiency(df_phys, parameters, best_theta_0=fit_params[0], tag="nominal")

    # ===================== STATISTICAL ERROR BUDGET =====================
    print("\n" + "=" * 50)
    print("Statistical error breakdown:")

    eff_err_stat_fitunc = chfun.compute_fit_uncertainty_systematic(df_phys, parameters, fit_efficiency)

    eff_err_stat = math.sqrt(eff_err_stat_binomial**2 + eff_err_stat_fitunc**2)
    print(f"\tbinomial              = {eff_err_stat_binomial:.3f} %")
    print(f"\tfit uncertainty       = {eff_err_stat_fitunc:.3f} %")
    print(f"\tcombined statistical  = {eff_err_stat:.3f} %")

    if BLOCK_STABILITY_CHECK:
        rms_blocks, mean_stat_err_blocks = chfun.compute_block_stability_check(df_phys, parameters, fit_params, n_blocks=10)
        print(f"\tblock stability check = {mean_stat_err_blocks:.3f} % (RMS = {rms_blocks:.3f} %)")

    if SAVE_FINAL_HISTO:
        import ROOT
        out_file = ROOT.TFile(f"{PLOT_DIR}/final_histo_run_{file}.root", "RECREATE")
        histo_final.Write(f"h_defl_run_{file}")
        out_file.Close()

    # ===================== SYSTEMATICS =====================
    systematics = {}
    if RUN_SYSTEMATICS:
        print("\n" + "=" * 50)
        print("Systematic error breakdown:")
        systematics = chfun.compute_efficiency_systematics(
            df_singletrack, df_phys, parameters, fit_params, fit_errors,
            x_min, x_max, y_min, y_max, rdf_surface_expr,
            theta0_shift=SYSTEMATICS["theta0_shift"], theta_resolution=SYSTEMATICS["theta_resolution"],
            spatial_box=SYSTEMATICS["spatial_box"], n_sigma_window=SYSTEMATICS["n_sigma_window"])

        if SYSTEMATICS["fit_model"]:
            systematics["fit_model"] = chfun.compute_torsion_variant_systematic(
                "fit model choice", df_phys, parameters, x_min, x_max, y_min_grid, y_max_grid,
                x_cut_margin, y_cut_margin,
                variant_a_kwargs=dict(chosen_model="parabolic_y"),
                variant_b_kwargs=dict(chosen_model="full_quadratic"))

        if SYSTEMATICS["grid_binning"]:
            systematics["grid_binning"] = chfun.compute_torsion_variant_systematic(
                "grid bin choice", df_phys, parameters, x_min, x_max, y_min_grid, y_max_grid,
                x_cut_margin, y_cut_margin,
                variant_a_kwargs=dict(nx_slices=2, ny_slices=5),
                variant_b_kwargs=dict(nx_slices=10, ny_slices=20))

        if SYSTEMATICS["torsion_margins"]:
            systematics["torsion_margins"] = chfun.compute_margin_systematic(
                df_phys, parameters, x_min, x_max, y_min_grid, y_max_grid,
                nx_slices, ny_slices, eff_nominal=eff_ch)

        if SYSTEMATICS["preliminary_cut"]:
            systematics["preliminary_cut"] = chfun.compute_preliminary_cut_systematic(
                df_phys, parameters, nx_slices, ny_slices, x_cut_margin, y_cut_margin)

    eff_err_syst = math.sqrt(sum(v**2 for v in systematics.values()))
    eff_err_total = math.sqrt(eff_err_stat**2 + eff_err_syst**2) if systematics else 0.0

    # ===================== REPORT =====================
    print("=" * 50)
    print(chfun.filter_message("1+2+3", count_0.GetValue(), count_3.GetValue()))
    print("=" * 50)
    print(f"Computed channeling efficiency = ({eff_ch:.1f} +/- {eff_err_stat:.1f} [stat] +/- {eff_err_syst:.3f} [syst]) %")
    print(f"Total error = +/- {eff_err_total:.1f} %")
    for name, val in systematics.items():
        print(f"\tsyst ({name}) = {val:.3f} %")
    print(f"Channeling peak = ({fit_efficiency[0]:.1f} +/- {fit_efficiency[1]:.1f}) urad, sigma = ({fit_efficiency[2]:.1f} +/- {fit_efficiency[3]:.1f}) urad")
    print(f"Torsion tau_x = {fit_params[1]:.2f} +/- {fit_errors[1]:.2f} urad/mm")
    print(f"Torsion tau_y = {fit_params[2]:.2f} +/- {fit_errors[2]:.2f} urad/mm")
    print(f"c_yy = {fit_params[3]:.2f} +/- {fit_errors[3]:.2f}")

    # ===================== SAVE NUMBERS =====================
    torsion = {name: {"value": v, "error": e}
               for name, v, e in zip(TORSION_PARAM_NAMES[TORSION_MODEL], fit_params, fit_errors)}
    save_results(file, "channeling", {
        "p_GeV": parameters["p_GeV"],
        "deflection_peak_search_urad": parameters["deflection_peak"],
        "theta_L_urad": parameters["theta_L"],
        "efficiency_percent": eff_ch,
        "stat_binomial_percent": eff_err_stat_binomial,
        "stat_fit_percent": eff_err_stat_fitunc,
        "stat_percent": eff_err_stat,
        # None = systematics not evaluated (RUN_SYSTEMATICS = False)
        "syst_percent": eff_err_syst if systematics else None,
        "total_error_percent": eff_err_total if systematics else None,
        "systematics_percent": systematics,
        "channeling_peak_urad": {"value": fit_efficiency[0], "error": fit_efficiency[1]},
        "channeling_peak_sigma_urad": {"value": fit_efficiency[2], "error": fit_efficiency[3]},
        "torsion_model": TORSION_MODEL,
        "torsion_urad_per_mm": torsion,
        "spatial_cut_mm": {"x_min": x_min, "x_max": x_max, "y_min": y_min, "y_max": y_max},
        "events": {"all": count_0.GetValue(), "single_track": count_1.GetValue(),
                   "spatial_cut": count_2.GetValue(), "lindhard_cut": count_3.GetValue()},
    })


if __name__ == "__main__":
    main()
