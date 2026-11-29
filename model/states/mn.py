"""Minnesota: income shares on gross (PICS), Minn. Stat. 2025 ch. 518A. Base support only.
Added 2026-11-28 (engine batch 3).

Rules (SOURCES):
  * PICS = gross income (no non-joint-child credits modelled); combined PICS from the 518A.35 subd. 2 schedule,
    $100 bands, capped at the $20,000 row (subd. 3).
  * each parent's share of the combined basic obligation = PICS share (518A.34(b)(3)-(5)).
  * parenting expense adjustment 518A.36 subd. 2: A = fewer overnights, B = more;
    (A^3 x B's share - B^3 x A's share) / (A^3 + B^3), using approximate annual overnights; a negative result means
    A is the obligor. Applies at ANY court-ordered overnight count (continuous, no threshold).
  * medical support (518A.41 subd. 5): premiums are divided pro rata to PICS; each parent's contribution to the
    other's premium is netted against basic support. Net transfer = payor share x recipient premium - recipient
    share x payor premium.
  * child care (518A.40 subd. 1): the payor owes his PICS share of the recipient's work-related child care
    (the DHS child care credit table is not in the record, so no credit is subtracted: used only when
    inp.childcare_wk > 0).
  * 518A.42: ability to pay (self-support reserve = 120% of the federal poverty guideline for one person) and the
    minimum basic support table (subd. 2). The poverty figure is NOT in the Minnesota text: FPL_ONE is the 2025 HHS
    guideline for one person, carried as an outside constant that only matters for payors below about $1,900/month.
"""
import csv
import os

STATE = "Minnesota"
SOURCES = [
    "data/source/fifty-state/Minnesota/Minnesota_statute_518A.35_schedule.pdf (subd. 2 schedule, subd. 3 cap at $20,000; "
    "transcribed to data/state-tables/mn.csv)",
    "data/source/fifty-state/Minnesota/Minnesota_statute_518A.34_guideline_computation.pdf (para. (b) steps, (f) total)",
    "data/source/fifty-state/Minnesota/Minnesota_chapter_518A_full.html (518A.36 subd. 2 parenting expense adjustment; "
    "518A.40 subd. 1 child care; 518A.41 subd. 5 medical support; 518A.42 self-support and minimum support)",
]
CAP_NOTE = ("Combined PICS above $20,000/month: the presumptive basic obligation is that of $20,000 (518A.35 subd. 3); "
            "more is for the court on a showing under 518A.43.")
FPL_ONE = 15_650.0   # 2025 HHS poverty guideline, one person -- outside constant, see docstring

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "data", "state-tables", "mn.csv")


def _load():
    rows = []
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income_low":
                continue
            rows.append([int(x) for x in r])
    return rows


_ROWS = _load()
_MIN = {1: 50, 2: 60, 3: 70, 4: 80, 5: 90, 6: 100}


def _basic(combined, kids):
    kids = min(max(kids, 1), 6)
    row = _ROWS[0]
    for r in _ROWS:
        if r[0] <= combined:
            row = r
    return row[kids]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    pics_p = inp.payor_annual / 12
    pics_r = inp.recip_annual / 12
    comb = pics_p + pics_r
    sp = pics_p / comb
    sr = 1 - sp
    basic = _basic(comb, kids)
    sh_p, sh_r = sp * basic, sr * basic
    n_p = inp.payor_overnights
    n_r = 365 - n_p
    if n_p <= n_r:       # payor is parent A (fewer overnights)
        pe = (n_p ** 3 * sh_r - n_r ** 3 * sh_p) / (n_p ** 3 + n_r ** 3)
        payor_basic = -pe            # pe < 0 means A (the payor) owes
    else:                # payor is parent B (more overnights)
        pe = (n_r ** 3 * sh_p - n_p ** 3 * sh_r) / (n_p ** 3 + n_r ** 3)
        payor_basic = pe             # pe > 0 means B (the payor) owes
    prem_p = inp.payor_premium_wk * 52 / 12
    prem_r = inp.recip_premium_wk * 52 / 12
    medical = sp * prem_r - sr * prem_p
    cc = sp * inp.childcare_wk * 52 / 12
    total = payor_basic + medical + cc
    # 518A.42 subd. 1: ability to pay -- reduce medical, then child care, then basic to income available for support
    avail = pics_p - 1.2 * FPL_ONE / 12
    if payor_basic > 0 and avail < total:
        total = max(avail, _MIN[min(max(kids, 1), 6)])
    return float(max(0.0, total))
