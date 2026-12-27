---
layout: finding
title: When one parent earns most of the money, equal parenting time barely lowers the order in Massachusetts
permalink: /findings/parenting-time/
description: >-
  For parents earning $201,000 and $29,640, equal time lowers the Massachusetts order
  only 6.9 percent, because no line on the Worksheet measures parenting time. Federal law should
  define joint custody as any schedule giving each parent at least a third of the time.
disclosure:
  - >-
    The worked example below runs three children, equal parenting time, the payor's income and
    the other parent's income entered as the Worksheet requires. They are Worksheet figures from a real Massachusetts case, and neither is either parent's current income. I pay child
    support in Massachusetts myself, so I have a stake in the outcome; a reader should be able to
    check whether the arithmetic changes when the numbers move.
  - >-
    The model that produced every figure on this page is
    <a href="/model/box1_fix.py"><code>model/box1_fix.py</code></a>, checked against
    <a href="/model/worksheet.py"><code>model/worksheet.py</code></a> and against the form's own
    official calculation scripts in
    <a href="/model/runs/official-xfa-vs-model-2026-09-05.txt">model/runs/official-xfa-vs-model-2026-09-05.txt</a>.
rail_label: "On this page"
sections:
  - id: third
    label: "Why the form starts at \"a third\""
  - id: small
    label: "Why the discount is so small"
  - id: mechanism
    label: "Line by line"
  - id: cross-credit
    label: "What a cross-credit formula would say"
  - id: joint-custody-definition
    label: "A federal definition of joint custody"
  - id: caveats
    label: "Limits"
  - id: check
    label: "Check it yourself"
seo_title: "50/50 Custody and Child Support in Massachusetts"
seo_description: "Equal parenting time barely lowers a Massachusetts child support order when one parent earns most of the money. The formula, an example and other states."
last_modified_at: 2026-12-27
---

<section class="hero" markdown="1">
<p class="eyebrow">Parenting time</p>

# When one parent earns most of the money, equal parenting time barely lowers the order in Massachusetts

<p class="lede">With minority custody, about a third of the time, the paying parent's order at the worked
example is $1,087.90 a week. With them half the time, it is $1,012.73. The difference is $75.17 a
week, or 6.9 percent. The form has no line for parenting time, so the discount comes from the income
gap alone.</p>
</section>

<div class="numeral-pair numeral-pair--compare">
  <div class="numeral">
    <span class="numeral-value">6.9%</span>
    <p class="numeral-caption">What equal parenting time takes off the order in Massachusetts, at the worked example</p>
    <p class="numeral-caption">The discount shrinks as the payor&rsquo;s share of income rises: 77.6% at a 56.3% share, 6.9% at the worked example&rsquo;s 87.7%</p>
  </div>
  <span class="numeral-arrow" aria-hidden="true" style="align-self:flex-start;margin-top:2.2rem">vs</span>
  <div class="numeral">
    <span class="numeral-value">55%</span>
    <p class="numeral-caption">What it takes off in Utah at the same incomes. Montana 51%, Hawaii 51%, Minnesota 48%</p>
  </div>
</div>

<p class="confidence-tag">Verified against the form's own calculation scripts</p>

{% include disclosure.html %}

<div class="page-shell" markdown="1">
{% include chapter-rail.html %}
<div class="content-col" markdown="1">

<section id="third" markdown="1">

## The form's primary-custody box already assumes the paying parent has the children a third of the time

The Guidelines build Box 2, the primary-custody calculation, around a paying parent who has the
children about one night in three. Box 1 is the equal-time box. Moving from Box 2 to Box 1 is the
only change between the two orders above. So "a third" is where the form starts. Moving from a third to a half
is worth 6.9 percent.

</section>

<section id="small" markdown="1">

## The discount is small because no line on the form measures time

The equal-time credit is the gap between the two parents' income shares and nothing else. The wider
the income gap, the less equal time is worth.

{% include figure.html
   id="e08"
   img="/figures/exhibits/E08-credit-shrinks-as-gap-widens-3-children.png"
   alt="Line chart of the Box 1 order's percentage reduction from the primary-custody order, across the payor's share of combined income, for the current Worksheet and two redlined variants, three children."
   title="The Worksheet's equal-time credit collapses as the income gap widens."
   deck="The discount for equal time, against the primary-custody order, falls from about 75 percent at a 57 percent payor income share to 7 percent at 88 percent and 1 percent at 96 percent, because no parenting-time quantity enters any line."
   notes="Variant A, applying Line 6e once, raises the discount to 14.0 percent. Variant B, the cross-credit design 18 states and DC use at a 1.5 duplication factor, raises it to 35.5 percent and stops it collapsing. This chart's continuous sweep runs from a 57.3 percent payor income share. The discrete sweep behind the numeral above runs further than either this chart or the table below displays, reaching a 56.3 percent share, where the discount is 77.6 percent."
   source_script="model/box1_fix.py · model/charts/fig3_credit.py"
   csv_href="/figures/working/fig3_credit_collapse.csv"
   lazy="false" %}

