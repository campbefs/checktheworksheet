"""Nevada: percentage of the obligor's GROSS monthly income, NAC 425.115 (tiers), 425.140 (joint custody offset).
Added 2026-11-28 (engine batch 3). Base support only.

Rules:
  * Each parent is an obligor on his or her own gross monthly income. Percentages by children and income tier:
    1 child 16/8/4, 2: 22/11/6, 3: 26/13/6, 4: 28/14/7, each child beyond four adds 2/1/0.5 points; the first
    tier is income up to $6,000/month, the second $6,000-$10,000, the third above $10,000 (NAC 425.140).
  * Joint physical custody (each parent at least 146 overnights = 40%): each parent's obligation is computed and
    the lower is subtracted from the higher (NAC 425.115(3)); otherwise the non-primary parent pays his obligation.
  * Minimum of $100 per child per month (NRS 125B.080(1)(a)) for the payor; the NAC "low income" tier is not modelled
    (the payor's gross is above it at every income this engine is run at).
"""
STATE = "Nevada"
SOURCES = [
    "data/extracted/NAC-425-nevada-2026-09-25.txt (NAC 425.115, 425.140)",
    "data/source/fifty-state/Nevada/Nevada_Child_Support_Worksheet_2026.pdf (Joint Custody section: subtract the lower "
    "earning parent's amount from the higher)",
    "data/source/fifty-state/Nevada/Nevada_Guidelines_Review_Report_2016.pdf (146-day / 40% joint custody line)",
]
SOURCES.append("data/extracted/NAC-425-nevada-2026-09-25.txt NAC 425.130 (child care): 'The court must consider the "
                "reasonable costs of child care paid by either or both parties and make an equitable division thereof.' "
                "No percentage or table exists (also Guideline Committee agenda 2024-11-15 item 5); the equitable "
                "division is modelled as a gross-income pro rata share, an assumption, not a formula in the rule.")
CAP_NOTE = ("NAC 425.140 sets a maximum monthly obligation per child that is adjusted every July 1; it is not in the "
            "record, so no cap is applied (the percentage tiers run on all income).")

_PCT = {1: (16, 8, 4), 2: (22, 11, 6), 3: (26, 13, 6), 4: (28, 14, 7)}


def _base(gross, kids):
    k = max(kids, 1)
    if k <= 4:
        a, b, c = _PCT[k]
    else:
        a, b, c = (x + (k - 4) * d for x, d in zip(_PCT[4], (2, 1, .5)))
    t1 = min(gross, 6000)
    t2 = min(max(gross - 6000, 0), 4000)
    t3 = max(gross - 10000, 0)
    return (a * t1 + b * t2 + c * t3) / 100


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    g_p = inp.payor_annual / 12
    g_r = inp.recip_annual / 12
    n_p = inp.payor_overnights
    n_r = 365 - n_p
    p = _base(g_p, kids)
    if n_p >= 146 and n_r >= 146:
        r = _base(g_r, kids)
        base = float(max(0.0, p - r))
    else:
        base = float(max(p, 100.0 * kids))
    # NAC 425.130: "The court must consider the reasonable costs of child care paid by either or both parties and
    # make an equitable division thereof." No formula; modelled as division in proportion to gross income
    # (the recipient paid it, so the payor owes his gross-income share). Judgement call: see SOURCES note.
    if inp.childcare_wk > 0 and g_p + g_r > 0:
        base += g_p / (g_p + g_r) * inp.childcare_wk * 52 / 12
    return base
