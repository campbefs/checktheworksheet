"""Utah: income shares on combined monthly ADJUSTED GROSS income; joint-custody overnight adjustment at 111+ nights.

Utah Code Title 81 ch. 6 (data/extracted/fifty-state/Utah/Utah_Code_Title81_Ch6_full_2024-09-01.pdf.txt) and the
OFA worksheets (Utah_Worksheet_1020FA_Joint_Custody.pdf.txt, 1020.5FA instructions):
  * 81-6-204: base combined obligation from the 81-6-304 table (data/state-tables/ut_base.csv) by combined monthly
    adjusted gross income and number of children; amounts are for the whole family; incomes rounded to the
    nearest dollar (204(10)); no amount in the table -> $0 (204(4)); above the table's top row ($100,000/month)
    the court sets an amount case by case but not below the top row (204(8)) -> the top row is used (CAP_NOTE).
  * Sole custody, 81-6-205: obligor's income share x base; a parent whose own income is below the low-income
    table's top ($2,450) pays the LESSER of that and the 81-6-305 low-income table amount (data/state-tables/
    ut_low.csv; a blank cell means use the base amount, 205(4)(b)); if the base is $0 the low-income amount is
    used (205(3)); minimum $30 (205(5)).
  * Joint physical custody, 81-6-206 (each parent >= 111 overnights, worksheet 1020FA / 1020.5FA instructions):
    the parent with FEWER overnights has award = income share x base - base x (.0027 x overnights over 110 and
    under 131 [at most 20] + .0084 x overnights over 130). Positive: that parent pays. Negative: the other parent
    pays the absolute value (206(6)). Equal time: the lower-income parent is treated as having 183 overnights
    whether 182 or 183 (206(7)). The low-income table does not apply to joint custody (worksheet note).
  * Health insurance (round 4, 2026-11-29): 81-6-208(3)(d) requires each parent to SHARE EQUALLY the out-of-pocket
    cost of the premium actually paid by a parent for the child's portion; 208(8)(a) gives the paying parent a credit
    against the base award or recovery of the other parent's share; 208(9) child's portion = per-capita share.
    Engine convention: the Inputs premiums are the children's portion, so each is shared 50/50 (not by income):
    the payor owes half of the recipient's premium less half of his own. Applied as an add-on to the base award.
  * Child care (added 2026-11-29), 81-6-209(1)(a)(i): the order shall require that "each parent share equally the
    reasonable work-related child care expenses of the parents" (defined 81-6-101(35)); the payor owes half of the
    recipient's child care. 209(2)(b)(ii) rebuts that presumption if adding it takes the obligor's obligation above
    50% of his adjusted gross income (then nothing added). The minimal child care table (81-6-306) applies only to
    orders from January 1, 2027 and is not modelled.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402

STATE = "Utah"
SOURCES = [
    "data/extracted/fifty-state/Utah/Utah_Code_Title81_Ch6_full_2024-09-01.pdf.txt: 81-6-204 (pp.11-12), 81-6-205 (pp.12-13), 81-6-206 (pp.13-14), 81-6-208(8) (p.15)",
    "data/extracted/fifty-state/Utah/Utah_Code_81-6-P3_Child_Support_Tables_2024-09-01.pdf.txt: 81-6-304 table pp.1-8 -> data/state-tables/ut_base.csv; 81-6-305 low income table pp.8-11 -> data/state-tables/ut_low.csv",
    "data/extracted/fifty-state/Utah/Utah_Worksheet_1020FA_Joint_Custody.pdf.txt and 1020.5FA_Instructions_Child_Support_Joint_Custody.pdf.txt: 111-overnight qualification, .0027 and .0084 factors",
]
CAP_NOTE = ("Above $100,000 combined monthly adjusted gross income the Code leaves the amount to the court, not less "
            "than the top row (81-6-204(8)): the top row is used. Health premium credit (81-6-208(8)) and child care "
            "are not in the base figure.")
BASE, LOW = "ut_base.csv", "ut_low.csv"


def _cell(table, income, n):
    r = tab.band(table, round(income))
    if r is None:
        return -1.0
    return r[1 + min(n, 6)]  # row = low, high, c1..c6


def _base(combined, n):
    v = _cell(BASE, combined, n)
    return 0.0 if v < 0 else v


def _sole_obligor_amount(obl_income, comb, share, n):
    base = _base(comb, n)
    amt = share * base
    if base == 0.0:
        low = _cell(LOW, obl_income, n)
        amt = 0.0 if low < 0 else low
    elif obl_income < 2450.5:
        low = _cell(LOW, obl_income, n)
        if low >= 0:
            amt = min(amt, low)
    return max(amt, 30.0)


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    prem = 0.5 * (inp.recip_premium_wk - inp.payor_premium_wk) * 52 / 12   # 208(3)(d): shared equally
    return _monthly_base(inp, n) + _childcare(inp, n) + prem


def _childcare(inp, n):
    """81-6-209(1)(a)(i): 'each parent share equally the reasonable work-related child care expenses'. The
    recipient pays the child care, so the payor owes half. 209(2)(b)(ii): the presumption is rebutted if by adding
    child care 'the obligor's child support obligation would exceed 50% of the obligor's adjusted gross income';
    then nothing is added. The minimal child care award (209(1)(a)(ii), table 81-6-306) applies only to orders
    entered or modified on or after 2027-01-01 and is not modelled."""
    if inp.childcare_wk <= 0:
        return 0.0
    cc = 0.5 * inp.childcare_wk * 52 / 12
    base = _monthly_base(inp, n)
    if base + cc > 0.5 * inp.payor_annual / 12.0:
        return 0.0
    return cc


def _monthly_base(inp, n):
    pay, rec = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pay + rec
    base = _base(comb, n)
    pn = inp.payor_overnights
    rn = 365 - pn
    if abs(pn - rn) <= 1:  # equal schedule: lower-income parent is treated as 183 (81-6-206(7))
        pn, rn = (182, 183) if pay >= rec else (183, 182)
    if min(pn, rn) >= 111:
        if base == 0.0:
            return 0.0
        payor_less = pn < rn
        less_n = pn if payor_less else rn
        less_share = (pay if payor_less else rec) / comb
        a1 = max(min(less_n, 130) - 110, 0) * 0.0027
        a2 = max(less_n - 130, 0) * 0.0084
        award = less_share * base - (a1 + a2) * base
        # award > 0: the fewer-overnight parent pays; < 0: the other parent pays abs(award)
        return award if payor_less else -award
    if pn <= rn:  # payor is the obligor
        return _sole_obligor_amount(pay, comb, pay / comb, n)
    return -_sole_obligor_amount(rec, comb, rec / comb, n)
