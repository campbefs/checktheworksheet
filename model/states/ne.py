"""Nebraska: income shares on combined NET income, Neb. Ct. R. ch. 4 art. 2 (4-201 to 4-221), Table 1 and
Worksheets 1 and 3. Added 2026-11-28 (engine batch 3). Base support only.

Rules:
  * Worksheet 1: monthly net = gross/12 less federal and state income tax on standard deductions (4-205(A)) and
    FICA; each parent's share = own net / combined net (line 6); Table 1 amount at the combined monthly net
    (table rows every $50; the row at or below the net is used); minimum $50 or 10% of net (4-209).
  * Health premiums: the fixture's premiums are read as each parent's OWN coverage (Line 2f deduction from net, capped
    at 5% of that parent's gross, 4-205(F)). A premium for the children (Line 8, 4-215(A)) is not used because the
    fixture does not say the premium covers the children; that reading moves the order about $25-$117.
  * MISMATCH (S1 $25.72 high, S2 $4.24 high): Nebraska tax is an outside constant and the premium reading is an
    assumption; with premiums not deducted, S2 is $24 high. Unresolved; no parameter was tuned.
  * Above $20,000 combined net (4-203(C)): the $20,000 amount plus 10% of the excess for 1-3 children, 12% for 4,
    13% for 5, 14% for 6 (guidance to the court, used as the presumptive here).
  * Joint physical custody (4-212): when each parent has MORE than 142 days it is presumed Worksheet 3: obligation
    x 1.5, each parent's share x the other parent's fraction of the year, difference paid by the larger; the premium
    adjustment follows (lines 10-16). One parent between 109 and 142 days: the court's discretion; this module
    uses Worksheet 1 (no credit), which is what the verified record did.
  * Net income needs state income tax: Nebraska rates and standard deduction are OUTSIDE constants (not in the
    record): single, std deduction $8,850, 2.46% to $4,030, 3.51% to $24,120, 5.01% to $38,870, then 4.55%.
    Federal tax and FICA come from model/net_position.py (TY2026). The brackets are the module's least certain input.
  * Child care (4-214): added to the obligation and allocated by Line 6, the obligor's share paid, only if
    inp.childcare_wk > 0; the federal child care credit imputation (Worksheet 6) is not modelled.
"""
import csv
import os
import sys

STATE = "Nebraska"
SOURCES = [
    "data/source/fifty-state/Nebraska/Nebraska_table1_income_shares.pdf (Table 1, transcribed to data/state-tables/ne.csv)",
    "data/source/fifty-state/Nebraska/Nebraska_worksheet1_basic.pdf (Lines 1-12)",
    "data/source/fifty-state/Nebraska/Nebraska_worksheet3_joint_custody.pdf (Lines 1-16)",
    "data/source/fifty-state/Nebraska/Nebraska_guidelines_article2_full.html (4-203(C), 4-205, 4-206, 4-209, 4-212, 4-214, 4-215)",
    "data/extracted/Nebraska-CtR-4-212-2026-09-25.txt (4-212 thresholds: 142 and 109 days)",
]
CAP_NOTE = ("Combined net above $20,000/month: 4-203(C) assists the court with the $20,000 amount plus 10% (1-3 children), "
            "12%, 13%, 14% of the excess; applied here as the presumptive amount.")
NE_STD, NE_BRACKETS = 8_850.0, ((4_030, .0246), (24_120, .0351), (38_870, .0501), (float("inf"), .0455))  # outside constants

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from . import share  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

_TABLE = os.path.join(_ROOT, "data", "state-tables", "ne.csv")


def _load():
    rows = []
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            rows.append([int(x) for x in r])
    return rows


_ROWS = _load()
_EXCESS = {1: .10, 2: .10, 3: .10, 4: .12, 5: .13, 6: .14}


TAX_YEAR = 2026


