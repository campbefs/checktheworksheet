"""Idaho: income shares on gross Guidelines Income, marginal-bracket schedule, 1.5x shared-custody offset.

Rules (IRFLP Rule 120, effective 2025-07-01; source text in SOURCES):
  * (i)(1) basic obligation: marginal brackets of combined annual gross income (data/state-tables/id.csv).
  * (i)(3) payor with 25% or less of overnights: basic amount split by income share.
  * (i)(4) payor with more than 25% (and the other parent too): basic x 1.5, x each parent's income share,
    x the other parent's share of overnights, then offset; never more than the no-shared-custody amount.
  * (g)(4)(A) health premiums shared pro rata by income; the premium share may be folded into the support.
  * (g)(1) child care (added 2026-11-29): "A basic child support calculation does not cover work-related child
    care costs. The court may order a sharing of reasonable work-related child care costs incurred by either
    parent in proportion to their Guideline Income." So the payor owes (his income share) x the recipient's
    child care. Discretionary ("may") in the rule; modelled as ordered, pro rata by gross Guidelines Income.
"""
import csv
import os

STATE = "Idaho"
SOURCES = [
    "data/source/fifty-state/Idaho/Idaho_IRFLP_Rule120_Child_Support_Guidelines_2025-07-01.txt "
    "(Rule 120(i)(1) schedule; (i)(3) primary; (i)(4) shared 1.5x; (i)(7) over $440,000; (g)(4) premiums)",
    "data/source/fifty-state/Idaho/Idaho_IRFLP_Form-7_Shared_Split_Mixed_Custody_Worksheet.pdf (lines 1-10, B)",
]
CAP_NOTE = ("Combined income above $440,000 a year is left to the court (Rule 120(i)(7)); the schedule is "
            "carried at its top rate beyond $440,000 as a stand-in. More than five children: the five-child "
            "schedule (Rule 120(i)(2) says the schedule is not a limit).")

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_T = {}
with open(os.path.join(_ROOT, "data", "state-tables", "id.csv")) as _f:
    for _row in csv.reader(l for l in _f if not l.startswith("#")):
        if _row[0] == "children":
            continue
        _T.setdefault(int(_row[0]), []).append((float(_row[1]), float(_row[2]) / 100))


def basic_annual(combined_annual, kids):
    rows = _T[min(max(kids, 1), 5)]
    left, tot = combined_annual, 0.0
    for i, (w, r) in enumerate(rows):
        take = left if i == len(rows) - 1 else min(left, w)
        tot += take * r
        left -= take
        if left <= 0:
            break
    return tot


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    comb = inp.payor_annual + inp.recip_annual
    sp, sr = inp.payor_annual / comb, inp.recip_annual / comb
    basic = basic_annual(comb, kids)
    # 182 vs 183 nights is treated as equal time (the project's overnight convention), so p_time = 0.5
    p_time = 0.5 if abs(inp.payor_overnights - (365 - inp.payor_overnights)) <= 1 else inp.payor_overnights / 365
    r_time = 1 - p_time
    if p_time <= 0.25:
        base = basic * sp
    elif r_time <= 0.25:
        base = -basic * sr
    else:
        a = basic * 1.5 * sp * r_time   # payor's obligation (time with the other parent)
        b = basic * 1.5 * sr * p_time
        base = min(a - b, basic * sp)    # never above the unshared amount
    # health premiums: total split pro rata, each parent has paid his own (Form 7 line B, +/-)
    prem = (inp.payor_premium_wk + inp.recip_premium_wk) * 52
    prem_adj = sp * prem - inp.payor_premium_wk * 52
    # work-related child care (Rule 120(g)(1)): "The court may order a sharing of reasonable work-related child
    # care costs incurred by either parent in proportion to their Guideline Income." Child care is paid by the
    # recipient, so the payor owes his income share of it (Form 7 'Other costs' line A, work-related childcare +/-).
    # Paid directly between the parents and in addition to basic support; added here to the monthly total.
    cc = sp * inp.childcare_wk * 52
    return (base + prem_adj + cc) / 12
