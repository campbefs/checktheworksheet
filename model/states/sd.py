"""South Dakota: income shares on combined monthly NET income; shared-parenting worksheet at 180+ nights each.

SDCL 25-7-6.2 (schedule; data/state-tables/sd.csv), 25-7-6.3, 25-7-6.9, 25-7-6.18 (data/source/fifty-state/
South_Dakota/) and the DSS worksheets (data/extracted/fifty-state/South_Dakota/South_Dakota_SE481A_worksheet.pdf.txt,
sharedparentingobliwkst.pdf.txt):
  * Net income = gross less federal income tax from the worksheet's own 2026 withholding table (single, one
    allowance, monthly wages; data/state-tables/sd_fit.csv) less Social Security and Medicare at 0.0765, no
    retirement or other deductions. Health premiums are not deducted from income.
  * Health premiums (round 4, 2026-11-29): SE481A line 9 (standard): the noncustodial parent's premium is subtracted
    x the custodial parent's share (9A), the custodial parent's is added x the noncustodial parent's share (9B);
    line 11 = line 8 +/- line 9. Shared worksheet line 12b-16: each parent's premium is in his/her column, total is
    split by share (line 14), each parent's net share = line 14 minus what he/she paid, floored at 0 (line 15), the
    larger pays the difference (line 16), added to line 11 (line 17). Engine convention: the Inputs premiums are the
    children's portion, so each enters in full. 8% reasonable-cost limit (line 10) is met at the verified pair.
  * Standard worksheet (SE481A): each parent's share of net income x the schedule amount for the combined net
    (whole-family amount, columns 1-6 children). If the NCP's obligation using the NCP's net income ALONE falls in
    the emboldened (self-support reserve) part of the schedule, line 8 is the LESSER of that and the share-based
    amount (SDCL 25-7-6.2; worksheet lines 7-8). Combined net above $30,000: top row used (CAP_NOTE).
  * Shared parenting worksheet: used only when the order allows at least 180 nights a year in EACH home (worksheet
    header). Line 6 = schedule x 1.5; line 7 = share x line 6; line 10 = each parent's line 7 x the OTHER parent's
    nights/365 (Column A = 7A x 9B); line 11 = the difference. The nights-based test is the text's; the DSS page
    also makes it discretionary even when met, which this module treats as met (module convention).
  * Child care (only when childcare_wk > 0): SDCL 25-7-6.18 lets the court allocate it; allocated by net-income
    share (shared worksheet lines 12a-16); the recipient is taken to pay it.
Round 2 (2026-11-28), record vs text at 122 nights: the record's $2,623.12 is the standard amount ($2,879.50) less
an SDCL 25-7-6.14 abatement that it capped at a HYPOTHETICAL 25-7-6.27 cross credit computed at 122/243 nights.
6.14 (fetched from sdlegislature.gov/api/Statutes/25-7-6.14.html, 2026-11-28; the local folder holds only its title)
says the court "may, if deemed appropriate" abate 38-66% of the basic obligation for the nights with the obligor,
burden on the obligor, and "No abatement may exceed the child support cross credit allowed under 25-7-6.27".
6.27 allows a cross credit only with a plan giving at least 180 nights in EACH home, so at 122 nights none is
allowed and the cap is $0. The presumptive amount is the standard worksheet amount, which is what this module
returns; an uncapped abatement would give $2,513.77 / $2,379.02 / $2,244.28 (38 / 52 / 66%).
Equal time: the line 10 cross-multiplication uses share(inp) = exactly 0.5 (engine convention), not 183/365 and
182/365; that moves the equal-time figure from the record's $1,788.96 to $1,782.00.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402
from . import share  # noqa: E402

STATE = "South Dakota"
SOURCES = [
    "data/source/fifty-state/South_Dakota/South_Dakota_SDCL_25-7-6.2_schedule.html: schedule, emboldened (self-support reserve) cells -> data/state-tables/sd.csv",
    "data/extracted/fifty-state/South_Dakota/South_Dakota_SE481A_worksheet.pdf.txt: lines 1-11 (standard worksheet), FIT table -> data/state-tables/sd_fit.csv",
    "data/extracted/fifty-state/South_Dakota/sharedparentingobliwkst.pdf.txt: header (180 nights), lines 1-20, Federal Income Tax Table",
    "data/source/fifty-state/South_Dakota/South_Dakota_SDCL_25-7-6.9_above_schedule.html; _6.3_net_income.html; _6.18_childcare.html",
]
CAP_NOTE = ("Combined net income above $30,000/month: SDCL 25-7-6.9 sets 'an appropriate level'; the module uses the "
            "top schedule row. Gross above $30,020/month: the withholding table's last row ($7,431) is used.")
SCHED, FIT = "sd.csv", "sd_fit.csv"


def _net(gross_m):
    r = tab.band(FIT, gross_m)
    return gross_m - (0.0 if r is None else r[2]) - 0.0765 * gross_m


def _row(income):
    return tab.band(SCHED, max(round(income), 0))


def _sched(income, n):
    return _row(income)[1 + min(n, 6)]       # row = low, high, c1..c6, b1..b6


def _bold(income, n):
    return _row(income)[1 + 6 + min(n, 6)] > 0.5


def _standard(ncp_net, comb, share, n):
    line6 = share * _sched(comb, n)
    if _bold(ncp_net, n):
        return min(line6, _sched(ncp_net, n))
    return line6


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pn, rn = _net(inp.payor_annual / 12.0), _net(inp.recip_annual / 12.0)
    comb = pn + rn
    sp, sr = pn / comb, rn / comb
    cc = inp.childcare_wk * 52.0 / 12.0
    hp, hr = inp.payor_premium_wk * 52.0 / 12.0, inp.recip_premium_wk * 52.0 / 12.0
    nights_p, nights_r = inp.payor_overnights, 365 - inp.payor_overnights
    if min(nights_p, nights_r) >= 180:
        line6 = 1.5 * _sched(comb, n)
        sh_p = share(inp)                        # equal time is exactly 0.5 (engine convention)
        p_ob = sp * line6 * (1 - sh_p)           # payor's line 7 x recipient's share of nights
        r_ob = sr * line6 * sh_p
        base = p_ob - r_ob
        # lines 11-18: additional costs (child care paid by the recipient, each parent's own premium)
        l11p, l11r = max(base, 0.0), max(-base, 0.0)
        c13 = cc + hp + hr
        l15p = max(sp * c13 - hp, 0.0)
        l15r = max(sr * c13 - cc - hr, 0.0)
        l16p, l16r = max(l15p - l15r, 0.0), max(l15r - l15p, 0.0)
        return (l11p + l16p) - (l11r + l16r)
    prem = sp * hr - sr * hp                     # line 9: premium credited to the parent who pays it
    if nights_p <= nights_r:
        return _standard(pn, comb, sp, n) + sp * cc + prem
    return -_standard(rn, comb, sr, n) + prem
