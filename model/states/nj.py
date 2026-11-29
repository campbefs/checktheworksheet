"""New Jersey: income shares on combined weekly NET income, Rule 5:6A Appendix IX (IX-A to IX-H), schedule effective
September 1, 2025. Added 2026-11-28 (engine batch 3). Base support only.

Rules (all weekly; monthly = weekly x 52 / 12):
  * Net income = weekly gross less the combined federal / NJ / Social Security / Medicare withholding from Appendix IX-H
    (single persons, 2026 weekly table; payor 0 allowances, the parent with primary residence claims one allowance per
    child for the child tax credit, as the worksheet's "eligible dependents" line describes). Above $5,800 weekly the
    last 10 rows' marginal rate is continued (outside the printed table).
  * Line 7 shares of combined net; Line 8 basic amount from Appendix IX-F (3,600 row above $3,600 combined: that is
    the minimum award, the court adds a discretionary amount, IX-F note; below $180 the $180 row).
  * Parent of primary residence (PPR) = more overnights; parent of alternate residence (PAR) = fewer.
  * Shared Parenting Worksheet (IX-D) when the PAR has at least 28% of the overnights: Line 11 fixed expenses =
    L8 x PAR share x 0.38 x 2; Line 12 = L8 + L11; Line 13 = share x L12; Line 14 variable = PAR share x L8 x 0.37;
    Line 15 = PAR L13 - L11 - L14; supplemental expenses (child care, children's premium) are shared by income and
    credited to the parent who paid (Lines 20-28); Line 29 = L15 + L28. Below 28% the Sole Parenting Worksheet (IX-C):
    PAR pays his share of the basic amount plus his net supplement; the discretionary parenting-time adjustment is not used.
  * The payor owes L29 if he is the PAR; if he is the PPR the PAR's obligation runs to him, so he owes nothing.
  * Self-support reserve (Lines 33-35): the order is capped at the obligor's net less 150% of the poverty guideline
    ($23,940/year, an OUTSIDE constant, 2026 HHS guideline for one person x 1.5) when the obligor falls below it.
  * Line 36 / IX-A para 14(d)-(e) (added round 2, 2026-11-28): no shared award if the PPR household's net (PPR net +
    the shared award) is below 2 x poverty for the household, here PPR + the children (weekly table in IX-A, 4 persons
    $1,237). At the fixture the recipient's net ($518) + the shared award (~$496) is ~$1,014 < $1,237 at BOTH 182 and
    122 nights, so the Sole Parenting Worksheet (IX-C) applies at both: the reason the record gives one amount.
    IX-C Line 20 (parenting-time credit) is not presumptive when the custodial household is below the same line
    (IX-A para 13(b)(3)) and is not used. Equal time uses share(inp) = 0.5 for the PAR's Line 10.
  * Residual vs the record: module 3,015.02 vs fixture 3,002.31 ($12.71, 0.4%), a net-income basis difference (the
    record did not use IX-H; its nets are not saved). See the fixture notes file.
  * The fixture's premiums are read as the children's premium (Line 17), paid by whoever pays it.
"""
import csv
import os

from . import share

STATE = "New Jersey"
SOURCES = [
    "data/source/fifty-state/New_Jersey/New_Jersey_App9F_schedule_of_awards_2025.pdf (Appendix IX-F, transcribed to data/state-tables/nj.csv)",
    "data/source/fifty-state/New_Jersey/New_Jersey_App9H_tax_withholding_tables.pdf (Appendix IX-H weekly single table, transcribed to data/state-tables/nj_tax.csv)",
    "data/source/fifty-state/New_Jersey/New_Jersey_App9D_shared_parenting_worksheet.pdf (Lines 1-36)",
    "data/source/fifty-state/New_Jersey/New_Jersey_App9C_sole_parenting_worksheet.pdf",
    "data/source/fifty-state/New_Jersey/New_Jersey_App9B_useofguidelines_2025.pdf (line instructions, 28% threshold, self-support reserve)",
]
CAP_NOTE = ("Combined weekly net above $3,600: IX-F says do not extrapolate; the $3,600 row is the minimum basic award and "
            "the court adds a discretionary amount (App. IX-A, Extreme Income Situations). This module returns the "
            "$3,600-row amount.")
