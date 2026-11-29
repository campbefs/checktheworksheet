"""Iowa: income shares on NET income, Iowa Ct. R. Ch. 9 (guidelines effective 2026-01-01).

  * Net income (9.5(2), 9.6): gross less federal tax, Iowa tax, Social Security/Medicare, computed by the guidelines method:
    unmarried parent files head of household if the custodial parent of a mutual child (or if care is joint, 9.6(3)),
    otherwise single; standard deduction for that status; the 2026 federal child credit follows the children claimed.
    Iowa: flat 3.8% of income after the standard deduction, less personal and dependent credits ($40 each).
  * Cash medical support (9.12): the Medical Support Table is 5% of the payor's gross for three children in Area C
    (preliminary net above $2,650 a month). It is deducted once from the payor's net (9.12(3)(f)) before the schedule
    lookup and ordered on top of child support, also under joint care (9.12(1); the verified record's reading).
  * Basic method (9.14(2)): schedule row for the combined adjusted net income (Rule 9.26); payor pays his income share.
    Extraordinary visitation credit (9.9) applies only above 127 overnights.
  * Joint (equally shared) physical care (9.14(3), Form 1 section IV): basic obligation x each income share x 1.5 x 0.5,
    offset. Child care in joint care is split by 9.14(3) (not the 9.11A add-on).
  * Health premiums: only the children's portion enters (9.14(5)); the fixture's premiums are the parents' own and are
    left out, as in the verified record.
"""
import csv
import os

from . import is_equal

STATE = "Iowa"
SOURCES = [
    "data/source/fifty-state/Iowa/Iowa_Chapter9_CourtRules_legis.pdf (9.5, 9.6, 9.8, 9.9, 9.11A, 9.12, 9.14)",
    "data/source/fifty-state/Iowa/Iowa_ChildSupportGuidelinesSchedule.pdf (Rule 9.26 schedule; data/state-tables/ia.csv)",
    "data/source/fifty-state/Iowa/Iowa_Form1_Worksheet.pdf (sections I-IV)",
]
CAP_NOTE = ("Combined adjusted net income above $25,000 a month is left to the court (Rule 9.26 note 3) but may not be "
            "less than the $25,000 row, which this module uses. Medical Support Table below $2,651 a month "
            "(shaded area, image only) is not transcribed: no cash medical support is computed there.")

# 2026 federal single / head-of-household schedules and standard deductions; child credit $2,200 per child.
# Not in the local Iowa sources (the rules say "tax table"); taken from 2026 federal law as the verified record did.
_FED = {
    "S": ([(12400, .10), (50400, .12), (105700, .22), (201775, .24), (256225, .32), (640600, .35), (1e18, .37)], 16100),
    "H": ([(17700, .10), (67450, .12), (105700, .22), (201750, .24), (256200, .32), (640600, .35), (1e18, .37)], 24150),
}
# Round 3 (2026-11-29), settled against the official Iowa Child Support Estimator (secureapp.dhs.state.ia.us/Estimator,
# tax year 2026; saved under data/fifty-state/official-calc/ia-*): the estimator's tax calculator gives federal tax with
# the federal standard deduction and NO child credit, Iowa tax = 3.8% of (income - Iowa standard deduction $13,000
# single / $19,500 head of household) less $40 per allowance (the parent plus each dependent), FICA 6.2% to the wage
# base plus 1.45% (no additional Medicare tax). The module's old federal child credit and federal-standard-deduction
# Iowa base were not what the guidelines method (Ct. R. 9.6) produces.
_CTC = 0.0
_IA_STD = {"S": 13000.0, "H": 19500.0}
_IA_RATE = 0.038
_IA_CREDIT = 40.0
_SS_BASE = 184500.0

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _rows():
    out = []
    with open(os.path.join(_ROOT, "data", "state-tables", "ia.csv")) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "low":
                continue
            out.append([float(x) for x in r])
    return out


_SCHED = _rows()


def _bracket(x, table):
    tax, lo = 0.0, 0.0
    for hi, r in table:
        if x > lo:
            tax += (min(x, hi) - lo) * r
        lo = hi
    return tax


def preliminary_net_monthly(gross_annual, status, kids_claimed):
    brackets, std = _FED[status]
    taxable = max(0.0, gross_annual - std)
    fed = max(0.0, _bracket(taxable, brackets) - _CTC * kids_claimed)
    ia_tax = max(0.0, _IA_RATE * max(0.0, gross_annual - _IA_STD[status]) - _IA_CREDIT * (1 + kids_claimed))
    fica = min(gross_annual, _SS_BASE) * .062 + gross_annual * .0145
    return (gross_annual - fed - ia_tax - fica) / 12