# Nebraska Department of Revenue 2026 Tax Calculation Schedule (form 8-460-2026, DRAFT AS OF 8/17/2026) and Form 1040N
# lines 6 and 18, saved at data/fifty-state/official-calc/ne-tax-calculation-schedule-2026-DRAFT.txt and ne-1040n-2026-DRAFT.txt:
# tax on Nebraska taxable income = federal AGI less the Nebraska standard deduction ($8,850 single, $12,950 head of
# household); the schedule's rows (over, base, rate on the excess); less $176 per personal exemption (the taxpayer and
# each dependent). Head of household has its own, wider brackets. Replaces r2.ne_tax, which used the 2025 thresholds
# and the single brackets for head of household. The 2026 forms are drafts; the final may differ in cents or dollars.
_NE_SCHED = {
    "single": [(0, 0.0, .0246), (4_130, 101.60, .0351), (24_760, 825.71, .0455), (39_900, 1514.58, .0455)],
    "hoh": [(0, 0.0, .0246), (7_700, 189.42, .0351), (39_620, 1309.81, .0455), (59_160, 2198.88, .0455)],
}
_NE_STD = {"single": 8_850.0, "hoh": 12_950.0}


def ne_tax_2026(gross, status, exemptions):
    taxable = max(0.0, gross - _NE_STD[status])
    base_row = _NE_SCHED[status][0]
    for row in _NE_SCHED[status]:
        if taxable > row[0]:
            base_row = row
    over, base, rate = base_row
    return max(0.0, base + rate * (taxable - over) - 176.0 * exemptions)


def _net_monthly(gross, recipient=False, kids=0, kids17=0, net_monthly=None):
    """Worksheet 1 line 3: monthly income less taxes (line 2a: "based on the annualized income and the number of
    exemptions provided by law"), FICA. Production: TY2026 federal tax (payor single; recipient head of household
    claiming the children, nonrefundable child tax credit only; 4-204(A) excludes the earned income credit from
    income), FICA, Nebraska tax (r2.ne_tax). The test hook replaces all of it. Premiums are NOT deducted here:
    under the engine convention they are the cost of the children's coverage (line 8), handled in monthly()."""
    if net_monthly is not None:
        return net_monthly
    hoh = recipient and kids
    status = "hoh" if hoh else "single"
    st = ne_tax_2026(gross, status, (1 + kids) if hoh else 1)
    return r2.net_monthly(gross, TAX_YEAR, status, kids17 if hoh else 0, st)


def _table(combined, kids):
    k = min(max(kids, 1), 6)
    if combined > 20_000:
        return _ROWS[-1][k] + _EXCESS[k] * (combined - 20_000)
    row = _ROWS[0]
    for r in _ROWS:
        if r[0] <= combined:
            row = r
    return row[k]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    k17 = sum(1 for a in inp.ages if a < 17)
    prem_p = inp.payor_premium_wk * 52 / 12     # engine convention: the cost of the CHILDREN's coverage each pays
    prem_r = inp.recip_premium_wk * 52 / 12
    n_p = _net_monthly(inp.payor_annual, False, 0, 0, inp.payor_net_monthly)
    n_r = _net_monthly(inp.recip_annual, True, kids, k17, inp.recip_net_monthly)
    comb = n_p + n_r
    pc_p, pc_r = n_p / comb, n_r / comb
    line7 = _table(comb, kids)
    cc = inp.childcare_wk * 52 / 12
    sp = share(inp)                  # payor's fraction of the year, exactly 0.5 at equal time
    sr = 1.0 - sp
    # Health premium (Worksheet 1 lines 8-12; Worksheet 3 lines 10-16): the total is added to the obligation, each
    # parent bears his percent contribution, and is credited the premium he actually paid.
    prem_adj = pc_p * (prem_p + prem_r) - prem_p
    if sp * 365 > 142 and sr * 365 > 142:
        # Worksheet 3
        joint = 1.5 * line7
        sh_p, sh_r = pc_p * joint, pc_r * joint
        l7 = sh_r * sp               # recipient's obligation to the payor
        l8 = sh_p * sr               # payor's obligation to the recipient
        basic = l8 - l7              # positive: payor pays
        total = basic + pc_p * cc + prem_adj
        return float(max(0.0, total))
    # Worksheet 1
    total = pc_p * line7 + pc_p * cc + prem_adj
    floor = max(50.0, 0.10 * n_p)
    return float(max(total, floor))
