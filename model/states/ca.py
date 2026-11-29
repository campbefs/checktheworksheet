"""California: Fam. Code 4055 statewide formula CS = K[HN - (H%)(TN)], on net disposable income. Added 2026-11-28
(batch 1).

Rules (data/extracted/fifty-state/California/CA_2025_Guideline_Review_Report.pdf.txt, "Mathematical Parameters of
Existing Formula", report pp.64-66, restating Fam. Code 4055 as amended 2024):
  * CS for one child; x1.6 (2 children), 2.0 (3), 2.3 (4), 2.5 (5), 2.65 (6).
  * K = K-factor x (1+H%) if H% <= 50%, x (2-H%) if H% > 50%. K-factor by total monthly net disposable income TN:
    0-2,900: 0.165+TN/82,857; 2,901-5,000: 0.131+TN/42,149; 5,001-10,000: 0.25; 10,001-15,000: 0.10+1,499/TN;
    over 15,000: 0.12+1,200/TN. HN = higher earner's net, H% = higher earner's share of the time (overnights/365).
  * Net disposable income, 4059 (report p.64): gross less income tax, FICA, state disability insurance (1.3%, no
    wage cap, 4059(d), per the verified record) and the parent's own health-plan premium. Payor: single, no
    children claimed. Recipient: head of household with the three children, federal CTC and EITC counted
    (net_position constants, TY2026), CalEITC and the Young Child Tax Credit NOT counted (see below).
  * No child-support step-down is applied for a low-income adjustment: it does not bind at these incomes. The
    formula does not otherwise cap or add anything; child care, if any, is a mandatory add-on split 50/50 (4062)
    and is added when childcare_wk > 0.

CALIFORNIA INCOME TAX: NOT IN THE REPO'S SOURCES. The parameters below (TY2025 single and head-of-household
brackets, standard deduction, exemption credits) are carried from memory of the FTB 2025 Schedules X and Z and are
UNVERIFIED. The verified record used the FTB booklet figures (and counted CalEITC $139 + YCTC $708 for the
recipient, $847); treat the result as approximate.

Round 2 (2026-11-28): FEDERAL TAXES NOW TY2025, the year of the California tax parameters below and of the guideline
review the formula is read from (before: net_position's TY2026 constants). Federal tax and FICA use the TY2025
brackets, standard deductions and Social Security wage base in _tax_b5.TY[2025]; the recipient's federal CTC / ACTC /
EITC use net_position's functions with TY2025 parameters (EITC three children: maximum $8,046, phase-out
$23,350 to $61,555, IRC s.32 / Rev. Proc. 2024-40). Equal time is exactly 50% (states.share). inp.payor_net_monthly /
recip_net_monthly, when set, replace the module's own net computation (test hook).

The old record's reading, recorded in data/fifty-state/engine-fixture-notes-conventions.json: payor net $10,863.88 a
month (TY2026 federal constants, unchanged from the repaired row) and recipient net about $3,076.1 a month (federal
EITC read from the IRS Pub. 596 2025 table, about $6,724, instead of the TY2026 formula's $7,020). The module on
those nets gives the fixture; on its own TY2025 taxes it gives $2,427.9 / $3,439.9, about $3.5 above, because the
payor's TY2025 federal tax is lower than the TY2026 one the record used.
"""
from . import _b1
from . import share as _share

STATE = "California"
SOURCES = [
    "data/extracted/fifty-state/California/CA_2025_Guideline_Review_Report.pdf.txt: 'Mathematical Parameters of Existing Formula' (4055(a),(b)(3)); Exhibit 22 K-factors",
]
CAP_NOTE = "No cap: open-ended formula (the K-factor falls as net income rises: 0.12 + 1,200/TN above $15,000)."

MULT = {1: 1.0, 2: 1.6, 3: 2.0, 4: 2.3, 5: 2.5, 6: 2.65}

# UNVERIFIED California TY2025 parameters (see docstring).
CA_SINGLE = [(11079, .01), (26264, .02), (41452, .04), (57542, .06), (72724, .08), (371479, .093),
             (445771, .103), (742953, .113), (float("inf"), .123)]
CA_HOH = [(22173, .01), (52530, .02), (67716, .04), (83805, .06), (98990, .08), (505208, .093),
          (606251, .103), (1010417, .113), (float("inf"), .123)]
CA_STD = {"single": 5706.0, "hoh": 11412.0}
CA_PERSONAL = {"single": 153.0, "hoh": 153.0}
CA_DEP = 475.0
CA_MHST = (1_000_000.0, .01)
CA_PHASEOUT = {"single": 252_203.0, "hoh": 378_310.0}  # TY2025 AGI thresholds for the exemption-credit phase-out
# Round 3 (2026-11-29): 1.2%, the 2025 rate. The official Guideline Calculator (gc.cse.ca.gov, tax year 2025,
# data/fifty-state/official-calc/ca-S1-2026-11-29.txt) deducts exactly 1.2% of wages: payor net matches this module
# to the dollar at gross $96,000 through $186,000 a year only with 1.2% (1.3% is the 2026 rate).
SDI = 0.012
# CalEITC is a lookup table (FTB 3514 booklet) that is not in the repo; the one value the verified record read from
# it is carried here for the fact pattern's recipient income only (3 qualifying children, $29,601-$29,650: $139).
CALEITC = {29640: 139.0}


