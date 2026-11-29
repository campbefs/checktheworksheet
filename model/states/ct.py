"""Connecticut: income shares on combined NET weekly income, Regulations of Connecticut State Agencies
46b-215a-1 to -2c (2025 guidelines). Added 2026-11-28 (batch 1).

Rules used (data/extracted/fifty-state/Connecticut/Connecticut_guidelines_2025.pdf.txt):
  * 46b-215a-2c(c)(2): net weekly income = gross less federal income tax (after exemptions, deductions and
    credits), Social Security and Medicare tax, state income tax, the parent's health premium payments for the
    parent and dependents (line 6) and the other listed deductions.
  * (c)(3): combined net weekly income rounded to the nearest $10 selects the schedule block
    (data/state-tables/ct.csv, 150 to 6,000); a noncustodial parent whose own net weekly income falls in the
    shaded low-income rows (up to $480) pays that row's dollar amount directly.
  * (a)(2): above $6,000 combined, the $6,000 amount is the minimum presumptive support and the maximum is the
    combined income times the $6,000 percentage (the module returns the maximum, which is the percentage at
    the income, see CAP_NOTE).
  * (c)(4): each parent's share = whole-percent share of combined net income; share of basic obligation =
    share x schedule amount; (c)(7)(B)(i): in shared physical custody ("substantially equal time",
    46b-215a-1(24)) the presumptive order is the higher-income parent's presumptive amount, payable to the
    lower-income parent; otherwise the noncustodial parent pays his own share.
  * Child care and health insurance are separate order components, not part of base support.

Assumptions not in the text: shared physical custody is taken as the payor having 45%-55% of overnights (the
guideline gives no number; fixture 182/365 = 49.9% qualifies, and it changes nothing because the payor is also
the higher-income parent). Weekly amounts are not rounded to the dollar ((c)(2) says "may be rounded").
Taxes: payor files single, recipient head of household; federal tax and credits and FICA from
model/net_position.py (TY2026 constants); the Connecticut income tax constants below are NOT in the repo's
sources and were carried from the Connecticut Department of Revenue Services TY2025 schedule as remembered
(rates 2/4.5/5.5/6/6.5/6.9/6.99 percent, single exemption $15,000 and head of household $24,000 each reduced
$1,000 per $1,000 of income above $30,000 and $48,000); the separate high-income tax recapture is NOT modelled.

MISMATCH: $50.35 a month low at both fixtures (3087.85 vs 3138.20). The schedule and share arithmetic are as
printed; the gap is in net income (the unmodelled state tax recapture and the tax-year constants are the likely
cause; the record's net-income steps are not preserved).
"""
import os
import sys

from . import _b1, share

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_r2 as r2  # noqa: E402

STATE = "Connecticut"
SOURCES = [
    "data/extracted/fifty-state/Connecticut/Connecticut_guidelines_2025.pdf.txt: 46b-215a-1(24), 46b-215a-2c(a)(2), (c)(2)-(c)(4), (c)(7)(B), (e) schedule (data/state-tables/ct.csv)",
]
CAP_NOTE = ("46b-215a-2c(a)(2): above $6,000 combined net weekly income the court decides case by case; this "
            "module returns the maximum presumptive amount (combined net income x the $6,000 percentage), "
            "the schedule's last row being the minimum.")

_head, _ROWS = _b1.load_csv("ct")
_BY_INC = {int(r[0]): r for r in _ROWS}

def _band(x, rows):
    """rows: (upper bound inclusive, value); first row whose bound >= x."""
    for upper, v in rows:
        if x <= upper:
            return v
    return rows[-1][1]


# Form CT-1040 TCS (Rev. 12/25), the 2025 Tax Calculation Schedule, saved at
# data/fifty-state/official-calc/ct-1040-tcs-2025.txt (the TY2026 schedule is not yet published; 2025 is used).
# Table B (initial tax): (upper bound, base, rate, lower bound) per filing status.
_B = {"single": [(10_000, 0, .02, 0), (50_000, 200, .045, 10_000), (100_000, 2000, .055, 50_000),
                 (200_000, 4750, .06, 100_000), (250_000, 10750, .065, 200_000), (500_000, 14000, .069, 250_000),
                 (float("inf"), 31250, .0699, 500_000)],
      "hoh": [(16_000, 0, .02, 0), (80_000, 320, .045, 16_000), (160_000, 3200, .055, 80_000),
              (320_000, 7600, .06, 160_000), (400_000, 17200, .065, 320_000), (800_000, 22400, .069, 400_000),
              (float("inf"), 50000, .0699, 800_000)]}
# Table C (2% phase-out add-back): single AGI over $56,500 adds $25 per $5,000 step to $250 above $101,500;
# head of household over $78,500 adds $40 per $4,000 step to $400 above $114,500.
_C = {"single": [(56_500, 0)] + [(56_500 + 5_000 * i, 25 * i) for i in range(1, 10)] + [(float("inf"), 250)],
      "hoh": [(78_500, 0)] + [(78_500 + 4_000 * i, 40 * i) for i in range(1, 10)] + [(float("inf"), 400)]}
# Table D (recapture), single: $0 to $105,000; $25 per $5,000 step to $250 at $150,000-$200,000; then $340 at
# $200,000-$205,000 rising $90 per $5,000 step to $2,950 at $345,000-$500,000. Head of household: $0 to $168,000.
_D_SINGLE = ([(105_000, 0)] + [(105_000 + 5_000 * i, 25 * i) for i in range(1, 10)] + [(200_000, 250)]
             + [(200_000 + 5_000 * i, 340 + 90 * (i - 1)) for i in range(1, 30)] + [(500_000, 2950)])