def basic_obligation(income, kids):
    k = min(max(kids, 1), 5)
    income = min(income, 30000.0)
    hit = _SCHED[0]
    for r in _SCHED:          # the printed table omits the 8,801-8,850 row; the row below it is used there
        if r[0] <= income:
            hit = r
    return hit[1 + k]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    pn = inp.payor_overnights
    joint = is_equal(inp)                     # court-ordered equally shared care (exactly 50%, engine convention)
    gp, gr = inp.payor_annual, inp.recip_annual
    # Preliminary net income (9.5(2), 9.6): real TY2026 federal + Iowa tax + FICA computed below, unless the
    # test hooks inp.payor_net_monthly / recip_net_monthly are given, which replace that computation.
    if joint:                                 # 9.6(3): both head of household; children split by decree, none given
        prelim_p = preliminary_net_monthly(gp, "H", 0)
        prelim_r = preliminary_net_monthly(gr, "H", kids)
    else:                                     # 9.6(1): custodial parent head of household with the children
        prelim_p = preliminary_net_monthly(gp, "S", 0)
        prelim_r = preliminary_net_monthly(gr, "H", kids)
    if inp.payor_net_monthly is not None:
        prelim_p = inp.payor_net_monthly
    if inp.recip_net_monthly is not None:
        prelim_r = inp.recip_net_monthly
    # 9.12(3)(a),(d): cash medical support is ordered only when no parent provides coverage. The engine's premiums are the
    # cost of the children's coverage, so when either is paid there is coverage and no cash medical support (the official
    # estimator returns none when insurance is entered, and $838 = 5% of gross when it is not).
    has_cover = (inp.payor_premium_wk + inp.recip_premium_wk) > 0
    cash_med = 0.05 * gp / 12 if (prelim_p > 2650 and not has_cover) else 0.0   # 9.12(3)(b), Medical Support Table Area C
    adj_p, adj_r = prelim_p - cash_med, prelim_r
    comb = adj_p + adj_r
    sp, sr = adj_p / comb, adj_r / comb
    basic = basic_obligation(comb, kids)
    # 9.14(5), Form 1 III.H-I: the children's portion of the premiums is prorated by income share and the payor's
    # obligation is adjusted by his share of the total less what he paid. With only the payor's plan this is the
    # estimator's "-$29.29" (recipient share x $186.33). Both parents' premiums: the same rule on the total.
    # Zround5 (2026-11-29): 9.14(5)(a) applies only to the parent ORDERED to provide coverage in the pending action. The
    # official estimator, given both parents' coverage, orders the payor only and returns recipient allowable $0.00 and
    # adjustment -$29.29 = -(recipient share 15.72%) x 186.33 (ia-s2-ins-worksheet-2026-11-29.png). So only the payor's
    # premium is used when he pays one; the recipient's is used only when she is the sole premium payer.
    if inp.payor_premium_wk > 0:
        prem_adj = -sr * inp.payor_premium_wk * 52 / 12
    else:
        prem_adj = sp * inp.recip_premium_wk * 52 / 12
    if joint:
        # Form 1 IV.E-K: each parent's share x 1.5, then x 0.5 for half the time, then offset. Child care in joint care
        # is allocated under 9.14(3) rather than the 9.11A add-on, so it adds nothing here. The premium adjustment is
        # applied once to the net (Form 1 IV.H does not say; applying it to each side would double it).
        amt = basic * sp * 1.5 * 0.5 - basic * sr * 1.5 * 0.5 + prem_adj
    else:
        amt = basic * sp
        if pn > 127:                           # 9.9 extraordinary visitation credit
            pct = 0.25 if pn >= 167 else (0.20 if pn >= 148 else 0.15)
            floor = {1: 50.0, 2: 75.0}.get(kids, 100.0)
            amt = max(amt * (1 - pct), min(floor, amt))
        amt += prem_adj                        # line I, after the credit (the credit is on line G, before health insurance)
        if inp.childcare_wk:                   # 9.11A: lesser of the proportional-share and 50%-of-disposable-income caps
            cc = inp.childcare_wk * 52 / 12    # no 25% credit estimate below the 9.11A(1)(b) gross threshold
            thresholds = {1: 3750, 2: 4550, 3: 5000, 4: 5500, 5: 6250}
            if gr / 12 >= thresholds.get(kids, 6900):
                cc *= 0.75
            mod_p = adj_p - amt
            a = cc * mod_p / (mod_p + adj_r)
            b = 0.5 * prelim_p - amt - cash_med - inp.payor_premium_wk * 52 / 12
            amt += max(0.0, min(a, b))
    return amt + cash_med
