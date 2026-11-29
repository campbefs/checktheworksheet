"""Oklahoma: income shares on combined gross monthly income; 43 O.S. sections 118D, 118E, 119.
Added 2026-11-28 (batch 4).
Round 2 (2026-11-28): time share = states.share(inp), exactly 50% at equal time; the MISMATCH note below is resolved.

MISMATCH: s1 (equal time) is off by about $4.7 against tier-50 (1284.42). The fixture's value is what the statute
gives with each parent's time share taken as exactly one half (182.5/365); this module uses the statute's
overnights/365 with the fixture's 182 and 183 nights (recipient 183/365 = .5014, payor 182/365 = .4986). s2 matches.

Rules, all from the state's text (43 O.S., Title 43 complete, oklegislature.gov):
  * 118D(A)-(C): combined gross monthly income -> schedule (119.A) -> each parent's share by income.
  * 119.A: row lookup is 'equal to or above' (floor to the $50 row); 119.B: above $15,000 combined the schedule
    amount is the $15,000 row plus an additional amount set by the court (module: the $15,000 row, CAP_NOTE);
    119.C: more than six children uses the six-child column.
  * 118E parenting-time adjustment: presumptive when the lower-time parent has 121+ overnights. Combined base
    x factor (2 at 121-131 nights, 1.75 at 132-143, 1.5 at 144+); split by income; each parent's share x the
    OTHER parent's time share (overnights/365); offset; the larger pays the difference. No payment by a parent with
    more than 205 overnights. The order may never exceed the unadjusted amount (118E(D)(5)): at 122 nights the
    factor 2 would exceed it, so the unadjusted amount is the figure.
  * Premiums, 43 O.S. 118F(H) (Title 43 pp.92-93) (round 4, 2026-11-29): the
    actual premium for the child is allocated between the parents by adjusted gross income and added to the base
    obligation; if the obligor pays it he is credited the obligee's allocated share, if the obligee pays it the obligor
    pays his allocated share to her. Engine convention: the Inputs premiums are the children's premium cost, so each
    enters in full. Net effect on what the payor owes: + share x recipient's premium - recipient's share x his.
  * Child care (118G): the recipient's actual annual cost is shared by income and the payor's share added.
"""
from . import _b4util as u
from . import share as _share

STATE = "Oklahoma"
SOURCES = [
    "data/source/fifty-state/Oklahoma/Oklahoma_Title43_complete_oklegislature.pdf: 43 O.S. 118D (p.87-88), 118E (p.88-90), 118G, 119.A-C (pp.98-105)",
    "data/state-tables/ok.csv",
]
CAP_NOTE = ("Combined gross monthly income above $15,000: the $15,000 row plus an additional amount set by the court "
            "(43 O.S. 119.B). Module returns the mandatory $15,000 row amount.")

_T = u.read_csv("ok.csv")


def basic(combined, n):
    n = min(max(n, 1), 6)
    c = min(combined, 15000.0)
    if c < 650:
        return 50.0
    i = int((c - 650) // 50) + 1
    return _T[i][n]


def monthly(inp):
    n = u.n_children(inp)
    pi, ri = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    ps, rs = pi / (pi + ri), ri / (pi + ri)
    base = basic(pi + ri, n)
    cc = u.mo(inp.childcare_wk)
    full = ps * (base + cc)
    sh = _share(inp)
    pn, rn = sh * 365.0, (1 - sh) * 365.0
    hp, hr = u.mo(inp.payor_premium_wk), u.mo(inp.recip_premium_wk)
    prem = ps * hr - rs * hp   # H.2 / H.3: premium allocated by income, credited to the parent who pays it
    if pn < 121:
        return full + prem
    if rn < 121:  # payor is the majority parent; recipient would owe
        return -(rs * (base + cc)) + prem
    factor = 2.0 if min(pn, rn) <= 131 else 1.75 if min(pn, rn) <= 143 else 1.5
    adj = base * factor
    p_owes = ps * adj * (1 - sh)
    r_owes = rs * adj * sh
    net = p_owes - r_owes
    if pn > 205:
        return min(0.0, net) + prem
    return min(net, ps * base) + ps * cc + prem
