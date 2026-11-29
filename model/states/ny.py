"""New York: Child Support Standards Act (DRL s 240(1-b), FCA s 413). Percentage of combined parental income
after FICA, applied up to the statutory cap, prorated by income. Added 2026-11-28 (batch 4).

Rules, all from the state's text:
  * Income = gross less FICA actually paid (DRL 240(1-b)(b)(5)(vii)(H)); NYC/Yonkers tax not applicable.
    FICA includes the 0.9% Additional Medicare Tax (computed from net_position TY2026 parameters; the
    verified 4067.61 is reproduced only with it).
  * Percentages 17/25/29/31/35 for 1/2/3/4/5+ children (240(1-b)(b)(3)); applied to combined parental income
    up to $193,000 (CSSA chart LDSS-4515, 3/1/2026), prorated by each parent's share (c)(2).
  * Above the cap: the court MAY apply the percentage and/or the (f) factors (c)(3); the verified record
    stops at the cap (CAP_NOTE).
  * Low income (d): if the payor's share would leave his income below poverty ($15,960) the order is $25/mo
    ($300/yr); between poverty and the self-support reserve ($21,546) it is the greater of $50/mo ($600/yr)
    or income minus the reserve (chart worksheet lines 3-7).
  * Shared custody: the statute has no overnight threshold or formula. At equal time the higher-income parent
    is treated as the noncustodial parent (Baraby v. Baraby, applied by the verified record: s1 = s2). If the
    payor has more than half the nights he is the custodial parent and owes nothing; returns the negative of
    the other parent's pro rata share so that the sign is meaningful.
  * Child care (c)(4): recipient's reasonable work-related child care is prorated by income and added.
  * Health insurance, DRL 240(1-b)(c)(5)(ii) (FCA 413(1)(c)(5)(ii)): "the cost of providing health insurance
    benefits shall be prorated between the parties in the same proportion as each parent's income is to the
    combined parental income. If the custodial parent is ordered to provide such benefits, the non-custodial
    parent's pro rata share of such costs shall be added to the basic support obligation. If the non-custodial
    parent is ordered to provide such benefits, the custodial parent's pro rata share of such costs shall be
    deducted from the basic support obligation." Engine convention (2026-11-29): each parent's premium is the
    cost of the children's coverage that parent provides, entered as given. Applied per provider: the
    recipient (custodial) provides -> + payor share x recipient premium; the payor provides -> - recipient share
    x payor premium. Net = ps x (total premiums) - payor premium. Proration uses actual parental incomes (gross
    less FICA), NOT the capped income, so the add-on sits outside the $193,000 cap: the cap limits only the
    percentage-of-income basic obligation; (c)(5) adjusts the basic obligation after it is computed.
    (c)(1)(ii) reasonable-cost test (5% of combined parental gross) is met: $3,952 < $11,532.
"""
from . import _b4util as u

STATE = "New York"
SOURCES = [
    "data/source/fifty-state/New_York/New_York_DRL_240_1-b_statute_2026-08-25.html (DRL 240(1-b)(b)(3),(5),(6); (c)(2)-(5); (d); (f))",
    "data/source/fifty-state/New_York/New_York_CSSA_Chart_2026-03-01.pdf p.1,22 ($193,000 cap; poverty $15,960; SSR $21,546)",
]
CAP_NOTE = ("Combined parental income above $193,000: discretionary (DRL 240(1-b)(c)(3)); module applies the "
            "percentage to the first $193,000 only, as the verified record did.")

CAP = 193_000.0
POVERTY = 15_960.0
SSR = 21_546.0
PCT = {1: .17, 2: .25, 3: .29, 4: .31}


def _pct(n):
    return PCT.get(n, .35)


def monthly(inp):
    n = u.n_children(inp)
    p = inp.payor_annual - u.fica(inp.payor_annual)
    r = inp.recip_annual - u.fica(inp.recip_annual)
    comb = p + r
    ps, rs = p / comb, r / comb
    basic = min(comb, CAP) * _pct(n)
    cc = u.mo(inp.childcare_wk) * 12.0  # annual
    pprem = inp.payor_premium_wk * 52.0  # annual cost of the children's coverage each parent provides
    rprem = inp.recip_premium_wk * 52.0
    if inp.payor_overnights > 365 - inp.payor_overnights + 1:  # payor clearly the majority parent
        # payor custodial, recipient non-custodial: custodial provider -> NCP share added; NCP provider -> deducted
        return -(rs * basic + rs * cc + rs * pprem - ps * rprem) / 12.0
    ob = ps * basic
    if p - ob < SSR:
        if p - ob < POVERTY:
            ob = 300.0
        else:
            ob = max(600.0, p - SSR)
    # (c)(5)(ii): recipient (custodial) provides -> add payor's share; payor (non-custodial) provides -> deduct
    # recipient's share. Applied after the low-income floors, which test the basic obligation only.
    return (ob + ps * cc + ps * rprem - rs * pprem) / 12.0
