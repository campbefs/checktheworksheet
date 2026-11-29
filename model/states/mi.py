"""Michigan: income shares on NET income, 2025 Michigan Child Support Formula (MCSF) and the 2025 Supplement.
Added 2026-11-28 (engine batch 3). Base support only.

Rules:
  * 3.02(B) General Care Equation, per parent: {A + B x (C - D)} x E, A/B/D from the General Care Support Table for the
    number of children at the highest level not exceeding family net income C, E = the parent's share of C (rounded to
    a hundredth of a percent, 3.01(B)(1)); rounded to the whole dollar. Tables are in data/state-tables/mi.csv.
  * 3.02(C)/(D) low income: a parent at or below the $1,255 Low Income Threshold owes 10% of net income and is left out
    of C (2.09(B)); the Transition Equation (H x 10%) + (I - H) x P applies when it is lower than the General Care result.
    Family income below the first table level ($2,013.94) is not tabulated: the first row's Base Percentage x C is used
    (an extrapolation, only reached at very low incomes).
  * 3.03 parental time offset: (Ao^2.5 x Bs - Bo^2.5 x As) / (Ao^2.5 + Bo^2.5) on approximate annual overnights; no
    threshold; negative = A pays, positive = B pays. A is the parent with FEWER overnights here.
  * 3.05(C) health premium: the children's net premium share is added to the offset result (after the offset). The
    fixture's weekly premiums are read as the part attributable to the children: payer's share of the recipient's
    premium less the recipient's share of the payer's premium.
  * 3.04(B) ordinary medical: a separate annual amount ($600 for 3 children) outside base support; NOT included.
  * Net income = gross less federal tax, FICA and Michigan tax. Michigan tax (4.25% flat, $5,800 personal exemption)
    is an OUTSIDE constant, not in the record; federal tax and FICA from model/net_position.py (TY2026, single).
    MISMATCH (S1 $36.24, S2 $28.71 high): with the fixture's generic MA-style net incomes S2 is $6 off and S1 $24 off, so
    most of the gap is the tax basis (Michigan tax is an outside constant); the rest is unresolved (premium reading).
    Child care (3.06): allocated by share and added only if inp.childcare_wk > 0 (recipient pays, payor owes his share).
"""
import csv
import os
import sys

STATE = "Michigan"
SOURCES = [
    "data/source/fifty-state/Michigan/Michigan_MCSF_2025.pdf (3.01(B), 3.02(B)-(E), 3.03(A) offset equation, 3.05(C), 2.09)",
    "data/source/fifty-state/Michigan/Michigan_MCSF_2025_Supplement.pdf (2.01 Low Income Threshold $1,255; 2.03(C) General Care "
    "Support Tables, transcribed to data/state-tables/mi.csv)",
]
CAP_NOTE = ("Family net income above $17,871.57/month: the last table row's base support and marginal percentage continue "
            "(3.02(B)(4)); the court may use discretion (3.02(E)).")
MI_RATE, MI_EXEMPT = 0.0425, 5_800.0   # outside constants, see docstring
LOW_THRESHOLD = 1255.0
_TRANSITION = {1: .50, 2: .55, 3: .60, 4: .65, 5: .70}

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from model import net_position as _np  # noqa: E402,F401
from . import share  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

_TABLE = os.path.join(_ROOT, "data", "state-tables", "mi.csv")


def _load():
    t = {}
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "children":
                continue
            t.setdefault(int(r[0]), []).append((float(r[1]), float(r[2]), float(r[3]), float(r[4])))
    return t


_T = _load()


TAX_YEAR = 2026   # round 3 (2026-11-29): the official MiChildSupport Calculator defaults to tax year 2026 and its estimated
#                   taxes for 2026 equal this module's TY2026 federal/FICA/Michigan ($5,900 exemption) to the cent
#                   (data/fifty-state/official-calc/mi-2026-11-29-summary.txt); its TY2025 estimate differs from r2's 2025 constants.
WEEK_TO_MONTH = 4.35   # 2025 MCSF 4.06(A): "multiply weekly amounts by 4.35" (the official calculator does the same)


def _net(gross, recipient=False, kids17=0, kids=0, net_monthly=None):
    """2.07 net income: gross less actual federal income tax, Michigan tax and FICA. Production: TY2025 federal tax
    after the nonrefundable child tax credit, FICA, Michigan flat 4.25% less personal exemptions ($5,600 each; the
    payor claims himself, the recipient herself and the children). 2025 MCSF 2.07(B)(3)(a): the parent with the
    children the majority of the year claims them; payor single, recipient head of household. The test hook
    replaces the three tax terms."""
    if net_monthly is not None:
        return net_monthly
    status = "hoh" if recipient and kids else "single"
    ex = 1 + (kids if recipient else 0)
    return r2.net_monthly(gross, TAX_YEAR, status, kids17 if recipient else 0, r2.mi_tax(gross, TAX_YEAR, ex))


def _family_base(c, kids):
    rows = _T[min(max(kids, 1), 5)]
    lvl = rows[0]
    for r in rows:
        if r[0] <= c:
            lvl = r
    if c < rows[0][0]:
        return rows[0][1] / 100 * c
    return lvl[2] + lvl[3] / 100 * (c - lvl[0])      # A + B x (C - D)


def _base_obligation(net_i, share, c, kids):
    if net_i <= LOW_THRESHOLD:
        return round(0.10 * net_i)
    general = round(_family_base(c, kids) * share)
    trans = round(LOW_THRESHOLD * .10 + (net_i - LOW_THRESHOLD) * _TRANSITION[min(max(kids, 1), 5)])
    return min(general, trans)


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    k17 = sum(1 for a in inp.ages if a < 17)
    n_p = _net(inp.payor_annual, False, 0, 0, inp.payor_net_monthly)
    n_r = _net(inp.recip_annual, True, k17, kids, inp.recip_net_monthly)
    c = (n_p if n_p > LOW_THRESHOLD else 0) + (n_r if n_r > LOW_THRESHOLD else 0)
    e_p = round(n_p / (n_p + n_r) * 10_000) / 10_000
    e_r = round((1 - e_p) * 10_000) / 10_000
    s_p = _base_obligation(n_p, e_p, c, kids)
    s_r = _base_obligation(n_r, e_r, c, kids)
    d_p = share(inp) * 365.0          # approximate annual overnights; exactly 182.5 each at equal time
    d_r = 365.0 - d_p
    # A = parent with fewer overnights (ties: payor), B = the other
    if d_p <= d_r:
        ao, bo, as_, bs = d_p, d_r, s_p, s_r
        res = (ao ** 2.5 * bs - bo ** 2.5 * as_) / (ao ** 2.5 + bo ** 2.5)
        payor = -res
    else:
        ao, bo, as_, bs = d_r, d_p, s_r, s_p
        res = (ao ** 2.5 * bs - bo ** 2.5 * as_) / (ao ** 2.5 + bo ** 2.5)
        payor = res
    prem_p = inp.payor_premium_wk * WEEK_TO_MONTH
    prem_r = inp.recip_premium_wk * WEEK_TO_MONTH
    health = e_p * prem_r - e_r * prem_p
    cc = e_p * inp.childcare_wk * WEEK_TO_MONTH
    return float(max(0.0, payor + health + cc))
