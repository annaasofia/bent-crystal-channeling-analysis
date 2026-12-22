"""
Run the analysis on all runs and collect the results in one table.

    python run_all.py                          # all scripts, all runs
    python run_all.py --runs 8430 8431         # only some runs
    python run_all.py --scripts channeling     # only some scripts (channeling, edges1, edges2)
    python run_all.py --summary-only           # just rebuild the table from results/*.json

Output:
    results/results_<run>.json   numbers of each run (written by the scripts)
    results/summary.csv          one row per run
    results/summary.md           same table, readable on GitHub
    results/logs/<script>_<run>.log   full terminal output of each script
"""
import argparse
import csv
import math
import subprocess
import sys

from paths import ANALYSIS_DIR, RUNS
from results import RESULTS_DIR, load_results

SCRIPTS = {
    "edges1": "compute_edges1.py",
    "edges2": "compute_edges2.py",
    "channeling": "compute_channeling.py",
}

# (column name, section, path inside the section, number format)
# Rounding (logbook, week 12): mm to 2 decimals; urad to 0 decimals, except statistical fit
# uncertainties, for which the decimals follow the first significant digit of the error.
# "pm<N>": "value ± error" (the path points to a {value, error} dict), decimals set by the
# error, at most N.
COLUMNS = [
    ("p [GeV/c]",            "channeling", ("p_GeV",),                                    "{:.0f}"),
    ("theta_L [urad]",       "channeling", ("theta_L_urad",),                             "{:.2f}"),
    ("eff_ch [%]",           "channeling", ("efficiency_percent",),                       "{:.2f}"),
    ("stat [%]",             "channeling", ("stat_percent",),                             "{:.2f}"),
    ("syst [%]",             "channeling", ("syst_percent",),                             "syst"),
    ("peak [urad]",          "channeling", ("channeling_peak_urad",),                     "pm1"),
    ("peak sigma [urad]",    "channeling", ("channeling_peak_sigma_urad",),               "pm1"),
    ("tau_x [urad/mm]",      "channeling", ("torsion_urad_per_mm", "tau_x"),              "pm2"),
    ("tau_y [urad/mm]",      "channeling", ("torsion_urad_per_mm", "tau_y"),              "pm2"),
    ("edges1 x [mm]",        "edges1",     ("x_mm",),                                     "range"),
    ("edges1 y [mm]",        "edges1",     ("y_mm",),                                     "range"),
    ("edges2 x [mm]",        "edges2",     ("x_mm",),                                     "range"),
    ("edges2 y [mm]",        "edges2",     ("y_mm",),                                     "range"),
    ("MCS crystal y [urad]", "edges2",     ("theta_mcs_crystal_urad", "y"),               "pm1"),
    ("MCS clamp y [urad]",   "edges2",     ("theta_mcs_clamp_y_urad",),                   "pm1"),
]


def run_scripts(runs, scripts):
    log_dir = RESULTS_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    failed = []
    for run in runs:
        for name in scripts:
            log = log_dir / f"{name}_{run}.log"
            print(f"run {run}: {SCRIPTS[name]} ... ", end="", flush=True)
            with open(log, "w") as f:
                ret = subprocess.run([sys.executable, str(ANALYSIS_DIR / SCRIPTS[name]), str(run)],
                                     stdout=f, stderr=subprocess.STDOUT, cwd=ANALYSIS_DIR)
            print("ok" if ret.returncode == 0 else f"FAILED (see {log})")
            if ret.returncode != 0:
                failed.append((run, name))
    return failed


def _get(data, section, keys):
    value = data.get(section, {})
    for k in keys:
        if not isinstance(value, dict) or k not in value:
            return None
        value = value[k]
    return value


def _decimals(err, max_dec):
    """Decimals that put the last digit on the first significant digit of err (0..max_dec)."""
    if not err or err <= 0:
        return max_dec
    return int(min(max(-math.floor(math.log10(err)), 0), max_dec))


def _fmt(value, fmt, data=None):
    if fmt == "syst":
        # systematics are computed only with RUN_SYSTEMATICS = True in compute_channeling.py
        if not (data or {}).get("channeling", {}).get("systematics_percent"):
            return "–"
        return f"{value:.2f}"
    if value is None:
        return ""
    if fmt == "range":
        return f"[{value['min']:.2f}, {value['max']:.2f}]"
    if fmt.startswith("pm"):
        d = _decimals(value["error"], int(fmt[2:]))
        return f"{value['value']:.{d}f} ± {value['error']:.{d}f}"
    return fmt.format(value)


def write_summary(runs):
    rows = []
    for run in runs:
        data = load_results(run)
        if data:
            rows.append([str(run)] + [_fmt(_get(data, sec, keys), fmt, data) for _, sec, keys, fmt in COLUMNS])
    if not rows:
        print("No results found: run the analysis first.")
        return
    header = ["run"] + [c[0] for c in COLUMNS]

    with open(RESULTS_DIR / "summary.csv", "w", newline="") as f:
        csv.writer(f).writerows([header] + rows)
    with open(RESULTS_DIR / "summary.md", "w") as f:
        f.write("| " + " | ".join(header) + " |\n")
        f.write("|" + "---|" * len(header) + "\n")
        for r in rows:
            f.write("| " + " | ".join(r) + " |\n")

    widths = [max(len(header[i]), *(len(r[i]) for r in rows)) for i in range(len(header))]
    print()
    print("  ".join(h.ljust(w) for h, w in zip(header, widths)))
    for r in rows:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))
    print(f"\nSummary written to {RESULTS_DIR / 'summary.csv'} and summary.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--runs", type=int, nargs="+", default=RUNS)
    parser.add_argument("--scripts", nargs="+", choices=list(SCRIPTS), default=list(SCRIPTS))
    parser.add_argument("--summary-only", action="store_true")
    args = parser.parse_args()

    failed = [] if args.summary_only else run_scripts(args.runs, args.scripts)
    write_summary(args.runs)
    if failed:
        print("\nFailed:", ", ".join(f"{name} {run}" for run, name in failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
