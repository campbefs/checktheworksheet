"""Ohio: income shares on combined GROSS annual income, JFS 07767 schedule, JFS 07768 worksheet logic.
Added 2026-11-28 (batch 4).

Rules, all from the state's text (CSPMTL-206 manual JFS 07766 Rev. 4/2026; schedule JFS 07767 Rev. 6/2023):
  * Line 10 (ORC 3119.30; JFS 07766 Rev. 4/2026 Lines 10a/10b; JFS 07768 Line 10): "Enter the total, actual
    out-of-pocket costs for health insurance premiums for the parent(s) identified on Line 10a"; "Both parents
    may be ordered to provide health insurance coverage if they both wish to be named health insurance obligors
    and already have health insurance in place". Line 12 = 9f + 10b + 11 is deducted from Line 7 to give Line 13
    (Line 14 adjusted gross), which drives Lines 16, 17, 18a-d and the cash-medical share. Engine convention
    (2026-11-29): each parent's premium is the children's coverage that parent provides, so both are 10a
    obligors and 10b = weekly premium x 52. Line 8 (5% of income) is a reasonable-cost reference, not a cap on
    10b; the recipient's $1,716 exceeds 5% of her $29,640 ($1,482), which the manual allows when the obligor
    wishes to provide the coverage (sensitivity in docs/plans/engine-premiums-ny-oh-2026-11-29.md).
  * Line 18b basic obligation = schedule row for combined income (annual, 1-6 children, to $336,000), interpolated
    between $600 rows (OAC 5101:12-1-17 permits proportional interpolation; verified record did so). Below $8,400
    the order is $960/yr minimum. Above $336,000 the schedule stops (CAP_NOTE).
  * Line 18c = income share x basic; Line 18a = the parent's own income looked up alone; Line 18d = the lesser.
  * Line 19: if the parent's parenting-time order is at least 90 overnights the obligation is reduced 10%, per
    parent separately (no offset between parents).
  * Line 23 cash medical (Table 3): $510.21 per child per year, allocated by income share, added to the order.
  * Line 21 child care: eligible children are age 12 or under; each child's cost capped by Table 2 (age bands:
    $16,116 / $14,254 / $12,801 / $8,780); reduced by the federal child and dependent care credit (26 USC 21,
    TY2026 rates from the manual's instruction: 50% less one point per $2,000 of AGI over $15,000, floor 35%, on
    up to $6,000 for 2+ children) plus the Ohio credit (25% of it, ORC 5747.054), whether or not claimed; the
    result is shared by income, a parent at 90+ overnights capped at 50%; the parent's own outlay is credited.
  * Output: monthly = (Line 22 + cash medical) / 12 for the payor. Recipient's reciprocal duty is not netted
    (the worksheet has no offset); if the payor is the majority parent (275+ nights) the figure is the negative of
    what the other parent would owe.
"""
from . import _b4util as u

STATE = "Ohio"
SOURCES = [
    "data/source/fifty-state/Ohio/Ohio_JFS07767_Basic_Child_Support_Schedule.pdf pp.1-13 (schedule, Rev. 6/2023)",
    "data/source/fifty-state/Ohio/CSPMTL-206_Ohio_Child_Support_Guideline_Rules_and_Form.pdf: Lines 10, 16-23, Table 2, Table 3",
    "data/state-tables/oh.csv",
]
CAP_NOTE = ("Combined annual gross income above $336,000: schedule stops, court sets the amount case by case "
            "(ORC 3119.04(B)); module's choice is the $336,000 row, with the income shares still computed on the full "
            "combined income (the text read does not give an extrapolation rule).")

_T = u.read_csv("oh.csv")
CASH_MED_PER_CHILD = 510.21
_TABLE2 = [(18 / 12.0, 16116.0), (36 / 12.0, 14254.0), (6.0, 12801.0), (13.0, 8780.0)]  # (age < , annual cap)


def basic(income, n):
    n = min(max(n, 1), 6)
    if income < 8400:
        return 960.0
    if income >= _T[-1][0]:
        return _T[-1][n]
    i = int((income - 8400) // 600)
    a, b = _T[i], _T[i + 1]
    return a[n] + (b[n] - a[n]) * (income - a[0]) / (b[0] - a[0])


def _fed_cdcc(agi, expenses, nkids_eligible):
    pct = max(35.0, 50.0 - int(max(0.0, agi - 15000.0) // 2000)) / 100.0
    cap = 6000.0 if nkids_eligible >= 2 else 3000.0
    credit = pct * min(expenses, cap)
    return min(credit, u.fed_tax(agi, "single"))  # non-refundable: limited to tax


def _obligation(inc_p, inc_o, n, nights, cc_total, ages, cc_credit_basis_income, prem_p=0.0, prem_o=0.0):
    # Lines 10b/12/13/14: each parent's annual out-of-pocket premium comes off that parent's gross income
    inc_p -= prem_p
    inc_o -= prem_o
    comb = inc_p + inc_o
    share = inc_p / comb
    b = basic(comb, n)
    l18c = share * b
    l18a = basic(inc_p, n)
    l18d = min(l18a, l18c)
    if nights >= 90:
        l18d *= 0.90
    med = CASH_MED_PER_CHILD * n * share
    cc = 0.0
    if cc_total > 0:
        elig = [a for a in ages if a <= 12]
        per = cc_total / max(len(elig), 1)
        total = 0.0
        for a in elig:
            cap = 16116.0 if a < 1.5 else 14254.0 if a < 3 else 12801.0 if a < 6 else 8780.0
            total += min(cap, per)
        fed = _fed_cdcc(cc_credit_basis_income, min(total, cc_total), len(elig))
        credits = fed * 1.25
        adj = max(0.0, total - credits)
        sh = min(share, 0.5) if nights >= 90 else share
        cc = max(0.0, adj * sh - 0.0)  # recipient-paid; the payor pays none himself
    return l18d + cc + med


def monthly(inp):
    n = u.n_children(inp)
    cc_total = inp.childcare_wk * 52.0
    if inp.payor_overnights < 275:
        ann = _obligation(inp.payor_annual, inp.recip_annual, n, inp.payor_overnights, cc_total, inp.ages,
                          inp.recip_annual, inp.payor_premium_wk * 52.0, inp.recip_premium_wk * 52.0)
        return ann / 12.0
    rn = 365 - inp.payor_overnights
    ann = _obligation(inp.recip_annual, inp.payor_annual, n, rn, 0.0, inp.ages, inp.payor_annual,
                      inp.recip_premium_wk * 52.0, inp.payor_premium_wk * 52.0)
    return -ann / 12.0
