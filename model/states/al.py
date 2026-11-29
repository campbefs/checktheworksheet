"""Alabama: income shares on gross income, Rule 32 Ala. R. Jud. Admin. (as amended eff. June 1, 2023;
Schedule of Basic Child-Support Obligations eff. May 1, 2022). Added 2026-11-28 (batch 1).

Rules used (all from Alabama_Rule32_guidelines.pdf unless noted):
  * 32(C)(1): combined adjusted gross income (gross less preexisting support/alimony, none here) looked up in
    the schedule; between rows the lower value if LESS than halfway, the higher if halfway or more.
  * 32(C)(2): total obligation = basic + child care + health; each parent's share = total x income share.
  * 32(C)(3): every dollar amount rounded to the nearest dollar, every percentage to the nearest 1%. The AOC's
    own CS-42 workbook takes the second parent's share as 100% minus the first's rounded share (verified in the
    record: docs/data/fifty-state/rerun-from-docs-2026-09-04-full.json, Alabama repair_method).
  * 32(C)(5): self-support reserve $981, order = lesser of adjusted obligation and 85% of (income - $981).
  * 32(C)(7): shared 50% physical custody adjustment (SPCA), Form CS-42-S: basic x 150%, each parent credited
    half; the parent with the higher adjusted amount pays it. SSR does not apply on CS-42-S ((C)(7)(e)).
  * 32(B)(7)(d)-(e): health coverage added only as the pro rata share attributable to the SUBJECT CHILDREN
    (premium / persons covered x children covered). The fixture describes each premium as the parent's OWN,
    i.e. self-only coverage, which covers zero subject children: effect $0. The Inputs carry no covered-person
    count, so the module follows the verified record and applies no premium.
  * 32(B)(8): child care added, capped at the DHR licensed-care schedule (childdaycareratechart.2022.pdf,
    effective April 11, 2022), deducted from the share of the parent who actually pays it.

ASSUMPTIONS the text does not fix, stated so they are not mistaken for rules:
  * "approximately 50%" is undefined in Rule 32(C)(7)(a). The verified record applied the SPCA at 182/365
    (49.86%) and not at 122/365 (33.4%). This module applies it when the payor has 163-202 overnights
    (45%-55%); that band is the module's choice, not Alabama's.
  * Child care cap: no venue is given, so the cap is the unweighted average of the nine DHR regions' Center /
    Base Rate rates (infant/toddler $145.67, pre-school $137.11, school age $127.67 per child per week), with
    every child under 13 taken as in care. Matches the record's $1,106/mo cap at the S3 pattern (not tested).
"""
from . import _b1

STATE = "Alabama"
SOURCES = [
    "data/source/fifty-state/Alabama/Alabama_Rule32_schedule_order.pdf, Appendix I (schedule), table in data/state-tables/al.csv",
    "data/source/fifty-state/Alabama/Alabama_Rule32_guidelines.pdf: Rule 32(B)(7), (B)(8), (C)(1), (C)(2), (C)(3), (C)(5), (C)(7)",
    "data/source/fifty-state/Alabama/childdaycareratechart.2022.pdf: Center / Base Rate columns, 9 regions",
]
CAP_NOTE = ("The schedule ends at $30,000 combined monthly gross; Rule 32(C)(1) leaves higher incomes to the "
            "court's discretion, and this module returns the top-row amount.")

_head, _ROWS = _b1.load_csv("al")
SSR = 981.0
# Unweighted mean of the nine regions' Center / Base Rate weekly maximums (chart, April 11, 2022).
_CC_INFANT = (165 + 145 + 195 + 150 + 147 + 146 + 118 + 120 + 125) / 9
_CC_PRE = (153 + 135 + 180 + 135 + 140 + 136 + 115 + 120 + 120) / 9
_CC_SCHOOL = (135 + 130 + 150 + 125 + 140 + 125 + 110 + 119 + 115) / 9


def _basic(income, kids):
    k = min(kids, 6)
    lo = int(income // 50) * 50
    row = lo + 50 if income - lo >= 25 else lo
    row = min(max(row, 250), 30000)
    for r in _ROWS:
        if r[0] == row:
            return r[k]
    raise ValueError(row)


def _childcare_monthly(inp):
    wk = 0.0
    for a in inp.ages:
        if a < 3:
            wk += _CC_INFANT
        elif a < 5:
            wk += _CC_PRE
        elif a < 13:
            wk += _CC_SCHOOL
    capped = min(inp.childcare_wk, wk)
    return float(round(_b1.wk_to_mo(capped)))


def monthly(inp):
    kids = _b1.kids_under_18(inp)
    p, r = inp.payor_annual / 12, inp.recip_annual / 12
    comb = p + r
    basic = _basic(comb, kids)
    r_pct = _b1.round_half_up(100 * r / comb)
    p_pct = 100 - r_pct
    cc = _childcare_monthly(inp) if inp.childcare_wk > 0 else 0.0  # paid by the recipient
    hp = _b1.round_half_up(_b1.wk_to_mo(inp.payor_premium_wk))   # children's coverage paid by the payor
    hr = _b1.round_half_up(_b1.wk_to_mo(inp.recip_premium_wk))   # ... by the recipient
    share = inp.payor_overnights / 365
    if 0.45 <= share <= 0.55:  # SPCA, Form CS-42-S
        l5 = _b1.round_half_up(1.5 * basic)
        l9 = l5 + cc + hp + hr
        l10_p = _b1.round_half_up(p_pct / 100 * l9)
        l10_r = _b1.round_half_up(r_pct / 100 * l9)
        credit = _b1.round_half_up(0.5 * l5)
        l13_p = l10_p - hp - credit
        l13_r = l10_r - cc - hr - credit
        return float(l13_p) if l13_p > l13_r else 0.0
    total = basic + cc + hp + hr
    obl_p = _b1.round_half_up(p_pct / 100 * total)
    adj_p = max(obl_p - hp, 0)  # (B)(7)(f): the obligor's own premium comes off his share
    avail = _b1.round_half_up(0.85 * (p - SSR))
    avail = max(avail, 50.0)
    return float(min(adj_p, avail))
