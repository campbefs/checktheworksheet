"""Pennsylvania: income shares on combined NET monthly income, 40% overnight gate with a 30-point offset.
Added 2026-11-28 (batch 4).

ROUND 3 (2026-11-29): settled on the official PA DHS Child Support Estimator (data/fifty-state/official-calc/pa-*-2026-11-29.*).
It returns payor net $11,957.72 (module: $11,957.73), basic obligation $3,590.00 at combined net $14,117.18 (module:
the same), premium line $92.61, total $3,133.34 at S2. The estimator has no overnights field, so S1 is its lines 5-8
carried through Part II of the rule's worksheet by hand: $2,415.34. The old record's $2,378.42 / $3,086.76 are
replaced (engine-fixture-notes-round3-r3a.json). Remaining difference: the estimator takes no child tax credit for the
recipient (federal tax $45.75 a month on $29,640 head of household), so on its own nets the module matches within
$0.13, and on the module's real taxes it is $3.84 below the estimator at S2. No code change.

Rules, from the state's text (Pa.R.Civ.P. 1910.16-2, -3, -4 as amended Aug. 11, 2025; Venohr 2024 report App. B):
  * 1910.16-2(c): net income = gross less federal, state and local income taxes, FICA, non-voluntary retirement,
    union dues. Hypothetical here: federal tax (TY2026, standard deduction, single), Pennsylvania flat 3.07% of
    gross, employee FICA incl. Additional Medicare Tax. NO local earned-income tax: the fixture gives none (the
    verified record's payor figure has none); this is the main uncertainty.
  * Schedule (Appendix B): combined net monthly income $1,300..$30,000 in $50 rows, 1-6 children; between rows
    linear interpolation is NOT stated, the lower row is used; above $30,000 the closing formula (top row plus
    4.0/4.0/4.7/5.3/5.8/6.3 percent of the excess). More than six children: 1910.16-4(b). Below $1,300 the first
    row is used (the schedule begins there).
  * 1910.16-4 Part I: obligor share = obligor net / combined net x basic.
  * Part II / (c): at 40% or more of the overnights with the obligor, obligor's share is reduced by (overnight % - 30)
    points (line 9). (c)(2): at exactly equal time, if that leaves the obligee with the larger share of combined
    income, adjust so the households are equalized. (c)(3): no reduction when the obligee's income is 10% or less of
    combined income.
  * Part III: obligor's share of child care (1910.16-6(a)) added; health premiums only when for the children
    (1910.16-6(b)); the fixture's premiums are the parents' own, so none enter.
  * Not implemented: the low-income SSR 'shaded area' test (payor net alone in the shaded cells), Part IV spousal
    support, multiple-family rule 1910.16-7. None applies at the fixture.
"""
import os
import sys

from . import _b4util as u
from . import is_equal, share as _share

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

STATE = "Pennsylvania"
SOURCES = [
    "data/source/fifty-state/Pennsylvania/Pennsylvania_guidelines_amended_rule1910.16_2026.pdf: 1910.16-2(c),(e); 1910.16-4 Part I-II, (c)(1)-(3)",
    "data/source/fifty-state/Pennsylvania/Pennsylvania_guidelines_review_Venohr_2024.pdf Appendix B (updated schedule to $30,000 net); DRPRC Adoption Report 2025",
    "data/state-tables/pa.csv",
]
CAP_NOTE = ("Combined net monthly income above $30,000: schedule plus the Appendix B percentage of the excess "
            "(Melzer discretion beyond that); module applies the formula.")

PA_TAX = 0.0307
_T = u.read_csv("pa.csv")
_ADD = [(3749, .040), (4981, .040), (5803, .047), (6482, .053), (7130, .058), (7750, .063)]


TAX_YEAR = 2026


def net_monthly(gross, recipient=False, kids17=0, override=None):
    """1910.16-2(c): gross less federal, state and local income tax and FICA. Production: TY2026 federal tax (payor
    single, recipient head of household claiming the children, nonrefundable child tax credit only), FICA,
    Pennsylvania 3.07% of gross (r2.pa_tax); no local earned-income tax (no municipality is given; the rule counts
    one where it applies). The test hook replaces all of it."""
    if override is not None:
        return override
    hoh = recipient and kids17
    return r2.net_monthly(gross, TAX_YEAR, "hoh" if hoh else "single", kids17 if hoh else 0, r2.pa_tax(gross))


def basic(combined, n):
    n = min(max(n, 1), 6)
    if combined >= 30000:
        base, pct = _ADD[n - 1]
        return base + pct * (combined - 30000)
    if combined < 1300:
        return _T[0][n]
    # QA tier (2026-11-29): the official DHS estimator uses the NEAREST $50 row (pair A: combined net $13,233.83 gave
    # the $13,250 row, $3,459; the $13,200 row is $3,451), not the row below. The rule text is silent on rounding.
    return _T[min(int((combined - 1300 + 25) // 50), len(_T) - 1)][n]


def monthly(inp):
    n = u.n_children(inp)
    k17 = sum(1 for a in inp.ages if a < 17)
    po = net_monthly(inp.payor_annual, False, 0, inp.payor_net_monthly)
    ro = net_monthly(inp.recip_annual, True, k17, inp.recip_net_monthly)
    comb = po + ro
    b = basic(comb, n)
    ps = po / comb
    cc = u.mo(inp.childcare_wk)
    t = _share(inp)                     # payor's fraction of the overnights, exactly 0.5 at equal time
    obl_share = ps
    if t >= 0.40 and ro / comb > 0.10:
        obl_share = ps - (t - 0.30)
        if is_equal(inp):
            # (c)(2): equalise combined income if the formula leaves the obligee with more than half
            payment = obl_share * b
            if ro + payment > comb / 2:
                obl_share = (po - comb / 2) / b if b else 0.0
    obl = obl_share * b
    # 1910.16-6(b): premiums are the cost of the children's coverage (engine convention); the total is shared by
    # net income, each parent credited what he paid.
    prem_p, prem_r = u.mo(inp.payor_premium_wk), u.mo(inp.recip_premium_wk)
    return obl + ps * cc + ps * (prem_p + prem_r) - prem_p
