"""Mississippi: percentage of the obligor's adjusted gross income (NET of mandatory deductions), Miss. Code
43-19-101, and the equal-time offset in 93-5-24(2)(c) as amended by HB 1662 (effective July 1, 2026).
Added 2026-11-28 (engine batch 3). Base support only.

Rules:
  * monthly award = 14% / 20% / 22% / 24% / 26% (1 / 2 / 3 / 4 / 5+ children) x monthly adjusted gross income, where
    adjusted gross = gross less federal, state and local income tax and Social Security (43-19-101(3)(b)).
  * equally shared joint custody (93-5-24(2)(c)): compute the award for each parent as if each were the obligor,
    the parent with the higher adjusted gross income pays the difference. Any other schedule: the payor pays his award.
  * above $100,000 or below $10,000 adjusted gross the court makes a finding; the percentage still applies here.
  * health insurance (43-19-101(6)) is a court finding, not a formula, so premiums do not enter.
MISMATCH (S1 and S2): the verified record's net income used generic effective tax rates (payor 30.4% of gross), not
Mississippi's. This module computes federal tax and FICA from model/net_position.py (TY2026) and Mississippi income
tax from the Mississippi DOR's own 2026 withholding formula and Form 89-350 (see _ms_tax_r3). With those the payor's net
is higher than the fixture's and the order is higher. No tuning. Round 3 (2026-11-29): MDHS's online calculator is
password-protected (www.mdhs.ms.gov/?p=23310, "Protected: Child Support Calculator"), so the route is the statute's
formula with the DOR's published tax rules; see docs/plans/engine-round3-r3c-2026-11-29.md.

CHILD CARE (childcare_wk, round 3): 43-19-101 contains no child-care line. The only mention is 43-19-103(i), a criterion
for overcoming the presumption: "Payment by the obligee of child care expenses in order that the obligee may seek or
retain employment, or because of the disability of the obligee." The statute gives no add-on, no allocation and no
amount; the court may find the guideline "unjust or inappropriate" on that ground (43-19-101(2)). The presumptive amount
therefore EXCLUDES child care, and this module deliberately ignores inp.childcare_wk (output unchanged at any value).
The 2022 Quadrennial Review (data/source/.../Mississippi_Quadrennial_Review_2022.pdf, n.5) likewise groups Mississippi
with states whose guideline has "no adjustments for childcare expenses and the out-of-pocket cost for the child's
healthcare". Medicare is deducted along with Social Security (FICA) -- 43-19-101(3)(b)(ii) says only "Social security
contributions", so deducting Medicare (about $54 a month of order at the payor) is a reading, not a settled rule.
"""
import os
import sys

STATE = "Mississippi"
SOURCES = [
    "data/source/fifty-state/Mississippi/Mississippi_MDHS_guidelines.pdf (43-19-101(1) percentages, (3) adjusted gross income, (4) $100,000 finding)",
    "data/extracted/Mississippi-HB1662-93-5-24-2c-2026-09-25.txt (93-5-24(2)(c) equal-time offset)",
]
CAP_NOTE = ("Above $100,000 adjusted gross income the court must find the guideline reasonable (43-19-101(4)); "
            "the percentage is applied without a ceiling.")
MS_ZERO_BRACKET, MS_RATE, MS_STD, MS_EXEMPT = 10_000.0, 0.04, 2_300.0, 6_000.0   # outside constants, see docstring

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from . import is_equal  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

_PCT = {1: .14, 2: .20, 3: .22, 4: .24}


TAX_YEAR = 2026   # HB 1662 and the 4% rate are 2026 law


def _agi_monthly(gross, recipient=False, kids=0, kids17=0, net_monthly=None):
    """43-19-101(3)(b): gross less federal and state income tax and Social Security (and Medicare). Production:
    TY2026 federal tax (payor single, recipient head of household with the nonrefundable child tax credit),
    FICA, and Mississippi tax (r2.ms_tax). The test hook replaces all three."""
    if net_monthly is not None:
        return net_monthly
    hoh = recipient and kids
    status = "hoh" if hoh else "single"
    st = _ms_tax_r3(gross, bool(hoh), kids if hoh else 0)
    return r2.net_monthly(gross, TAX_YEAR, status, kids17 if hoh else 0, st)


def _ms_tax_r3(gross, head_of_family, dependents):
    """Mississippi TY2026 income tax per the Mississippi DOR's own published withholding formula and Form 89-350
    (data/fifty-state/official-calc/ms-2026-11-29-dor-withholding-sources.txt). Added in round 3 (2026-11-29) because
    _tax_r2.ms_tax used the MARRIED standard deduction ($4,600) for head of family and counted the dependent who
    qualifies the head of family twice. DOR 'Computer Payroll Accounting - For Periods In 2026' (rev. 8/13/25):
    standard deduction Single $2,300, Head of Family $3,400, Married $4,600; taxable income = annual pay - (exemption +
    standard deduction); tax = 4.0% of taxable income above $10,000. Form 89-350: personal exemption Single $6,000,
    Head of family $9,500, and $1,500 for each dependent EXCLUDING the one who qualifies the taxpayer as head of
    family."""
    if head_of_family:
        std, ex = 3_400.0, 9_500.0 + 1_500.0 * max(dependents - 1, 0)
    else:
        std, ex = 2_300.0, 6_000.0
    return 0.04 * max(0.0, gross - std - ex - MS_ZERO_BRACKET)


def monthly(inp):
    # inp.childcare_wk is intentionally unused: see the CHILD CARE paragraph in the module docstring (43-19-103(i)).
    kids = sum(1 for a in inp.ages if a < 18)
    k17 = sum(1 for a in inp.ages if a < 17)
    pct = _PCT.get(kids, .26) if kids >= 1 else .14
    p = pct * _agi_monthly(inp.payor_annual, False, 0, 0, inp.payor_net_monthly)
    if is_equal(inp):             # equally shared parenting time (93-5-24(2)(c))
        r = pct * _agi_monthly(inp.recip_annual, True, kids, k17, inp.recip_net_monthly)
        diff = p - r              # the higher-income parent pays the difference
        return float(max(0.0, diff))
    return float(p)
