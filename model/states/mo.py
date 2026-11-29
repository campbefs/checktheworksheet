"""Missouri: Form 14 (income shares on gross), effective 2026-01-01. Base support only.

Added 2026-11-28 (engine batch 3). Rules, all from the Form 14 directions (SOURCES):
  Line 1 gross income; Line 3 adjusted (no adjustments modelled: no maintenance or other orders);
  Line 4 each parent's share to the nearest tenth of a percent; Line 5 basic amount from the schedule,
  combined income rounded to the nearest $50 row ($25 and $75 round up); Line 6a recipient child care
  net of the child care tax credit (table + $250 / $500 monthly caps), 6b payor child care, 6c health
  insurance premium (each parent's own premium is entered as a cost of the children); Line 9 = Line 8
  x share; Line 10 credit = payor's own Line 7; Line 11 = Line 5 x overnight adjustment table, allowed
  only if the recipient's Line 3 income exceeds the self-support-reserve table for the number of
  children (or the payor's Line 3 less the presumed amount is at or below it); Line 12 = 9 - 10 - 11,
  floored at 0. Every worksheet entry is rounded to the nearest dollar (Direction A).

Not modelled (and stated): the shaded low-income double calculation (the shading is not in the extracted
text); maintenance / other-order adjustments; the court's discretion for a Line 11 credit above 34%.
"""
import csv
import os

STATE = "Missouri"
SOURCES = [
    "data/source/fifty-state/Missouri/Missouri_Form14_Worksheet_and_Directions_effective2026-01-01.pdf "
    "(Lines 1-12 and directions pp.1-34; Line 11 overnight table p.30; SSR gate table p.31; child care tax credit table p.21)",
    "data/source/fifty-state/Missouri/Missouri_Schedule_of_Basic_Child_Support_Obligations_2024_Review_effective2026-01-01.pdf "
    "(schedule; transcribed to data/state-tables/mo.csv)",
]
CAP_NOTE = ("Combined adjusted gross income above $40,000/month is outside the schedule; Form 14 comment (A)(3) "
            "leaves it to deviation. This module uses the top schedule row.")

_HERE = os.path.dirname(os.path.abspath(__file__))
_TABLE = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "data", "state-tables", "mo.csv")


def _load():
    rows = []
    with open(_TABLE) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "income":
                continue
            rows.append([int(x) for x in r])
    return rows


_ROWS = _load()

# Line 11 table: (low overnights, adjustment)
_ADJ = [(181, .34), (176, .33), (171, .32), (165, .31), (159, .30), (153, .29), (148, .28), (142, .27),
        (137, .25), (131, .23), (126, .20), (120, .17), (116, .15), (110, .13), (92, .10), (73, .09),
        (36, .06), (0, 0.0)]
_SSR = {1: 1750, 2: 2200, 3: 2550, 4: 2850, 5: 3100, 6: 3600}
# child care tax credit table: (upper bound of monthly gross income, pct); above the last row: .20
_CCTC = [(1250, .35), (1416, .34), (1583, .33), (1750, .32), (1916, .31), (2083, .30), (2250, .29),
         (2416, .28), (2583, .27), (2750, .26), (2916, .25), (3083, .24), (3250, .23), (3416, .22), (3583, .21)]


def _r(x):
    """Round to the nearest dollar, .50 upward (Direction A)."""
    return int(x + 0.5)


def _basic(combined, kids):
    kids = min(max(kids, 1), 6)
    # nearest $50 row; $25 and $75 round up
    row = int((combined + 25) // 50) * 50
    row = min(max(row, 1300), 40000)
    for r in _ROWS:
        if r[0] == row:
            return r[kids]
    raise ValueError(row)


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    g_p = _r(inp.payor_annual / 12)
    g_r = _r(inp.recip_annual / 12)
    comb = g_p + g_r
    sh_p = round(g_p / comb, 3)
    sh_r = round(1 - sh_p, 3)
    l5 = _basic(comb, kids)
    # 6a recipient child care net of the credit (one eligible child cap $250, more than one $500)
    cc = inp.childcare_wk * 52 / 12
    l6a = 0
    if cc > 0:
        elig = sum(1 for a in inp.ages if a < 13)
        cap = 250 if elig <= 1 else 500
        pct = .20
        for ub, p in _CCTC:
            if g_r <= ub:
                pct = p
                break
        l6a = _r(cc) - _r(min(cc, cap) * pct)
    l6c_p = _r(inp.payor_premium_wk * 52 / 12)
    l6c_r = _r(inp.recip_premium_wk * 52 / 12)
    l7_p = l6c_p
    l7_r = l6a + l6c_r
    l8 = l5 + l7_p + l7_r
    l9_p = _r(l8 * sh_p)
    l10 = l7_p
    adj = 0.0
    for lo, a in _ADJ:
        if inp.payor_overnights >= lo:
            adj = a
            break
    l11 = _r(l5 * adj)
    base = max(0, l9_p - l10)
    if l11 and not (g_r > _SSR[min(max(kids, 1), 6)] or (g_p - max(0, base) <= _SSR[min(max(kids, 1), 6)])):
        l11 = 0
    return float(max(0, l9_p - l10 - l11))
