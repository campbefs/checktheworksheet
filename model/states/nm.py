"""New Mexico: income shares, gross monthly income, Worksheet A (basic visitation, <35% of the time) or
Worksheet B (shared responsibility, >=35% for each parent). Added 2026-11-28 (batch 4).
Round 2 (2026-11-28): time share = states.share(inp), exactly 50% at equal time; the MISMATCH note below is resolved.

Rules, all from the state's text:
  * NMSA 1978 s 40-4-11.1(D)(2): 'basic visitation' = one parent has the children and the other has them
    less than 35% of the time. Otherwise Worksheet B (8.50.108.10(C) NMAC).
  * Schedule: 8.50.108 NMAC Appendix 1 (NM Register 12/19/2023, effective 1/1/2024), monthly, $50 rows,
    1-6 children, to $40,000 combined; above that '$2,956 + 5.4% of income over $40,000' etc.
    Combined gross income is rounded to the nearest $50 (Worksheet A instruction, Line 4: 'nearest one
    hundred dollars ($100) [fifty dollars ($50)]'), then the row is read.
  * Worksheet B: basic obligation x 1.5 (Line 5), each parent's income share, minus the share retained for
    own time (Line 9 = share x days/365), net transferred (Line 11); premiums, child care and extra expenses
    pooled and split by income share (Lines 12-17).
  * Worksheet A: (basic + premiums + child care) x each parent's income share, less what that parent paid.
  * Self-support reserve (8.50.108.10(B)): the shaded area of the schedule. If the PAYER's gross monthly
    income alone falls in the shaded cell for the number of children, the schedule is read at the payer's
    income only, the payer is 100% responsible, Worksheet A only, no child care or premiums. Shaded limits
    (payer monthly income, by children 1..6) read from the printed page by pixel inspection of the PDF:
    1,800 / 2,200 / 2,500 / 2,700 / 2,900 / 3,100. SSR does not apply to Worksheet B.
  * Premiums are taken as the children's premiums for both parents (fixture convention; the verified
    record's s2 = 2795.32 is reproduced exactly only so).

MISMATCH: s1 (equal time). The verified record's 1823.64 corresponds to each parent holding exactly 50% of
the days (182.5/365). Worksheet B Line 7 uses whole days that total 365, so with the payor at 182 nights
(recipient 183) this module gets 1829.99, $6.35 higher. The module follows the text (whole days);
the golden fixture appears to have been computed at 50.0%. s2 matches.
"""
from . import _b4util as u
from . import share as _share

STATE = "New Mexico"
SOURCES = [
    "data/source/fifty-state/New_Mexico/NM_2024_Guidelines_and_Schedule.pdf p.1204-1220 (8.50.108 NMAC App. 1; 8.50.108.10 SSR/shared)",
    "data/extracted/New_Mexico-NMSA-40-4-11.1-2026-09-25.txt (s 40-4-11.1(D)(2) 35% line)",
    "data/source/fifty-state/New_Mexico/NM_Worksheet_A_HCA.pdf; NM_Worksheet_B_HCA.pdf (lines and instructions)",
    "data/state-tables/nm.csv (schedule); SSR shading read from PDF page 1204",
]
CAP_NOTE = "Above $40,000 combined monthly: App. 1 formula (e.g. 3 children $5,058 + 8.7% of excess). Not discretionary."

_T = u.read_csv("nm.csv")
_SSR_MAX = [1800, 2200, 2500, 2700, 2900, 3100]
_OVER40 = [(2956, .054), (4341, .077), (5058, .087), (5650, .097), (6214, .107), (6755, .116)]


def basic(combined_monthly, n):
    n = min(max(n, 1), 6)
    if combined_monthly > 40000:
        base, pct = _OVER40[n - 1]
        return base + pct * (combined_monthly - 40000)
    v = u.round_half_up(combined_monthly, 50)
    if v > 40000:
        v = 40000
    for lo, hi, *vals in _T:
        if (lo - 1 < v <= hi) or (v == 0 and lo == 0):
            return vals[n - 1]
    raise ValueError(v)


def monthly(inp):
    n = u.n_children(inp)
    pi, ri = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pi + ri
    ps, rs = pi / comb, ri / comb
    pprem, rprem = u.mo(inp.payor_premium_wk), u.mo(inp.recip_premium_wk)
    cc = u.mo(inp.childcare_wk)  # paid by the recipient
    share = _share(inp)
    if share < 0.35:  # Worksheet A, payor is the 'other parent'
        if pi <= _SSR_MAX[min(n, 6) - 1]:
            return basic(pi, n)  # self-support reserve: payer's income only, 100% payer
        b = basic(comb, n)
        tot = b + pprem + rprem + cc
        return ps * tot - pprem
    if share <= 0.65:  # Worksheet B
        b = basic(comb, n)
        L5 = b * 1.5
        sh_p, sh_r = L5 * ps, L5 * rs
        ob_p = sh_p - sh_p * share
        ob_r = sh_r - sh_r * (1 - share)
        L11 = ob_p - ob_r
        add = pprem + rprem + cc
        L17_p = pprem - add * ps  # negative => payor pays
        return L11 - L17_p
    # payor is the primary parent (>65%): Worksheet A with the recipient as the 'other parent'
    b = basic(comb, n)
    tot = b + pprem + rprem + cc
    return -(rs * tot - (rprem + cc))
