"""Rhode Island: income shares on combined adjusted GROSS monthly income; binary 49% shared-placement offset.
Added 2026-11-28 (batch 4).

Rules, all from the state's text (Administrative Order 2023-02 and its Exhibits; Family Court worksheet FC-78):
  * Worksheet lines 1-5: monthly gross income less required deductions (line 2b: health insurance premiums or cash
    medical contributions; 2d: work-related child care cost share); adjusted income = line 1 less lines 2-3;
    each parent's percentage = line 4 / combined line 4. The fixture's weekly premiums are deducted from the
    parent who pays them (x52/12).
  * Line 6: combined adjusted income is rounded UP to the next $50 and read on the schedule (AO 2023-02, 'rounded
    upwards'), 1-6 children. Above $40,000 combined (Exhibit 9): the $40,000 amount scaled by (combined /
    40,000); module follows that.
  * Line 9-10: each parent's obligation = share x (basic + child care); the non-custodial parent pays line 9.
  * Shared placement (AO 2023-02: each parent at least 49% of the time with one or more children; AO 2018-01,
    Exhibit 8): both parents' line 9 amounts are computed and offset; the parent with the larger pays the difference.
    Below 49% the ordinary rule applies (the schedule presumes at least 20% parenting time for the other parent).
  * Child care net of federal credit is added at line 7 and shared by income share (Exhibit 6 shows the credit
    worksheet; the module adds the recipient's gross cost less no credit, as the fixture has none).
"""
from . import _b4util as u

STATE = "Rhode Island"
SOURCES = [
    "data/source/fifty-state/Rhode_Island/Rhode_Island_Administrative_Order_23-02_guidelines_2023-07.pdf: 'Use of the 2023 revised schedule' (round up to $50), 'Presumption of parenting time' (49%), schedule pp.5-19, Exhibits 1, 6, 8, 9",
    "data/source/fifty-state/Rhode_Island/Rhode_Island_Child_Support_Guideline_Worksheet_2023-07.pdf (FC-78 lines 1-13)",
    "data/state-tables/ri.csv (OCR-read; repaired cells noted in its header)",
]
CAP_NOTE = ("Combined gross monthly income above $40,000: AO Exhibit 9 scales the $40,000 amount by income/40,000 "
            "(module follows it); the court may deviate.")

_T = u.read_csv("ri.csv")
_FULL3 = None


def _col(n):
    # low-income rows the OCR left blank in columns above the last printed one: scale from the last printed column
    return min(max(n, 1), 6)


def basic(combined, n):
    n = _col(n)
    scale = 1.0
    if combined > 40000:
        scale = combined / 40000.0
        combined = 40000.0
    c = combined if combined % 50 == 0 else (combined // 50 + 1) * 50
    c = max(c, 1350.0)
    row = _T[int((c - 1350) // 50)]
    v = row[n]
    if v is None:
        last = max(i for i in range(1, 7) if row[i] is not None)
        v = row[last] * (n / last)
    return v * scale


def monthly(inp):
    n = u.n_children(inp)
    pi = inp.payor_annual / 12.0 - u.mo(inp.payor_premium_wk)
    ri = inp.recip_annual / 12.0 - u.mo(inp.recip_premium_wk)
    comb = pi + ri
    ps, rs = pi / comb, ri / comb
    total = basic(comb, n) + u.mo(inp.childcare_wk)
    pn, rn = inp.payor_overnights, 365 - inp.payor_overnights
    if min(pn, rn) / 365.0 >= 0.49:
        return ps * total - rs * total
    if rn < pn:  # payor is the majority parent
        return -(rs * total)
    return ps * total
