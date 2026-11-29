"""Tennessee: income shares on combined monthly ADJUSTED GROSS income (the schedule embeds the tax adjustments);
variable-multiplier parenting-time credit from 92 days.

Tenn. Comp. R. & Regs. 1240-02-04 (data/extracted/fifty-state/Tennessee/Tennessee_guidelines_1240-02-04_20211001.pdf.txt):
  * AGI (.02(1), .04(4)): a wage earner's AGI is gross income (only self-employment tax is deducted; FICA and
    withholding are built into the schedule, .03(3)(b)3).
  * .04(6): BCSO from the schedule (data/state-tables/tn.csv, rule .09) for the COMBINED AGI, "round up to the next
    amount of combined Adjusted Gross Income" ($50 rows); above $28,250 the rule's footer: top row plus
    6.81/7.22/7.77/8.05/8.66% of the excess for 1/2/3/4/5+ children.
  * .04(7): parenting-time adjustment. ARP = the parent with the children under 50% of the time; in an equal split
    the Father/Parent 2 is deemed the ARP, taken here as the payor (module convention). From 92 days the
    variable multiplier = days x .0109589 (2/182.5) is applied to the BCSO; the extra cost (BCSO x (multiplier - 1))
    is split by income share and the PRP's share is credited against the ARP's share of the BCSO. ARP's PCSO =
    PI(ARP) x BCSO - PI(PRP) x BCSO x (multiplier - 1); a negative result means the PRP pays the ARP (.04(7)(f)).
    Equal-parenting (182/183 nights) is the rule's own "Fifty-Fifty" category and is taken as 182.5 days.
  * Additional expenses (.04(8)-(9) pro rata by income share): premiums and work-related child care are added to
    the total and each parent is credited for what they pay. The Inputs premiums are treated as the child-related
    health insurance cost each parent pays (module convention, as the verified record did); child care is the
    recipient's and is apportioned only when childcare_wk > 0.
  * .07(2)(g): the PCSO is limited to 21/32/41/46/50% of $10,000 ($2,100-$5,000) for 1-5+ children unless the PRP
    proves greater need; applied as a ceiling.
  * Not applied: the self-support-reserve (shaded area) comparison, .04(6)(a)/.03(3)(b)2. The shaded cells are
    not recoverable from the text extract (see CAP_NOTE); it matters only for obligors below about $957/month.
Sign: positive = payor pays recipient; negative = recipient pays payor.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tab_b5 as tab  # noqa: E402

STATE = "Tennessee"
SOURCES = [
    "data/extracted/fifty-state/Tennessee/Tennessee_guidelines_1240-02-04_20211001.pdf.txt: rule .04(6)(b) rounding, .04(7)(a)-(h) parenting time (pp.26-28), .07(2)(g) cap, .09 schedule (pp.58-73) -> data/state-tables/tn.csv",
    "data/extracted/fifty-state/Tennessee/Tennessee_guidelines_1240-02-04_20211001.pdf.txt: .02(1),(4),(25) definitions, .03(3)(b) schedule assumptions",
]
CAP_NOTE = ("Above $28,250 combined AGI the rule's footer percentages are applied to the excess. The self-support-reserve "
            "(shaded area) comparison is not applied because the shaded cells are not in the text extract. PCSO is "
            "limited to $2,100/$3,200/$4,100/$4,600/$5,000 for 1-5+ children (.07(2)(g)).")
TABLE = "tn.csv"
TOP = 28250.0
EXCESS = {1: 0.0681, 2: 0.0722, 3: 0.0777, 4: 0.0805, 5: 0.0866}
LIMIT = {1: 2100.0, 2: 3200.0, 3: 4100.0, 4: 4600.0, 5: 5000.0}
PER_DIEM = 2.0 / 182.5


def _bcso(combined, n):
    k = min(n, 5)
    header, rows = tab.load(TABLE)
    if combined > TOP:
        return rows[-1][k] + EXCESS[k] * (combined - TOP)
    for r in rows:                      # round UP to the next table amount
        if r[0] >= combined - 1e-9:
            return r[k]
    return rows[-1][k]


def monthly(inp):
    n = min(sum(1 for a in inp.ages if a < 18), 6)
    if n == 0:
        return 0.0
    pay, rec = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pay + rec
    pi_p, pi_r = pay / comb, rec / comb
    bcso = _bcso(comb, n)
    pp = inp.payor_premium_wk * 52.0 / 12.0
    rp = inp.recip_premium_wk * 52.0 / 12.0
    cc = inp.childcare_wk * 52.0 / 12.0
    payor_is_arp = inp.payor_overnights <= 182
    equal = abs(2 * inp.payor_overnights - 365) <= 1   # "Fifty-Fifty / Equal-Parenting" (.04(7)(b)2): 182.5 days
    arp_days = 182.5 if equal else (inp.payor_overnights if payor_is_arp else 365 - inp.payor_overnights)
    pi_arp, pi_prp = (pi_p, pi_r) if payor_is_arp else (pi_r, pi_p)
    arp_pay, prp_pay = (pp, rp) if payor_is_arp else (rp, pp)
    arp_cc = 0.0 if payor_is_arp else cc   # child care is the recipient's expense
    pcso = pi_arp * bcso
    if arp_days >= 92:
        pcso -= pi_prp * bcso * (arp_days * PER_DIEM - 1.0)
    pcso = min(pcso, LIMIT[min(n, 5)])
    extras = pi_arp * (arp_pay + prp_pay + cc) - arp_pay - arp_cc
    arp_owes = pcso + extras
    return arp_owes if payor_is_arp else -arp_owes