# Table E (personal tax credit decimal), head of household, $27,500 to $34,000 is .35; single is 0 above $64,500.
_E_HOH = [(19_000, 0.0), (24_000, .75), (24_500, .70), (25_000, .65), (25_500, .60), (26_000, .55), (26_500, .50),
          (27_000, .45), (27_500, .40), (34_000, .35), (34_500, .30), (35_000, .25), (35_500, .20), (44_000, .15),
          (44_500, .14), (45_000, .13), (45_500, .12), (46_000, .11), (74_000, .10), (74_500, .09), (75_000, .08),
          (75_500, .07), (76_000, .06), (76_500, .05), (77_000, .04), (77_500, .03), (78_000, .02), (78_500, .01),
          (float("inf"), 0.0)]


def _ct_tax(gross, status):
    """Connecticut tax per the 2025 Tax Calculation Schedule: Table A exemption (reduced $1,000 per $1,000 of AGI
    over $30,000 single / $38,000 head of household, to zero), Table B tax, Table C add-back, Table D recapture,
    Table E credit. AGI = gross wages. Exemption steps are whole $1,000 bands of AGI ("More Than ... Equal To")."""
    start, full = (30_000.0, 15_000.0) if status == "single" else (38_000.0, 19_000.0)
    steps = 0.0 if gross <= start else float(-(-(gross - start) // 1000.0))
    exempt = max(0.0, full - 1000.0 * steps)
    taxable = max(0.0, gross - exempt)
    tax = 0.0
    for upper, base, rate, low in _B[status]:
        if taxable <= upper:
            tax = base + rate * (taxable - low)
            break
    c_add = _band(gross, _C[status])
    if status == "single":
        d_rec = _band(gross, _D_SINGLE) if gross <= 500_000 else 3400.0
        if gross <= 64_500:
            raise ValueError("single Table E credit below $64,500 is not transcribed")
        e_dec = 0.0                       # Table E, single: .00 above $64,500
    else:
        if gross > 168_000:
            raise ValueError("head-of-household recapture above $168,000 is not transcribed")
        d_rec = 0.0
        e_dec = _band(gross, _E_HOH)
    total = tax + c_add + d_rec
    return total * (1.0 - e_dec)


TAX_YEAR = 2026   # the guidelines revision in force is Rev. 5-25, effective August 1, 2026


def _net_weekly(gross, status, kids, premium_wk, net_monthly=None):
    """Net weekly income, 46b-215a-2c(c)(2): gross less federal income tax, Social Security and Medicare, state
    income tax and the parent's health premiums (line 6). Production (net_monthly None): TY2026 federal tax after
    the nonrefundable child tax credit (a refundable credit is not tax paid; 46b-215a-1(11)(B) also excludes the
    earned income credit from income), FICA, and Connecticut tax (r2.ct_tax). The test hook, a monthly net
    after tax and FICA (before premiums), replaces the three tax terms."""
    if net_monthly is not None:
        ann = net_monthly * 12.0 - premium_wk * 52.0
    else:
        k17 = r2_kids17(kids)
        ann = (gross - r2.fed_tax(gross, TAX_YEAR, status, k17) - r2.fica(gross, TAX_YEAR)
               - _ct_tax(gross, status) - premium_wk * 52.0)
    return ann / 52.0


def r2_kids17(kids):
    return kids   # ages (5, 8, 14) are all under 17; callers pass the count of children claimed


def _row(inc10):
    inc10 = min(max(inc10, 150), 6000)
    return _BY_INC[inc10]


def _round10(x):
    return int(round(x / 10.0)) * 10


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    k = min(max(kids, 1), 6)
    kids17 = sum(1 for a in inp.ages if a < 17)
    p = _net_weekly(inp.payor_annual, "single", 0, inp.payor_premium_wk, inp.payor_net_monthly)
    r = _net_weekly(inp.recip_annual, "hoh", kids17, inp.recip_premium_wk, inp.recip_net_monthly)
    share_time = share(inp)
    shared = 0.45 <= share_time <= 0.55
    if share_time > 0.55:
        return 0.0  # the recipient is the noncustodial parent here; the engine models a payor-pays case only
    if shared and p < r:
        return 0.0
    cc_wk = inp.childcare_wk or 0.0
    if p <= 480:
        # (g)(3)(B): low-income obligor pays the lesser of his line 25 share and 100%/parents (50%) when the
        # custodial parent's net is also in the shaded area, otherwise 20% of qualifying child care costs.
        low_pct = min(round(100.0 * p / (p + r)) / 100.0, 0.5) if r <= 480 else 0.20
        return (_row(_round10(p))[2 * k] + low_pct * cc_wk) * 52.0 / 12.0
    comb = p + r
    inc = _round10(comb)
    row = _row(inc)
    amt = row[2 * k]
    if inc > 6000:
        amt = comb * float(row[2 * k - 1]) / 100.0
    pct = round(100.0 * p / comb) / 100.0
    support = pct * amt
    # 46b-215a-2c(g)(2)(B)(i): "the noncustodial parent's percentage share of combined net disposable income, as
    # entered on line 25 of the worksheet, multiplied by the qualifying child care costs as they are incurred".
    # Net disposable income (lines 21-23, (f)(1)(A)-(B)): the payor's line 14 less, the recipient's line 14 plus,
    # the presumptive support (line 30); line 25 = payor line 23 / combined, rounded to the whole percent.
    line25 = round(100.0 * (p - support) / comb) / 100.0
    return (support + line25 * cc_wk) * 52.0 / 12.0
