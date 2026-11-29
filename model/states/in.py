"""Indiana: income shares on weekly gross income, Child Support Rules and Guidelines (schedule effective 2024-01-01).

  * Line 1/3: weekly gross income = annual / 52; combined weekly adjusted income (no deductions modelled).
  * Line 4 / Guideline 3D: basic obligation from the weekly schedule, rounded to the nearest $10 row.
  * Line 4B / 7C: the children's weekly health premium is added to the obligation, each parent credited for
    what he pays. The fixture premiums are entered as the children's premiums (as the verified record did).
  * Guideline 6 (Parenting Time Credit), Table PT: the noncustodial parent's overnights give TOTAL and DUPLICATED
    fractions of the basic obligation. Transferred = (TOTAL - DUPLICATED) x basic; the credit to the parent
    who gets it = transferred + the OTHER parent's income share x (DUPLICATED x basic). Credit is zero at 51
    overnights or fewer. Equal time (181 to 183 overnights): the court designates who pays the "controlled
    expenses" and the other parent gets the credit; the fixture's payor gets the credit.
  * Line 4A child care: added to the obligation; the parent who pays it is credited.
Above $9,200 combined weekly the schedule stops; the top row is carried (CAP_NOTE).

Worksheet Line 5/6/7/8 arithmetic is reproduced from data/extracted/fifty-state/Indiana/Indiana_csow_worksheet.pdf.txt;
the Parenting Time Credit step is reconstructed from the Guideline 6 commentary because the credit worksheet itself is
not among the local files (it reproduces the verified S1 and S2 to the cent).
"""
import csv
import os

STATE = "Indiana"
SOURCES = [
    "data/extracted/fifty-state/Indiana/Indiana_child-support-rules-guidelines_current.pdf.txt "
    "(Guideline 3D basic obligation; 3E/7 premiums and child care; Guideline 6 commentary: Table PT, "
    "transferred / duplicated / controlled expenses, equal time at 181-183 overnights)",
    "data/extracted/fifty-state/Indiana/Indiana_schedule.pdf.txt and data/source/fifty-state/Indiana/Indiana_schedule.pdf (table)",
    "data/extracted/fifty-state/Indiana/Indiana_csow_worksheet.pdf.txt (Lines 1-8)",
]
CAP_NOTE = ("The weekly schedule ends at $9,200 combined weekly adjusted income; the top row is carried above it. "
            "The Guidelines set no minimum order (Guideline 2); below $100 the $100 row is used.")

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_SCHED = {}
with open(os.path.join(_ROOT, "data", "state-tables", "in.csv")) as _f:
    for _r in csv.reader(l for l in _f if not l.startswith("#")):
        if _r[0] != "income":
            _SCHED[int(_r[0])] = [int(x) for x in _r[1:]]
_PT = []
with open(os.path.join(_ROOT, "data", "state-tables", "in_pt.csv")) as _f:
    for _r in csv.reader(l for l in _f if not l.startswith("#")):
        if _r[0] != "from":
            _PT.append((int(_r[0]), int(_r[1]), float(_r[2]), float(_r[3])))


def basic_weekly(combined_weekly, kids):
    row = int((combined_weekly + 5) // 10 * 10)
    row = min(max(row, 100), 9200)
    return float(_SCHED[row][min(max(kids, 1), 8) - 1])


def _pt(overnights):
    for lo, hi, tot, dup in _PT:
        if lo <= overnights <= hi:
            return tot, dup
    return (0.0, 0.0)


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    wp, wr = inp.payor_annual / 52, inp.recip_annual / 52
    comb = wp + wr
    sp, sr = wp / comb, wr / comb
    basic = basic_weekly(comb, kids)
    cc = inp.childcare_wk                    # paid by the recipient
    hp, hr = inp.payor_premium_wk, inp.recip_premium_wk
    total = basic + cc + hp + hr             # Line 5
    pay_p = sp * total - hp                  # Line 6 less the parent's own premium credit (Line 7C)
    pay_r = sr * total - hr - cc             # (Line 7B child care credit to the recipient)
    pn, rn = inp.payor_overnights, 365 - inp.payor_overnights
    payor_ncp = pn <= rn
    ncp_nights = pn if payor_ncp else rn
    tot, dup = _pt(min(ncp_nights, 183))
    transferred = (tot - dup) * basic
    other_share = sr if payor_ncp else sp    # the custodial parent's share of the duplicated expenses
    credit = transferred + other_share * dup * basic
    if payor_ncp:
        weekly = pay_p - credit
    else:
        weekly = -(pay_r - credit)           # the recipient is the NCP; a positive amount is owed to the payor
    return weekly * 52 / 12
