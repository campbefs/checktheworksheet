"""South Carolina: income shares on combined adjusted GROSS monthly income; Worksheet C shared parenting (x1.5, offset)
with a graduated zone at 110-128 overnights. Added 2026-11-28 (batch 4).
Round 2 (2026-11-28): time share = states.share(inp), exactly 50% at equal time; the MISMATCH note below is resolved.

MISMATCH: s1 +$6.38 (got 1838.60, want 1832.22); s2 exact. Same class as NM/OK/OR: the fixture's equal-time value is
not the statute at 182/183 nights (it sits about $6 lower; 50.0% time on both sides gives 1830.6, also not exact).
The text is followed at 182/365.

Rules, all from the state's text (Child Support Guidelines booklet, Form 2819 updated 1/2024; Reg. 114-4710, 114-4730):
  * Worksheet A: combined adjusted gross monthly income (line 4C) read on the schedule (booklet pp.17-32, $750..$40,000
    in $50 rows, 1-6 children); each parent's share = own income / combined; obligor pays share x (basic + adjustments).
  * Between schedule rows the booklet says (section 10) the court 'is encouraged to extrapolate upwardly'. The module
    interpolates linearly between the two rows; this reproduces the verified record's s2 exactly. Reading it as 'use
    the next row up' instead gives +$3 at the fixture (s2 2672.19, the record's own attack-corrected figure).
  * Above $40,000 combined: same sentence; the module scales the $40,000 amount by combined / 40,000 (assumption).
  * Self-support reserve $1,010.50 (section 11): when the obligor's income and child count fall in the shaded area of
    the schedule, support is computed on the obligor's income only. Last shaded row per child column, read from the
    printed pages 17-18: 1 child $1,300, 2 $1,500, 3 $1,700, 4 $1,800, 5 $1,950, 6 $2,050 (module: shaded when
    obligor income <= that row; shading beyond page 18 appears absent).
  * 114-4730(A): shared physical custody = more than 109 overnights each. Worksheet C: basic x 1.5; each parent's share
    x the OTHER parent's time share; the two amounts offset.
  * 114-4730(A)(3): 110-128 overnights graduated: Worksheet A less (A - C) x factor, factor = (overnights - 109)/19
    (the printed table: 110 -> .0526 ... 122 -> .6842 ... 128 -> 1.000).
  * Adjustments (A line 6, C line 14): the fixture's weekly premiums are treated as premiums covering the children
    (as the verified record did); each parent's share of the total adjustments less what that parent paid directly
    is transferred. Work-related child care is paid by the recipient; the federal-credit reduction is not modelled.
"""
from . import _b4util as u
from . import share as _share

STATE = "South Carolina"
SOURCES = [
    "data/source/fifty-state/South_Carolina/South_Carolina_guidelines_booklet_2024_final.pdf: schedule pp.17-32; sec.10 (extrapolate upwardly), sec.11 (SSR $1,010.50); Reg. 114-4730(A)(1)-(5); Worksheets A, C and the 109-129 overnight worksheet (Form 2819 pp.32-37)",
    "data/state-tables/sc.csv",
]
CAP_NOTE = ("Combined gross monthly income above $40,000: the schedule ends; the booklet says the court is encouraged to "
            "extrapolate upwardly. Module scales the $40,000 amount by income/40,000.")

_T = u.read_csv("sc.csv")
_SHADE = [1300, 1500, 1700, 1800, 1950, 2050]


def basic(combined, n):
    n = min(max(n, 1), 6)
    scale = 1.0
    if combined > 40000:
        scale, combined = combined / 40000.0, 40000.0
    c = max(combined, 750.0)
    i = int((c - 750) // 50)
    lo = _T[i][n]
    if i + 1 >= len(_T) or c == _T[i][0]:
        return lo * scale
    frac = (c - _T[i][0]) / 50.0
    return (lo + (_T[i + 1][n] - lo) * frac) * scale


def _obligor_a(o_inc, other_inc, n, adj_total, o_paid):
    """Worksheet A amount the obligor (income o_inc) owes."""
    comb = o_inc + other_inc
    if o_inc <= _SHADE[min(n, 6) - 1]:
        return basic(o_inc, n)  # self-support reserve: obligor's income only
    share = o_inc / comb
    return share * (basic(comb, n) + adj_total) - o_paid


def monthly(inp):
    n = u.n_children(inp)
    pi, ri = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pi + ri
    pp, rp = u.mo(inp.payor_premium_wk), u.mo(inp.recip_premium_wk)
    cc = u.mo(inp.childcare_wk)
    adj = pp + rp + cc
    dp, dr = pp, rp + cc  # what each parent pays directly
    sh = _share(inp)
    pn, rn = sh * 365.0, (1 - sh) * 365.0
    ps, rs = pi / comb, ri / comb
    # signed Worksheet A: positive = payor pays
    wa = _obligor_a(pi, ri, n, adj, dp) if rn >= pn else -_obligor_a(ri, pi, n, adj, dr)
    if min(pn, rn) <= 109:
        return wa
    shared = 1.5 * basic(comb, n)
    wc = ps * shared * (1 - sh) - rs * shared * sh + ps * adj - dp
    low = min(pn, rn)
    if low < 129:
        f = min(1.0, (low - 109) / 19.0)
        return wa - (wa - wc) * f
    return wc
