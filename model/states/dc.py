"""District of Columbia: income shares on adjusted gross income, D.C. Code 16-916.01 as enacted by the Child
Support Guideline Revision Act of 2006 (the text and Appendix I schedule in the repo). Added 2026-11-28
(batch 1).
Round 2 (2026-11-28): time share = states.share(inp), exactly 50% at equal time; the earlier MISMATCH note below is resolved (s1 and s2 both match).

Rules used (data/extracted/fifty-state/District_of_Columbia/DC_Child_Support_Guideline_Revision_Act.pdf.txt):
  * (d)-(e): adjusted gross income = gross income (no tax deduction); other-child and alimony adjustments not
    modelled (none in the fact pattern).
  * (f)(1): basic obligation from Appendix I (annual amounts, data/state-tables/dc.csv) at combined adjusted
    gross income, "rounded up to the next higher amount" between rows; the payor pays his income share of it.
  * (i)(2): premiums paid for the child are shared by income share and added; (k): child care likewise;
    the parent who pays directly is credited (Worksheet B lines 12-15). Both parents' premiums are treated
    as the child's portion, as the verified record did (the Act counts only the cost of adding the child, so
    self-only premiums would add $0 and the orders fall about $100 a month).
  * (q)(1): if the child spends 35% or more of the year with each parent, the shared formula: basic x 1.5,
    split by income share, each parent keeps their share x their time percentage, the larger remainder pays the
    difference; (q)(1)(G) caps it at what the sole-custody calculation would give.
  * (m): low-income adjustment: lesser of the calculated order and adjusted gross income less the
    self-support reserve ($12,382, (g)(1)); below the reserve a $50 a month presumptive minimum, (g)(3).
  * (n): total order including add-ons never exceeds 35% of the payor's adjusted gross income.
  * (h): combined income above $240,000 is not presumptive; the order is not less than the $240,000 amount.

Time share: payor_overnights/365, per Worksheet B line 8 (time totals 365).

MISMATCH: s1 $7.94 high (2261.67 vs 2253.73); s2 matches to the cent. Backing the record's s1 out gives a payor time
share of exactly 50%, not 182/365 = 49.86%; the Act's worksheet divides by 365, so that is used.

Schedule note: the Act's Appendix I is the only DC schedule in the repo; the verified record used it.
"""
from . import _b1
from . import share as _share

STATE = "District of Columbia"
SOURCES = [
    "data/extracted/fifty-state/District_of_Columbia/DC_Child_Support_Guideline_Revision_Act.pdf.txt: 16-916.01(d)-(h), (i), (k), (m), (n), (q); Appendix I (data/state-tables/dc.csv)",
]
CAP_NOTE = ("16-916.01(h): above $240,000 combined adjusted gross income the guideline is not presumptive and "
            "the order is at least the $240,000 amount; this module uses the $240,000 row. QA tier 2026-11-29: the "
            "official calculator at 400,000 / 100,000 uses the $240,000 row with actual income shares and skips the "
            "add-on step (1,786); this module keeps the premium add-on share (1,862.92), a $77 difference.")

_head, _ROWS = _b1.load_csv("dc")
SRR = 12_382.0


def _basic_annual(comb, kids):
    k = min(max(kids, 1), 4)
    if comb > 240_000:
        return _ROWS[-1][k]
    for r in _ROWS:
        if r[0] >= comb:  # round up to the next higher amount
            return r[k]
    return _ROWS[-1][k]


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    p, r = inp.payor_annual, inp.recip_annual
    comb = p + r
    # QA tier (2026-11-29): the official CSSD Guideline Calculator (csgc.oag.dc.gov) rounds each parent's percentage
    # share of combined adjusted gross income to a whole percent (Worksheet line 3: 29% / 71% at 60,000 / 150,000) and
    # runs every later line on the rounded share (data/fifty-state/official-calc/dc-pairA-*-2026-11-29.txt).
    ps = int(100.0 * p / comb + 0.5) / 100.0
    rs = 1 - ps
    basic = _basic_annual(comb, kids) / 12.0
    cc = _b1.wk_to_mo(inp.childcare_wk)  # paid by the recipient
    prem_p = _b1.wk_to_mo(inp.payor_premium_wk)
    prem_r = _b1.wk_to_mo(inp.recip_premium_wk)
    # (i)(2), (k): add-ons shared by income share; the parent who pays directly is credited (Worksheet B 12d-15)
    tot_add = cc + prem_p + prem_r
    p_add = max(ps * tot_add - prem_p, 0.0)
    r_add = max(rs * tot_add - (prem_r + cc), 0.0)
    add_on = p_add - r_add
    sole = ps * basic + add_on
    share = _share(inp)
    if share >= 0.35 and (1 - share) >= 0.35:
        adj = basic * 1.5
        p_ob = ps * adj - ps * adj * share
        r_ob = rs * adj - rs * adj * (1 - share)
        order = max(p_ob - r_ob, 0.0) + add_on
        order = min(order, sole)
    else:
        if share > 0.5:
            return 0.0
        order = sole
    max_pay = (p - SRR) / 12.0
    if max_pay * 12 < 600:
        order = 50.0
    else:
        order = min(order, max_pay)
    order = min(order, 0.35 * p / 12.0)
    return max(order, 0.0)
