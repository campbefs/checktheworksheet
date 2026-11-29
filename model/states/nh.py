"""New Hampshire: RSA 458-C percentage-of-net table (income shares), DCSS 650 Worksheet and the 2026 DCSS s651
Guideline Calculation Table (effective 4/1/2026). Base support only. Added 2026-11-28 (engine batch 3).

The table already converts combined adjusted GROSS income to net (BCSS deducts federal tax and FICA at the
median of each $10 row), so the module needs no tax code. Worksheet:
  Line 4 gross (annual / 12); Line 6 adjusted gross (round 4, 2026-11-29: Line 5F = the obligor's actual cost of the
  CHILDREN's coverage is a deduction from his income; Line 8B = the obligee's, deducted on Line 9 only. Engine
  convention: the Inputs premiums are the children's coverage cost, so each is entered in full); Line 7A guideline
  amount for the row holding combined Line 6; Line 8A recipient's work-related child care reduces her Line 9
  (used only if inp.childcare_wk > 0); Line 10 proportional share of Line 9; Line 11 = share x Line 7A;
  Line 12 self-support reserve $1,729; Line 13 = payor Line 9 - 1,729; Line 14 = smaller of 11 and 13, $50 minimum.
The worksheet has NO overnight input (RSA 458-C:5 I(h) leaves a shared-time deviation to the court), so S1 = S2.
"""
import csv
import os

STATE = "New Hampshire"
SOURCES = [
    "data/source/fifty-state/New_Hampshire/New_Hampshire_guidelines_2026_book.pdf (2026 DCSS s651 table, pages 1-98 of the table; "
    "glossary p.1; transcribed to data/state-tables/nh.csv)",
    "data/source/fifty-state/New_Hampshire/New_Hampshire_worksheet_DCSS_s650.pdf (Lines 1-15 and instructions 5F, 8A, 8B, 12-15)",
    "data/source/fifty-state/New_Hampshire/New_Hampshire_RSA_458-C_statute.html (RSA 458-C:3 formula; 458-C:5 I(h) parenting-time deviation)",
]
CAP_NOTE = ("Combined adjusted gross income above $31,119/month is beyond the printed table; the top row is used "
            "(module's choice: the statute and worksheet give no extrapolation rule; amounts above are left to the "
            "court under RSA 458-C:5 I(a)(1), high-income adjustment, so the top row is the presumptive floor). "
            "Below $1,720 the first row is used.")
SSR = 1729.0   # 2026 self-support reserve, printed at the top of each table page

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "data", "state-tables", "nh.csv")


def _load():
    rows = []
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "lo":
                continue
            rows.append([float(x) for x in r])
    return rows


_ROWS = _load()


def _guideline(combined, kids):
    k = min(max(kids, 1), 4)
    col = {1: 7, 2: 9, 3: 11, 4: 13}[k]       # amount column
    row = _ROWS[0]
    for r in _ROWS:
        if r[0] <= int(combined):
            row = r
    return row[col]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    g_p = inp.payor_annual / 12
    g_r = inp.recip_annual / 12
    hp = inp.payor_premium_wk * 52 / 12     # Line 5F (obligor)
    hr = inp.recip_premium_wk * 52 / 12     # Line 8B (obligee)
    line6 = (g_p - hp) + g_r
    line7a = _guideline(line6, kids)
    line8c = inp.childcare_wk * 52 / 12 + hr
    line9_p = g_p - hp
    line9_r = g_r - line8c
    share = line9_p / (line9_p + line9_r)
    line11 = share * line7a
    line13 = line9_p - SSR
    line14 = min(line11, line13)
    if line13 < 50:
        line14 = 50.0
    return float(line14)
