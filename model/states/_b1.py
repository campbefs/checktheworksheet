"""Shared helpers for the batch-1 state modules (AL AK AZ AR CA CO CT DE DC FL). Added 2026-11-28.

Underscore-prefixed so states.modules() skips it. Nothing here encodes a state rule: it only reads the
CSV schedule tables in data/state-tables/ and does the standard conversions.
"""
import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TABLES = os.path.join(ROOT, "data", "state-tables")


def load_csv(name):
    """Read data/state-tables/<name>.csv. Lines starting '#' are comments; first other line is the header.
    Returns (header, rows) with every cell float where it parses, else str."""
    path = os.path.join(TABLES, name + ".csv")
    with open(path, newline="") as fh:
        lines = [ln for ln in fh if ln.strip() and not ln.startswith("#")]
    rdr = list(csv.reader(lines))
    head, body = rdr[0], rdr[1:]
    rows = []
    for r in body:
        row = []
        for c in r:
            try:
                row.append(float(c))
            except ValueError:
                row.append(c)
        rows.append(row)
    return head, rows


def net_pos():
    """model/net_position.py (federal TY2026 constants, re-verified 2026-09-09 per that module)."""
    import sys
    d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if d not in sys.path:
        sys.path.insert(0, d)
    import net_position
    return net_position


def fed_tax(gross, status="single"):
    """Federal income tax before credits, standard deduction, TY2026 (net_position constants)."""
    n = net_pos()
    return n.federal_tax(gross, status, n.TAX_PARAMS)


def fica_tax(gross):
    n = net_pos()
    return n.fica(gross, n.TAX_PARAMS)


def fed_credits(gross, kids, status="hoh"):
    """Federal CTC + EITC (net_position.refundable_credits), TY2026 constants. 0 children -> 0."""
    n = net_pos()
    return n.refundable_credits(gross, kids, status, n.TAX_PARAMS)


def net_after_fed(gross, status="single", kids=0):
    """Gross less federal income tax, plus federal credits for the claimed children, less FICA."""
    return gross - fed_tax(gross, status) + (fed_credits(gross, kids, status) if kids else 0.0) - fica_tax(gross)


def kids_under_18(inp):
    return sum(1 for a in inp.ages if a < 18)


def wk_to_mo(x):
    return x * 52.0 / 12.0


def round_half_up(x, nd=0):
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-nd)
    return float(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))
