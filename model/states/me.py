"""Maine: income shares on GROSS income, 19-A M.R.S. ch. 63 (sections 2001-2012), worksheets FM-040 and FM-040-A.

  * Combined ANNUAL gross income -> Child Support Table (DHHS Ch. 6, 2023): a weekly amount PER CHILD in the column for the
    total number of children, taken from the row CLOSEST to combined income (FM-040 instruction 2); line 9c = number of
    children x that amount.  Rows are $600 apart to $360,000 and $400 apart above; top row $400,000.
  * Primary care (FM-040): each parent's obligation = income share x (line 9c + health insurance + child care); the
    non-primary parent is credited with what he pays directly (health insurance, child care).
  * Substantially equal care (19-A 2006(5)(D-1), FM-040-A): enhanced entitlement = 1.5 x line 9c, split by income share; the
    higher-income parent pays the LESSER of the difference of the two shares and his own share of the basic entitlement
    (as if the other were primary); insurance and child care are shared in proportion to incomes (a payor-paid expense is
    reduced by the lower-income parent's share).
  * The statute defines "substantially equal care" (2001(8-A)) with NO night count, so the module treats it as equal time:
    182 vs 183 nights.  Any lesser split is primary care with the recipient as primary provider.
  * The fixture premiums are entered as the children's.
"""
import csv
import os

STATE = "Maine"
SOURCES = [
    "data/extracted/fifty-state/Maine/Maine_2023_child_support_table_dhhs.pdf.txt (table, parsed to data/state-tables/me.csv)",
    "data/extracted/fifty-state/Maine/Maine_statute_title19A_ch63_2025.pdf.txt (2001(8-A), 2006(5)(D-1))",
    "data/extracted/fifty-state/Maine/Maine_worksheet_FM-040.pdf.txt and Maine_worksheet_FM-040A_supplemental.pdf.txt",
]
CAP_NOTE = ("The table ends at $400,000 combined annual gross income; above that 19-A M.R.S. 2006(5)(B) presumes the "
            "basic entitlement is NOT LESS than the $400,000 row and leaves more to the court, so the module uses "
            "the $400,000 row, the statutory floor (module's choice of the minimum).")

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load():
    out = {}
    with open(os.path.join(_ROOT, "data", "state-tables", "me.csv")) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            out[int(r[0])] = [int(x) for x in r[1:]]
    return out


_TABLE = _load()
_KEYS = sorted(_TABLE)


def per_child(income, kids):
    k = min(max(kids, 1), 6)
    best = min(_KEYS, key=lambda r: (abs(r - income), r))
    return _TABLE[best][k - 1]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    gp, gr = inp.payor_annual, inp.recip_annual
    comb = gp + gr
    sp, sr = gp / comb, gr / comb
    l9c = kids * per_child(comb, kids)
    cc = inp.childcare_wk
    pp, pr = inp.payor_premium_wk, inp.recip_premium_wk
    pn = inp.payor_overnights
    rn = 365 - pn
    if abs(pn - rn) <= 1:                                  # FM-040-A
        hi_share, lo_share = max(sp, sr), min(sp, sr)
        l15 = hi_share * l9c
        l19 = (hi_share - lo_share) * 1.5 * l9c
        l20 = min(l15, l19)
        exp = cc + pp + pr
        # expenses are shared by income; the payor is credited with what he pays directly (line 21)
        pay_exp = sp * exp - pp
        w = (l20 if sp >= sr else -l20) + pay_exp
        return max(w, 0.0) * 52 / 12
    total = l9c + pp + pr + cc                             # FM-040, payor is non-primary
    w = sp * total - pp
    return max(w, 0.0) * 52 / 12
