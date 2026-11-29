"""Kentucky: income shares on GROSS income, KRS 403.211-403.2122, worksheet CS-71 (effective July 15, 2024).

  * Combined monthly adjusted gross income; obligation from the Guidelines Table (KRS 403.212(9)) for the number of
    children. The table moves in $100 steps; income between rows is interpolated linearly (the guideline prints no
    rounding rule; this is the reading the earlier verified record used).
  * CS-71 lines 8-11: child care and the children's health premium are added to the table amount and split by income
    share; each parent is credited with what he pays the provider directly.  The fixture premiums are entered as the
    children's, as in that record.
  * Shared parenting time credit (KRS 403.2122): the obligor's days give an adjustment percentage (88-115 days 15%,
    116-129 20.5%, 130-142 25%, 143-152 30.5%, 153-162 36%, 163-172 42%, 173-181 48.5%, 182-182.5 50%) applied to the
    table obligation alone (worksheet line 7C) and subtracted from the obligor's share. Below 88 days: no credit.
  * Self-support reserve (403.212(5)(b)): an obligor at or below $1,100/$1,300/$1,400/$1,500/$1,600 (1/2/3/4-5/6+ children)
    pays on his own income alone; the lesser amount governs (5)(c). Minimum $60 a month (403.212(6)).
"""
import csv
import os

STATE = "Kentucky"
SOURCES = [
    "data/extracted/fifty-state/Kentucky/Kentucky_KRS_403.212_statute.pdf.txt (403.212(3), (5), (6), (9) table)",
    "data/extracted/fifty-state/Kentucky/Kentucky_KRS_403.2122_statute_justia_2024.txt (shared parenting time credit chart; fetched from Justia 2026-11-28)",
    "data/source/fifty-state/Kentucky/Kentucky_CS-71_worksheet_official.docx (lines 4-17)",
]
CAP_NOTE = ("Combined income above $30,000 a month is left to the court's discretion (403.212(7)); this module uses the "
            "$30,000 row.")

_SSR_LIMIT = {1: 1100, 2: 1300, 3: 1400, 4: 1500, 5: 1500, 6: 1600}
_CREDIT = [(88, 115, .15), (116, 129, .205), (130, 142, .25), (143, 152, .305), (153, 162, .36), (163, 172, .42),
           (173, 181, .485), (182, 182.5, .50)]

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load():
    out = {}
    with open(os.path.join(_ROOT, "data", "state-tables", "ky.csv")) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            out[int(r[0])] = [int(x) for x in r[1:]]
    return out


_TABLE = _load()


def table_obligation(income, kids):
    k = min(max(kids, 1), 6)
    income = min(max(income, 0.0), 30000.0)
    lo = int(income // 100) * 100
    hi = min(lo + 100, 30000)
    a, b = _TABLE[lo][k - 1], _TABLE[hi][k - 1]
    return a + (b - a) * (income - lo) / 100.0 if hi > lo else float(a)


def credit_pct(days):
    for lo, hi, p in _CREDIT:
        if lo <= days <= hi:
            return p
    return 0.0


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    gp, gr = inp.payor_annual / 12, inp.recip_annual / 12
    comb = gp + gr
    sp = gp / comb
    t = table_obligation(comb, kids)
    cc = inp.childcare_wk * 52 / 12
    pp, pr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    total = t + cc + pp + pr
    amt = sp * total - pp                                  # line 11B less the obligor's direct payment (line 9B)
    # the recipient pays the care provider, so the obligor has nothing to credit against the child care share
    pct = credit_pct(inp.payor_overnights)
    if pct:
        amt -= pct * t                                     # lines 14-15: percentage x the table obligation (line 7C)
    if gp <= _SSR_LIMIT.get(min(max(kids, 1), 6), 1600):   # self-support reserve, the lesser amount (5)(c)
        amt = min(amt, table_obligation(gp, kids))
    return max(amt, 60.0)
