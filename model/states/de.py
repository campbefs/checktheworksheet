"""Delaware: the Melson Formula, Family Court Rules 500-510 as printed on Form 509i (Rev 2/26) and its
instructions. Added 2026-11-28 (batch 1). Matches the verified record to the cent at both fixtures.

Rules used:
  * Rule 502 / Form 509i lines 4-8: net available income = gross monthly less allowable deductions and the Self
    Support Allowance ($1,600, Form 509i instructions Line 5); NO income tax or FICA is deducted (502(b)(1)).
    A parent supporting other children keeps 70% (no other children here).
  * Rule 503 / lines 9-14: primary share = net available / combined; primary need = Primary Support Allowance
    (1 child $800, each additional +$420; half-child $590, each additional half +$210) + child care + the
    child-coverage share of medical premiums (75%, 50% if the parent has other children); each parent owes
    share x need. Shared equal placement (at least 164 overnights each) counts each child as one half in each
    household (503(d)).
  * Rule 504 / lines 15-18: SOLA = (net available - primary obligation) x 12% / 17% / 21% (+2% per extra child);
    high-income offset: if either parent's SOLA base is $16,000 or more, 30% of the combined excess over
    $16,000 is subtracted from both (Form 509i line 16).
  * Rule 505 / lines 19-22, 24: gross obligation = primary + SOLA; each parent retains the primary allowance and
    per-child SOLA for the children in that household, the child care/premium they pay, and, if the OTHER
    parent has 80-124 overnights 10% (125-163: 30%) of the retained amount of the parent who has the children.
  * Rule 506: obligation capped at 50% of line 8 net available income; minimum order 20% of the primary
    allowance (one child: for one child; else two children), rounded to ten, not in shared or split placement;
    shared placement: no order under $50.

Assumption carried from the verified record (it reproduces both fixtures exactly): each parent's premium is for
a policy covering the children, so it is not deducted from income (502(c)(1) deducts only premiums for policies
that do NOT cover the children) and instead enters primary need at 75% (503(b)(3)), credited to the parent who
pays it. If the premiums were self-only, Rule 502(c)(1) would deduct them from income instead and the orders
fall about $60-70 a month (s1 2218.81, s2 3918.88).

Not rounded: Rule 502(a) says values are rounded to whole numbers; the verified record carried cents.
"""
from . import _b1

STATE = "Delaware"
SOURCES = [
    "data/extracted/fifty-state/Delaware/Delaware_Form509_worksheet_instructions.pdf.txt: Form 509i Rev 2/26, lines 5-24 (allowance $1,600, primary allowance table, SOLA table, $16,000 high-income line, overnight table)",
    "data/extracted/fifty-state/Delaware/Delaware_child_support_formula_rules500-510.pdf.txt: Rules 502-506 (pp. 57-62 of the Nov. 4, 2022 report)",
]
CAP_NOTE = ("No income ceiling; the High Income Offset (Form 509i line 16) reduces SOLA above $16,000 of net "
            "available income per parent.")

SSA = 1600.0
_SOLA = {1: .12, 2: .17, 3: .21}


def _allowance(nc):
    """Primary Support Allowance for nc children (nc may end in .5), Form 509i line 11."""
    if nc <= 0:
        return 0.0
    if nc == int(nc):
        return 800.0 + 420.0 * (nc - 1)
    # half-integer: 0.5 -> 590, each additional half +210
    halves = int(round(nc * 2))
    return 590.0 + 210.0 * (halves - 1)


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    p_inc = max(inp.payor_annual / 12 - SSA, 0.0)
    r_inc = max(inp.recip_annual / 12 - SSA, 0.0)
    tot = p_inc + r_inc
    ps, rs = p_inc / tot, r_inc / tot
    pm = _b1.wk_to_mo(inp.payor_premium_wk) * 0.75
    rm = _b1.wk_to_mo(inp.recip_premium_wk) * 0.75
    cc = _b1.wk_to_mo(inp.childcare_wk)  # paid by the recipient
    p_nights = inp.payor_overnights
    r_nights = 365 - p_nights
    shared = p_nights >= 164 and r_nights >= 164
    if shared:
        pk = rk = kids / 2.0
    elif p_nights > r_nights:
        pk, rk = float(kids), 0.0
    else:
        pk, rk = 0.0, float(kids)
    p_allow, r_allow = _allowance(pk), _allowance(rk)
    need = p_allow + r_allow + pm + rm + cc
    p_po, r_po = ps * need, rs * need
    p_base, r_base = max(p_inc - p_po, 0.0), max(r_inc - r_po, 0.0)
    excess = max(p_base - 16000.0, 0.0) + max(r_base - 16000.0, 0.0)
    if p_base >= 16000.0 or r_base >= 16000.0:
        off = 0.30 * excess
    else:
        off = 0.0
    pct = _SOLA.get(kids, .21 + .02 * (kids - 3) if kids > 3 else .12)
    p_sola = max(p_base - off, 0.0) * pct
    r_sola = max(r_base - off, 0.0) * pct
    per_child = (p_sola + r_sola) / kids if kids else 0.0
    p_ret = p_allow + pk * per_child
    r_ret = r_allow + rk * per_child
    # parenting-time adjustment: a parent with 80-163 overnights keeps a share of the OTHER parent's line 20
    def pt(n):
        if 80 <= n <= 124:
            return 0.10
        if 125 <= n <= 163:
            return 0.30
        return 0.0
    p_adj = pt(p_nights) * r_ret
    r_adj = pt(r_nights) * p_ret
    p_net = (p_po + p_sola) - p_ret - pm - cc * 0 - p_adj
    r_net = (r_po + r_sola) - r_ret - rm - cc - r_adj
    order = p_net
    cap = (0.50 * p_inc)
    order = min(order, cap)
    if shared:
        if order < 50.0:
            order = 0.0
    else:
        floor = 0.20 * _allowance(1 if kids == 1 else 2)
        floor = round(floor / 10.0) * 10.0
        if p_nights < r_nights and order < floor:
            order = min(floor, cap)
    return max(order, 0.0)
