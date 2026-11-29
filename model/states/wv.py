"""West Virginia: income shares on combined monthly adjusted GROSS income; extended shared parenting at 128+ days each.

W. Va. Code 48-13 (data/extracted/fifty-state/West_Virginia/West_Virginia_Code_Chapter48_Article13_Guidelines_for_Child_Support_Awards.pdf.txt):
  * 48-13-301 table (data/state-tables/wv.csv), $50 steps from $550 to $35,000, columns 1-6 children. The Code
    gives NO rule for a combined income that falls between two rows, so this module linearly interpolates between
    the two bracketing rows (module convention; round-down gives $1,723.50 at equal time and round-up $1,725.29
    for the same fixture, so the choice matters by about $1-2). Below $550: $50 (48-13-302). Above $35,000: not
    less than the $35,000 amount; the module uses the Code's optional formula, the $35,000 amount plus 8.8/12.9/
    15.3/16.9/18.3/19.6% of the excess for 1-6 children (48-13-303).
  * Worksheet A (48-13-403, 401-402, 404), used unless each parent has MORE than 127 days: payor's share of
    (basic obligation + all adjustments) less the payor's own adjustments; if the payor's adjusted gross income
    is under $2,600 the order is the lesser of that and 80% of income less the $997 self-support reserve (not
    under $50).
  * Worksheet B / 48-13-501 (each parent more than 127 days): basic obligation x 1.6, split by income share;
    each parent's obligation = their share x the OTHER parent's percentage of the 365 nights; the larger pays the
    difference. Additional direct expenses by income share with each parent's net share floored at $0.
  * Adjustments: work-related child care enters at 0.75 x actual (48-13-601(a)) when childcare_wk > 0 and the
    recipient's gross is at or above the 601(a) threshold; health premiums (48-13-602(b)) enter only as the
    children's portion of the premium. The Inputs premiums are each parent's own whole-policy premium with no
    covered-person count, so the children's portion cannot be derived and none is added (as in the verified record).
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402

STATE = "West Virginia"
SOURCES = [
    "data/extracted/fifty-state/West_Virginia/West_Virginia_Code_Chapter48_Article13_Guidelines_for_Child_Support_Awards.pdf.txt: 48-13-301 table (pp.10-29) -> data/state-tables/wv.csv; 302, 303 (pp.29-30)",
    "same file: 48-13-401 to 404 Worksheet A incl. $2,600 / $997 low-income step (pp.31-35); 48-13-501/502 extended shared parenting at more than 127 days, x1.6, Worksheet B (pp.36-38); 48-13-601 child care 0.75 and thresholds, 48-13-602 premiums (pp.40-41)",
]
CAP_NOTE = ("Above $35,000 combined: the 48-13-303 optional formula ($35,000 amount plus 8.8-19.6% of the excess) is used; "
            "the Code says only that the obligation may not be less than the $35,000 amount. Between table rows the module interpolates (the Code is silent).")
TABLE = "wv.csv"
TOP = 35000.0
EXCESS = {1: 0.088, 2: 0.129, 3: 0.153, 4: 0.169, 5: 0.183, 6: 0.196}
CC_THRESH = {1: 1150.0, 2: 1550.0, 3: 1750.0, 4: 1950.0, 5: 2150.0, 6: 2350.0}
SSR = 997.0


def _basic(combined, n):
    header, rows = tab.load(TABLE)
    keys = [r[0] for r in rows]
    if combined < keys[0]:
        return 50.0
    if combined >= TOP:
        return rows[-1][n] + EXCESS[n] * (combined - TOP)
    import bisect
    i = bisect.bisect_right(keys, combined) - 1
    a, b = rows[i], rows[i + 1]
    f = (combined - a[0]) / (b[0] - a[0])
    return a[n] + f * (b[n] - a[n])


def _cc_adj(cc_month, custodial_gross, n):
    return cc_month * (0.75 if custodial_gross >= CC_THRESH[n] else 1.0)


def _worksheet_a(pay, rec, n, cc_month, hp=0.0, hr=0.0):
    """Payor parent = the non-primary parent; the other parent carries the child care.
    Premiums (48-13-602(b)-(c), round 4 2026-11-29): added to the basic obligation, split by income,
    and the premium is deducted from the obligor's share if the obligor pays it."""
    comb = pay + rec
    sp = pay / comb
    adj_rec = _cc_adj(cc_month, rec, n)
    total = _basic(comb, n) + adj_rec + hp + hr
    order = sp * total - hp          # payor deducts the premium he pays
    if pay < 2600.0:
        order = min(order, max(0.8 * pay - SSR, 50.0))
    return order


def _worksheet_b(pay, rec, n, pay_nights, cc_month, hp=0.0, hr=0.0):
    comb = pay + rec
    sp, sr = pay / comb, rec / comb
    shared = 1.6 * _basic(comb, n)
    rec_nights = 365 - pay_nights
    p_obl = sp * shared * rec_nights / 365.0
    r_obl = sr * shared * pay_nights / 365.0
    basic = p_obl - r_obl
    adj_rec = _cc_adj(cc_month, rec, n)
    tot = adj_rec + hp + hr          # additional direct expenses incl. premiums (48-13-602(b))
    p_net = max(sp * tot - hp, 0.0)
    r_net = max(sr * tot - adj_rec - hr, 0.0)
    return basic + (p_net - r_net)


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pay, rec = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    cc = inp.childcare_wk * 52.0 / 12.0
    pn, rn = inp.payor_overnights, 365 - inp.payor_overnights
    hp, hr = inp.payor_premium_wk * 52.0 / 12.0, inp.recip_premium_wk * 52.0 / 12.0
    if min(pn, rn) > 127:
        return _worksheet_b(pay, rec, n, pn, cc, hp, hr)
    if pn < rn:
        return _worksheet_a(pay, rec, n, cc, hp, hr)
    return -_worksheet_a(rec, pay, n, 0.0, hr, hp)
