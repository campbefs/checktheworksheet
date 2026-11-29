"""Florida: income shares on combined NET income, Fla. Stat. 61.30 (2026 Florida Statutes). Added 2026-11-28
(batch 1).

Rules used (data/source/fifty-state/Florida/FL-Stat-61.30-leg.state.fl.us-2026-09-05.txt, subsection numbers):
  * (3): net income = gross less federal tax "adjusted for actual filing status and allowable dependents",
    FICA, and health insurance payments "excluding payments for coverage of the minor child".
  * (5)-(6): schedule on combined monthly net income (data/state-tables/fl.csv); (6)(b) above $10,000 add
    5.0/7.5/9.5/11.0/12.0/12.5 percent of the excess for 1-6 children.
  * (7)-(8): child care and the child's health-insurance cost are added to the basic obligation; amounts a
    parent prepaid are deducted from that parent's share.
  * (9)-(10): each parent's share = net income share.
  * (11)(b): when each parent has at least 20% of overnights ("substantial amount of time"): obligation without
    child care/health x 1.5, each parent's amount x the OTHER parent's overnight %, the difference is the
    transfer, adjusted by the net child care/health amounts.

Tax conventions (not in the statute): payor files single; the recipient files head of household, standard
deduction, TY2026 constants from model/net_position.py; no refundable credits (CTC/EITC are not income tax
"deductions"; including them lowers the order by about $240 a month, so the choice matters); no state tax in
Florida.
Each parent's own premium is deducted from net income (3)(e) and is NOT a child-coverage add-on, so it adds $0
under (8) (verified-record reading).
Schedule between $50 rows: the row at or below the combined net income (the statute prints a $50 grid and
gives no interpolation rule). Below $800: the $800 row is used (the (6)(a) low-income rule needs the federal
poverty line, which is not in the statute text).

MISMATCH: $21 at s1 (1713.89 vs 1735.21) and $7 at s2 (2505.62 vs 2512.99). The statute's schedule and shared
formula are applied as printed; the gap is in net income. Solving the record's two outputs for the formula
inputs implies a combined net near $13,780 a month (payor share about 86.5%) against $14,378 here; the
record's tax steps are not preserved, so the difference could not be traced to a statutory rule.
"""
import os
import sys

from . import _b1, share

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

STATE = "Florida"
SOURCES = [
    "data/source/fifty-state/Florida/FL-Stat-61.30-leg.state.fl.us-2026-09-05.txt: 61.30(3), (5)-(10), (11)(b); schedule in data/state-tables/fl.csv",
]
CAP_NOTE = ("61.30(6)(b): above $10,000 combined monthly net income the schedule amount at $10,000 plus a "
            "percentage of the excess; applied here with no ceiling.")

_head, _ROWS = _b1.load_csv("fl")
_EXCESS = {1: .05, 2: .075, 3: .095, 4: .11, 5: .12, 6: .125}


def _basic(comb, kids):
    k = min(max(kids, 1), 6)
    if comb > 10_000:
        return _ROWS[-1][k] + (comb - 10_000) * _EXCESS[k]
    row = _ROWS[0]
    for r in _ROWS:
        if r[0] <= comb:
            row = r
    return row[k]


def _nets(inp, kids):
    """Monthly net income of each parent, 61.30(3): gross less federal income tax "adjusted for actual filing
    status and allowable dependents" and FICA. Production (hooks None): TY2026 (the 2026 statutes), payor single,
    recipient head of household claiming the children under 17, nonrefundable child tax credit only (a refundable
    credit is not tax paid); no state tax in Florida. The hooks inp.payor_net_monthly / recip_net_monthly, when
    given, replace this (they are net of tax and FICA, before any premium)."""
    k17 = sum(1 for a in inp.ages if a < 17)
    p = inp.payor_net_monthly if inp.payor_net_monthly is not None else r2.net_monthly(inp.payor_annual, 2026)
    r = inp.recip_net_monthly if inp.recip_net_monthly is not None else r2.net_monthly(
        inp.recip_annual, 2026, "hoh", k17)
    return p, r


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    p_net, r_net = _nets(inp, kids)
    comb = p_net + r_net
    ps = p_net / comb
    basic = _basic(comb, kids)
    cc = _b1.wk_to_mo(inp.childcare_wk)
    # Premiums (engine convention): the cost of the CHILDREN's coverage each parent pays. 61.30(8) adds the total to
    # the obligation, each parent bears his income share, and each is credited what he paid.
    prem_p = _b1.wk_to_mo(inp.payor_premium_wk)
    prem_r = _b1.wk_to_mo(inp.recip_premium_wk)
    prem_adj = ps * (prem_p + prem_r) - prem_p          # payor's share of the total less what the payor paid
    p_share_time = share(inp)
    r_share_time = 1 - p_share_time
    if p_share_time >= 0.20 and r_share_time >= 0.20:
        big = basic * 1.5
        transfer = ps * big * r_share_time - (1 - ps) * big * p_share_time
        order = transfer + ps * cc + prem_adj
    else:
        order = ps * (basic + cc) + prem_adj
    return max(order, 0.0)
