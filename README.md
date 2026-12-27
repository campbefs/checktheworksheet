# The Massachusetts child support worksheet, line by line

**The site: [checktheworksheet.org](https://checktheworksheet.org/)**

> **About these documents.** The comments here are prepared for submission to the Chief Justice of the
> Massachusetts Trial Court, and the petition for rulemaking is prepared for the U.S. Department of Health and
> Human Services. The model, the data and the figures are final and can be checked today.

This repository holds a reproduction in code of the Massachusetts Child Support Guidelines Worksheet
(form CJ-D 304, 2025 edition), the tests that pin it to the form's own calculation scripts, a federal
and Massachusetts tax model, a fifty-one-jurisdiction comparison at one set of incomes, and the figures
drawn from them. Everything a reader needs to check a number is here.

## What the worksheet does that its text does not say

1. **The hardship test reads the wrong income.** Section IV.C presumes hardship when an order reaches
   40 percent of a payor's available income. Line 7e divides by gross-derived income; the order is paid
   from after-tax income. At the worked example the form reports 40 percent when the payor is at 57
   percent of net. [E05](figures/exhibits/E05-what-line-7e-sees-vs-true-burden-worked-example.png)
2. **Child care is split on an income measure the form has already adjusted away from.** Line 6b
   allocates child care on pre-transfer income shares after base support has moved money between the
   households. [E06](figures/exhibits/E06-child-care-share-three-rules-worked-example.png)
3. **The credit for equal parenting time contains no parenting-time term.** It is the difference in
   income shares, clipped by Line 6e, so it shrinks as the income gap widens. Going from a third of
   the time to half lowers the order 75 percent when the parents earn about the same, and 7 percent
   when one parent earns 88 percent of the total.
   [E08](figures/exhibits/E08-credit-shrinks-as-gap-widens-3-children.png)
4. **Massachusetts charges more for joint custody than 48 states charge when the recipient has
   primary custody.** Only Hawaii and Wisconsin charge more. One family.
   [E17](figures/exhibits/E17-ma-equal-time-vs-others-primary-custody.png)
5. **Five reviews have taken up gross versus net. None changed it.** Two are task force decisions in
   the task forces' own reports (2009, 2013); three are statements by the Commonwealth's consultants
   in the economic reviews (2017, 2021, 2025). The 2012 report declines on grounds of simplicity and
   states no finding that a gross basis is more accurate.
   [E27](figures/exhibits/E27-gross-vs-net-deferred-1-of-5-cycles.png)

The worked example throughout runs a fixed family of two parents' incomes and three
children, and the comments disclose that the author pays child
support in Massachusetts and has a stake in the outcome. The findings on this site are about the internal consistency of a computation, not about whether
any support amount is right.

## Check it yourself

```
python3 -m venv .venv && .venv/bin/pip install matplotlib numpy pypdf
.venv/bin/python model/test_guidelines.py      # Table A reconstruction against all 1,104 published chart rows
.venv/bin/python model/test_worksheet.py       # the worksheet, pinned to the form's own XFA scripts
.venv/bin/python model/submission_figures.py   # prints every figure quoted in the comments
node model/official_xfa_harness.js             # runs the form's own calculation scripts (see run_official_xfa.py)
.venv/bin/python model/charts/make_all.py      # redraws every figure into figures/
```

`data/extracted/cjd304-xfa.xml` is the calculation logic extracted from the blank official form; `model/run_official_xfa.py`
executes it and diffs it against the model on six scenarios (`model/runs/official-xfa-vs-model-2026-09-05.txt`).

## Contents

| Folder | What |
|---|---|
| `model/` | `worksheet.py` (CJ-D 304), `guidelines.py` (Tables A and B), `net_position.py` (TY2026 federal + MA tax), `box1_fix.py`, `childcare_post_transfer.py`, `marginal_retention.py`, tests, the XFA harness |
| `model/states/` | The fifty-state engine: one module per state and DC, each citing the guideline text it implements; `test_golden.py` checks each against the fixture notes in `data/fifty-state/`. `model/compare.py` ranks every state at any incomes (`--payor 201000 --recip 29640 --nights 182 --payor-premium 43 --recip-premium 33`, which gives New York $4,168.48; without the premiums New York prints $4,067.61) |
| `data/state-tables/` | The schedules and tax tables the state modules read, transcribed from each state's own documents |
| `model/runs/` | Printed output of each script on the date named |
| `data/fifty-state/` | The fifty-one-jurisdiction rows (`engine-51`, and the earlier `tier-50` record), the credit-at-122-overnights tally, the schedule ceilings |
| `figures/exhibits/` | One chart per file, E01 to E27 (no gaps in the numbering are meaningful; a few numbers were retired as multi-panel and split), each with its CSV beside the working figure in `figures/working/` |
| `paper/` | The figures appendix (Attachment E), and the comments to the Trial Court as prepared for submission |

## Method for the fifty-one jurisdictions

Each state's amount comes from its own guidelines: one module per state computes it, and every module
was checked against that state's official calculator or, where the calculator is not open to the public,
a worksheet filled in by hand from the state's own statute. All fifty-one pass. Georgia's online
calculator needs an account, so Georgia was checked on its statutory worksheet. The amounts are in
`data/fifty-state/engine-51-2026-11-29.json`; the earlier fifty-jurisdiction record
(`tier-50-2026-09-05.json`) stays for reference. The full verification record is available from the
author on request.

## Author

An independent Massachusetts child support payor. Code under the MIT licence (`LICENSE-CODE.txt`); documents and figures
under CC BY 4.0. Corrections are welcome as issues or pull requests; a checkable error will be fixed and
credited.
