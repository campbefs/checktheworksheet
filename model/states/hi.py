"""Hawaii: Melson-formula / SOLA worksheet (2024 Hawai'i Child Support Guidelines, Appendix A-1 and A-2).

Worksheet lines implemented:
  1-3   gross -> net by the Table of Incomes rule; each parent's percentage of combined net, whole percent
  4-7   primary need = $455 x children + child care + health insurance (or cash medical, 10% of net, if none)
  8-13  SOLA: (gross - $1,303) each, less primary need, x 10% per child (30% max), added to the primary need
  14    each parent's share = Line 13 x Line 3 (min $91 per child, max the parent's net income)
  15-17 credits for child care and health insurance each parent pays
  18-21 equal time-sharing (each parent about 183 nights): the two Line 17 amounts x 6 months, difference / 12
  22-29 extensive time-sharing: parent with fewer than 183 but more than 143 nights gets a credit of
        (Line 23 +/- Line 24) / 40 for each night over 143.

Net income (Guidelines section V.J.4 and Appendix B): gross less 2022 federal income tax, 2022 Hawaii income tax and
2022 FICA for a single filer, less the self-support reserve of $1,693 (section V.U). Reading the 11,698 rows of
the Table of Incomes (gross $1,304 to $13,001) shows the table applies the 2022 bracket schedules to annual gross
with NO standard deduction or exemption; this module reproduces every table row to the cent (max error $0.005).
Above $13,001 the table stops and the automated worksheet continues the same computation to $999,999 a month
(Guidelines p.2), which is what this module does.

Health premiums (round 4, 2026-11-29): the Inputs premiums are each parent's cost of the children's coverage and
enter on Lines 6 and 16(A)/(B) (see the HEALTH comment in _line17).
Additional Medicare tax (0.9% above $200,000) is not applied: the table range (to $156,012 a year) cannot show it.
Nights: 182/183 is treated as equal time-sharing (Guidelines II.H.1, "approximately 183").
"""
import re

STATE = "Hawaii"
SOURCES = [
    "data/extracted/fifty-state/Hawaii/Child_Support_Guidelines_2024.pdf.txt (pp.2-4 worksheet lines; "
    "V.J.4 net income; V.U self-support reserve $1,693; V.V and V.J.6 SOLA income = gross - $1,303; "
    "II.H equal and extensive time-sharing; V.K maximum; V.M minimum $91 per child)",
    "data/source/fifty-state/Hawaii/Child_Support_Guidelines_Worksheet.pdf (Appendix A-1, Lines 1-17)",
    "data/source/fifty-state/Hawaii/Extensive_Time_Sharing_Worksheet.pdf (Appendix A-2, Lines 18-29)",
    "data/source/fifty-state/Hawaii/Table_of_Incomes.pdf (Appendix B; used to calibrate the net-income computation)",
]
CAP_NOTE = ("No cap: the automated worksheet extends the Table of Incomes to $999,999 a month; the SOLA percentage "
            "stops at 30% for three or more children. QA tier 2026-11-29: the official Excel worksheet is defective above "
            "$200,000 a year (its Hawaii tax lookup returns blank, so state tax is zero; K35 Additional Medicare rate is "
            "0.0009, not 0.009), giving 4,309 at 400,000 / 100,000 against this module's 4,056 (Guidelines V.J.4 taxes); "
            "the module omits Additional Medicare tax; premiums are entered per Lines 6 and 16 (workbook with "
            "premiums: A182 1,562, matched).")

# 2022 single-filer schedules, applied to annual gross with no deduction (confirmed against Appendix B).
_FED = [(10275, .10), (41775, .12), (89075, .22), (170050, .24), (215950, .32), (539900, .35), (1e18, .37)]
_HI = [(2400, .014), (4800, .032), (9600, .055), (14400, .064), (19200, .068), (24000, .072), (36000, .076),
       (48000, .079), (150000, .0825), (175000, .09), (200000, .10), (1e18, .11)]
_SSR = 1693.0
_SOLA_FLOOR = 1303.0
_NEED_PER_CHILD = 455.0
_SS_BASE = 147000.0


def _bracket(x, table):
    tax, lo = 0.0, 0.0
    for hi, r in table:
        if x > lo:
            tax += (min(x, hi) - lo) * r
        lo = hi
    return tax


def net_monthly(gross_m):
    g = gross_m * 12
    fica = min(g, _SS_BASE) * .062 + g * .0145
    tax = _bracket(g, _FED) + _bracket(g, _HI) + fica
    return max(0.0, gross_m - tax / 12 - _SSR)


def _sola_income(gross_m):
    return max(0.0, gross_m - _SOLA_FLOOR)


def _rnd(x):
    return int(x + 0.5)


def _line17(inp, kids):
    """Return (net_p, net_r, 17_p, 17_r) in dollars per month for payor (p) and recipient (r)."""
    gp, gr = inp.payor_annual / 12, inp.recip_annual / 12
    np_, nr = net_monthly(gp), net_monthly(gr)
    tot = np_ + nr
    pct_p = _rnd(100 * np_ / tot) / 100
    pct_r = _rnd(100 * nr / tot) / 100
    cc = inp.childcare_wk * 52 / 12
    # HEALTH (engine convention 2026-11-29): the Inputs premiums are each parent's cost of the CHILDREN's coverage.
    # Guidelines 2024 Appendix A-1 Line 6 = children's premiums actually paid (both parents' summed into the
    # primary need), Lines 16(A)/16(B) = the premium each parent pays, credited against that parent's Line 14 share.
    # Reasonable-cost test V.III.C.3 (10% of the paying parent's net) passes for both at the verified pair.
    hp, hr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    need = _NEED_PER_CHILD * kids + cc + hp + hr
    sola = max(0.0, _sola_income(gp) + _sola_income(gr) - need)
    line13 = need + sola * min(0.30, 0.10 * kids)
    def share(pct, net):
        v = line13 * pct
        v = max(v, 91.0 * kids)
        if net > 91.0 * kids:
            v = min(v, net)
        return v
    sp, sr = share(pct_p, np_), share(pct_r, nr)
    return sp - hp, sr - cc - hr


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    p17, r17 = _line17(inp, kids)
    pn = inp.payor_overnights
    rn = 365 - pn
    if abs(pn - rn) <= 1:       # equal time-sharing: Lines 18-21
        return float(_rnd(abs((p17 - r17) * 6) / 12)) * (1 if p17 >= r17 else -1)
    fewer, ncp_is_payor = (pn, True) if pn < rn else (rn, False)
    own = p17 if ncp_is_payor else r17
    if fewer <= 143:
        return float(_rnd(own)) if ncp_is_payor else float(-_rnd(r17))
    eq = abs((p17 - r17) * 6) / 12
    eq_payer_is_payor = p17 >= r17
    # Lines 23-29, for the parent with fewer overnights
    same = (ncp_is_payor == eq_payer_is_payor)
    diff = (own - eq) if same else (own + eq)
    credit = diff / 40 * (fewer - 143)
    amt = own - credit
    return float(_rnd(amt)) if ncp_is_payor else float(-_rnd(amt))
