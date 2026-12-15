"""
Numerical results of the analysis, one JSON file per run:

    data_analysis/results/results_<run>.json
    {
      "channeling": {...},   written by compute_channeling.py
      "edges1": {...},       written by compute_edges1.py
      "edges2": {...}        written by compute_edges2.py
    }

Each script only replaces its own section. run_all.py collects them in a table.
"""
import json
from datetime import datetime

from paths import RESULTS_DIR



def results_file(run):
    return RESULTS_DIR / f"results_{run}.json"


def _clean(value):
    """Plain Python types (ROOT and numpy return their own number types)."""
    if isinstance(value, dict):
        return {k: _clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_clean(v) for v in value]
    if isinstance(value, (str, bool)) or value is None:
        return value
    if isinstance(value, int):
        return value
    return float(value)


def save_results(run, section, values):
    """Write `values` (dict) as section `section` of results_<run>.json."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = results_file(run)
    data = json.loads(path.read_text()) if path.exists() else {}
    data[section] = {"updated": datetime.now().isoformat(timespec="seconds"), **_clean(values)}
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Results saved in {path} [{section}]")
    return path


def load_results(run):
    path = results_file(run)
    return json.loads(path.read_text()) if path.exists() else {}
