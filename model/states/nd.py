"""North Dakota: percentage-of-obligor-net-income schedule (N.D. Admin. Code ch. 75-02-04.1). Added 2026-11-28 (batch 4).

Rules, all from the state's text (guidelines annotated through 2024-08-23, text effective 2023-07-01):
  * 75-02-04.1-01(6) 'net income' = gross less a hypothetical federal income tax (standard deduction for 'single' and
    the single-person tax tables for the most recent year published; TY2026 here, from net_position), a hypothetical
    state tax equal to 11% of that federal figure, hypothetical FICA/Medicare, and the part of health-insurance
    premiums attributable to the children. The fixture's premiums are treated as covering the children (the verified
    record's convention; it is what reproduces 2939 / 3219).
  * 75-02-04.1-02(4),(5): the obligor's monthly net is rounded to the nearest $100 (ending in 50 or more rounds up);
    final dollar results round half up.
  * 75-02-04.1-10 schedule: monthly support by obligor net income and number of children 1-6+; 800 or less = 0;
    25,000 or more = 3,500 / 4,250 / 5,000 / 5,500 / 6,000 / 6,500 (above $25,000 net the amount is a deviation
    factor, -09(2)(b); CAP_NOTE).
  * 75-02-04.1-08.1 extended parenting time: if the order gives the obligor more than 100 overnights (and not equal
    residential responsibility), the schedule amount is divided by the number of children, each child's share is
    multiplied by (365 - overnights x .32)/365, and summed.
  * 75-02-04.1-08.2 equal residential responsibility: each parent's obligation is computed as though the other had
    primary residence; the lesser is subtracted from the greater. Equal = 182 or 183 overnights for the payor.
  * Child care is not part of the guideline amount (-02(1): apportioned separately), so childcare_wk is ignored.
"""
import math

from . import _b4util as u

STATE = "North Dakota"
SOURCES = [
    "data/source/fifty-state/North_Dakota/North_Dakota_guidelines_annotated_through_2024-08-23.pdf: 75-02-04.1-01(6) net income; -02(4)-(6) rounding; -08.1; -08.2; -10 schedule",
    "data/state-tables/nd.csv",
]
CAP_NOTE = ("Obligor monthly net income above $25,000: schedule stops (3 children $5,000); more is a deviation factor "
            "75-02-04.1-09(2)(b). Module returns the $25,000 row.")

_T = {int(r[0]): r[1:] for r in u.read_csv("nd.csv")}
_TOP = [3500, 4250, 5000, 5500, 6000, 6500]


def _round100(x):
    return (x // 100) * 100 + (100 if x % 100 >= 50 else 0)


def _sched(net_monthly, n):
    r = _round100(net_monthly)
    n = min(max(n, 1), 6)
    if r <= 800:
        return 0.0
    if r >= 25000:
        return float(_TOP[n - 1])
    return _T[int(r)][n - 1]


# Added 2026-11-29 (QA tier): the state's own Guidelines Calculator (guidelinescalculator.xlsm, updated Jan 1, 2026;
# data/fifty-state/official-calc/nd-guidelinescalculator-2026-11-29.xlsm, sheets Rates / Sch1 / Wks1) implements
# -01(6) with the tax year 2025 IRS figures ("tax tables ... for the most recent year published by the IRS": the
# 2025 Form 1040 tables; 2026 tables are not out): standard deduction 15,750, 2025 single brackets, Social Security
# base 176,100, Medicare 1.45% and 2.35% above $200,000. For taxable income under $103,350 it taxes the MIDPOINT of
# the IRS table row ($25 rows to $3,000, $50 rows above), as the printed 1040 table does. Tax and each deduction are
# rounded to whole dollars; the health-insurance deduction is Schedule 2 section 2 (premium / persons covered x
# insured children, rounded). The module formerly used TY2026 figures; that moved one fixture-pair net across a
# $100 schedule row (A182: 1745 vs the calculator's 1711).
_BR25 = [(0, .10), (11925, .12), (48475, .22), (103350, .24), (197300, .32), (250525, .35), (626350, .37)]


def _mid(t):
    if t <= 0:
        return 0.0
    if t < 5:
        return 2.5
    if t < 15:
        return 10.0
    if t < 25:
        return 20.0
    if t < 3000:
        return 25 * (t // 25) + 12.5
    return 50 * (t // 50) + 25.0


def _fed25(gross):
    t = max(0.0, gross - 15750.0)
    if t < 103350:
        t = _mid(t)
    tax = 0.0
    for i, (lo, r) in enumerate(_BR25):
        hi = _BR25[i + 1][0] if i + 1 < len(_BR25) else float("inf")
        if t > lo:
            tax += (min(t, hi) - lo) * r
    return float(u.round_half_up(tax))


def _fica25(g):
    if g < 176100:
        v = g * 0.062 + g * 0.0145
    elif g < 200000:
        v = 176100 * 0.062 + g * 0.0145
    else:
        v = 176100 * 0.062 + 200000 * 0.0145 + (g - 200000) * 0.0235
    return float(u.round_half_up(v))


def net_monthly(gross, premium_monthly):
    fed = _fed25(gross)
    state = float(u.round_half_up(0.11 * fed))
    prem_year = float(u.round_half_up(premium_monthly * 12.0))
    net = gross - fed - state - _fica25(gross) - prem_year
    return float(u.round_half_up(net / 12.0))


def monthly(inp):
    n = u.n_children(inp)
    pn = net_monthly(inp.payor_annual, u.mo(inp.payor_premium_wk))
    rn = net_monthly(inp.recip_annual, u.mo(inp.recip_premium_wk))
    equal = abs(inp.payor_overnights - (365 - inp.payor_overnights)) <= 1
    if equal:
        return float(u.round_half_up(_sched(pn, n)) - u.round_half_up(_sched(rn, n)))
    base = _sched(pn, n)
    if inp.payor_overnights > 100:
        # The calculator's Schedule D: per-child amount to cents, overnights x .32 rounded to a whole number,
        # fraction rounded to 2 decimals, product truncated to cents, total rounded (the rule text states no rounding).
        per = math.floor(base / n * 100 + 0.5) / 100.0
        frac = math.floor((365 - math.floor(inp.payor_overnights * 0.32 + 0.5)) / 365.0 * 100 + 0.5) / 100.0
        return float(u.round_half_up(math.floor(per * frac * 100 + 1e-9) / 100.0 * n))
    return base
