"""Kansas: income shares on GROSS income, Kansas Child Support Guidelines effective May 1, 2025 (Appendix I worksheet).

  * Child support income (II.C): domestic gross income, no tax deduction.
  * Gross obligation (IV.D, Appendix II): the schedule for the number of children, one amount per child by that child's
    age group (0-5, 6-11, 12-18), indexed by combined income rounded to the nearest listed row (VI.G rounding rule).
    Above the top $18,000 row the schedule's amount is the presumptive one and the extended formula is discretionary
    (IV.G); this module uses the $18,000 row.
  * Each parent pays his proportionate share (Line D.5). Primary residency parent keeps hers (IV.K).
  * Parenting time adjustment (IV.H.2): 35-39% of time 10%, 40-44% 20%, 45-49% 30% of the nonresidential parent's D.5.
    The guideline says the court "shall determine whether an adjustment is appropriate"; the table is applied when the
    payor has 35% or more.  At 122 of 365 nights (33.4%) there is none.
  * Equal parenting time (VI.F, Direct Expense Formula; the old Equal Parenting Time Formula may no longer be used):
    step 1 = (higher D.5 - lower D.5)/2; step 2 = 15% (7% / 10.5% at lower combined income) of Line D.4 for the parent
    NOT paying direct expenses.  The guidelines name no default; the payor is taken as the parent not paying them.
  * Health premiums (IV.I, worksheet F.1/F.2/I.1; round 4, 2026-11-29): the actual cost paid for the child is entered in
    the column of the parent paying it on Line F.1, added to the obligation and split by income share (F.2 = share x
    total), and the paying parent is credited on Line I.1 (I.2 = H.1 - I.1). Engine convention: the Inputs premiums are
    the children's coverage cost, so each is entered in full. The old record ignored them.
  * Work-related child care (IV.J): added to the obligation and split by income share; the care-credit netting the
    guideline asks for is not modelled.
"""
import csv
import os

STATE = "Kansas"
SOURCES = [
    "data/source/fifty-state/Kansas/2024-Child-Support-Guidlines-adopted-May-1-2025-clean.pdf (II.C, IV.A-K, VI.E-F; Appendix II schedules pp.30-41)",
    "data/source/fifty-state/Kansas/Kansas-Child-Support-Worksheet.pdf (Appendix I)",
]
CAP_NOTE = ("Combined income above $18,000 a month uses the $18,000 row (the presumptive amount); the extended formula "
            "above it is discretionary. The schedule PDF has no text layer for its tables: ks.csv was read by OCR and "
            "repaired with the schedule's own footnote ratios (see the header of data/state-tables/ks.csv).")

_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _load():
    sched = {}
    with open(os.path.join(_ROOT, "data", "state-tables", "ks.csv")) as f:
        for r in csv.reader(l for l in f if not l.startswith("#")):
            if r[0] == "children":
                continue
            sched.setdefault(int(r[0]), {})[int(r[1])] = (int(r[2]), int(r[3]), int(r[4]))
    return sched


_SCHED = _load()


def _age_col(age):
    return 0 if age <= 5 else (1 if age <= 11 else 2)


def gross_obligation(combined, ages):
    kids = min(max(len(ages), 1), 6)
    rows = _SCHED[kids]
    incomes = sorted(rows)
    inc = min(combined, incomes[-1])
    near = min(incomes, key=lambda x: (abs(x - inc), x))      # nearest listed row (VI.G rounding)
    return float(sum(rows[near][_age_col(a)] for a in ages))


def monthly(inp):
    ages = [a for a in inp.ages if a < 18]
    gp, gr = inp.payor_annual / 12, inp.recip_annual / 12
    comb = gp + gr
    sp, sr = gp / comb, gr / comb
    d4 = gross_obligation(comb, ages)
    d5p, d5r = sp * d4, sr * d4
    pn = inp.payor_overnights
    rn = 365 - pn
    cc = inp.childcare_wk * 52 / 12
    # the recipient pays the care (and, under equal time, the extra amount is split by share the same way)
    hp, hr = inp.payor_premium_wk * 52 / 12, inp.recip_premium_wk * 52 / 12
    # F.2 (share of total premiums) added; I.1 credits the payor with the premium he pays; the recipient's own is hers
    cc_share = (cc * sp if cc else 0.0) + sp * (hp + hr) - hp
    if abs(pn - rn) <= 1:                         # equal time: Direct Expense Formula, payor does not pay direct expenses
        step1 = abs(d5p - d5r) / 2
        pct = 0.07 if comb <= 4690 else (0.105 if comb < 8125 else 0.15)
        amt = (step1 if d5p >= d5r else -step1) + pct * d4
        return amt + cc_share
    frac = pn / 365
    if frac >= 0.35:
        adj = 0.10 if frac < 0.40 else (0.20 if frac < 0.45 else 0.30)
        d5p *= (1 - adj)
    return d5p + cc_share
