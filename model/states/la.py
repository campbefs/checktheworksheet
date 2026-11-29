"""Louisiana: income shares on GROSS income, La. R.S. 9:315.1-315.20, Worksheets A and B (R.S. 9:315.20).

  * Combined monthly adjusted gross income -> Schedule of Basic Child Support Obligations (R.S. 9:315.19), linearly
    interpolated between the $50 rows (no rounding rule is printed; interpolation reproduces the earlier verified
    record to the cent), capped at the $50,000 top row.
  * Worksheet A (not shared custody): total obligation = basic + child care + children's health premium; each parent
    owes his income share; direct payments by the obligor are credited (line 8).
  * Worksheet B (shared custody, R.S. 9:315.9; "approximately equal" time -- 48%-52% in the case law cited in the 2024
    Quadrennial Report): basic x 1.5, split by income share (theoretical obligations), cross-multiplied by the other
    parent's share of time (line 9); expenses are added by income share (lines 10-11), direct payments deducted (line 12),
    and the net of the two parents' line-13 amounts is the order.  Below roughly equal time there is no credit at all
    (the statute and worksheet are binary), so 122 nights uses Worksheet A.
  * The fixture premiums are entered as the child's (R.S. 9:315.4).
"""
import csv
import os

STATE = "Louisiana"
SOURCES = [
    "data/source/fifty-state/Louisiana/Louisiana_RS_9-315-19_schedule.html (schedule, parsed to data/state-tables/la.csv)",
    "data/source/fifty-state/Louisiana/Louisiana_RS_9-315-20_Worksheets_A_B.html (Worksheets A and B, with R.S. 9:315.9 cites)",
    "data/source/fifty-state/Louisiana/Louisiana_RS_9-315_principles.html (definitions of income, health premium)",
    "data/extracted/fifty-state/Louisiana/Louisiana_2024_Quadrennial_Report.pdf.txt (shared custody = approximately equal; 48-52% case law)",
]
CAP_NOTE = "The schedule stops at $50,000 combined monthly income; above that the $50,000 row is used (court discretion)."

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load():
    out = {}
    with open(os.path.join(_ROOT, "data", "state-tables", "la.csv")) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            out[int(r[0])] = [int(x) for x in r[1:]]
    return out


_TABLE = _load()


def basic_obligation(income, kids):
    k = min(max(kids, 1), 6)
    income = min(income, 50000)
    if income < 1050:
        return 0.0
    row = int(income // 50) * 50
    a = _TABLE[row][k - 1]
    if row >= 50000:
        return float(a)
    b = _TABLE[row + 50][k - 1]
    return a + (b - a) * (income - row) / 50.0


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    gp, gr = inp.payor_annual / 12, inp.recip_annual / 12
    comb = gp + gr
    sp, sr = gp / comb, gr / comb
    basic = basic_obligation(comb, kids)
    cc = inp.childcare_wk * 52 / 12
    pp, pr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    pn = inp.payor_overnights
    rn = 365 - pn
    if abs(pn - rn) <= 1:                      # approximately equal time: Worksheet B
        theo_p, theo_r = sp * basic * 1.5, sr * basic * 1.5
        l9_p, l9_r = theo_p * 0.5, theo_r * 0.5
        exp = cc + pp + pr
        # Zround5 (2026-11-29): Worksheet B line 12 deducts "each party's PROPORTIONATE SHARE of an expense owed directly
        # to a third party" and enters zero where the share is owed to the other parent. A parent who pays a premium
        # therefore deducts only his own share of it; the other's share stays owed to him. Deducting the whole premium
        # from each side and then subtracting the two column totals counted the premiums twice (+$201.35, not +$100.68).
        l13_p = l9_p + sp * exp - sp * pp
        l13_r = l9_r + sr * exp - sr * (pr + cc)   # child care is paid by the recipient
        return max(l13_p - l13_r, 0.0)
    total = basic + cc + pp + pr               # Worksheet A
    return max(sp * total - pp, 0.0)
