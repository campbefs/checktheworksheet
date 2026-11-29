"""Montana: Melson-style formula, ARM 37.62.101-148 and CSSD worksheets WS-A to WS-E, tables CS 404.2 (effective
February 1, 2026). Added 2026-11-28 (engine batch 3). Base support only.

Rules (annual dollars, then / 12):
  * Line 3 income after deductions = gross less federal tax, state tax, FICA (ARM 37.62.110(1)(d)-(e): single, one exemption).
  * Line 4 personal allowance $20,748 (CS 404.2 Table 1); Line 5 = Line 3 - Line 4, floored at 0; Line 6 = 12% of
    Line 3 when Line 5 > 0 (otherwise the WS-C minimum table); Line 7 = higher of 5 and 6; Line 9 = parental share.
  * Line 11 primary allowance: Table 2 ($6,224 / $10,374 / $14,523 / $16,598 / $18,673 / $20,748 for 1-6 children);
    Line 12 supplements: child care cost (12a) and children's health premium (12b), divided by the Line 9 shares and
    credited to the parent who paid them (Lines 15, 23).
  * SOLA (ARM 37.62.128): Line 16 = lower of Line 15 and Line 5; income available for SOLA = Line 5 - Line 16 x factor
    .14/.21/.27/.31/.35/.39 for 1-6 children; Line 22 = higher of (Line 16 + SOLA) and Line 6; Line 24 = 22 - 23.
  * ARM 37.62.134(2): if all children live primarily with one parent and spend 110 days or fewer with the other, the
    transfer is the other parent's Line 24 / 12. Otherwise WS-B per child: each parent's per-child obligation is reduced
    by a credit of 0.0069 x (days - 110) of the obligation for the days over 110 the child spends with that parent
    (each parent's obligation), the lower is subtracted from the higher per child, and the monthly amounts are summed.
    A parent with 110 days or fewer has no credit. Monthly amounts are not rounded to whole dollars (ARM rounds each child).
  * Health premium: the fixture's weekly premiums are read as premiums paid for the children (Line 12b).
  * Round 2 (2026-11-28). The first version took both parents single with one exemption and real capped FICA, and
    dropped Line 1f and the child tax credit. CSSD policy 404.1 (data/source/fifty-state/Montana/
    Montana_CSSD_policy404-1_guidelines.pdf, pp.14, 18-19) directs, with no tax return: Line 1f = the federal EITC,
    counted as INCOME; Line 2e = withholding-table federal tax LESS the child tax credit, no floor at zero; Line 2g =
    Social Security + Medicare estimated at 7.65% of wages. The parent the children live with claims them (head of
    household, EITC, CTC). `_after_deductions` now does this. The Inputs premiums stay on Line 12b (children's
    premium, engine convention).
  * What the old record (repaired-rows-2026-09-04.json, Montana) did: read the $43 / $33 as the parents' own premiums
    (deducted, not on Line 12b), credited the recipient's EITC/CTC, and states her Line 7 as $17,146 (Line 3 =
    17,146 + 20,748 = 37,894). Run through Lines 4-27 and WS-B with that Line 3 and a payor Line 3 of $137,430, this
    module gives 1,461.04 / 3,073.41 (fixture 1,461.00 / 3,073.50): the worksheet lines are transcribed correctly and
    the old figures are a different (own-premium) reading. The same payor Line 3 fits both scenarios. This module's
    own Line 3 with premiums off is 1,469.61 / 3,079.22 ($8.6 / $5.7 above): the rest is the record's Montana EITC
    (MCA 15-30-2318, not modelled) and its own tax approximations.
  * Equal time is 182.5 days each (ARM 37.62.124(3): disputed days are "totaled and divided equally"), engine
    convention; the record split 182 / 183, which moves WS-B by about $13 a month.
  * Test hook: payor_net_monthly / recip_net_monthly, when set, are taken as Line 3 / 12.
  * Montana income tax is an OUTSIDE constant (not in the record): 4.7% to $21,100 and 5.9% above on taxable income
    after $5,540 standard deduction and a $3,070 exemption. Federal tax and FICA from model/net_position.py.
"""
import os
import sys

from . import is_equal, share as time_share

STATE = "Montana"
SOURCES = [
    "data/source/fifty-state/Montana/Montana_GuidelinesARM_current_2026-09-23.pdf (ARM 37.62.110, .114, .116, .118, .121, .123, .124, .126, .128, .134)",
    "data/source/fifty-state/Montana/Montana_CSSD_policy404-2_tables.pdf (Table 1 personal allowance $20,748; Table 2 primary allowance)",
    "data/source/fifty-state/Montana/Montana_worksheets_and_instructions.pdf (WS-A lines 1-27, WS-B parts 1-2 credit factor 0.0069 over 110 days, WS-C, WS-E SOLA factors)",
]
CAP_NOTE = "No income cap: the formula has no schedule, so any income is computed directly."
PERSONAL = 20_748.0
_TABLE2 = {1: 6_224.0, 2: 10_374.0, 3: 14_523.0, 4: 16_598.0, 5: 18_673.0, 6: 20_748.0}
_SOLA = {1: .14, 2: .21, 3: .27, 4: .31, 5: .35, 6: .39}
_MIN = [(.25, 0.0), (.31, .01), (.38, .02), (.45, .03), (.52, .04), (.59, .05), (.66, .06), (.73, .07),
        (.80, .08), (.87, .09), (.94, .10), (1.0, .11)]
MT_STD, MT_EXEMPT, MT_B1, MT_R1, MT_R2 = 5_540.0, 3_070.0, 21_100.0, .047, .059   # outside constants

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from model import net_position as _np  # noqa: E402


