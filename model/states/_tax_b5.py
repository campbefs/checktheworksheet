"""Federal income tax and FICA for the batch-5 states, by tax year (single and head-of-household filers).

Added 2026-11-28 for model/states/{sd,tx,wa,wy}.py (and any batch-5 module needing a tax figure).
Underscore-prefixed so states.modules() skips it. Parameters are the federal statutory/Rev. Proc. figures:
  TY2025: Rev. Proc. 2024-40 brackets; standard deduction raised by the 2025 reconciliation act (P.L. 119-21)
          to $15,750 single / $23,625 HoH (the Texas OAG 2025 REVISED tax chart states the $15,750 figure;
          data/extracted/fifty-state/Texas/Texas_OAG_TaxCharts_2025_REVISED.pdf.txt p.1).
          SS wage base $176,100.
  TY2026: Rev. Proc. 2025-32 (as carried in model/net_position.py TAX_PARAMS): std $16,100 / $24,150,
          SS wage base $184,500.
No state income tax is computed here (callers add it where the state's rule needs it).
"""

TY = {
    2025: dict(
        std={"single": 15_750, "hoh": 23_625},
        brackets={
            "single": [(0.10, 11_925), (0.12, 48_475), (0.22, 103_350), (0.24, 197_300),
                       (0.32, 250_525), (0.35, 626_350), (0.37, float("inf"))],
            "hoh": [(0.10, 17_000), (0.12, 64_850), (0.22, 103_350), (0.24, 197_300),
                    (0.32, 250_500), (0.35, 626_350), (0.37, float("inf"))],
        },
        ss_base=176_100),
    2026: dict(
        std={"single": 16_100, "hoh": 24_150},
        brackets={
            "single": [(0.10, 12_400), (0.12, 50_400), (0.22, 105_700), (0.24, 201_775),
                       (0.32, 256_225), (0.35, 640_600), (0.37, float("inf"))],
            "hoh": [(0.10, 17_700), (0.12, 67_450), (0.22, 105_700), (0.24, 201_750),
                    (0.32, 256_200), (0.35, 640_600), (0.37, float("inf"))],
        },
        ss_base=184_500),
}


def fed_tax(gross, year=2025, status="single"):
    p = TY[year]
    taxable = max(0.0, gross - p["std"][status])
    tax, last = 0.0, 0.0
    for rate, upper in p["brackets"][status]:
        if taxable <= last:
            break
        tax += rate * (min(taxable, upper) - last)
        last = upper
    return tax


def fica(gross, year=2025):
    p = TY[year]
    return (0.062 * min(gross, p["ss_base"]) + 0.0145 * gross
            + 0.009 * max(0.0, gross - 200_000))


def fica_flat(gross):
    """Flat 7.65% with no wage-base cap (South Dakota's worksheet line)."""
    return 0.0765 * gross


def ss_med(gross, year=2025):
    """Social Security and Medicare without the Additional Medicare Tax (OAG tax charts use 6.2% + 1.45%)."""
    p = TY[year]
    return 0.062 * min(gross, p["ss_base"]) + 0.0145 * gross
