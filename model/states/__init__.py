"""The fifty-state engine: one module per jurisdiction, all with the same interface.

Added 2026-11-28 per docs/plans/2026-11-27-fifty-state-engine.md (base support only).

Every module in this package defines:
    STATE    -- the jurisdiction's name exactly as in data/fifty-state/tier-50-2026-09-05.json
    SOURCES  -- list of local source files (data/source/fifty-state/<State>/...) the rules were read from,
                each with the page or section relied on
    monthly(inp: Inputs) -> float
             -- the presumptive monthly support the higher-time-share-adjusted payor owes the recipient,
                in dollars per month, BASE SUPPORT (schedule + that state's shared-parenting rule +
                that state's health-premium adjustment). Child care only when inp.childcare_wk > 0.

Conventions (fixed, so every state is computed on the same facts):
  * payor = the parent who owes; recipient = the other. Incomes are gross annual W-2 wages.
  * payor_overnights is the payor's overnights out of 365. Equal time is 182 (recipient 183).
  * Premiums are weekly, each parent's own premium as described in the verified fact pattern.
  * Weekly -> monthly is x 52 / 12, applied to unrounded figures.
  * Where a state's rule leaves the amount to the court (above a schedule cap, a discretionary band),
    the module returns the figure the verified record used and says so in a CAP_NOTE string.
"""
from dataclasses import dataclass, field
import importlib
import pkgutil


@dataclass(frozen=True)
class Inputs:
    payor_annual: float
    recip_annual: float
    ages: tuple = (5, 8, 14)
    payor_overnights: int = 182
    payor_premium_wk: float = 0.0
    recip_premium_wk: float = 0.0
    childcare_wk: float = 0.0  # work-related child care paid by the recipient
    # Test-only hooks (2026-11-28). The golden fixtures came from a record that, for net-income states,
    # used its own net incomes rather than each state's real taxes. A net-income module must use these
    # monthly nets when given, and compute real taxes when they are None. Production never sets them.
    payor_net_monthly: float = None
    recip_net_monthly: float = None


# ---- Conventions every module follows (settled 2026-11-28) ----
# EQUAL TIME is exactly 50%. payor_overnights of 182 or 183 means equal time; share() returns 0.5.
# A module keyed on whole nights uses its state's own equal-time rule or row when is_equal(inp).
# PREMIUMS: payor_premium_wk / recip_premium_wk are the cost of the CHILDREN'S health coverage each
# parent pays, i.e. the figure that goes on the state's worksheet line. Modules do not pro-rate them.


def is_equal(inp):
    return inp.payor_overnights in (182, 183) or abs(inp.payor_overnights - 182.5) < 1e-9


def share(inp):
    """Payor's share of the time, 0..1. Exactly 0.5 at equal time."""
    return 0.5 if is_equal(inp) else inp.payor_overnights / 365.0


# The verified fact pattern (docs/2026-09-02-fifty-state-VERIFIED.md, header).
FIXTURE = dict(payor_annual=201_000.0, recip_annual=29_640.0, ages=(5, 8, 14),
               payor_premium_wk=43.0, recip_premium_wk=33.0)
S1 = Inputs(payor_overnights=182, **FIXTURE)   # equal time
S2 = Inputs(payor_overnights=122, **FIXTURE)   # recipient primary, payor a third of the nights


def modules():
    """Every state module present, keyed by STATE."""
    out = {}
    for m in pkgutil.iter_modules(__path__):
        if m.name.startswith("_") or m.name.startswith("test"):
            continue
        mod = importlib.import_module(f"{__name__}.{m.name}")
        out[mod.STATE] = mod
    return out