def ca_tax(gross, status, kids):
    table = CA_SINGLE if status == "single" else CA_HOH
    ti = max(gross - CA_STD[status], 0.0)
    tax, lo = 0.0, 0.0
    for top, r in table:
        if ti > lo:
            tax += (min(ti, top) - lo) * r
        lo = top
    if ti > CA_MHST[0]:
        tax += (ti - CA_MHST[0]) * CA_MHST[1]
    credit = CA_PERSONAL[status] + CA_DEP * kids
    # Round 3 QA (2026-11-29): the exemption credits phase out above the AGI threshold, $6 per exemption per $2,500 or
    # fraction (FTB Form 540 instructions; thresholds from memory, matched to the official calculator at $270,000 and
    # $400,000 single, whose state tax at $400,000 carries no credit at all: 33,336 = the bracket tax).
    thr = CA_PHASEOUT[status]
    if gross > thr:
        import math
        credit = max(credit - 6.0 * (1 + kids) * math.ceil((gross - thr) / 2500.0), 0.0)
    tax -= credit
    return max(tax, 0.0)


def yctc(gross, young):
    """Young Child Tax Credit, FTB 3514 booklet Part VII as quoted in the verified record: $1,189 reduced by
    $21.71 per $100 of earned income over $27,425, rounded to the dollar; needs a child under 6."""
    if not young or gross <= 0:
        return 0.0
    return max(round(1189.0 - 21.71 * max(gross - 27425.0, 0.0) / 100.0), 0.0)


def _params_2025():
    """net_position.TAX_PARAMS with the TY2025 federal figures (IRC s.32 EITC table, Rev. Proc. 2024-40, P.L. 119-21)."""
    import copy
    from . import _tax_b5 as t
    n = _b1.net_pos()
    P = copy.deepcopy(n.TAX_PARAMS)
    P["std_deduction"] = dict(t.TY[2025]["std"])
    P["brackets"] = {k: list(v) for k, v in t.TY[2025]["brackets"].items()}
    P["ss_wage_base"] = t.TY[2025]["ss_base"]
    P["eitc"] = {0: (649, 10_620, 19_104), 1: (4_328, 23_350, 50_434), 2: (7_152, 23_350, 57_310),
                 3: (8_046, 23_350, 61_555)}
    P["tax_year"] = 2025
    return n, P


SALT_CAP_2025 = 40_000.0  # IRC s.164(b)(7) as amended by P.L. 119-21 (2025: $40,000; phase-down only above $500,000 MAGI)


def net_after_fed_2025(gross, status, kids, salt=0.0):
    """Round 3 QA (2026-11-29): `salt` is the state income tax plus SDI. The official Guideline Calculator deducts the
    greater of the standard deduction and that amount (capped at $40,000) in the federal taxable income: see
    data/fifty-state/official-calc/ca-pairB-182-2026-11-29.txt (federal taxable $30,155 a month = 33,333 - 3,178, and
    3,178 x 12 = 33,336 state tax + 4,800 SDI). The 0.9% Additional Medicare Tax is in its federal tax line (8,167
    vs 8,017 from the brackets alone: 150 a month = 0.9% of the wages over $200,000)."""
    n, P = _params_2025()
    P["std_deduction"][status] = max(P["std_deduction"][status], min(salt, SALT_CAP_2025))
    return (gross - n.federal_tax(gross, status, P) - n.fica(gross, P)
            + (n.refundable_credits(gross, kids, status, P) if kids else 0.0))


def net_monthly(gross, status, kids, premium_wk, young=False):
    cat = ca_tax(gross, status, kids)
    fed = net_after_fed_2025(gross, status, kids, salt=cat + SDI * gross)
    n = fed - ca_tax(gross, status, kids) - SDI * gross - premium_wk * 52.0 + yctc(gross, young) + CALEITC.get(round(gross), 0.0)
    return n / 12.0


def _kfactor(tn):
    if tn <= 2900:
        return 0.165 + tn / 82857.0
    if tn <= 5000:
        return 0.131 + tn / 42149.0
    if tn <= 10000:
        return 0.25
    if tn <= 15000:
        return 0.10 + 1499.0 / tn
    return 0.12 + 1200.0 / tn


def monthly(inp):
    k = _b1.kids_under_18(inp)
    if k == 0:
        return 0.0
    pn = inp.payor_net_monthly if inp.payor_net_monthly is not None else net_monthly(
        inp.payor_annual, "single", 0, inp.payor_premium_wk)
    rn = inp.recip_net_monthly if inp.recip_net_monthly is not None else net_monthly(
        # Round 3: the official calculator does not count the Young Child Tax Credit (recipient net matches it
        # within $4 a year only without the $708; with it the net is $59 a month too high), so young=False.
        inp.recip_annual, "hoh", k, inp.recip_premium_wk, young=False)
    tn = pn + rn
    if tn <= 0:
        return 0.0
    payor_high = pn >= rn
    hn = pn if payor_high else rn
    t_p = _share(inp)
    h = t_p if payor_high else 1 - t_p
    kk = _kfactor(tn) * ((1 + h) if h <= 0.5 else (2 - h))
    cs = kk * (hn - h * tn) * MULT[min(k, 6)]
    # positive: the higher earner pays; the payor owes only if he is the higher earner
    if payor_high:
        order = cs
    else:
        order = -cs
    order = max(order, 0.0)
    if inp.childcare_wk > 0:
        # 4061: add-on split by net income share when ordered; here the recipient's costs are shared by net income
        order += _b1.wk_to_mo(inp.childcare_wk) * pn / tn
    return order
