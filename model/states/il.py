"""Illinois: income shares on NET income, 750 ILCS 5/505, HFS 2026 tables.

  * Net income = gross less the standardized tax amount, read from the 2026 Gross to Net Income Conversion Table
    (column for the parent WITH the majority of parenting time vs the parent without) -- 505(a)(3)(B),(C).
  * Basic obligation from the 2026 Schedule of Basic Obligations by combined monthly net income -- 505(a)(1.5);
    above the schedule's top row the basic obligation is not less than the top row (505(a)(3.5)).
  * Shared physical care (505(a)(3.8)): if EACH parent has 146 or more overnights, basic x 1.5, split by net-income
    share, each share x the other parent's fraction of overnights (overnights/365), then offset.
  * Otherwise: the obligor pays his net-income share of the basic obligation (the receiving parent's share is not paid).
  * Minimum obligation (505(a)(3.3a)): obligor gross at or below 75% of the federal poverty guideline for one person:
    $40 per child a month, at most $120 a month.
  * Child care (505(a)(3.7)): net of the federal credit, prorated by net-income share. The credit is not modelled
    (the verified record capped it by IRC 26(a) at $549 for TY2026); child care is outside the base-support scope.
  * Health premiums (round 4, 2026-11-29): worksheet line 18 is the actual premium attributable to the subject child,
    in the providing parent's column; line 19 = each premium x each parent's line 9 share. Provided by the obligor:
    the obligee's share is SUBTRACTED from the obligor's line 17; provided by the obligee: the obligor's share is
    ADDED to the obligation (Support Obligation worksheets, text under line 19). Engine convention: the Inputs premiums
    are the children's coverage cost, so each enters in full. The old record ignored them.
"""
import csv
import os

STATE = "Illinois"
SOURCES = [
    "data/source/fifty-state/Illinois/Illinois_750ILCS5-505_statute.html (505(a)(1.5), (3)(B)-(C), (3.3a), (3.5), (3.7), (3.8))",
    "data/source/fifty-state/Illinois/Illinois_2026_Gross_to_Net_Income_Conversion_Table.pdf (table)",
    "data/source/fifty-state/Illinois/Illinois_2026_Schedule_of_Basic_Obligations.pdf (table)",
    "data/source/fifty-state/Illinois/Illinois_Shared_Physical_Care_Support_Obligation_Worksheet.pdf (lines 9-17)",
]
CAP_NOTE = ("Gross above $30,024.99 a month is beyond the conversion table: net is extended along the table's last "
            "20-row slope. Combined net above $27,374.99 uses the schedule's top row (505(a)(3.5) sets that as the "
            "floor; the court may go higher). The federal poverty guideline in the minimum-order test is the 2025 "
            "figure ($15,650); the 2026 figure is not in the local sources.")
_POVERTY_1 = 15650.0   # HHS 2025 guideline, one person. Used only for the (3.3a) minimum order; not in local sources.

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _rows(name):
    out = []
    with open(os.path.join(_ROOT, "data", "state-tables", name)) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "low":
                continue
            out.append([float(x) for x in r])
    return out


_G2N = _rows("il_gross_to_net.csv")
_SCHED = _rows("il_schedule.csv")


def _lookup(rows, x):
    for r in rows:
        if r[0] <= x <= r[1] + 0.0099:
            return r
    return None


def net_monthly(gross, majority):
    col = 2 if majority else 3
    if gross < _G2N[0][0]:
        return gross
    r = _lookup(_G2N, gross)
    if r is not None:
        return r[col]
    last, prev = _G2N[-1], _G2N[-21]          # extend the table's own recent slope
    slope = (last[col] - prev[col]) / (last[0] - prev[0])
    return last[col] + slope * (gross - last[0])


def basic_obligation(combined_net, kids):
    k = min(max(kids, 1), 6)
    r = _lookup(_SCHED, combined_net)
    if r is None:
        r = _SCHED[-1] if combined_net > _SCHED[-1][1] else _SCHED[0]
    return r[1 + k]


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    pn, rn = inp.payor_overnights, 365 - inp.payor_overnights
    payor_major = pn > rn
    np_ = net_monthly(inp.payor_annual / 12, payor_major)
    nr = net_monthly(inp.recip_annual / 12, not payor_major)
    comb = np_ + nr
    sp, sr = np_ / comb, nr / comb
    basic = basic_obligation(comb, kids)
    if pn >= 146 and rn >= 146:
        shared = basic * 1.5
        a = shared * sp * (rn / 365)       # payor's calculated obligation
        b = shared * sr * (pn / 365)
        amt = a - b
    elif pn > rn:                           # payor has the majority but under 146 overnights for the other: other pays
        amt = -basic * sr
    else:
        amt = basic * sp
    if amt > 0 and inp.payor_annual / 12 * 12 <= 0.75 * _POVERTY_1:
        amt = min(40.0 * kids, 120.0)
    hp, hr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    amt += sp * hr - sr * hp   # line 19: payor owes his share of the recipient's premium less hers of his
    cc = inp.childcare_wk * 52 / 12
    if cc:
        amt += cc * sp   # the recipient pays the care; the payor owes his net-income share (credit not netted)
    return amt
