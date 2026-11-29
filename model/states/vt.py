"""Vermont: income shares on "available income", table-driven; shared-custody credit at 30% of the year.

15 V.S.A. §§ 653-657 as carried in the OCS worksheets (data/extracted/fifty-state/Vermont/):
  * Gross -> after-tax by the state's own conversion tables (no tax computation): the SHARED table for
    each parent when each has >= 30% of the nights; the SOLE/SPLIT table (custodial parent by number of
    children, noncustodial parent in the far-right column) otherwise. data/state-tables/vt_tax_*.csv.
  * Available income = after-tax less pre-existing support, less premiums "actually paid for the benefit of
    the child(ren)" (CS-Shared-Custody p.2 LINE 3B). Module convention (as in the verified record, which this
    reproduces at $0.01): the Inputs premiums are treated as that LINE 3B premium. Combined available income -> Table of Intact Family Expenditures (vt_intact.csv).
  * Shared (each parent >= 30%, § 657(a)): Line 8 = 150% x table; each parent's obligation = income share x
    (Line 8 + combined child costs); parent B (fewer nights) owes that less B's own child costs less
    (B's share of time x Line 8) (LINES 11-15). Payable = the smaller of that and the ability-to-pay figure
    (B's available income less the self-support reserve, LINE 16-18), and no more than B's obligation
    without the shared-custody adjustment (LINE 18 note). A negative LINE 15 means the other parent pays
    abs(value) or $50, whichever is greater (LINE 18 note).
  * Sole (the other parent over 75%, § 657(a),(d)): income share x (table + child costs), capped at available
    income less the self-support reserve. 25%-30% band, § 657(b): the OCS worksheet adds LINE 14 from a
    "Partial Shared Costs Table" that is NOT in the local sources, so this module applies the shared
    worksheet with LINE 14 = 0 and says so in CAP_NOTE.
Self-support reserve: $1,596/month effective February 2, 2026 (dcf_calculator_page.html).
Sign: positive = the payor pays the recipient; negative = the recipient owes the payor (payor has the
children more than half the time and the formula runs the other way).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402

STATE = "Vermont"
SOURCES = [
    "data/extracted/fifty-state/Vermont/Vermont_CS-Shared-Custody.pdf.txt: pp.1-6 (30% threshold, LINES 1-18, $50 minimum, note under LINE 18)",
    "data/extracted/fifty-state/Vermont/Vermont_CS-Guidelines.pdf.txt: pp.1-5 sole/split instructions, LINES 1-12 (75% sole custody)",
    "data/extracted/fifty-state/Vermont/Vermont_Intact-Table.pdf.txt -> data/state-tables/vt_intact.csv",
    "data/extracted/fifty-state/Vermont/Vermont_Shared-Custody-Worksheet.pdf.txt -> data/state-tables/vt_tax_shared.csv",
    "data/extracted/fifty-state/Vermont/Vermont_Sole-Split-Worksheet.pdf.txt -> data/state-tables/vt_tax_sole.csv",
    "data/source/fifty-state/Vermont/dcf_calculator_page.html: self-support reserve $1,596/month from February 2, 2026",
]
CAP_NOTE = ("Combined available income above $30,024.99 (top row of the Intact table): the local sources give no "
            "rule above the table, so the top row is used. Below $625 combined the table is silent: $0. "
            "25%-30% band: Partial Shared Costs Table (LINE 14) not in local sources, applied as zero.")
SSR = 1596.0
INTACT = "vt_intact.csv"
TAX_SHARED = "vt_tax_shared.csv"
TAX_SOLE = "vt_tax_sole.csv"


def _intact(combined, n):
    r = tab.band(INTACT, combined)
    return 0.0 if r is None else r[1 + min(n, 6) + 0]  # cols: low, high, c1..c6


def _tax(table, gross_monthly, col):
    r = tab.band(table, gross_monthly)
    return 0.0 if r is None else r[2 + col]


def _shared(inp, n):
    pay_g, rec_g = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    pay_t = _time_share(inp)
    pay_is_b = inp.payor_overnights <= 365 - inp.payor_overnights  # B = parent with fewer nights
    # after tax (shared table, number-of-children column), less the premiums (LINE 3B)
    p_av = _tax(TAX_SHARED, pay_g, n - 1) - inp.payor_premium_wk * 52.0 / 12.0
    r_av = _tax(TAX_SHARED, rec_g, n - 1) - inp.recip_premium_wk * 52.0 / 12.0
    comb = p_av + r_av
    line7 = _intact(comb, n)
    line8 = 1.5 * line7
    cc_pay, cc_rec = 0.0, (inp.childcare_wk * 52.0 / 12.0)
    line10 = line8 + cc_pay + cc_rec
    share = {"p": p_av / comb, "r": r_av / comb}
    if pay_is_b:
        b, bshare, bcc, btime, bavail = "p", share["p"], cc_pay, pay_t, p_av
    else:
        b, bshare, bcc, btime, bavail = "r", share["r"], cc_rec, 1 - pay_t, r_av
    line11 = bshare * line10
    line15 = line11 - bcc - btime * line8                      # LINE 14 = 0 (see CAP_NOTE)
    noshared = bshare * (line7 + cc_pay + cc_rec) - bcc        # LINE 18 note
    if line15 < 0:
        pay_b = -max(abs(line15), 50.0)                        # parent A pays B abs value or $50
    else:
        pay_b = min(line15, bavail - SSR, noshared)
    # pay_b > 0: B pays A; < 0: A pays B
    return pay_b if pay_is_b else -pay_b


def _time_share(inp):
    """Payor's share of the year. Equal time (182/183 nights, the module convention) is 50%: the worksheet
    speaks of parents who 'each have the child(ren) 50% of the time' (CS-Shared-Custody p.1)."""
    if abs(2 * inp.payor_overnights - 365) <= 1:
        return 0.5
    return inp.payor_overnights / 365.0


def _sole(inp, n):
    pay_g, rec_g = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    pp, rp = inp.payor_premium_wk * 52.0 / 12.0, inp.recip_premium_wk * 52.0 / 12.0
    if inp.payor_overnights <= 365 - inp.payor_overnights:      # recipient custodial
        p_av = _tax(TAX_SOLE, pay_g, 6) - pp                    # far-right noncustodial column
        r_av = _tax(TAX_SOLE, rec_g, n - 1) - rp
        comb = p_av + r_av
        cc = inp.childcare_wk * 52.0 / 12.0
        line8 = _intact(comb, n) + cc
        return min(p_av / comb * line8, p_av - SSR)
    p_av = _tax(TAX_SOLE, pay_g, n - 1) - pp                    # payor custodial; recipient owes
    r_av = _tax(TAX_SOLE, rec_g, 6) - rp
    comb = p_av + r_av
    line8 = _intact(comb, n)
    return -min(r_av / comb * line8, r_av - SSR)


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pay_share_time = _time_share(inp)
    rec_share_time = 1 - pay_share_time
    if min(pay_share_time, rec_share_time) < 0.25:
        return _sole(inp, n)
    return _shared(inp, n)