POVERTY_150 = 23_940.0   # outside constant, see docstring
# App. IX-A para 14(d) table "Shared-Parenting Primary Household Net Income Thresholds (2.0 x 2025 Poverty
# Guideline)", weekly net by total persons in the PPR household (New_Jersey_App9A_considerations.pdf, p.12-13).
_HH_THRESHOLD = {2: 813.0, 3: 1025.0, 4: 1237.0, 5: 1448.0, 6: 1660.0, 7: 1871.0, 8: 2083.0}

_HERE = os.path.dirname(os.path.abspath(__file__))
_DIR = os.path.join(os.path.dirname(os.path.dirname(_HERE)), "data", "state-tables")


def _load(name, hdr):
    rows = []
    with open(os.path.join(_DIR, name)) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == hdr:
                continue
            rows.append([int(x) for x in r])
    return rows


_SCHED = _load("nj.csv", "income")
_TAX = _load("nj_tax.csv", "lo")


def _tax_week(gross_w, allowances):
    a = min(max(allowances, 0), 8) + 2
    if gross_w >= _TAX[-1][1]:
        last, prev = _TAX[-1], _TAX[-11]
        rate = (last[a] - prev[a]) / (last[0] - prev[0])
        return last[a] + rate * (gross_w - last[1])
    for r in _TAX:
        if r[0] <= gross_w < r[1]:
            return float(r[a])
    return 0.0


def _basic(comb_w, kids):
    k = min(max(kids, 1), 6)
    row = _SCHED[0]
    for r in _SCHED:
        if r[0] <= comb_w:
            row = r
    return float(row[k])


def monthly(inp):
    kids = sum(1 for a in inp.ages if a < 18)
    n_p = inp.payor_overnights
    n_r = 365 - n_p
    payor_is_par = n_p <= n_r
    g_p, g_r = inp.payor_annual / 52, inp.recip_annual / 52
    # allowances: the PPR carries the children
    a_p = 0 if payor_is_par else kids
    a_r = kids if payor_is_par else 0
    net_p = g_p - _tax_week(g_p, a_p)
    net_r = g_r - _tax_week(g_r, a_r)
    if inp.payor_net_monthly is not None:      # test hook (engine convention): monthly net replaces IX-H
        net_p = inp.payor_net_monthly * 12 / 52
    if inp.recip_net_monthly is not None:
        net_r = inp.recip_net_monthly * 12 / 52
    comb = net_p + net_r
    sh_p, sh_r = net_p / comb, net_r / comb
    l8 = _basic(comb, kids)
    prem_p, prem_r = inp.payor_premium_wk, inp.recip_premium_wk
    cc = inp.childcare_wk
    supp = cc + prem_p + prem_r                                  # Line 20
    par_share, par_paid = (sh_p, prem_p) if payor_is_par else (sh_r, prem_r + cc)
    par_time = share(inp) if payor_is_par else 1 - share(inp)
    l15 = par_share * l8                                         # IX-C sole: PAR's share of the basic amount
    ppr_net = net_r if payor_is_par else net_p
    if par_time >= .28:
        l11 = l8 * par_time * .38 * 2
        l13_par = par_share * (l8 + l11)
        l14 = par_time * l8 * .37
        l15_shared = l13_par - l11 - l14
        l29_shared = l15_shared + (par_share * supp - par_paid)
        # Line 36 / IX-A para 14(d)(1), 14(e): no shared award if the PPR household's net (PPR net + the shared
        # award) is below 2 x poverty for the household (PPR + the children); then a sole award is calculated.
        if ppr_net + l29_shared >= _HH_THRESHOLD[min(max(kids + 1, 2), 8)]:
            l15 = l15_shared
    l29 = l15 + (par_share * supp - par_paid)
    net_par = net_p if payor_is_par else net_r
    if not payor_is_par:
        return 0.0
    # Line 33-35 self-support reserve: obligor keeps at least 150% of the poverty guideline
    cap = max(0.0, net_par - POVERTY_150 / 52)
    return float(max(0.0, min(l29, cap)) * 52 / 12)
