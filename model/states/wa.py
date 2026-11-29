"""Washington: income shares on combined NET income, per-child economic table, no residential-time credit.

Washington State Child Support Schedule (WSCSS, June 2026; data/extracted/fifty-state/Washington/
Washington_WSCSS_Schedule_2026_06.pdf.txt: Definitions and Standards, Instructions, Economic Table):
  * Net income = gross less federal income tax and FICA (Washington has no income tax). Module convention:
    tax year 2026 (the schedule is the June 2026 edition), single filer with the standard deduction for both
    parents, Social Security + Medicare only (no Additional Medicare Tax); see MISMATCH below.
  * Instructions lines 4-7: combined net income -> the Economic Table (data/state-tables/wa.csv), the row
    "closest" to line 4: round down if the last two digits are 49 or less, up at 50 or more, i.e. the
    nearest $100 row (Economic Table Instructions, p.10); the table gives the amount PER CHILD for a family
    of 1-5 children; the family obligation is per-child x number of children (6+ children use the 5-child
    column, the table's last). Each parent owes their income share of that (line 7).
  * Line 8 limits: combined net under $2,200 -> $50 per child each; a parent whose net income is under the
    self-support reserve ($2,394, 180% of the poverty guideline as of January 13, 2026) owes $50 per child;
    otherwise the obligation is no more than net income less the reserve (but not under $50 per child) (8c);
    Limitation Standard 1: no obligation above 45% of that parent's net income except for good cause.
    Line 9 = the lowest of those, not under $50 per child. Above $50,000 combined net the table's top row is
    used (RCW 26.19.065(3) leaves more to the court on written findings; CAP_NOTE).
  * No residential-schedule formula: the standard calculation does not change with overnights (the only
    adjustment is a discretionary deviation, Deviation Standard 1(d)); the parent with fewer overnights pays
    their line 9 obligation. Hence s1 = s2 in the verified record.
  * Child care (daycare) is shared in the same proportion as the basic obligation (Allocation Standard 3);
    added only when childcare_wk > 0: the non-recipient parent's share of the child care the recipient pays.
    Health premiums (Part III, line 10a): the children's premium is shared by income proportion and each parent is
    credited what he or she pays, so the standard calculation adds sp x (premiums) - the payor's own premium
    (round 3, 2026-11-29: the official calculator does exactly this).
ROUND 3 (2026-11-29): settled against the official DSHS Division of Child Support WSCSS Worksheet Calculator
(data/fifty-state/official-calc/wa-withstate-2026-11-29.*). Two rule gaps fixed: line 2c now deducts the employee PFML
premium and the WA Cares premium (state_deductions), and the premium allocation above. With the calculator's own
net incomes the module matches its standard calculation ($2,940.67) within $0.71 (the calculator rounds the income
proportion to three places and the obligation to whole dollars). The old record's $2,819.56 rests on a combined net
of about $13,782 that is not recoverable; it is replaced by the calculator figure in the round-3 notes file.
The calculator takes tax lines as user input, so the federal tax and FICA fed to it were the engine's (r2).
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402
import _tax_r2 as r2  # noqa: E402
from . import share  # noqa: E402

STATE = "Washington"
SOURCES = [
    "data/extracted/fifty-state/Washington/Washington_WSCSS_Schedule_2026_06.pdf.txt: Instructions (lines 4-9, Economic Table Instructions p.10, self-support reserve $2,394 p.11), Limitation Standards 1-3 (45% p.4), Allocation Standards, Deviation Standard 1(d)",
    "data/extracted/fifty-state/Washington/Washington_WSCSS_Schedule_2026_06.pdf.txt lines 1348-2016: Economic Table -> data/state-tables/wa.csv",
]
CAP_NOTE = ("Combined net income above $50,000/month: the top table row is used (RCW 26.19.065(3) lets the court go "
            "higher on written findings). Below $2,200 combined: $50 per child each parent.")
YEAR = 2026
SSR = 2394.0
MIN_PER_CHILD = 50.0
TABLE = "wa.csv"


def net_monthly(gross_annual, recipient=False, kids17=0, override=None):
    """RCW 26.19.071(5): gross less federal income tax and FICA (Washington has no income tax). Production: TY2026
    (the June 2026 schedule), payor single, recipient head of household claiming the children, nonrefundable child
    tax credit only (r2.fed_tax). The test hook (monthly net after tax and FICA) replaces it."""
    if override is not None:
        return override
    hoh = recipient and kids17
    return (r2.net_monthly(gross_annual, YEAR, "hoh" if hoh else "single", kids17 if hoh else 0)
            - state_deductions(gross_annual) / 12.0)


# Worksheet Line 2c / Income Standard 5 (RCW 26.19.071(5)): "mandatory state deductions ... for the paid family and
# medical leave program and long-term services and supports trust program" come off gross. Added 2026-11-29 (round 3):
# the official DCS calculator (data/fifty-state/official-calc/wa-withstate-2026-11-29.*) takes them on line 2c.
PFML_RATE = 0.0113           # 2026 total premium, esd.wa.gov/node/1109
PFML_EMPLOYEE = 0.7143       # employee share, same page (employer 28.57%)
PFML_CAP = 184_500.0         # premiums apply up to the Social Security wage cap
WA_CARES_RATE = 0.0058       # wacaresfund.wa.gov: 0.58% of gross wages, no cap


def state_deductions(gross_annual):
    """Annual employee PFML premium plus WA Cares premium."""
    return min(gross_annual, PFML_CAP) * PFML_RATE * PFML_EMPLOYEE + gross_annual * WA_CARES_RATE


def _per_child(combined, n):
    header, rows = tab.load(TABLE)
    keys = [r[0] for r in rows]
    # nearest $100 row; .5 rounds up
    key = int((combined + 50.0) // 100) * 100
    key = min(max(key, keys[0]), keys[-1])
    i = int((key - keys[0]) // 100)
    return rows[i][min(n, 5)]


def _line9(net, combined, share, n):
    if combined < 2200.0:
        return MIN_PER_CHILD * n
    line7 = share * _per_child(combined, n) * n
    floor = MIN_PER_CHILD * n
    if net < SSR:
        return floor
    out = min(line7, max(net - SSR, floor))
    out = min(out, 0.45 * net)
    return max(out, floor)


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    k17 = sum(1 for a in inp.ages if a < 17)
    pn = net_monthly(inp.payor_annual, False, 0, inp.payor_net_monthly)
    rn = net_monthly(inp.recip_annual, True, k17, inp.recip_net_monthly)
    comb = pn + rn
    sp, sr = pn / comb, rn / comb
    cc = inp.childcare_wk * 52.0 / 12.0
    # Part III line 10a: the children's health premium is an expense shared by income proportion, each parent credited
    # what he or she pays (Standard Calculation = line 9 + share of expenses - credits). Added 2026-11-29 (round 3):
    # the official calculator's FatherStandardCalculation includes it (wa-withstate-2026-11-29.txt).
    prem_p, prem_r = inp.payor_premium_wk * 52.0 / 12.0, inp.recip_premium_wk * 52.0 / 12.0
    if share(inp) <= 0.5:   # recipient is the residential parent (at equal time the recipient is, by convention)
        return _line9(pn, comb, sp, n) + sp * (cc + prem_p + prem_r) - prem_p
    return -(_line9(rn, comb, sr, n) + sr * (prem_p + prem_r) - prem_r)
