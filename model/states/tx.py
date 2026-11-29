"""Texas: percentage of the obligor's net resources; no possession-time formula.

Tex. Fam. Code § 154.125(b): 20/25/30/35/40% of the obligor's monthly net resources for 1-5 children
(6+: not less than the 5-child figure); § 154.125(c): below $1,000 net resources, 15/20/25/30/35%.
§ 154.125(a)/(a-1) + OAG 2025 Revised Tax Charts: the presumptive percentage applies only to net resources up
to the Cap, $11,700/month effective September 1, 2025; above it § 154.126(a) leaves any further amount to the
court, so the module returns the percentage of the Cap (the figure the verified record used; see CAP_NOTE).
Net resources, § 154.062(d): less social security taxes, federal income tax "for a single person claiming
one personal exemption and the standard deduction", state income tax (none in Texas). The OAG chart uses 6.2%
OASDI (wage base $176,100) + 1.45% Medicare and the 2025 standard deduction of $15,750; reproduced here and
checked against the chart row for $15,692.51 gross -> $11,700.00 net.
The recipient's income and the possession schedule play no part (verified record: s1 = s2 = percentage x Cap;
possession time is only a § 154.123 deviation). Health premiums (round 4, 2026-11-29): § 154.062(d)(5) deducts the
cost of health insurance for the obligor's child ordered under §§ 154.182 / 154.1825 from the obligor's net
resources; engine convention: the payor's Inputs premium is that cost, so it is deducted (the recipient's premium is
not the obligor's expense and does not enter). At the verified pair net resources less the deduction stay above the
$11,700 Cap, so the presumptive amount is unchanged (the OAG review: a premium cuts the order by only the
percentage, 30% of it for three children, and only below the Cap).
Child care: no add-on in the guidelines, so childcare_wk is ignored.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _tax_b5 as tax  # noqa: E402

STATE = "Texas"
SOURCES = [
    "data/source/fifty-state/Texas/Texas_Family_Code_Chapter154_statute_tcss.html: § 154.062(d), § 154.125(a),(a-1),(b),(c), § 154.126(a)",
    "data/extracted/fifty-state/Texas/Texas_OAG_TaxCharts_2025_REVISED.pdf.txt: p.1 (Cap $11,700 from September 1, 2025; 2025 standard deduction $15,750), Employed Persons chart",
]
CAP = 11_700.0
CAP_NOTE = ("Percentage applied to the first $11,700/month of net resources (Cap effective September 1, 2025); "
            "above the Cap Tex. Fam. Code § 154.126(a) lets the court order more, so the module returns the "
            "Cap-based presumptive amount.")
YEAR = 2026  # QA tier 2026-11-29: OAG 2026 Tax Charts (standard deduction $16,100) replace the 2025 REVISED chart
# (valid through Aug 2026); evidence data/fifty-state/official-calc/tx-OAG-2026-taxcharts.txt. Cap still $11,700.
PCT = {1: 0.20, 2: 0.25, 3: 0.30, 4: 0.35, 5: 0.40}
PCT_LOW = {1: 0.15, 2: 0.20, 3: 0.25, 4: 0.30, 5: 0.35}


def net_resources_monthly(gross_annual):
    net = gross_annual - tax.ss_med(gross_annual, YEAR) - tax.fed_tax(gross_annual, YEAR, "single")
    return net / 12.0


def monthly(inp):
    n = sum(1 for a in inp.ages if a < 18)
    if n == 0:
        return 0.0
    k = min(n, 5)
    net = net_resources_monthly(inp.payor_annual) - inp.payor_premium_wk * 52.0 / 12.0   # (d)(5)
    table = PCT_LOW if net < 1000 else PCT
    return table[k] * min(net, CAP)