The chart also shows the two redlines in the comments. Variant A applies the Line 6e limit once
and gives $935.06. Variant B rebuilds the credit as the cross-credit 18 states and DC use and gives $701.30,
a 30.8 percent drop from today's $1,012.73. The count and the factor are Oldham and Venohr's
(*The Relationship Between Child Support and Parenting Time*, 54 Fam. L.Q. 141, 152-53 (2020)),
who record that those states raise the basic obligation by 50 percent for the expenses both
households duplicate; a few use no multiplier, or one other than 1.5. Neither redline adds a term for how much time either
parent actually has.

Research on custody decided mainly by a financial incentive finds children can fare worse under it
(Fernández-Kranz, Roff and Sun, *Journal of Economic Behavior & Organization* 189 (2021)), an argument against pricing parenting time by formula in
either direction, whether a credit shrinks or grows. Both variants above still price it by formula;
the caution applies to them the same way it applies to today's line.

<details markdown="1">
<summary>Method: the credit at eight other incomes for the other parent</summary>

<table class="exhibit-table">
  <caption>The Box 1 discount for equal parenting time, by the other parent's weekly gross income: full data behind <a href="#e08">Exhibit E08</a></caption>
  <thead>
    <tr>
      <th scope="col">Other parent's weekly gross</th>
      <th scope="col">Payor's share of combined income</th>
      <th scope="col">Box 1 order</th>
      <th scope="col">Discount against Box 2</th>
    </tr>
  </thead>
  <tbody>
    <tr><td class="numeric">$2,500</td><td class="numeric">60.8%</td><td class="numeric">$340</td><td class="numeric">64.5%</td></tr>
    <tr><td class="numeric">$1,800</td><td class="numeric">68.4%</td><td class="numeric">$536</td><td class="numeric">46.2%</td></tr>
    <tr><td class="numeric">$1,200</td><td class="numeric">76.6%</td><td class="numeric">$826</td><td class="numeric">20.5%</td></tr>
    <tr><td class="numeric">$900</td><td class="numeric">81.5%</td><td class="numeric">$920</td><td class="numeric">13.3%</td></tr>
    <tr><td class="numeric">$700</td><td class="numeric">85.1%</td><td class="numeric">$977</td><td class="numeric">9.2%</td></tr>
    <tr class="is-reader-state"><td class="numeric">$570 (worked example)</td><td class="numeric">87.7%</td><td class="numeric">$1,013</td><td class="numeric">6.9%</td></tr>
    <tr><td class="numeric">$400</td><td class="numeric">91.2%</td><td class="numeric">$1,075</td><td class="numeric">2.6%</td></tr>
    <tr><td class="numeric">$250</td><td class="numeric">94.6%</td><td class="numeric">$1,103</td><td class="numeric">1.3%</td></tr>
  </tbody>
</table>

Below $391 a week of the other parent's available income (the bottom two rows), Line 5c substitutes
a fixed floor amount instead of a percentage of income, so the order stops behaving like a
cross-credit. (Source: `model/runs/box1-fix-run-2026-09-05.txt`, printed by `model/box1_fix.py`.)

</details>

</section>

<section id="mechanism" markdown="1">

## Nothing between the Worksheet's total and its credit asks how many nights either parent has

Both boxes on the form (CJ-D 304) start from the same total at Line 4c: $1,240.73 a week at the worked example (three
children, a payor at $201,000 a year, the other parent at $570 a week). Line 5b splits that by
income share, giving the payor 87.68 percent, or $1,087.90; this is the Box 2 order. Box 1 then
subtracts one credit at Line 6g, the payor's own Line 6e, capped low because the payor's column's Line 6d
sits below 10 percent. The credit comes to
$75.17, leaving $1,012.73. Nothing between Line 4c and Line 6g asks how many overnights either
parent has.

<p class="stat-callout">
  <span class="stat-value">$75 of $1,088</span>
  <span class="stat-label">the equal-parenting discount at the worked example against the order Box 2 would produce for the same family: 6.9 percent, and no line in the calculation measures time</span>
</p>

</section>

<section id="cross-credit" markdown="1">

<details markdown="1">
<summary>What a cross-credit formula would say</summary>

