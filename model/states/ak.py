"""Alaska: percentage of the obligor's adjusted (net) annual income, Civil Rule 90.3 (current as of Oct. 16, 2023).
Added 2026-11-28 (batch 1).

Rules used (Alaska_Rule90.3_child_support_awards.pdf):
  * (a)(1): adjusted annual income = total income less mandatory deductions (federal/state/local income tax,
    Social Security, Medicare), less work-related child care for the subject children (E), less the parent's own
    health premium for the parent only, capped at 10% of total income (F). No Alaska income tax.
  * (a)(2): 20% / 27% / 33% for 1 / 2 / 3 children, plus 3% for each additional child.
  * (a)(5): a parent whose total income is $30,000 or less gets adjusted income = lesser of the deduction-based
    figure and total income less $7,500.
  * (c)(2): paragraph (a) does not apply above $138,000 of adjusted annual income; this module caps at $138,000
    (the court may add more; see CAP_NOTE). (c)(3): $50 a month minimum.
  * (b)(1) and (f): shared custody = child resides with the parent at least 30% and no more than 70% of the year.
    Each parent's (a) amount, with the income limit and minimum applied, is multiplied by the OTHER parent's share
    of the time; the parent with the larger figure is the obligor and owes the difference times 1.5, capped at the
    plain (a) primary-custody amount. Primary custody (a) applies when the payor has under 30% of the year.

Tax conventions (not in the Rule): federal income tax as a single filer taking the standard deduction, plus FICA,
both TY2026 constants from model/net_position.py, no credits. The payor is far above the $138,000 cap under any
filing convention, and the recipient is bound by the (a)(5) $7,500 floor under any convention, so the fixture does
not depend on these choices.

Overnights: payor share = payor_overnights/365, recipient share = 1 - that.

ROUND 3 (2026-11-29): the old record's $2,367.95 / $3,462.96 are replaced (notes file engine-fixture-notes-round3-r3a.json).
The CSSD online calculator could not be reached, so the module was checked against the court's own forms DR-305 and
DR-306 line by line (data/fifty-state/official-calc/ak-worksheet-2026-11-29.txt): $2,389.61 and $3,484.54. The result
does not depend on the tax convention (payor capped at $138,000, recipient at the (a)(5) floor of $22,140). The
record's figures imply a payor adjusted income near $137,482, which the form does not allow. No code change.
"""
import os
import sys

from . import _b1, share

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

STATE = "Alaska"
SOURCES = [
    "data/source/fifty-state/Alaska/Alaska_Rule90.3_child_support_awards.pdf: Rule 90.3(a)(1), (a)(2), (a)(5), (b)(1), (c)(2), (c)(3), (f)(1)-(2)",
]
CAP_NOTE = ("Rule 90.3(c)(2): above $138,000 of adjusted income the court may award more only if just and "
            "proper; this module stops at $138,000.")

LIMIT = 138_000.0
MIN_ANNUAL = 600.0


def _pct(kids):
    kids = max(kids, 1)
    if kids <= 3:
        return {1: 0.20, 2: 0.27, 3: 0.33}[kids]
    return 0.33 + 0.03 * (kids - 3)


def _adjusted(total, childcare_annual, tax_annual):
    """Rule 90.3(a)(1): total income less mandatory deductions (federal income tax, Social Security, Medicare; no
    Alaska income tax) and work-related child care. The health premium deduction in (a)(1) is for the parent's own
    coverage only; the engine's premiums are the cost of the CHILDREN's coverage, which is not deducted here."""
    adj = total - tax_annual - childcare_annual
    if total <= 30_000:
        adj = min(adj, total - 7_500)
    return max(adj, 0.0)


TAX_YEAR = 2026


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    k17 = sum(1 for a in inp.ages if a < 17)
    pct = _pct(kids)
    cc_annual = inp.childcare_wk * 52  # paid by the recipient
    # Taxes: real TY2026 federal tax (payor single; recipient head of household, nonrefundable child tax credit) and
    # FICA, unless the test hooks give the monthly net, in which case deductions = total - 12 x net.
    p_tax = (inp.payor_annual - 12 * inp.payor_net_monthly if inp.payor_net_monthly is not None
             else r2.fed_tax(inp.payor_annual, TAX_YEAR) + r2.fica(inp.payor_annual, TAX_YEAR))
    r_tax = (inp.recip_annual - 12 * inp.recip_net_monthly if inp.recip_net_monthly is not None
             else r2.fed_tax(inp.recip_annual, TAX_YEAR, "hoh", k17) + r2.fica(inp.recip_annual, TAX_YEAR))
    p_adj = _adjusted(inp.payor_annual, 0.0, p_tax)
    r_adj = _adjusted(inp.recip_annual, cc_annual, r_tax)
    p_amt = max(min(p_adj, LIMIT) * pct, MIN_ANNUAL)
    r_amt = max(min(r_adj, LIMIT) * pct, MIN_ANNUAL)
    p_time = share(inp)
    r_time = 1.0 - p_time
    # Rule 90.3(d)(1)(B)-(C) (round 4, 2026-11-29): the children's insurance cost is allocated equally between the
    # parents; the obligor's award is DECREASED by the obligee's half of what the obligor pays and INCREASED by the
    # obligor's half of what the obligee pays. Engine convention: the Inputs premiums are the children's coverage cost.
    hins = (0.5 * inp.recip_premium_wk - 0.5 * inp.payor_premium_wk) * 52.0 / 12.0   # monthly change to the award
    if p_time < 0.30:
        base = p_amt / 12.0
        return max(base + hins, 0.0) if base > 0 else base
    # shared custody (30%-70%): each parent's figure times the other parent's time
    p_fig = p_amt * r_time
    r_fig = r_amt * p_time
    if p_fig <= r_fig:
        return 0.0
    annual = min((p_fig - r_fig) * 1.5, p_amt)
    return max(annual / 12.0 + hins, 0.0)
