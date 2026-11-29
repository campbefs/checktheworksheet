"""Arkansas: income shares on gross income, Administrative Order 10 (2022 Ark. 185, amended). Added 2026-11-28
(batch 1).
Round 2 (2026-11-28): time share = states.share(inp). Remaining $1 against the record is the chart lookup between $50 rows (text silent) plus the AO 10 round-down to whole dollars; see data/fifty-state/engine-fixture-notes-conventions.json.

Rules used (data/extracted/fifty-state/Arkansas/Arkansas_AO10_2022Ark185_amend.pdf.txt):
  * Worksheet Parts I-IV (p.17-18): combined gross income -> Basic obligation from the monthly Family Support
    Chart (table in data/state-tables/ar.csv); each parent's share = income share; add-ons (child's health
    insurance, extraordinary medical, work-related child care) shared pro rata; the payor is credited the
    add-ons he pays himself (Line 12); the presumed order is rounded DOWN to a whole dollar (Step 5 example).
  * II.2 Shared Custody Adjustment: if time is approximately equal, the order is the larger parent's total
    obligation less the smaller's (offset); if each parent has at least 141 overnights but time is less than
    approximately equal, any credit is discretionary (none applied here); under 141 no adjustment.
  * II.3: payor gross income under $900 a month -> presumptive minimum order $125 (SSR area of the Chart).

Assumptions that are NOT in the text (flagged):
  * "approximately equal" is taken as 45% to 55% of overnights (the text gives no number); the fixture's 182
    nights is 49.9%.
  * Chart lookup between the $50 rows: the current text is silent; this module uses the row at or below the
    combined income (the superseded 2002 order said "use the lower figure"). The verified record instead
    interpolated linearly between rows (B = 2580.6 vs 2579 at $19,220), which is the whole of the gap below.
  * Premiums: both parents' premiums are treated as "the child's health insurance" (Line 6), as the verified
    record did; unlike AL/AZ, the Worksheet has no own-versus-child split to apply.
  * Chart begins at $1,100; below that the first row is used.

MISMATCH: $1.7 a month at each fixture (s1 2117 vs 2118.68, s2 2348 vs 2349.64): about $1.1 from the record's
chart interpolation (the text gives no interpolation rule) and the rest from rounding down to whole dollars.
"""
from . import _b1
from . import share as _share

STATE = "Arkansas"
SOURCES = [
    "data/extracted/fifty-state/Arkansas/Arkansas_AO10_2022Ark185_amend.pdf.txt: Section II.2 (shared custody), II.3 (SSR, $125 minimum), Worksheet p.17-18, Family Support Chart (data/state-tables/ar.csv)",
]
CAP_NOTE = ("Chart ends at $30,000 combined monthly gross income; this module uses the $30,000 row above it "
            "(the Guidelines treat amounts above as a court determination).")

_head, _ROWS = _b1.load_csv("ar")


def _basic(income, kids):
    income = min(income, 30_000.0)
    k = min(max(kids, 1), 6)
    row = _ROWS[0]
    for r in _ROWS:
        if r[0] <= income:
            row = r
    return row[k]


def monthly(inp):
    import math
    kids = _b1.kids_under_18(inp)
    p, r = inp.payor_annual / 12, inp.recip_annual / 12
    comb = p + r
    if p < 900:
        return 125.0
    ps = p / comb
    rs = 1 - ps
    basic = _basic(comb, kids)
    prem_p = _b1.wk_to_mo(inp.payor_premium_wk)
    prem_r = _b1.wk_to_mo(inp.recip_premium_wk)
    cc = _b1.wk_to_mo(inp.childcare_wk)
    extras = prem_p + prem_r + cc
    share = _share(inp)
    if 0.45 <= share <= 0.55:
        # Zround5 (2026-11-29): II.2 offsets only the Part II basic obligations ("deducting the smaller obligation from
        # the larger obligation as determined in Part II"); the add-ons then enter through the payor's Line 10 share
        # less Line 12, "obligor's line 9 only". The old code offset the add-ons too and credited the recipient's own
        # costs, which counted the premiums twice (+$201 instead of +$100.67 a month at the verified pair).
        order = (ps - rs) * basic + ps * extras - prem_p
    else:
        order = ps * (basic + extras) - prem_p
    return float(math.floor(max(order, 0.0)))
