"""North Carolina: income shares, gross (adjusted gross) monthly income. Worksheet A (payor under 123 nights),
Worksheet B (each parent at least 123 nights; basic x 1.5, time-weighted offset). Added 2026-11-28 (batch 4).

Rules, all from the state's text (AOC-A-162 Rev. 1/23; Worksheets AOC-CV-627 / AOC-CV-628):
  * Schedule of Basic Support Obligations, monthly, rows every $50 from $1,350 to $40,000, 1-6 children;
    combined income between rows is INTERPOLATED (guidelines p.4, 'Basic Child Support Obligation');
    combined AGI of $1,300 or less = $50 on every row (the printed first row).
  * Shared custody (p.5-6, Worksheet B): both parents at least 123 nights. Line 5 = basic x 1.5; Line 6 = share of
    income x Line 5; Line 9 = a parent's Line 6 x the OTHER parent's share of overnights; adjustments paid in
    excess of fair share (Line 12, floored at zero); Line 13 = Line 9 - Line 12; order = difference of Line 13s.
  * Worksheet A (payor under 123 nights): payor share x (basic + adjustments) less the adjustments he pays.
  * Self-support reserve (p.4): if the obligor's AGI falls in the shaded area and Worksheet A is used, the
    schedule is read at the obligor's income alone and child care / premiums are not used. Obligor AGI at or
    below $1,150 = $50 minimum order. Shaded limits (obligor monthly AGI, children 1..6), read from the printed
    schedule pages by pixel inspection: 1,750 / 2,150 / 2,500 / 2,800 / 3,100 / 3,450. Not applied in
    Worksheet B (p.5).
  * Adjustments: work-related child care paid by the recipient; health premiums only the 'child's/children's
    portion' (form line 5b/10b: total premium / persons covered x children). Round 4 (2026-11-29): the engine
    convention is that the Inputs premiums ARE the children's coverage cost, so each parent's whole premium is that
    parent's line 5b/10b entry. (The earlier reading, own-coverage premiums = $0, is retired.)
  * Above $40,000 combined monthly the schedule does not apply (court sets support on need); module returns the
    $40,000 schedule row as the minimum the guidelines say the schedule 'may assist' with (CAP_NOTE).
"""
from . import _b4util as u

STATE = "North Carolina"
SOURCES = [
    "data/source/fifty-state/North_Carolina/North_Carolina_guidelines_2023_A162_v2.pdf p.4-6 (SSR, interpolation, worksheet use, 123 nights, x1.5), pp.7-25 (schedule)",
    "data/source/fifty-state/North_Carolina/North_Carolina_worksheet_A_CV627.pdf; North_Carolina_worksheet_B_CV628.pdf (lines 1-14, instructions)",
    "data/state-tables/nc.csv",
]
CAP_NOTE = ("Combined AGI above $40,000/month: court-determined on need (AOC-A-162 p.4); module uses the $40,000 "
            "schedule row as the floor.")

_T = u.read_csv("nc.csv")
_SSR_MAX = [1750, 2150, 2500, 2800, 3100, 3450]


def basic(combined, n):
    n = min(max(n, 1), 6)
    if combined <= 1300:
        return 50.0
    if combined >= _T[-1][0]:
        return _T[-1][n]
    for i in range(len(_T) - 1):
        a, b = _T[i], _T[i + 1]
        if a[0] <= combined <= b[0]:
            return a[n] + (b[n] - a[n]) * (combined - a[0]) / (b[0] - a[0])
    raise ValueError(combined)


def monthly(inp):
    n = u.n_children(inp)
    pi, ri = inp.payor_annual / 12.0, inp.recip_annual / 12.0
    comb = pi + ri
    ps, rs = pi / comb, ri / comb
    cc = u.mo(inp.childcare_wk)  # recipient's
    hp, hr = u.mo(inp.payor_premium_wk), u.mo(inp.recip_premium_wk)   # line 5b / 10b, each parent's own column
    recip_nights = 365 - inp.payor_overnights
    if inp.payor_overnights < 123:  # Worksheet A
        if pi < 1150:
            return 50.0
        if pi <= _SSR_MAX[min(n, 6) - 1]:
            return basic(pi, n)
        tot = basic(comb, n) + cc + hp + hr
        return ps * tot - hp          # Worksheet A: share of (basic + adjustments) less the adjustments he pays
    if recip_nights < 123:  # payor has primary custody: Worksheet A the other way round
        return -(rs * (basic(comb, n) + cc + hp + hr) - cc - hr)
    b = basic(comb, n)
    L5 = b * 1.5
    L6p, L6r = ps * L5, rs * L5
    L9p = L6p * recip_nights / 365.0
    L9r = L6r * inp.payor_overnights / 365.0
    comb_adj = cc + hp + hr                       # line 10d Combined
    L11p, L11r = ps * comb_adj, rs * comb_adj
    L12p = max(0.0, hp - L11p)                    # payor pays hp directly
    L12r = max(0.0, cc + hr - L11r)               # recipient pays child care and her premium
    return (L9p - L12p) - (L9r - L12r)
