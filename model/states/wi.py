"""Wisconsin: percentage of the payer's GROSS income; shared-placement formula at 92+ days each.

DCF 150 as carried in the DCF worksheets (data/extracted/fifty-state/Wisconsin/Wisconsin_worksheet_shared_placement.pdf.txt,
Wisconsin_worksheet_high_income.pdf.txt; rule text data/source/fifty-state/Wisconsin/Wisconsin_DCF150_admin_code.html
reaches only DCF 150.02(13), so the percentages are read from the worksheets):
  * Percentage Standard (shared-placement worksheet note 4, high-income worksheet note 4 first $7,000 line): 17/25/
    29/31/34% of monthly gross income for 1/2/3/4/5+ children, applied to the payer's whole income. The high-
    income step-down (14-27% on $7,000-$12,500, 10-20% above $12,500) is "at the court's discretion" (high-income
    worksheet note 2), so it is NOT the presumptive default and is not applied here (as in the verified record).
  * Shared placement (worksheet lines 1-10): each parent's income x the percentage x 150%, times the OTHER
    parent's share of the 365 days; the higher figure pays the difference. The court "may" use the formula when
    the order gives each parent at least 25% of the time, at least 92 days a year (note 2), and has each parent
    bear basic costs in proportion to time; this module treats those conditions as met whenever each parent has
    92 or more nights (module convention, as in the verified record). Variable costs (child care, tuition,
    special needs) are outside the estimate (note 7); childcare_wk is therefore ignored.
  * Below 92 nights for the payor: the payor pays the percentage of his gross. The mirror case (recipient under
    92 nights) has the recipient pay the percentage of her gross.
  * Not applied: the low-income payer rule (DCF 150.04(3)); the governing text and table are not in the local
    sources (the low-income page returned a 404; only an .xlt calculator is held), see CAP_NOTE.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
from . import share

STATE = "Wisconsin"
SOURCES = [
    "data/extracted/fifty-state/Wisconsin/Wisconsin_worksheet_shared_placement.pdf.txt: notes 2-7, lines 1-10 (percentages, 150% multiplier, 25% / 92-day condition)",
    "data/extracted/fifty-state/Wisconsin/Wisconsin_worksheet_high_income.pdf.txt: note 2 (court's discretion), first-$7,000 percentages",
    "data/source/fifty-state/Wisconsin/Wisconsin_DCF150_admin_code.html: DCF 150.02(13) gross income (rule text beyond that is not in the saved page)",
]
CAP_NOTE = ("Flat percentage of all gross income, no cap: the discretionary high-income step-down (14-27% from $7,000/month, "
            "10-20% from $12,500) is not applied. The low-income payer rule is not applied (text not in local sources).")
PCT = {1: 0.17, 2: 0.25, 3: 0.29, 4: 0.31, 5: 0.34}


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pct = PCT[min(n, 5)]
    pay, rec = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    pn, rn = inp.payor_overnights, 365 - inp.payor_overnights
    if min(pn, rn) >= 92:
        # Line 6 time is each parent's days / 365; an equal-time order is exactly 50% (engine convention, round 2;
        # QA tier 2026-11-29: the module had used 182/365 and 183/365).
        ps = share(inp)
        p7 = pay * pct * 1.5 * (1.0 - ps)   # payor's line 5 x recipient's share of the time
        r7 = rec * pct * 1.5 * ps
        diff = p7 - r7
        # DCF 150.03(5)(b)7 / 150.035: the shared-placement payer pays the lesser of the formula amount and the
        # amount at the designated percentage of his own income (added QA tier 2026-11-29).
        if diff > 0:
            return min(diff, pay * pct)
        return max(diff, -(rec * pct))
    if pn < rn:
        return pay * pct
    return -(rec * pct)
