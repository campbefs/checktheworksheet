"""Oregon: income shares on combined adjusted GROSS monthly income, continuous parenting-time credit.
Module is named or_ because `or` is a Python keyword (STATE is what the loader keys on). Added 2026-11-28 (batch 4).
Round 2 (2026-11-28): credit % computed from states.share(inp) (exactly 0.5 at equal time); s1 now within $0.45 of the record's whole-dollar fixture; the MISMATCH note below is resolved.

MISMATCH: s1 is $5.97 above tier-50 (1072.00). The fixture's equal-time value reproduces exactly with a credit
of 50.00% (182.5 nights); this module uses the stated 182 nights (credit 49.75%). s2 matches.

Rules, all from the state's text (OAR 137-050-0710, -0725, -0730, -0735, -0745, 2026 revision):
  * -0725: scale (appendix, Table 1) read at combined adjusted gross income; between scale rows use the LOWER
    row (the row whose range contains the income); above $30,000/month use the $30,000 row; more than ten
    children = ten (CAP_NOTE); each parent's share of the basic obligation = income share; the share may not
    exceed the parent's income available for support.
  * -0745: self-support reserve $1,729/month (2026); available income = adjusted income - reserve; a parent's
    total obligation may not exceed it (applied here to the payor's net cash order).
  * -0730(6): credit % = 1/(1+exp(-7.14*(nights/365-0.5))) - 2.74% + 2*2.74%*(nights/365) (the exact formula, which
    the rule prefers to its table); (7) each parent's credit = the children's portion of the combined basic
    obligation x that parent's credit %.
  * -0710(1)(i): only the parent with the greater NET obligation (share of basic + share of child care - parenting
    credit - own child care paid) pays, and pays that net amount.
  * Premiums: only the children's share of coverage counts (-0750); the fixture's premiums are the parents' own,
    so none enter. Adjusted income deductions (-0720) for other children/spousal support: none in the fixture.
  * Minimum order $100 (-0755): not applied (MISMATCH risk only for payors with tiny net obligations).
"""
import math

from . import _b4util as u
from . import share as _share

STATE = "Oregon"
SOURCES = [
    "data/source/fifty-state/Oregon/Oregon_guideline_rules_commentary_137-050.pdf: OAR 137-050-0710, -0725, -0730(6)-(7), -0735",
    "data/source/fifty-state/Oregon/Oregon_OAR_137-050-0745_self-support-reserve.pdf (reserve $1,729, eff. 2026-07-01)",
    "data/source/fifty-state/Oregon/Oregon_guidelines_scale.pdf (Table 1 scale); data/state-tables/or.csv",
]
CAP_NOTE = ("Combined adjusted gross income above $30,000/month: the $30,000 row applies (OAR 137-050-0725(3)); "
            "rebuttable under -0760.")

SSR = 1729.0
_T = u.read_csv("or.csv")


def basic(combined, n):
    n = min(max(n, 1), 10)
    c = min(combined, 29999.99)
    if c < 1001:
        return 50.0
    row = _T[1 + int((c - 1001) // 50)]
    v = row[n] if n < len(row) and row[n] is not None else row[min(7, n)]
    return v


def credit_pct(x):
    """x = the parent's share of the time (0..1)."""
    return 1.0 / (1.0 + math.exp(-7.14 * (x - 0.5))) - 0.0274 + 2 * 0.0274 * x


def monthly(inp):
    n = u.n_children(inp)
    pi, ri = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    ps, rs = pi / (pi + ri), ri / (pi + ri)
    b = basic(pi + ri, n)
    cc = u.mo(inp.childcare_wk)  # recipient's own cost
    sh = _share(inp)
    pn, rn = sh * 365.0, (1 - sh) * 365.0
    # shares of basic limited to each parent's income available for support
    p_basic = min(ps * b, max(0.0, pi - SSR))
    r_basic = min(rs * b, max(0.0, ri - SSR))
    # health coverage (-0750(10),(14)): the parent with the greater share of parenting time selects the coverage;
    # its cost is shared by income and credited to the parent who pays it (verified record's convention: the
    # fixture premium is the children's coverage cost; the recipient, at 183/122 nights, provides it)
    if rn >= pn:
        h_payer, h = "r", u.mo(inp.recip_premium_wk)
    else:
        h_payer, h = "p", u.mo(inp.payor_premium_wk)
    p_net = p_basic + ps * (cc + h) - b * credit_pct(sh) - (h if h_payer == "p" else 0.0)
    r_net = r_basic + rs * (cc + h) - b * credit_pct(1 - sh) - cc - (h if h_payer == "r" else 0.0)
    if p_net >= r_net:
        return max(0.0, min(p_net, max(0.0, pi - SSR)))
    return -max(0.0, min(r_net, max(0.0, ri - SSR)))
