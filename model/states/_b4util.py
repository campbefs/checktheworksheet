"""Shared helpers for the batch-4 state modules (NM NY NC ND OH OK OR PA RI SC). Added 2026-11-28.

Table CSVs live in data/state-tables/. Lines starting '#' are source comments.
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLES = os.path.join(ROOT, "data", "state-tables")


import sys as _sys

_MODEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _MODEL not in _sys.path:
    _sys.path.insert(0, _MODEL)
import net_position as _np  # noqa: E402  (TY2026 federal parameters, verified 2026-09-09)

TP = _np.TAX_PARAMS


def fica(gross):
    """Employee FICA incl. Additional Medicare Tax, TY2026."""
    return _np.fica(gross, TP)


def fica_ex_addl(gross):
    """Employee Social Security + 1.45% Medicare, without the 0.9% Additional Medicare Tax."""
    return TP["ss_rate"] * min(gross, TP["ss_wage_base"]) + TP["medicare_rate"] * gross


def fed_tax(gross, status="single"):
    """Federal income tax before credits (standard deduction only), TY2026."""
    return _np.federal_tax(gross, status, TP)


def read_csv(name):
    """Rows of floats (blank cells -> None) from data/state-tables/<name>, skipping '#' lines."""
    out = []
    with open(os.path.join(TABLES, name)) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            out.append([float(x) if x != "" else None for x in line.split(",")])
    return out


def round_half_up(x, step=1.0):
    return math.floor(x / step + 0.5) * step


def n_children(inp):
    return sum(1 for a in inp.ages if a < 18)


def mo(x_weekly):
    """weekly -> monthly, unrounded."""
    return x_weekly * 52.0 / 12.0
