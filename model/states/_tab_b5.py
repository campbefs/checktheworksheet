"""CSV table loader and band lookup for the batch-5 state modules (underscore: skipped by states.modules()).

Tables live in data/state-tables/<xx>*.csv: leading '#' comment lines, one header row, then rows.
"""
import bisect
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_cache = {}


def load(name):
    """-> (header, rows) with every cell parsed to float where possible."""
    if name in _cache:
        return _cache[name]
    path = os.path.join(ROOT, "data", "state-tables", name)
    with open(path) as f:
        lines = [ln for ln in f if not ln.startswith("#") and ln.strip()]
    rd = list(csv.reader(lines))
    header = rd[0]
    rows = [[float(c) for c in r] for r in rd[1:]]
    _cache[name] = (header, rows)
    return _cache[name]


def band(name, x, key_col=0, clamp=True):
    """Row whose key_col is the largest value <= x (rows sorted ascending on key_col).
    Below the first row returns None; above the last returns the last row if clamp."""
    header, rows = load(name)
    keys = [r[key_col] for r in rows]
    i = bisect.bisect_right(keys, x + 1e-9) - 1
    if i < 0:
        return None
    if i >= len(rows) - 1 and not clamp and x > rows[-1][key_col + 1]:
        return None
    return rows[i]
