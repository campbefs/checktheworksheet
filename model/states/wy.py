"""Wyoming: income shares on combined NET monthly income, marginal-percentage tables; 150% shared formula above 25% of nights each.

W.S. 20-2-303 (net income), 20-2-304 (data/extracted/fifty-state/Wyoming/Wyoming_statutes_title20_2026.pdf.txt; tables also on
CSMP-11 pp.1-2, data/extracted/fifty-state/Wyoming/Wyoming_worksheet_CSMP-11_net-income-calc_2025.pdf.txt):
  * Net income (20-2-303, CSMP-11 p.5): gross less federal income tax, Social Security, Medicare (Wyoming has no state income
    tax), mandatory pension, premium paid for the CHILDREN's health insurance and support paid for other children. Federal tax is
    computed here with _tax_b5 (single filer, standard deduction, tax year TAX_YEAR); the Inputs premiums are whole-policy premiums
    with no covered-person count, so the children's portion cannot be derived and none is deducted (module convention).
  * Basic obligation (20-2-304(a)): combined net monthly income run through the marginal-percentage table
    (data/state-tables/wy.csv): base at the highest threshold at or below the income plus the marginal percentage of the excess;
    five or more children use the five-children table. Below $1,000 combined the module applies the first row's percentage to the
    income (the table has no row below $1,000; base/threshold equals that percentage in every column). Each parent's share is
    their net income over the combined net income.
  * Shared custody (304(c), CSMP-11 table B lines 8-11): when each parent has the children overnight more than 25% of the year
    (and both contribute substantially, a factual finding this module treats as met), each parent's share x 150% x the OTHER
    parent's percent of the year; the larger obligation pays the difference.
  * Standard custody (Table A line 7): the non-primary parent pays their share.
  * Self-support reserve (304(f), Table D lines 16-20): if the obligor's net income less the reserve is below the obligation,
    the order is that difference. Reserve = federal poverty line for one person, 2026, $15,960/year (HHS, as listed in
    data/extracted/fifty-state/Wyoming/detailed-guidelines-2026.pdf.txt line 5, 100% column).
MISMATCH: s1 1925.98 vs fixture 1900.85 (+$25.13), s2 2821.90 vs 2801.97 (+$19.93). Every rule is from the statute; the gap is in
the net-income inputs the record does not spell out (tax year 2025 gives 1929.31/2825.74; deducting each parent's whole premium
gives 1932.50/2813.99). Nothing was tuned to the fixture.
Child care is not a Wyoming schedule add-on in the statute text held locally; childcare_wk is ignored.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402
import _tax_r2 as r2  # noqa: E402
from . import share  # noqa: E402

STATE = "Wyoming"
SOURCES = [
    "data/extracted/fifty-state/Wyoming/Wyoming_statutes_title20_2026.pdf.txt: 20-2-303 net income; 20-2-304(a) tables -> data/state-tables/wy.csv, (c) shared custody 150%, (f) self-support reserve",
    "data/extracted/fifty-state/Wyoming/Wyoming_worksheet_CSMP-11_net-income-calc_2025.pdf.txt: pp.1-2 tables, p.3 Table A/B lines 1-11, p.4 Table D lines 16-20, p.5 net income worksheet",
    "data/extracted/fifty-state/Wyoming/detailed-guidelines-2026.pdf.txt: 2026 poverty guideline for one person ($15,960)",
]
CAP_NOTE = ("Combined net income above $15,000/month continues at the last marginal percentage (10.3-22.2%); "
            "the statute states no cap. The 304(c) 'contribute substantially' prong is a factual finding and is assumed met.")
TAX_YEAR = 2026
SELF_SUPPORT_RESERVE = 15960.0 / 12.0


def _nets(inp):
    """Monthly net incomes (payor, recipient). Production (hooks None): TY2026 federal tax + FICA, no state tax
    (Wyoming has none); payor files single, recipient head of household claiming the children under 17, with the
    nonrefundable child tax credit only (a refundable credit is not a tax paid; CSMP-11 p.5 lists non-negative
    deductions). When inp.payor_net_monthly / recip_net_monthly are given they replace this computation."""
    kids17 = sum(1 for a in inp.ages if a < 17)
    p = inp.payor_net_monthly if inp.payor_net_monthly is not None else r2.net_monthly(inp.payor_annual, TAX_YEAR)
    r = inp.recip_net_monthly if inp.recip_net_monthly is not None else r2.net_monthly(
        inp.recip_annual, TAX_YEAR, "hoh", kids17)
    # Round 4 (2026-11-29), W.S. 20-2-303 / CSMP-11 p.5: the premium paid for the CHILDREN's health insurance is
    # deducted from the paying parent's net income. Engine convention: the Inputs premiums are the children's cost.
    p -= inp.payor_premium_wk * 52.0 / 12.0
    r -= inp.recip_premium_wk * 52.0 / 12.0
    return p, r


def _basic(combined, n):
    header, rows = tab.load("wy.csv")
    k = min(n, 5)
    tbl = [r for r in rows if int(r[0]) == k]
    if combined < tbl[0][1]:
        return combined * tbl[0][2] / tbl[0][1]
    row = [r for r in tbl if r[1] <= combined][-1]
    return row[2] + row[3] / 100.0 * (combined - row[1])


def monthly(inp):
    n = sum(1 for a in inp.ages if a < 18)
    if n == 0:
        return 0.0
    pnet, rnet = _nets(inp)
    comb = pnet + rnet
    basic = _basic(comb, n)
    pshare, rshare = pnet / comb * basic, rnet / comb * basic
    sp = share(inp)          # payor's share of the year; exactly 0.5 at equal time (engine convention)
    sr = 1.0 - sp
    pn = sp * 365.0
    rn = sr * 365.0
    if min(sp, sr) > 0.25:
        pobl = pshare * 1.5 * sr
        robl = rshare * 1.5 * sp
        diff = pobl - robl
        obligor_net = pnet if diff >= 0 else rnet
        cap = max(obligor_net - SELF_SUPPORT_RESERVE, 0.0)
        return (1 if diff >= 0 else -1) * min(abs(diff), cap)
    if pn < rn:
        return min(pshare, max(pnet - SELF_SUPPORT_RESERVE, 0.0))
    return -min(rshare, max(rnet - SELF_SUPPORT_RESERVE, 0.0))
