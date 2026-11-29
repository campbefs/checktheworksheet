"""Maryland: income shares on gross income, Md. Code Fam. Law 12-204 (version effective July 1, 2022), and
Worksheet A / B (CC-DR-034 / 035). Base support only. Added 2026-11-28 (engine batch 3).
Round 2 (2026-11-28): time share = states.share(inp), exactly 50% at equal time (Worksheet B Line 7); the MISMATCH note below is resolved.

Rules (all from SOURCES):
  * adjusted actual income = gross monthly (no alimony / other-order adjustments modelled).
  * basic obligation from the 12-204(e) schedule at the combined income, extrapolated to the NEXT HIGHER row
    (12-204(c)); above $30,000/month the court has discretion (12-204(d)); this module uses the top row.
  * adjusted basic obligation = basic x 1.5 (12-204(f)) when shared physical custody applies.
  * shared physical custody = each parent keeps the children MORE than 25% of the year, i.e. at least 92
    overnights (12-201(n)); below that Worksheet A (sole custody: payor owes his income share of basic).
  * Worksheet B: each parent's share of the adjusted obligation x the OTHER parent's time share = theoretical
    obligation; 25%-30% adjustment table (+10% ... +2%) on the parent with 92-109 overnights; the parent owing
    the greater amount owes the difference (12-204(m)(3)).
  * health insurance premiums (12-204(h)(1), (m)(4)): the premium each parent pays is divided between the parents
    pro rata to income; the other parent pays his or her share to the parent who incurred it. Net transfer =
    payor share x recipient's premium - recipient share x payor's premium (the Worksheet C result).
  * the shared-custody order may not exceed the Worksheet A (sole custody) amount (12-204(m)(5); Worksheet B Line 16).
  * MISMATCH at S1 ($8.15/month): this module gives $2,317.69 at 182/183 overnights (Worksheet B Line 7 divides
    ACTUAL overnights by 365: 49.86% / 50.14%); the verified record's $2,309.54 is exactly what results from a
    nominal 50%/50% split. S2 (122 overnights) matches to the cent ($3,295.11). No parameter was tuned.
  * work-related child care: added to the basic obligation and divided pro rata (12-204(g), (m)(4)); the
    recipient pays it, so the payor owes his share. Used only when inp.childcare_wk > 0.
"""
from . import share as _share
import csv
import math
import os

STATE = "Maryland"
SOURCES = [
    "data/source/fifty-state/Maryland/Maryland_FL_12-204_statute.pdf (2022 version: (c) next higher row, (d) above schedule, "
    "(e) schedule transcribed to data/state-tables/md.csv, (f) x1.5, (g) child care, (h)(1) health insurance, (l) sole custody, "
    "(m) shared physical custody incl. the 25%-30% adjustment, (m)(5) cap)",
    "data/source/fifty-state/Maryland/Maryland_FL_12-201_statute.pdf ((n) shared physical custody: more than 25% of the year)",
    "data/source/fifty-state/Maryland/Maryland_worksheetB_CCDR035.pdf (Lines 1-16 and Worksheet C)",
]
CAP_NOTE = ("Combined adjusted actual income above $30,000/month: FL 12-204(d) leaves the amount to the court's discretion; "
            "this module uses the top schedule row.")

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "data", "state-tables", "md.csv")


def _load():
    rows = []
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            rows.append([int(x) for x in r])
    return rows


_ROWS = _load()
_STEP = 50


def _basic(combined, kids):
    kids = min(max(kids, 1), 6)
    row = int(math.ceil(combined / _STEP - 1e-9)) * _STEP   # next higher row (12-204(c))
    row = min(max(row, _ROWS[0][0]), _ROWS[-1][0])
    for r in _ROWS:
        if r[0] == row:
            return r[kids]
    raise ValueError(row)


def _adj(overnights):
    # 12-204(m)(2)(ii): applies to a parent with at least 92 and not more than 109 overnights
    if 92 <= overnights <= 94:
        return .10
    if 95 <= overnights <= 98:
        return .08
    if 99 <= overnights <= 102:
        return .06
    if 103 <= overnights <= 105:
        return .04
    if 106 <= overnights <= 109:
        return .02
    return 0.0


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    inc_p = inp.payor_annual / 12
    inc_r = inp.recip_annual / 12
    comb = inc_p + inc_r
    s_p = inc_p / comb
    s_r = 1 - s_p
    basic = _basic(comb, kids)
    cc = inp.childcare_wk * 52 / 12            # paid by the recipient
    prem_p = inp.payor_premium_wk * 52 / 12
    prem_r = inp.recip_premium_wk * 52 / 12
    # expenses: payor's share of the recipient's costs, less the recipient's share of the payor's premium
    exp_net = s_p * (prem_r + cc) - s_r * prem_p
    # Worksheet A (sole custody): payor's share of basic, plus expenses
    sole = s_p * basic + exp_net
    n_p = inp.payor_overnights
    n_r = 365 - n_p
    sh = _share(inp)
    if sh > .25 and (1 - sh) > .25:
        adjusted = 1.5 * basic
        # Lines 8-9: each parent's share of the adjusted obligation x the OTHER parent's time share
        th_p = s_p * adjusted * (1 - sh)
        th_r = s_r * adjusted * sh
        # Lines 10-11: the 25%-30% adjustment multiplies the Line 9 amount of the parent with 92-109 overnights
        th_p += th_p * _adj(n_p)
        th_r += th_r * _adj(n_r)
        base = th_p - th_r
        order = base + exp_net
        return float(max(0.0, min(order, sole)))
    return float(max(0.0, sole))