Massachusetts doesn't say how much cost two households duplicate when they share custody. Eighteen
states and the District of Columbia answer that with a cross-credit ([which states, and how it
works](/findings/shared-parenting-formula/)): multiply the basic obligation by a duplication factor
(Indiana's commentary sets 1.5) before subtracting the lower earner's share.

Solving the Box 1 arithmetic backward through that formula turns up a coincidence: the 6.9 percent
discount for full equal time is close to what a cross-credit would give a parent with the children
one night in three, a different "third" from the Box 2 assumption above, backed out of another
state's formula rather than anything Massachusetts's own form assumes.

<p class="stat-callout">
  <span class="stat-value">33.3% at factor 1.5 &middot; 46.9% at factor 2.0</span>
  <span class="stat-label">the overnight share the Box 1 order at the worked example implies under a standard cross-credit. Never quote one of these numbers without its factor</span>
</p>

{% include figure.html
   id="e09"
   img="/figures/exhibits/E09-implied-overnight-share-by-factor-3-children.png"
   alt="Line chart of the overnight share that would reproduce the Box 1 order under a standard cross-credit, at duplication factors 1.5 and 2.0, across the payor's income share, three children."
   title="The equal-time credit is what a standard formula pays a parent who has the children one night in three."
   deck="The overnight share that reproduces the Box 1 order under a standard cross-credit, at the stated factor. Never quoted without the factor beside it."
   notes="Blank below the Line 5c floor, where the order is no longer a cross-credit and no overnight share can be backed out of it."
   source_script="model/box1_fix.py · model/charts/fig3_credit.py"
   csv_href="/figures/working/fig3_credit_collapse.csv" %}

At the 1.5 factor, neither implied share, 33.3 percent or 46.9 percent, reaches the 50 percent this
parent actually has.

</details>

</section>

<section id="joint-custody-definition" markdown="1">

## Federal law should define joint custody as any schedule giving each parent at least a third of the time

The Worksheet already treats a third of the time as its starting point. Box 2 assumes the children
have "a primary residence with one parent and spending approximately one-third of the time with
another parent," and the 2025 Guidelines let a court deviate once a parent has well over a third of
the time but less than half, § II.D.4, deviation factor IV.B.9. Between a
third and a half, nothing on the form does the arithmetic. A judge decides it, case by case.

Massachusetts tried pricing that middle range once already, and undid it. Its 2017 Commentary
removed a similar provision and gave its reason: "The 2012 change increased litigation and acrimony
between parents, shifted the focus from a parenting plan that is in the best interests of the
children to a contest about a parenting plan that attempts to reduce a child support order, and
failed to create the consistency in child support orders that it sought to create." It added a rule
of its own: "Child support should not be driving the parenting plan." The 2025 Guidelines brought
the same kind of pricing back, as § II.D.4.

Federal law should say what joint custody is, so that no night of parenting time is worth fighting
over. Once each parent has the child at least a third of the time, the order should follow the
cross-credit, weighted by each parent's share of the time, and be capped at 30 percent of net pay, the same ceiling the [federal-law finding](/findings/federal-law/#fix) proposes. That is the
harm the 2017 Commentary already named: parents litigating over an extra day, and child support
driving the parenting plan.

<p class="stat-callout">
  <span class="stat-value"><a href="/findings/fifty-one-jurisdictions/">9 of 50</a></span>
  <span class="stat-label">states, including New York, where splitting time equally lowers the order not at all from a one-third schedule</span>
</p>

</section>

<section id="caveats" markdown="1">

## Every figure here is one worked example at equal time, though the mechanism is the form's own

<p class="caveat">Every figure on this page comes from one worked example: three children, equal
parenting time, no child care claimed, at the incomes stated. The mechanism, Box 1's discount
equalling the payor's own capped Line 6e, is a property of the form itself and does not depend on
the worked example; the specific dollar amounts and percentages do. The primary-custody order appears only as the baseline the equal-time discount is measured
from.</p>

<p class="caveat">Per person, the standing caveat applies here too: nothing on this page compares
what the payor keeps for himself against what each member of the recipient's household holds. See
the <a href="/findings/hardship-test/">hardship-test</a> and <a href="/findings/child-care/">child
care</a> findings for that comparison at the same worked example.</p>

</section>

<section id="check" markdown="1">

<div class="check-yourself">
<h2>Check it yourself</h2>
<p>Every number above is printed by a committed script and backed by a CSV of the plotted values.</p>
<ul>
  <li><strong><a href="/model/box1_fix.py"><code>model/box1_fix.py</code></a></strong>
    Computes the Box 1 discount, the two redlined variants, and the overnight share a cross-credit would need to match the order.</li>
  <li><strong><a href="/model/runs/box1-fix-run-2026-09-05.txt">The full printed run</a></strong>
    Behind every figure on this page.</li>
  <li><strong><a href="/figures/working/fig3_credit_collapse.csv">fig3_credit_collapse.csv</a></strong>
    The data behind Exhibits E08 and E09.</li>
</ul>
</div>

</section>

</div>
</div>
