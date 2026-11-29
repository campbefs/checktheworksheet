"""Colorado: income shares on adjusted gross income, C.R.S. 14-10-115 as amended by HB25-1159 (effective
March 1, 2026). Added 2026-11-28 (batch 1).

Sources (all in the repo):
  * Schedule of basic obligations, 14-10-115(7)(b): data/source/fifty-state/Colorado/Colorado_HB25-1159_enacted.pdf
    (a scanned image PDF). OCR'd with tesseract at 200 and 300 dpi, the two passes merged cell by cell
    (data/state-tables/co.csv, monthly dollars, combined monthly adjusted gross income in $50 steps, one to six
    children). EIGHT cells were garbled in both passes and were rebuilt from the row above/below
    (all strictly monotone in the column; rows 50 and 550 and 18850, 24450, 27700, 28450, 32400, 34250).
  * Parenting Time Table, 14-10-115(8)(h) (same bill, pp.27-31): data/state-tables/co_ptt.csv, overnights
    -> credit %. 361 of 366 entries read directly; 11, 111, 128, 145 and 311 were unreadable and are linearly
    interpolated from the neighbouring entries (flagged interpolated=1; none is at 122/182/183).
  * Shared overnight rule, 14-10-115(8)(b) (bill p.26): total obligation = each parent's basic obligation
    (their income share of the schedule amount) plus their income share of child care and the insurance
    premium; the parenting time credit (total BASIC obligation x that parent's credit %) is deducted from each
    parent's share of the basic obligation; the parent owing more pays the difference; the result may not exceed
    what the same parent would owe with no overnights.
  * Child care 14-10-115(9): net child care added to the basic obligation and shared by income.
    Health insurance (10)(b)-(d): premium for the children added and shared; deducted from the obligor's share
    if the obligor pays it. Engine convention 2026-11-29: the Inputs premiums are the children's coverage, so both count.
  * Low income (bill p.4-6): self-support reserve = minimum wage x 29 h x 50 wk / 12; the minimum wage used is
    Colorado's 2026 $15.16 (NOT in the repo's primary sources; the record cites a secondary source), so the
    reserve is $1,831.83 a month. Obligor above the reserve: shown adjusted via the bill's 80/85/89/92/94/95%
    of the difference per child count. This does not bind at the fact pattern's incomes.

Overnights: the payor has payor_overnights, the recipient 365 - payor_overnights.

Uncertainties: the schedule is interpolated linearly between the $50 rows (the verified record did the same);
whether the schedule above $40,000 combined is non-presumptive is not modelled (the table tops out and the
$40,000 row is used above that).
"""
from . import _b1
from . import is_equal as _is_equal, share as _share

STATE = "Colorado"
SOURCES = [
    "data/source/fifty-state/Colorado/Colorado_HB25-1159_enacted.pdf: new 14-10-115(7)(b) schedule, (8)(b), (8)(h) parenting time table (OCR)",
    "data/extracted/fifty-state/Colorado/Colorado_CRS_Title14_2025.pdf.txt: 14-10-115(9) child care, (10) health insurance",
]
CAP_NOTE = ("Schedule tops out at $40,000/month combined adjusted gross income; the $40,000 row is used above "
            "that. The shared-time order never exceeds the no-overnights amount (8)(b).")

_head, _ROWS = _b1.load_csv("co")
_h2, _PTT = _b1.load_csv("co_ptt")
CREDIT = {int(r[0]): r[1] for r in _PTT}
MIN_WAGE_2026 = 15.16
SRR = MIN_WAGE_2026 * 29 * 50 / 12
LOW_PCT = {1: 0.80, 2: 0.85, 3: 0.89, 4: 0.92, 5: 0.94, 6: 0.95}


def _basic(combined, k):
    k = max(1, min(6, k))
    col = k
    if combined <= _ROWS[0][0]:
        return _ROWS[0][col] * combined / _ROWS[0][0]
    if combined >= _ROWS[-1][0]:
        return _ROWS[-1][col]
    lo, hi = 0, len(_ROWS) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _ROWS[mid][0] <= combined:
            lo = mid
        else:
            hi = mid
    a, b = _ROWS[lo], _ROWS[hi]
    return a[col] + (b[col] - a[col]) * (combined - a[0]) / (b[0] - a[0])


def monthly(inp):
    k = _b1.kids_under_18(inp)
    if k == 0:
        return 0.0
    p_inc = inp.payor_annual / 12.0
    r_inc = inp.recip_annual / 12.0
    comb = p_inc + r_inc
    if comb <= 0:
        return 0.0
    p_sh = p_inc / comb
    r_sh = 1 - p_sh
    basic = _basic(comb, k)
    # (10)(b)-(d) (round 4, 2026-11-29): engine convention = the Inputs premiums are the children's coverage cost, so
    # the whole amount is attributable to the children. Both are added to the basic obligation and shared by
    # income; the obligor's own comes off his share, the obligee's needs no further adjustment ((10)(d)); in shared
    # time the premium is credited to the parent actually paying it.
    ppay = _b1.wk_to_mo(inp.payor_premium_wk)
    rpay = _b1.wk_to_mo(inp.recip_premium_wk)
    prem = ppay + rpay
    care = _b1.wk_to_mo(inp.childcare_wk)
    addon = prem + care
    # obligor low-income adjustment (above the reserve) applied to the obligor's basic share
    p_basic = p_sh * basic
    if p_inc > SRR:
        sched_p = _basic(comb, k)
        diff = LOW_PCT[min(k, 6)] * (p_inc - SRR)
        p_basic = min(p_basic, diff) if p_inc < SRR * 3 else p_basic
    p_ov = inp.payor_overnights
    if _is_equal(inp):
        # Colorado's own equal-time rule is its Parenting Time Table row: 182 nights for the payor and 183 for the
        # recipient (49.75% / 50.25%). The table is keyed on whole nights, so 182.5 would KeyError.
        p_ov = 182
    r_ov = 365 - p_ov
    shared = p_ov > 92 and r_ov > 92

    def credit(n_nights):
        return CREDIT[int(round(n_nights))]
    if not shared:
        total = p_basic + p_sh * addon
        # premium paid by the obligor is credited against his share: (10)(d)
        total -= ppay
        return max(total, 0.0)
    # Zround5 (2026-11-29): only the BASIC obligations are offset (8)(b). The add-ons are one settlement, not two
    # crossing debts: 14-10-115(10)(d) deducts the premium from the obligor's share of the total obligation if the
    # obligor pays it, and "if the obligee is actually paying the premium, no further adjustment is necessary". The old
    # code also credited the recipient's premium and child care in her column and subtracted her column, which counted
    # the premiums twice (+$201.36 instead of +$100.68 at the verified pair, equal time).
    p_owed = p_basic - basic * credit(p_ov) / 100.0
    r_owed = r_sh * basic - basic * credit(r_ov) / 100.0
    order = p_owed - r_owed + p_sh * addon - ppay
    nosleep = p_basic + p_sh * addon - ppay
    return max(min(order, nosleep), 0.0)