# Round 3 (2026-11-29): CS 404.1 line 2f directs the STATE WITHHOLDING TABLE, not a computed return. Montana's 2026
# wage-withholding table (Dept. of Revenue "2026 withholding updates", December 8, 2025, HB 337; formula reproduced in
# data/fifty-state/official-calc/mt-withholding-2026.txt): 0% to the federal standard deduction for the filing status,
# 4.7% through the next $47,500 (single) / $71,250 (head of household), 5.65% above. The old constants above
# (5,540 / 3,070 / 5.9%) were the 2025 return rules and are kept only for reference.
_MT_WH = {"single": (16_100.0, 47_500.0, .047, .0565), "hoh": (24_150.0, 71_250.0, .047, .0565)}


def mt_withholding(gross, status):
    zero, band, r1, r2 = _MT_WH[status]
    return r1 * min(max(gross - zero, 0.0), band) + r2 * max(gross - zero - band, 0.0)


def _after_deductions(gross, custodial=False, kids=0, kids_u17=0):
    """Line 3 (annual) from Lines 1a/1f and 2e-2g as CS 404.1 directs when no tax return is available.
    2e: federal tax less the child tax credit, NO floor at zero (CS 404.1 steps 4a-4c); 1f: federal EITC is INCOME
    (CS 404.1, Line 1f); 2g: Social Security + Medicare estimated at 7.65% of wages (CS 404.1, Line 2g).
    The parent the children live with primarily (the custodial parent) is taken to claim them: head of household,
    EITC and CTC; the other parent is single with none. State tax: outside constants, see docstring."""
    P = _np.TAX_PARAMS
    st = mt_withholding(gross, "hoh" if (custodial and kids) else "single")
    fica = 0.0765 * gross
    if not custodial or kids == 0:
        return gross - _np.federal_tax(gross, "single", P) - fica - st
    eitc = _np._federal_eitc(gross, kids, P)
    ctc = _np.refundable_credits(gross, kids_u17, "hoh", P) - _np._federal_eitc(gross, kids_u17, P) if kids_u17 else 0.0
    return gross + eitc - (_np.federal_tax(gross, "hoh", P) - ctc) - fica - st


def _min_contrib(l3):
    ir = l3 / PERSONAL
    for upper, mult in _MIN:
        if ir <= upper:
            return mult * l3
    return 0.12 * l3


def _parent(l3):
    l5 = max(0.0, l3 - PERSONAL)
    l6 = 0.12 * l3 if l5 > 0 else _min_contrib(l3)
    return l5, l6, max(l5, l6)


def monthly(inp):
    kids = min(max(sum(1 for a in inp.ages if a < 18), 1), 6)
    k_all = sum(1 for a in inp.ages if a < 18)
    k17 = sum(1 for a in inp.ages if a < 17)
    payor_cust = inp.payor_overnights > 182.5 and not is_equal(inp)
    l3p = (inp.payor_net_monthly * 12 if inp.payor_net_monthly is not None   # test hook: Line 3 given directly
           else _after_deductions(inp.payor_annual, payor_cust, k_all, k17))
    l3r = (inp.recip_net_monthly * 12 if inp.recip_net_monthly is not None
           else _after_deductions(inp.recip_annual, not payor_cust, k_all, k17))
    l5p, l6p, l7p = _parent(l3p)
    l5r, l6r, l7r = _parent(l3r)
    l9p = l7p / (l7p + l7r)
    l9r = 1 - l9p
    l11 = _TABLE2[kids]
    cc = inp.childcare_wk * 52                       # paid by the recipient
    hp, hr = inp.payor_premium_wk * 52, inp.recip_premium_wk * 52
    l12 = cc + hp + hr
    l13 = l11 + l12
    out = {}
    for who, l5, l6, l9, paid in (("p", l5p, l6p, l9p, hp), ("r", l5r, l6r, l9r, hr + cc)):
        if l6 > l5:                                   # line 14: minimum contribution applies
            l20, l21 = 0.0, l6
        else:
            l15 = l13 * l9
            l16 = min(l15, l5)
            l17 = l5 - l16
            l20 = l17 * _SOLA[kids]
            l21 = l16 + l20
        l22 = max(l21, l6)
        out[who] = (l22, l20, paid)
    l22p, l20p, paid_p = out["p"]
    l22r, l20r, paid_r = out["r"]
    d_p = 365.0 * time_share(inp)         # equal time = 182.5 days each (engine convention)
    d_r = 365.0 - d_p
    if d_r > 110 and d_p <= 110:
        return float(max(0.0, (l22p - paid_p) / 12))
    if d_p > 110 and d_r <= 110:
        return float(max(0.0, -(l22r - paid_r) / 12)) if l22r - paid_r < 0 else 0.0
    # WS-B: per child (children are identical here)
    share = 1.0 / kids
    total = 0.0
    for _ in range(kids):
        # Part 1: per-child obligation = (line 22 - line 20) x share + line 20 / kids - credit for expenses paid / kids
        ob_p = (l22p - l20p) * share + l20p / kids - paid_p / kids
        ob_r = (l22r - l20r) * share + l20r / kids - paid_r / kids
        # Part 2: credit factor 0.0069 per day over 110, applied to each parent's own obligation
        cp = 0.0069 * (d_p - 110) * ob_p
        cr = 0.0069 * (d_r - 110) * ob_r
        a_p, a_r = ob_p - cp, ob_r - cr
        diff = a_p - a_r
        if diff >= 0:
            total += min(diff, ob_p)
        else:
            total -= min(-diff, ob_r)
    return float(max(0.0, total / 12))
