"""Georgia: income shares on gross income, O.C.G.A. 19-6-15 as amended by SB 454 (effective 2026-01-01).

Steps implemented (statute subsection in brackets):
  (b)(1)-(3)  monthly gross income; combined adjusted gross income (no self-employment tax / preexisting order here)
  (b)(4),(o)  basic child support obligation (BCSO) from the table, nearest $50 row, one to six children
  (b)(5)      each parent's pro rata share of the BCSO
  (b)(5.1),(g)(2)(B)  parenting time adjustment, the eight enacted steps: raise each parent's court-ordered days to
              the 2.5 power, cross-multiply with the other parent's BCSO share, divide by the sum, add to the
              noncustodial parent's share.  Applied exactly as written: algebraically this is
              BCSO x NCPdays^2.5 / (NCPdays^2.5 + CPdays^2.5), which does not depend on income shares. The statute's
              own prose at (g)(1)(B) says the adjustment can depend on relative income; the enacted steps do not.
  (h),(b)(6)  health premiums for the child and work-related child care are prorated by the flat income shares and
              added to each parent's share; a parent's direct payment is credited (Schedule D).
  (i.1),(p)   low-income adjustment: the lesser of the presumptive amount and the table amount.
Noncustodial parent = the parent with the child fewer than half the nights ((a)(14)(A)).  A negative NCP amount
means the custodial parent pays ((b)(9)).

Premiums (round 4, 2026-11-29): (h)(2) adds the child's premium as an additional expense, prorated by income share
and credited to the parent who pays it; the engine convention is that the Inputs premiums are the children's coverage
cost, so both enter in full. The record's S1 ,671.47 / S2 .07 ignored them. No fixture exists for Georgia
(held out of tier-50); the independent computations in data/fifty-state/rerun-from-docs-2026-09-04-full.json give
S1 $1,671.47 and S2 $510.07 with the same literal formula, which this module reproduces.
"""
import csv
import os

from . import is_equal as _is_equal, share as _share

STATE = "Georgia"
SOURCES = [
    "data/source/fifty-state/Georgia/OCGA-19-6-15-effective-01-01-2026.pdf "
    "((a)(14), (b)(1)-(9), (g)(2)(B), (h), (i.1), (o) table, (p) low-income table)",
    "data/source/fifty-state/Georgia/19-6-15-BCSO-table-07-01-2024.pdf (table, 16 pp.)",
]
CAP_NOTE = ("Combined adjusted gross income above $40,000 a month is the table's top row; the statute leaves higher "
            "incomes to a high-income deviation (i)(2)(A), so the $40,000 row is carried. Below $800 the $800 row.")

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load(name):
    out = {}
    with open(os.path.join(_ROOT, "data", "state-tables", name)) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            out[int(r[0])] = [int(x) if x else None for x in r[1:]]
    return out


_BCSO = _load("ga_bcso.csv")
_LOW = _load("ga_lowincome.csv")
_LOW_RATE = {1: .19, 2: .24, 3: .25, 4: .26, 5: .27, 6: .28}


def _nearest50(x):
    return int((x + 25) // 50 * 50)


def _bcso(combined, kids):
    row = min(max(_nearest50(combined), 800), 40000)
    return float(_BCSO[row][min(max(kids, 1), 6) - 1])


def _low_income_amount(income, kids):
    """The (p) table amount, or None if the parent's income is at/above the top of the table for this child count."""
    k = min(max(kids, 1), 6)
    if income <= 1500:
        return _LOW_RATE[k] * income
    col = [(i, v[k - 1]) for i, v in _LOW.items() if v[k - 1] is not None]
    top = max(i for i, _ in col)
    if income >= top:
        return None
    row = min(max(_nearest50(income), 1550), top)
    return float(_LOW[row][k - 1])


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    pm, rm = inp.payor_annual / 12, inp.recip_annual / 12
    comb = pm + rm
    bcso = _bcso(comb, kids)
    sp, sr = pm / comb, rm / comb
    # Equal time (states.share = exactly 0.5): the payor is the noncustodial parent by convention (182 v 183), and
    # each parent's days are 182.5.
    payor_is_ncp = _is_equal(inp) or inp.payor_overnights < 365 / 2
    d_p, d_r = _share(inp) * 365.0, (1 - _share(inp)) * 365.0
    if payor_is_ncp:
        d_n, d_c, s_n, s_c = d_p, d_r, sp, sr
    else:
        d_n, d_c, s_n, s_c = d_r, d_p, sr, sp
    n_share, c_share = bcso * s_n, bcso * s_c
    a, b = d_n ** 2.5, d_c ** 2.5
    # (g)(2)(B)(i)-(viii): step (vii) gives L = n + (a*c - b*n)/(a+b) = BCSO*a/(a+b), the NCP's expenses during his
    # time. (g)(1)(B): the adjustment REDUCES the NCP's share, so the NCP's adjusted obligation is n - L (Schedule C
    # line 6 shows -L; worksheet line 8 = line 5 + line 6). Fixed 2026-11-29 against the Commission's own worked
    # example (data/fifty-state/official-calc/ga-csc-using-parenting-time-adj-2026-11-29.pdf: BCSO 1,777, shares
    # 1,107.43/669.57, NCP 120 days, adjustment -255.46, line 8 = 414.11). Before, L itself was used as the obligation.
    ncp_basic = n_share - (n_share + (a * c_share - b * n_share) / (a + b))
    # Schedule D (h), (h)(2): child care (paid by the recipient) and the children's health premiums (each parent's own,
    # engine convention 2026-11-29: the Inputs premiums are the children's coverage cost, so all of it is
    # attributable to the child) are additional expenses prorated by income share; a parent's direct payment is credited.
    cc = inp.childcare_wk * 52 / 12
    hp, hr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    addons = cc + hp + hr
    ncp_paid = hp if payor_is_ncp else (cc + hr)                     # what the NCP already pays directly
    ncp = ncp_basic + s_n * addons - ncp_paid                        # prorated share, less what the NCP already paid
    # (i.1) low-income adjustment on the paying parent's presumptive amount
    n_inc = pm if payor_is_ncp else rm
    c_inc = rm if payor_is_ncp else pm
    payer_amt = abs(ncp)
    payer_inc = n_inc if ncp > 0 else c_inc
    lim = _low_income_amount(payer_inc, kids)
    if lim is not None:
        payer_amt = min(payer_amt, lim)
    owed_by_ncp = payer_amt if ncp > 0 else -payer_amt
    return owed_by_ncp if payor_is_ncp else -owed_by_ncp
