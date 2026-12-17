#!/bin/bash
# Efficiency vs crystal length scan.
# For each length (MIN..MAX in steps of STEP) and for each beam:
#   1. run_simulation_xcoll.py  -> creates <L>mm_xcoll_<beam>_<A>mrad.npz
#   2. plot_simulation.py       -> analyses it and appends a row to <A>mrad_xcoll_<beam>.csv
#   3. deletes the .npz (only if the analysis succeeded)
#
# Usage:  ./run_all.sh            (or: nohup ./run_all.sh > /dev/null 2>&1 &)

# ---------------- PARAMETERS ----------------
MIN=60          # minimum length [mm]
MAX=100         # maximum length [mm]
STEP=2          # step [mm]
ANGLE=13        # bending angle [mrad]
BEAMS=(pencil beam h8)
PYTHON=python
# --------------------------------------------

cd "$(dirname "$(readlink -f "$0")")" || exit 1

LOG="run_all_${ANGLE}mrad_$(date +%Y%m%d_%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1

echo "Started $(date) | L = ${MIN}..${MAX} step ${STEP} mm | angle = ${ANGLE} mrad | beams: ${BEAMS[*]}"

# Back up existing CSVs so that new rows do not mix with old ones
STAMP=$(date +%Y%m%d_%H%M%S)
for beam in "${BEAMS[@]}"; do
    csv=$(printf "%.0fmrad_xcoll_%s.csv" "$ANGLE" "$beam")
    if [ -f "$csv" ]; then
        mv "$csv" "${csv%.csv}_backup_${STAMP}.csv"
        echo "Backup: $csv -> ${csv%.csv}_backup_${STAMP}.csv"
    fi
done

FAILED=()

for length in $(seq "$MIN" "$STEP" "$MAX"); do
    for beam in "${BEAMS[@]}"; do
        npz=$(printf "%.0fmm_xcoll_%s_%.0fmrad.npz" "$length" "$beam" "$ANGLE")
        echo
        echo "=================== L = ${length} mm | beam = ${beam} | $(date +%H:%M:%S) ==================="

        if ! "$PYTHON" run_simulation_xcoll.py "$length" "$beam" "$ANGLE"; then
            echo "!!! Simulation FAILED: L=${length} beam=${beam}"
            FAILED+=("sim L=${length} ${beam}")
            continue
        fi

        if ! "$PYTHON" plot_simulation.py xcoll "$beam" "$length" "$ANGLE"; then
            echo "!!! Analysis FAILED: L=${length} beam=${beam} (keeping $npz)"
            FAILED+=("plot L=${length} ${beam}")
            continue
        fi

        if [ -f "$npz" ]; then
            rm -f "$npz"
            echo "Removed $npz"
        else
            echo "Warning: $npz not found, nothing to remove"
        fi
    done
done

echo
echo "Finished $(date)"
if [ ${#FAILED[@]} -eq 0 ]; then
    echo "All runs completed successfully."
else
    echo "${#FAILED[@]} failures:"
    printf '  - %s\n' "${FAILED[@]}"
fi
echo "Log: $LOG"
