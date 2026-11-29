"""Virginia: income shares on combined GROSS income; shared-custody formula when each parent has > 90 days.
Round 2 (2026-11-28): custody share = states.share(inp), exactly 50% at equal time (1,878.74). The record's 1,872.18 is the payor-183-nights reading; see data/fifty-state/engine-fixture-notes-conventions.json (corrected fixture).

Va. Code § 20-108.2 (data/source/fifty-state/Virginia/Virginia_Code_20-108.2_guideline.html) and worksheet
DC-640 (data/extracted/fifty-state/Virginia/Virginia_DC-640_shared_custody_worksheet.pdf.txt):
  * § 20-108.2(B) schedule (data/state-tables/va_schedule.csv), amounts between rows "extrapolated" (linear
    between the $50 rows); above $42,500 combined, the $42,500 amount plus 2.6/3.4/3.8/4.2/4.6/5.0% of the
    excess for 1-6 children.
  * (G)(3)(a): shared custody applies when each parent has MORE than 90 days; shared support need = schedule
    amount x 1.4. (G)(3)(b)/DC-640: each parent's obligation = (other parent's custody share x need + the
    other parent's health-care-coverage cost + the other parent's work-related child care) x that parent's
    gross-income share; the difference is the support, payable by the parent with the larger obligation.
  * (E): cost of coverage for the child(ren) is added; module convention (as in the verified record): the
    Inputs premiums are each parent's coverage cost for the children, added in full (the 5% "reasonable
    cost" test in § 63.2-1900 is an availability test, not a cap on the amount added).
  * Sole custody ((G)(1), (the other parent has 90 days or fewer): payor's gross share of (schedule +
    coverage + child care), less coverage the payor pays himself.
  * (G)(3)(a) lets a party show sole custody support is LESS than shared; that is a party's showing, so this
    module returns the presumptive shared amount and does not apply that comparison. (G)(3)(f), the case
    where the shared net would run to the parent who would not receive under sole custody, is not applied
    either (it only ever substitutes the shared amount, which this module already returns).
Custody share = overnights / 365 for each parent; the payor's 182 nights and the recipient's 183 are used as
given. MISMATCH: the verified record's equal-time figure ($1,872.18) is reproduced exactly only when the
PAYOR is given 183 nights and the recipient 182, the reverse of the module convention (payor 182); with the
convention's 182 the same formula gives $1,885.29. S2 matches to the cent.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import bisect
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402
from . import share as _share  # noqa: E402

STATE = "Virginia"
SOURCES = [
    "data/source/fifty-state/Virginia/Virginia_Code_20-108.2_guideline.html: § 20-108.2(B) schedule + above-$42,500 percentages, (E), (F), (G)(1), (G)(3)(a)-(c)",
    "data/extracted/fifty-state/Virginia/Virginia_DC-640_shared_custody_worksheet.pdf.txt: lines 15-31",
    "data/state-tables/va_schedule.csv",
]
CAP_NOTE = ("Above $42,500 combined monthly gross income: the $42,500 amount plus 2.6/3.4/3.8/4.2/4.6/5.0% of "
            "the excess (1-6 children), per § 20-108.2(B). Below $350 the first row ($68 for one child) is used.")
ABOVE_PCT = {1: 0.026, 2: 0.034, 3: 0.038, 4: 0.042, 5: 0.046, 6: 0.050}


def schedule(combined, n):
    header, rows = tab.load("va_schedule.csv")
    keys = [r[0] for r in rows]
    if combined <= keys[0]:
        return rows[0][n]
    if combined >= keys[-1]:
        return rows[-1][n] + ABOVE_PCT[n] * (combined - keys[-1])
    i = bisect.bisect_right(keys, combined) - 1
    a, b = rows[i], rows[i + 1]
    f = (combined - a[0]) / (b[0] - a[0])
    return a[n] + f * (b[n] - a[n])


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pay, rec = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pay + rec
    sp, sr = pay / comb, rec / comb
    base = schedule(comb, n)
    cov_p = inp.payor_premium_wk * 52.0 / 12.0
    cov_r = inp.recip_premium_wk * 52.0 / 12.0
    cc_r = inp.childcare_wk * 52.0 / 12.0
    sh = _share(inp)
    p_days, r_days = sh * 365.0, (1 - sh) * 365.0
    if min(p_days, r_days) > 90:
        need = base * 1.4
        o_p = ((1 - sh) * need + cov_r + cc_r) * sp   # payor's obligation to recipient
        o_r = (sh * need + cov_p) * sr           # recipient's obligation to payor
        return o_p - o_r
    if p_days <= r_days:  # recipient is the custodial parent
        return sp * (base + cov_p + cov_r + cc_r) - cov_p
    return -(sr * (base + cov_p + cov_r) - cov_r)
