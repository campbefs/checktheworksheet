---
layout: page
title: The fix
permalink: /recommendations/
description: >-
  Three changes to how child support is set, and one way to get relief now, with the charts that
  show the problem each one fixes.
---

# The fix: three changes, and relief now for parents whose orders exceed the caps

Massachusetts gives almost no credit for joint custody when one parent earns most of the money, never
works out what a parent has left after tax, and splits child care as if the order had not moved any
money. Three changes would fix that. Every chart uses the same
worked example as the rest of this site: a payor at $201,000 a year, the other parent at $29,640,
three children.

The full proposed wording, line by line, is on the page
[Proposed language and full recommendations](/documents/proposed-language/).

## 1. In joint custody, use the cross-credit formula, weighted by each parent's actual time

Eighteen states and the District of Columbia already use the cross-credit formula, and I believe every state should. Each parent's
share of the time sets the amount, so no single night decides it. The Massachusetts Worksheet has
no line that measures time. At this site's worked example, going from a third of the time to half
lowers the order by 6.9%. Until a state adopts the formula, no joint custody order should take more
than 30% of ability to pay.

{% include figure.html
   id="e08"
   img="/figures/exhibits/E08-credit-shrinks-as-gap-widens-3-children.png"
   alt="Line chart of the Box 1 order's percentage reduction from the primary-custody order, across the payor's share of combined income, for the current Worksheet and two redlined variants, three children."
   title="The Worksheet's equal-time credit collapses as the income gap widens."
   deck="The discount for equal time, against the primary-custody order, falls from about 75 percent at a 57 percent payor income share to 7 percent at 88 percent and 1 percent at 96 percent, because no parenting-time quantity enters any line."
   notes="Variant B, the cross-credit design 18 states and DC use at a 1.5 duplication factor, raises the discount to 35.5 percent and stops it collapsing."
   source_script="model/box1_fix.py · model/charts/fig3_credit.py"
   csv_href="/figures/working/fig3_credit_collapse.csv" %}

## 2. Set orders on pay after tax

### Work out net pay on every worksheet, and run every percentage test on it

The Worksheet measures income before tax, and the order is paid from income after tax. The
hardship test is the clearest case. It is meant to fire when an order reaches 40% of income. It
fires late, because it reads the wrong income. Computing net pay on the form, and testing against
it, closes that gap.

{% include figure.html
   id="e28"
   img="/figures/exhibits/E28-hardship-test-vs-share-of-net-3-children-primary.png"
   alt="Scatter plot of Line 7e against the order as a share of the payor's net pay, one point per income combination on the three-child primary-custody grid, with the 40 percent threshold marked on both axes."
   title="The order passes 40 percent of net pay in 473 of 1,147 income combinations"
   deck="The Worksheet's own hardship test flags none of them. Each dot is one pair of incomes."
   notes="Across is what Line 7e prints; up is what the order actually takes. Every point sits above the dashed diagonal because Line 7e divides by a gross-derived figure. Net is the withholding basis: gross less federal income tax at the single filing status with the standard deduction, Social Security and Medicare, and Massachusetts income tax."
   source_script="model/charts/fig12_net_pay_ceiling.py"
   csv_href="/figures/working/fig12_net_pay_ceiling.csv" %}

### Cap every order at 40% of ability to pay

Ability to pay is net pay less the child care that parent pays. No order should take more than 40%
of it. Federal law caps what an employer can withhold from
wages, but it sets no cap on the order itself.

{% include figure.html
   id="e31"
   img="/figures/exhibits/E31-income-pairs-over-ceiling-grid.png"
   alt="Grid of 1,147 income pairs, payor income across and other parent's income up, shaded where the order at $100 of child care per child is over the federal limit on wage withholding."
   title="At $100 a child, 10.6% of income pairs produce an order over the federal limit on wage withholding."
   deck="Each square is one pair of incomes: the Worksheet's order with $300 a week of child care claimed for three children, primary custody."
   notes="Dark squares are over the federal limit on wage withholding, 60 percent of take-home pay. Light squares are over half of take-home pay but under that limit. Hatched squares are pairs where the other parent would be the higher earner."
   source_script="model/ccpa_grid.py"
   csv_href="/figures/working/fig_ceiling_grid.csv"
   lazy="false" %}

### Make child support deductible for the parent who pays it and taxable to the parent who receives it

Today an order is set on pay before tax, paid out of pay after tax, and received tax-free. Alimony
was treated the other way until 2019: deductible for the parent who paid it and taxable to the
parent who received it. The 2017 federal tax law ended that for agreements signed after 2018.
Child support should get the treatment alimony had. When the parent who receives support pays tax
at a lower rate than the parent who pays it, the two households together keep more of the same
money. States would then re-base their schedules to match. Only Congress can make this change for
federal income tax, and Massachusetts can make it for its own. There is no chart for this one.

## 3. Split child care by what each parent has after the base order

The Worksheet sets each parent's share of child care from income before the order. The base order then
moves part of the payor's income to the other parent, and the split does not count it. At this site's
worked example, the payor is charged 88% of the child care while holding 53% of what the two parents
have after the order and taxes. The finding is [Child care](/findings/child-care/).

## Also: end child support to the other parent at 18 or high school graduation, whichever is later

After that, any money should go to the child or to the college. A parent can pay tuition, room and
board and still owe support to the other parent for the same months. Federal law sets no age at
which support ends and no rule on who receives it, so this is a change for states to make. There
is no chart for this one: it is a rule, not an arithmetic gap. The finding is
[After a child turns 18](/findings/support-after-18/).

## And relief now

Any parent whose order exceeds these caps should be able to apply for a reduction now, without
waiting for a state to rewrite its Worksheet.

[Read the full proposed language and recommendations](/documents/proposed-language/), or go back to
[the findings](/findings/).
