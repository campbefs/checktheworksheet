"""Real net-income computation for the net-income states (engine round 2). Added 2026-11-28.

Underscore-prefixed so states.modules() skips it. Does not edit _tax_b5.py / _b1.py (other groups import them);
it builds on _tax_b5's federal brackets (TY2025: Rev. Proc. 2024-40 as amended by P.L. 119-21; TY2026:
Rev. Proc. 2025-32) and adds: the nonrefundable child tax credit, Additional Medicare Tax FICA, and the
state income taxes of the ten "taxes" group states.

Filing-status convention (stated per module, since several guidelines are silent): the PAYOR files single
with no dependents; the RECIPIENT files head of household and claims every child under 18 when the
recipient has at least half the overnights (always true at the engine's S1/S2 facts). Only the
NONREFUNDABLE child tax credit ($2,200 per child under 17, P.L. 119-21, both years) is applied: a
refundable ACTC or EITC is a transfer, not a tax paid, and none of these guidelines directs it into net income.

State income-tax constants below are NOT in the repo's local sources (the guidelines say "actual taxes" and
point to the tax authorities); each is the published figure for the stated tax year, carried here with its
source named and a note where it is the least certain input.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_b5 as b5  # noqa: E402

CTC_PER_CHILD = 2_200.0          # P.L. 119-21 (TY2025), indexed figure for TY2026 is also $2,200 (Rev. Proc. 2025-32)
CTC_AGE_LIMIT = 17               # child must be under 17
CTC_PHASEOUT_START = 200_000.0   # single / head of household; $50 per $1,000 above


def n_kids(inp, under=18):
    return sum(1 for a in inp.ages if a < under)


def _bracket_tax(taxable, brackets):
    tax, last = 0.0, 0.0
    for rate, upper in brackets:
        if taxable <= last:
            break
        tax += rate * (min(taxable, upper) - last)
        last = upper
    return tax


def fed_tax(gross, year, status="single", ctc_kids=0):
    """Federal income tax liability after the nonrefundable child tax credit (floored at zero)."""
    tax = b5.fed_tax(gross, year, status)
    if ctc_kids:
        credit = CTC_PER_CHILD * ctc_kids
        over = max(0.0, gross - CTC_PHASEOUT_START)
        credit = max(0.0, credit - 50.0 * (-(-over // 1000.0)))
        tax = max(0.0, tax - credit)
    return tax


def fica(gross, year):
    """Employee Social Security (6.2% to the wage base) + Medicare 1.45% + Additional Medicare 0.9% over $200,000."""
    return b5.fica(gross, year)


# ---------------------------------------------------------------- state income taxes (annual dollars)

def ct_tax(gross, year, status):
    """Connecticut income tax, TY2025/2026 (CT DRS Form CT-1040 instructions). Personal exemption: single $15,000
    phased out $1,000 per $1,000 of CT AGI over $30,000; head of household $19,000 phased out over $38,000.
    Rates 2/4.5/5.5/6/6.5/6.9/6.99 percent. NOT modelled (constants not available locally): the Table B/C
    tax recapture and the Table D personal tax credit; the recapture adds tax for single filers above about
    $56,500 AGI and is the least certain omission."""
    if status == "single":
        br = [(0.02, 10_000), (0.045, 50_000), (0.055, 100_000), (0.06, 200_000), (0.065, 250_000),
              (0.069, 500_000), (0.0699, float("inf"))]
        exempt, start = 15_000.0, 30_000.0
    else:
        br = [(0.02, 16_000), (0.045, 80_000), (0.055, 160_000), (0.06, 320_000), (0.065, 400_000),
              (0.069, 800_000), (0.0699, float("inf"))]
        exempt, start = 19_000.0, 38_000.0
    exempt = max(0.0, exempt - max(0.0, gross - start))
    return _bracket_tax(max(0.0, gross - exempt), br)


def ia_tax(gross, year, status, kids):
    """Iowa individual income tax TY2026: flat 3.8% on income after the federal standard deduction (Iowa follows
    it for guideline purposes, Ct. R. 9.6), less $40 personal credit per taxpayer and dependent (Iowa Code 422.12)."""
    std = b5.TY[year]["std"][status]
    return max(0.0, 0.038 * max(0.0, gross - std) - 40.0 * (1 + kids))


def mi_tax(gross, year, exemptions):
    """Michigan: flat 4.25% of income less personal exemptions ($5,600 each TY2025, $5,900 TY2026; Mich. Dept. of
    Treasury annual exemption notice)."""
    per = {2025: 5_600.0, 2026: 5_900.0}[year]
    return 0.0425 * max(0.0, gross - per * exemptions)


def ms_tax(gross, year, status, kids):
    """Mississippi TY2026: 4.0% above a $10,000 zero bracket after standard deduction and exemptions
    (Miss. Code 27-7-5 as amended by HB 1 (2025)): standard deduction single $2,300 / head of household $4,600;
    exemption single $6,000 / head of household $9,500, $1,500 per dependent. Constants not in local sources."""
    std = 4_600.0 if status == "hoh" else 2_300.0
    ex = (9_500.0 if status == "hoh" else 6_000.0) + 1_500.0 * kids
    return 0.04 * max(0.0, gross - std - ex - 10_000.0)


def ne_tax(gross, year, status, kids):
    """Nebraska TY2026 (Neb. Dept. of Revenue, Rev. 2-2026 per the record): standard deduction single $8,850 /
    head of household $12,950 (CPI estimate, record), brackets 2.46% to $4,030, 3.51% to $24,120, 4.55% above
    (the 2026 top rate after LB 754; thresholds are the 2025 figures, the 2026 indexation is not in local sources),
    less a $176 personal-exemption credit per taxpayer and dependent."""
    std = 12_950.0 if status == "hoh" else 8_850.0
    taxable = max(0.0, gross - std)
    tax = _bracket_tax(taxable, [(0.0246, 4_030), (0.0351, 24_120), (0.0455, float("inf"))])
    return max(0.0, tax - 176.0 * (1 + kids))


def pa_tax(gross):
    """Pennsylvania personal income tax: flat 3.07% of gross compensation (72 P.S. 7302), no deductions."""
    return 0.0307 * gross


def net_monthly(gross, year, status="single", ctc_kids=0, state_tax=0.0):
    """(gross - federal tax after nonrefundable CTC - FICA - state tax) / 12, before any premium deduction."""
    return (gross - fed_tax(gross, year, status, ctc_kids) - fica(gross, year) - state_tax) / 12.0


def parent_status(is_recipient, kids):
    """Single for the payor; head of household for the recipient when she has children (module convention)."""
    return "hoh" if is_recipient and kids else "single"
