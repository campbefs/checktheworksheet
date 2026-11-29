"""Arizona: income shares on gross "Child Support Income", Arizona Child Support Guidelines (eff. Jan 1, 2022,
revised Sept 21, 2022). Added 2026-11-28 (batch 1).

Rules used (child-support-guidelines-2022.pdf, the file's own section numbers):
  * III.A.1: schedule row closest to Combined Adjusted Child Support Income; exactly halfway rounds UP.
    III.A.1.c: above $30,000 a month the $30,000 amount is the presumptive Basic Obligation (CAP_NOTE).
  * III.B.2: Older Child Adjustment, +10% of the Basic Obligation for children 12 or older, prorated by the
    share of children who are 12+ (the guideline's own 1-of-3 example: Basic/3 x 10%).
  * III.B.3: medical insurance adjustment counts only the cost attributable to the child. Engine convention
    2026-11-29 (round 4): the Inputs premiums ARE each parent's cost of the CHILDREN's coverage, so the whole
    amount is the cost attributable to the children (III.B.3.b.i). It is added to the Basic Obligation, shared
    by income, and subtracted from the share of the parent who pays it (Section IX examples, Leslie / Reese).
  * III.B.4: childcare paid so a parent can work is added to the Basic Obligation in full.
  * IV / V.D: Combined Obligation split by income share; the parent exercising parenting time gets a credit =
    Basic Child Support Obligation (Section III.A figure, NOT the adjusted/combined one) x the Parenting Time
    Table percentage for that parent's days, subtracted from that parent's proportionate share.
  * VI: a parent who pays an add-on directly is credited it; here the recipient pays child care and the payor
    pays nothing directly, so no credit applies to the payor.
  * VIII: Self-Support Reserve = 80% of monthly full-time Arizona minimum wage ($12.15 x 40 x 52 / 12 = $2,106;
    80% = $1,685, as printed in the guideline's examples); the order is limited to the payor's income less the
    reserve (the guideline says the court "may" reduce; applied here as a cap, it never binds at the fixture).

Not rounded: the guideline's own worksheet rounds only the final award to whole dollars (X.A.4); the verified
record carried cents, and so does this module.
Parenting time: the payor is the less-time parent when payor_overnights <= 182; with more nights than the
recipient the recipient would pay, and this module returns 0.
"""
from . import _b1
from . import is_equal as _is_equal

STATE = "Arizona"
SOURCES = [
    "data/source/fifty-state/Arizona/child-support-guidelines-2022.pdf: III.A (schedule, table in data/state-tables/az.csv), III.B.2-4, IV, V.D (Parenting Time Table), VI, VIII",
]
CAP_NOTE = ("III.A.1.c: above $30,000 combined monthly income the $30,000 row is the presumptive Basic "
            "Obligation; a court may go higher on request.")

_head, _ROWS = _b1.load_csv("az")
SSR = 1685.0
# Parenting Time Table (V.D): (low day, adjustment)
_PTT = [(0, 0.0), (20, 0.025), (35, 0.05), (50, 0.075), (70, 0.10), (85, 0.15), (100, 0.175),
        (115, 0.20), (130, 0.25), (143, 0.325), (153, 0.40), (164, 0.50)]


def _ptt(days):
    pct = 0.0
    for lo, p in _PTT:
        if days >= lo:
            pct = p
    return pct


def _basic(income, kids):
    income = min(income, 30_000.0)
    k = min(kids, 6)
    best = None
    for r in _ROWS:
        d = abs(r[0] - income)
        # closest row; exactly halfway rounds up (later row wins on a tie)
        if best is None or d < best[0] or (d == best[0] and r[0] > best[1][0]):
            best = (d, r)
    return best[1][k]


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    p, r = inp.payor_annual / 12, inp.recip_annual / 12
    comb = p + r
    basic = _basic(comb, kids)
    older = sum(1 for a in inp.ages if 12 <= a < 18)
    older_adj = basic / kids * 0.10 * older if kids else 0.0
    cc = _b1.wk_to_mo(inp.childcare_wk)
    hp, hr = _b1.wk_to_mo(inp.payor_premium_wk), _b1.wk_to_mo(inp.recip_premium_wk)
    total = basic + older_adj + cc + hp + hr
    p_share = total * p / comb
    if inp.payor_overnights > 182 and not _is_equal(inp):
        return 0.0
    credit = basic * _ptt(182 if _is_equal(inp) else inp.payor_overnights)
    order = p_share - credit - hp   # III.B.3 / examples: the payor's own premium comes off his share
    order = min(order, max(p - SSR, 0.0))
    return max(order, 0.0)
