---
layout: finding
title: When one parent earns most of the money, Massachusetts orders the most of fifty-one jurisdictions at equal parenting time
permalink: /findings/fifty-one-jurisdictions/
description: >-
  One worked example, computed for all fifty states and the District of Columbia from each state's
  own guidelines, each state's result checked against its official calculator or worksheet. It rests on a single worked example and generalizes to nothing beyond the one tested.
disclosure:
  - >-
    The worked example run through all fifty-one jurisdictions on this page is fixed: three
    children, a payor at $201,000 a year, the other parent at $29,640 a year ($570 a week), no
    child care claimed. I pay child support in Massachusetts myself, so I have a stake in the
    outcome; the ranking below only means what it says if the reader can see exactly what was
    held fixed.
  - >-
    The data behind every figure on this page is described on
    <a href="/the-data/">the data</a> page, which links each of the underlying files directly.
scripts:
  - "/assets/js/sortable-table.js"
  - "/assets/js/jurisdiction-finder.js"
rail_label: "On this page"
sections:
  - id: mechanism
    label: "How the ranking was built"
  - id: equal
    label: "Equal parenting time"
  - id: primary
    label: "Lower earner primary"
  - id: credit-count
    label: "Who gives a formula credit"
  - id: ceilings
    label: "Where each schedule stops"
  - id: combined
    label: "Equal time vs. everyone else's primary"
  - id: gross-net
    label: "Why gross vs. net complicates this"
  - id: caveats
    label: "Limits"
  - id: check
    label: "Check it yourself"
seo_title: "Child Support by State: One Family in All 50 States"
seo_description: "The monthly child support order for the same family under every state's guidelines, at equal parenting time and primary custody, with data to download."
last_modified_at: 2026-12-27
schema_type: dataset
---

<section class="hero" markdown="1">
<p class="eyebrow">The fifty-state comparison</p>

# When one parent earns most of the money, Massachusetts orders the most of fifty-one jurisdictions at equal parenting time

<p class="lede">At the one worked example tested, Massachusetts's equal-parenting order ranks
first of fifty-one. Each state's amount comes from its own guidelines and was checked against that
state's official calculator or worksheet.</p>

<p class="lede">This is the weakest claim on this site. It rests on a single worked example and
generalizes to nothing beyond it.</p>
</section>

<div class="numeral-pair numeral-pair--solo">
  <div class="numeral">
    <span class="numeral-value">1 of 51</span>
    <p class="numeral-caption">Massachusetts's rank on the equal-parenting-time order, one worked example: three children, $201,000 and $29,640 a year, no child care</p>
  </div>
</div>

<p class="confidence-tag">See method below. One worked example; the ranking generalizes to nothing else.</p>

{% include disclosure.html %}

<div class="page-shell" markdown="1">
{% include chapter-rail.html %}
<div class="content-col" markdown="1">

<section id="mechanism" markdown="1">

## Every jurisdiction's amount was checked against its own official calculator or worksheet

Each state's amount comes from its own guidelines: one module per state computes it, and every module was checked against that state's official calculator or, where the calculator is not open to the public, a worksheet filled in by hand from the state's own statute. All fifty-one
pass. Georgia's online calculator needs an account, so Georgia was checked on its statutory worksheet.
Colorado was worked by hand from its 2026 statute, under which the parent who owes more pays the
difference between the two amounts. A 2023 commission example reads it lower. That reading gives $1,427 at equal time and $2,392 at primary custody, moves
the equal-time median from $2,000 to $1,979, and does not change where Massachusetts ranks.

New York is shown at its income cap: its schedule stops at $193,000 of combined income, and a New
York court may order more above it.

All fifty-one jurisdictions are ranked, at one set of incomes. Change the income level, the custody
split, or the number of children, and every ranking below could move, in either direction.

</section>

<section id="equal" markdown="1">

## At equal parenting time, Massachusetts's order is the highest of the fifty-one jurisdictions

<p class="stat-callout">
  <span class="stat-value">$4,388 a month</span>
  <span class="stat-label">Massachusetts's Box 1 (equal parenting time) order at the worked example: $220 more than New York, the next-highest of the fifty-one jurisdictions</span>
</p>

<figure class="exhibit" id="e11">
  <a class="lightbox-trigger" data-lightbox href="/figures/exhibits/E11-fifty-states-equal-parenting-one-fact-pattern.png"
     data-caption="At equal parenting time, Massachusetts orders the most of the fifty states."
     data-csv-href="/figures/working/fig5_states.csv" data-csv-label="Data (CSV)">
  <img src="/figures/exhibits/E11-fifty-states-equal-parenting-one-fact-pattern.png"
         width="1744" height="2189"
         alt="Bar chart ranking fifty-one jurisdictions' equal-parenting-time monthly child support orders at one set of incomes, three children, $201,000 and $29,640 in annual income, Massachusetts highlighted.">
  </a>
  <figcaption>
    <h3 class="exhibit-title">At equal parenting time, Massachusetts orders the most of the fifty states.</h3>
    <p class="exhibit-deck">Monthly order at one set of incomes, three children, $201,000 and $29,640, no child care.</p>
    <p class="exhibit-notes">New York is shown at its income cap; see method, above. One worked example; the ranking generalizes to nothing else.</p>
    <p class="exhibit-source">Source: <code>model/charts/fig5_states.py</code> ·
      <a href="/data/fifty-state/engine-51-2026-11-29.json">data (JSON)</a> ·
      <a href="/figures/working/fig5_states.csv">data (CSV)</a></p>
  </figcaption>
</figure>

<details markdown="1">
<summary>Method: the full fifty-one-jurisdiction ranking, equal parenting time</summary>

<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable data table: Full ranking, equal parenting time">
<table class="exhibit-table">
  <caption>Equal-parenting-time monthly order, all fifty-one jurisdictions: full data behind Exhibit E11</caption>
  <thead>
    <tr><th scope="col">Rank</th><th scope="col">Jurisdiction</th><th scope="col">Monthly order</th></tr>
  </thead>
  <tbody>
    <tr class="is-reader-state"><td>1</td><td>Massachusetts<span class="visually-hidden">, this page&rsquo;s worked example</span></td><td class="numeric">$4,388.48</td></tr>
    <tr><td>2</td><td>New York</td><td class="numeric">$4,168.48</td></tr>
    <tr><td>3</td><td>New Hampshire</td><td class="numeric">$3,828.23</td></tr>
    <tr><td>4</td><td>Texas</td><td class="numeric">$3,510.00</td></tr>
    <tr><td>5</td><td>Missouri</td><td class="numeric">$3,139.00</td></tr>
    <tr><td>6</td><td>Connecticut</td><td class="numeric">$3,112.20</td></tr>
    <tr><td>7</td><td>Wisconsin</td><td class="numeric">$3,105.90</td></tr>
    <tr><td>8</td><td>New Jersey</td><td class="numeric">$3,015.02</td></tr>
    <tr><td>9</td><td>North Dakota</td><td class="numeric">$2,950.00</td></tr>
    <tr><td>10</td><td>Washington</td><td class="numeric">$2,941.38</td></tr>
    <tr><td>11</td><td>Maine</td><td class="numeric">$2,899.02</td></tr>
    <tr><td>12</td><td>Hawaii</td><td class="numeric">$2,865.00</td></tr>
    <tr><td>13</td><td>Colorado</td><td class="numeric">$2,753.00</td></tr>
    <tr><td>14</td><td>Rhode Island</td><td class="numeric">$2,684.45</td></tr>
    <tr><td>15</td><td>Ohio</td><td class="numeric">$2,553.74</td></tr>
    <tr><td>16</td><td>California</td><td class="numeric">$2,459.18</td></tr>
    <tr><td>17</td><td>Pennsylvania</td><td class="numeric">$2,409.90</td></tr>
    <tr><td>18</td><td>Kansas</td><td class="numeric">$2,397.31</td></tr>
    <tr><td>19</td><td>Alaska</td><td class="numeric">$2,367.95</td></tr>
    <tr><td>20</td><td>Maryland</td><td class="numeric">$2,309.54</td></tr>
    <tr><td>21</td><td>Indiana</td><td class="numeric">$2,283.25</td></tr>
    <tr><td>22</td><td>Delaware</td><td class="numeric">$2,281.35</td></tr>
    <tr><td>23</td><td>District of Columbia</td><td class="numeric">$2,244.61</td></tr>
    <tr><td>24</td><td>Louisiana</td><td class="numeric">$2,126.55</td></tr>
    <tr><td>25</td><td>Mississippi</td><td class="numeric">$2,110.76</td></tr>
    <tr><td>26</td><td>Arkansas</td><td class="numeric">$2,016.00</td></tr>
    <tr><td>27</td><td>North Carolina</td><td class="numeric">$1,983.80</td></tr>
    <tr><td>28</td><td>Illinois</td><td class="numeric">$1,974.82</td></tr>
    <tr><td>29</td><td>Wyoming</td><td class="numeric">$1,896.36</td></tr>
    <tr><td>30</td><td>Virginia</td><td class="numeric">$1,878.74</td></tr>
    <tr><td>31</td><td>Iowa</td><td class="numeric">$1,878.27</td></tr>
    <tr><td>32</td><td>South Dakota</td><td class="numeric">$1,875.99</td></tr>
    <tr><td>33</td><td>Alabama</td><td class="numeric">$1,846.00</td></tr>
    <tr><td>34</td><td>Nevada</td><td class="numeric">$1,842.80</td></tr>
    <tr><td>35</td><td>Tennessee</td><td class="numeric">$1,832.55</td></tr>
    <tr><td>36</td><td>South Carolina</td><td class="numeric">$1,832.22</td></tr>
    <tr><td>37</td><td>West Virginia</td><td class="numeric">$1,824.89</td></tr>
    <tr><td>38</td><td>New Mexico</td><td class="numeric">$1,823.64</td></tr>
    <tr><td>39</td><td>Idaho</td><td class="numeric">$1,794.22</td></tr>
    <tr><td>40</td><td>Florida</td><td class="numeric">$1,774.03</td></tr>
    <tr><td>41</td><td>Vermont</td><td class="numeric">$1,686.42</td></tr>
    <tr><td>42</td><td>Nebraska</td><td class="numeric">$1,553.49</td></tr>
    <tr><td>43</td><td>Montana</td><td class="numeric">$1,524.62</td></tr>
    <tr><td>44</td><td>Michigan</td><td class="numeric">$1,435.36</td></tr>
    <tr><td>45</td><td>Arizona</td><td class="numeric">$1,410.03</td></tr>
    <tr><td>46</td><td>Oklahoma</td><td class="numeric">$1,385.10</td></tr>
    <tr><td>47</td><td>Georgia</td><td class="numeric">$1,351.11</td></tr>
    <tr><td>48</td><td>Minnesota</td><td class="numeric">$1,174.51</td></tr>
    <tr><td>49</td><td>Kentucky</td><td class="numeric">$1,087.79</td></tr>
    <tr><td>50</td><td>Oregon</td><td class="numeric">$1,071.55</td></tr>
    <tr><td>51</td><td>Utah</td><td class="numeric">$1,036.65</td></tr>
  </tbody>
</table>
</div>

</details>

</section>

<section id="primary" markdown="1">

## With the children primarily with the lower earner, only Hawaii's order is higher

<figure class="exhibit" id="e12">
  <a class="lightbox-trigger" data-lightbox href="/figures/exhibits/E12-fifty-states-lower-earner-primary-one-fact-pattern.png"
     data-caption="With the lower earner primary, only Hawaii orders more than Massachusetts."
     data-csv-href="/figures/working/fig5_states.csv" data-csv-label="Data (CSV)">
  <img src="/figures/exhibits/E12-fifty-states-lower-earner-primary-one-fact-pattern.png"
         width="1759" height="2230"
         loading="lazy"
         alt="Bar chart ranking fifty-one jurisdictions' monthly child support orders with the children primarily with the lower earner, same worked example as the equal-parenting ranking, Massachusetts highlighted.">
  </a>
  <figcaption>
    <h3 class="exhibit-title">With the lower earner primary, only Hawaii orders more than Massachusetts.</h3>
    <p class="exhibit-deck">The same family with the children primarily with the lower earner.</p>
    <p class="exhibit-notes">Hawaii's design is shared with Delaware and Montana; at this income gap it exhausts the self-support reserve (the income floor a worksheet protects for the payor) differently from an income-shares schedule (the combined-income method most states, including Massachusetts, use).</p>
    <p class="exhibit-source">Source: <code>model/charts/fig5_states.py</code> ·
      <a href="/data/fifty-state/engine-51-2026-11-29.json">data (JSON)</a> ·
      <a href="/figures/working/fig5_states.csv">data (CSV)</a></p>
  </figcaption>
</figure>

<details markdown="1">
<summary>Method: the full fifty-one-jurisdiction ranking, lower earner primary</summary>

<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable data table: Full ranking, lower-earner primary custody">
<table class="exhibit-table">
  <caption>Lower-earner-primary monthly order, all fifty-one jurisdictions: full data behind Exhibit E12</caption>
  <thead>
    <tr><th scope="col">Rank</th><th scope="col">Jurisdiction</th><th scope="col">Monthly order</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Hawaii</td><td class="numeric">$5,860.00</td></tr>
    <tr class="is-reader-state"><td>2</td><td>Massachusetts<span class="visually-hidden">, this page&rsquo;s worked example</span></td><td class="numeric">$4,714.22</td></tr>
    <tr><td>3</td><td>Wisconsin</td><td class="numeric">$4,491.71</td></tr>
    <tr><td>4</td><td>New York</td><td class="numeric">$4,168.48</td></tr>
    <tr><td>5</td><td>Delaware</td><td class="numeric">$3,990.73</td></tr>
    <tr><td>6</td><td>Kansas</td><td class="numeric">$3,938.71</td></tr>
    <tr><td>7</td><td>New Hampshire</td><td class="numeric">$3,828.23</td></tr>
    <tr><td>8</td><td>Texas</td><td class="numeric">$3,510.00</td></tr>
    <tr><td>9</td><td>California</td><td class="numeric">$3,466.95</td></tr>
    <tr><td>10</td><td>Alaska</td><td class="numeric">$3,462.88</td></tr>
    <tr><td>11</td><td>District of Columbia</td><td class="numeric">$3,461.72</td></tr>
    <tr><td>12</td><td>Maryland</td><td class="numeric">$3,295.11</td></tr>
    <tr><td>13</td><td>Louisiana</td><td class="numeric">$3,269.06</td></tr>
    <tr><td>14</td><td>North Dakota</td><td class="numeric">$3,217.00</td></tr>
    <tr><td>15</td><td>Colorado</td><td class="numeric">$3,190.97</td></tr>
    <tr><td>16</td><td>Missouri</td><td class="numeric">$3,139.00</td></tr>
    <tr><td>17</td><td>Illinois</td><td class="numeric">$3,131.27</td></tr>
    <tr><td>18</td><td>Pennsylvania</td><td class="numeric">$3,129.50</td></tr>
    <tr><td>19</td><td>Montana</td><td class="numeric">$3,127.72</td></tr>
    <tr><td>20</td><td>Rhode Island</td><td class="numeric">$3,123.22</td></tr>
    <tr><td>21</td><td>Connecticut</td><td class="numeric">$3,112.20</td></tr>
    <tr><td>22</td><td>North Carolina</td><td class="numeric">$3,034.98</td></tr>
    <tr><td>23</td><td>Iowa</td><td class="numeric">$3,018.16</td></tr>
    <tr><td>24</td><td>New Jersey</td><td class="numeric">$3,015.02</td></tr>
    <tr><td>25</td><td>South Dakota</td><td class="numeric">$2,973.49</td></tr>
    <tr><td>26</td><td>Washington</td><td class="numeric">$2,941.38</td></tr>
    <tr><td>27</td><td>Maine</td><td class="numeric">$2,899.02</td></tr>
    <tr><td>28</td><td>Alabama</td><td class="numeric">$2,836.00</td></tr>
    <tr><td>29</td><td>Michigan</td><td class="numeric">$2,817.36</td></tr>
    <tr><td>30</td><td>New Mexico</td><td class="numeric">$2,795.32</td></tr>
    <tr><td>31</td><td>Wyoming</td><td class="numeric">$2,789.92</td></tr>
    <tr><td>32</td><td>Virginia</td><td class="numeric">$2,672.09</td></tr>
    <tr><td>33</td><td>South Carolina</td><td class="numeric">$2,669.21</td></tr>
    <tr><td>34</td><td>West Virginia</td><td class="numeric">$2,619.45</td></tr>
    <tr><td>35</td><td>Mississippi</td><td class="numeric">$2,609.85</td></tr>
    <tr><td>36</td><td>Vermont</td><td class="numeric">$2,594.42</td></tr>
    <tr><td>37</td><td>Florida</td><td class="numeric">$2,581.22</td></tr>
    <tr><td>38</td><td>Ohio</td><td class="numeric">$2,553.74</td></tr>
    <tr><td>39</td><td>Idaho</td><td class="numeric">$2,549.85</td></tr>
    <tr><td>40</td><td>Indiana</td><td class="numeric">$2,548.03</td></tr>
    <tr><td>41</td><td>Georgia</td><td class="numeric">$2,524.03</td></tr>
    <tr><td>42</td><td>Nebraska</td><td class="numeric">$2,510.02</td></tr>
    <tr><td>43</td><td>Nevada</td><td class="numeric">$2,485.00</td></tr>
    <tr><td>44</td><td>Arizona</td><td class="numeric">$2,390.73</td></tr>
    <tr><td>45</td><td>Arkansas</td><td class="numeric">$2,348.00</td></tr>
    <tr><td>46</td><td>Utah</td><td class="numeric">$2,311.00</td></tr>
    <tr><td>47</td><td>Minnesota</td><td class="numeric">$2,271.10</td></tr>
    <tr><td>48</td><td>Oklahoma</td><td class="numeric">$2,109.46</td></tr>
    <tr><td>49</td><td>Tennessee</td><td class="numeric">$2,031.17</td></tr>
    <tr><td>50</td><td>Kentucky</td><td class="numeric">$1,871.67</td></tr>
    <tr><td>51</td><td>Oregon</td><td class="numeric">$1,771.64</td></tr>
  </tbody>
</table>
</div>

</details>

</section>

<section id="credit-count" markdown="1">

## In Massachusetts and 22 other states, having the children a third of the time lowers the order by nothing.

Massachusetts's primary-custody box already assumes the paying parent has the children about a
third of the time and gives nothing for it: the order is the same as for a parent with no
overnights.

<figure class="exhibit" id="e13">
  <a class="lightbox-trigger" data-lightbox href="/figures/exhibits/E13-credit-at-122-overnights-28-of-51.png"
     data-caption="In Massachusetts and 22 other states, having the children a third of the time lowers the order by nothing."
     data-csv-href="/data/fifty-state/credit-at-122-2026-09-05.json" data-csv-label="Data (JSON)">
  <img src="/figures/exhibits/E13-credit-at-122-overnights-28-of-51.png"
         width="1736" height="1554"
         loading="lazy"
         alt="Tile map of fifty-one jurisdictions showing which give a formula-based child support credit at 122 overnights, about one-third time, and which do not.">
  </a>
  <figcaption>
    <h3 class="exhibit-title">In Massachusetts and 22 other states, having the children a third of the time lowers the order by nothing.</h3>
    <p class="exhibit-deck">Twenty-eight states give that parent a formula credit; 23 do not. A count, not a dollar amount.</p>
    <p class="exhibit-notes">In the one clean pairing with a credit-giving state the dollar effect runs the other way, so the count is a structural fact and nothing more.</p>
    <p class="exhibit-source">Source: <a href="/data/fifty-state/credit-at-122-2026-09-05.json">data (JSON)</a></p>
  </figcaption>
</figure>

</section>

<section id="ceilings" markdown="1">

## Massachusetts keeps its formula running past the income where most states hand the decision to a judge

**This is a ceiling on income, not a ceiling on support.** Most states stop applying their formula
once the parents' combined income passes a stated figure. Above it a judge decides the amount
instead of the schedule. Nothing here caps what anyone pays.

Massachusetts runs its formula up to $450,000 of combined parental income. That is the 13th highest
income ceiling among the 41 states that set one, so most of them stop before Massachusetts does,
and a family whose income they would leave to a judge is still inside the formula here. Ten states set no income ceiling at all, so their formula never stops.

This corrects an earlier comparison this project made against nine benchmark states, where
Massachusetts appeared second.

<figure class="exhibit" id="e16">
  <a class="lightbox-trigger" data-lightbox href="/figures/exhibits/E16-where-each-presumptive-schedule-stops-51.png"
     data-caption="Massachusetts's presumptive formula runs to $450,000; 12 schedules run higher, 28 stop lower."
     data-csv-href="/figures/working/fig9_schedule_ceilings.csv" data-csv-label="Data (CSV)">
  <img src="/figures/exhibits/E16-where-each-presumptive-schedule-stops-51.png"
         width="1663" height="2584"
         loading="lazy"
         alt="Bar chart ranking the combined-income ceiling of each jurisdiction's presumptive child support schedule, forty-one jurisdictions with a stated ceiling, Massachusetts marked at $450,000.">
  </a>
  <figcaption>
    <h3 class="exhibit-title">Massachusetts's presumptive formula runs to $450,000; 12 schedules run higher, 28 stop lower.</h3>
    <p class="exhibit-deck">Forty-one jurisdictions have a combined-income schedule that stops at a stated figure; the median is $360,000, seven stop at exactly $40,000 a month, and Utah's runs to $1.2 million.</p>
    <p class="exhibit-notes">Ten jurisdictions use a percentage-of-obligor, Melson, or open formula with no combined ceiling. Net-income ceilings are not dollar-for-dollar comparable with gross ones.</p>
    <p class="exhibit-source">Source: <code>model/charts/fig9_ceilings.py</code> ·
      <a href="/data/fifty-state/ceilings-2026-09-06.json">data (JSON)</a> ·
      <a href="/figures/working/fig9_schedule_ceilings.csv">data (CSV)</a></p>
  </figcaption>
</figure>

<details markdown="1">
<summary>Method: every jurisdiction's stated ceiling, and the ten with none</summary>

<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable data table: Combined-income ceilings, jurisdictions with one stated">
<table class="exhibit-table">
  <caption>Combined-income ceiling of the presumptive schedule, 41 jurisdictions that state one: full data behind Exhibit E16</caption>
  <thead>
    <tr><th scope="col">Rank</th><th scope="col">Jurisdiction</th><th scope="col">Ceiling (annual)</th><th scope="col">Basis</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Utah</td><td class="numeric">$1,200,000</td><td>gross</td></tr>
    <tr><td>2</td><td>Louisiana</td><td class="numeric">$600,000</td><td>gross</td></tr>
    <tr><td>3</td><td>Washington</td><td class="numeric">$600,000</td><td>net</td></tr>
    <tr><td>4</td><td>Virginia</td><td class="numeric">$510,000</td><td>gross</td></tr>
    <tr><td>5</td><td>Colorado</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>6</td><td>Georgia</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>7</td><td>Missouri</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>8</td><td>New Mexico</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>9</td><td>North Carolina</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>10</td><td>Rhode Island</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>11</td><td>South Carolina</td><td class="numeric">$480,000</td><td>gross</td></tr>
    <tr><td>12</td><td>Indiana</td><td class="numeric">$478,400</td><td>gross</td></tr>
    <tr class="is-reader-state"><td>13</td><td>Massachusetts<span class="visually-hidden">, this page&rsquo;s worked example</span></td><td class="numeric">$450,000</td><td>gross</td></tr>
    <tr><td>14</td><td>Idaho</td><td class="numeric">$440,000</td><td>gross</td></tr>
    <tr><td>15</td><td>West Virginia</td><td class="numeric">$420,000</td><td>gross</td></tr>
    <tr><td>16</td><td>Maine</td><td class="numeric">$400,000</td><td>gross</td></tr>
    <tr><td>17</td><td>New Hampshire</td><td class="numeric">$373,068</td><td>gross</td></tr>
    <tr><td>18</td><td>Vermont</td><td class="numeric">$360,300</td><td>other</td></tr>
    <tr><td>19</td><td>Alabama</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>20</td><td>Arizona</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>21</td><td>Arkansas</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>22</td><td>Iowa</td><td class="numeric">$360,000</td><td>net</td></tr>
    <tr><td>23</td><td>Kentucky</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>24</td><td>Maryland</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>25</td><td>Oregon</td><td class="numeric">$360,000</td><td>gross</td></tr>
    <tr><td>26</td><td>Pennsylvania</td><td class="numeric">$360,000</td><td>net</td></tr>
    <tr><td>27</td><td>South Dakota</td><td class="numeric">$360,000</td><td>net</td></tr>
    <tr><td>28</td><td>Tennessee</td><td class="numeric">$339,000</td><td>gross</td></tr>
    <tr><td>29</td><td>Ohio</td><td class="numeric">$336,000</td><td>gross</td></tr>
    <tr><td>30</td><td>Illinois</td><td class="numeric">$328,500</td><td>net</td></tr>
    <tr><td>31</td><td>Connecticut</td><td class="numeric">$312,000</td><td>net</td></tr>
    <tr><td>32</td><td>District of Columbia</td><td class="numeric">$240,000</td><td>gross</td></tr>
    <tr><td>33</td><td>Minnesota</td><td class="numeric">$240,000</td><td>gross</td></tr>
    <tr><td>34</td><td>Nebraska</td><td class="numeric">$240,000</td><td>net</td></tr>
    <tr><td>35</td><td>Kansas</td><td class="numeric">$216,000</td><td>gross</td></tr>
    <tr><td>36</td><td>Michigan</td><td class="numeric">$214,459</td><td>net</td></tr>
    <tr><td>37</td><td>New York</td><td class="numeric">$193,000</td><td>gross</td></tr>
    <tr><td>38</td><td>New Jersey</td><td class="numeric">$187,200</td><td>net</td></tr>
    <tr><td>39</td><td>Oklahoma</td><td class="numeric">$180,000</td><td>gross</td></tr>
    <tr><td>40</td><td>Wyoming</td><td class="numeric">$180,000</td><td>net</td></tr>
    <tr><td>41</td><td>Florida</td><td class="numeric">$120,000</td><td>net</td></tr>
  </tbody>
</table>
</div>

<p>Ten further jurisdictions state no combined-income ceiling for their presumptive schedule:</p>

<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable data table: Jurisdictions with no stated combined-income ceiling">
<table class="exhibit-table">
  <caption>Jurisdictions with no stated combined-income ceiling</caption>
  <thead>
    <tr><th scope="col">Jurisdiction</th><th scope="col">Formula type</th></tr>
  </thead>
  <tbody>
    <tr><td>Alaska</td><td>obligor cap, not combined income</td></tr>
    <tr><td>California</td><td>no stated ceiling</td></tr>
    <tr><td>Delaware</td><td>no stated ceiling</td></tr>
    <tr><td>Hawaii</td><td>no stated ceiling</td></tr>
    <tr><td>Mississippi</td><td>obligor cap, not combined income</td></tr>
    <tr><td>Montana</td><td>no stated ceiling</td></tr>
    <tr><td>Nevada</td><td>obligor cap, not combined income</td></tr>
    <tr><td>North Dakota</td><td>obligor cap, not combined income</td></tr>
    <tr><td>Texas</td><td>obligor cap, not combined income</td></tr>
    <tr><td>Wisconsin</td><td>no stated ceiling</td></tr>
  </tbody>
</table>
</div>

</details>

</section>

<section id="combined" markdown="1">

## Massachusetts charges more for joint custody than 48 states charge when the recipient has primary custody

<p class="caveat">Here and throughout the site, "48 states" counts the District of Columbia,
which sets its own guidelines, as one of the 48.</p>

The same worked example, recombined: Massachusetts under Box 1 (children half the time with each
parent) is placed on the same scale as every other jurisdiction computed with the children primarily
with the lower earner. Only Hawaii and Wisconsin order more at primary custody than Massachusetts
does at equal time; Massachusetts's own primary-custody order, $4,714.22, is included for scale.
Both states' amounts were checked against each state's own official calculator or worksheet. In their own words: Hawaii's own 2024 Guidelines compute the
order on net income, converting each parent's gross pay through a published table before the
worksheet runs; Wisconsin's own court-form worksheets set the percentage-of-income schedule on gross
income, the same basis Massachusetts uses.

The Commonwealth's own consultant attributes Massachusetts's higher amounts to cost of living, not
formula design (see
<a href="/paper/Comments-to-the-Trial-Court-with-Attachments-A-and-D.pdf">Attachment D</a>). Cost of
living may explain the level of Massachusetts's orders generally, but it doesn't explain why an
arrangement giving each parent half the time is priced here where sole primary custody is priced
almost everywhere else.

The federal government's own cost-of-living measure does not back the explanation either. The
Bureau of Economic Analysis's Regional Price Parities, all items, score Massachusetts 105.8 for
2024, lower than six other places: California scores 110.7, Hawaii scores 110.0, the District of
Columbia scores 109.9, New Jersey scores 108.8, New York scores 107.9, and Washington scores 107.0.
Every one of those six orders less than Massachusetts at equal parenting time. If cost of living
set the ranking, the six most expensive places in the country would sit above Massachusetts, not
below it. (Source: Bureau of Economic Analysis, Regional Price Parities by State, 2024, released
February 19, 2026.) [The cost-of-living page](/findings/cost-of-living/) sets the six side by side,
at equal time and at primary custody.

<figure class="exhibit" id="e17">
  <a class="lightbox-trigger" data-lightbox href="/figures/exhibits/E17-ma-equal-time-vs-others-primary-custody.png"
     data-caption="At primary custody, only Wisconsin and Hawaii order more than Massachusetts does at equal time."
     data-csv-href="/figures/working/fig10_ma_shared_vs_primary.csv" data-csv-label="Data (CSV)">
  <img src="/figures/exhibits/E17-ma-equal-time-vs-others-primary-custody.png"
         width="1852" height="2264"
         loading="lazy"
         alt="Bar chart of monthly child support orders in fifty-one jurisdictions, fifty computed with the children primarily with the lower earner and Massachusetts computed twice: once under equal parenting time and once under primary custody for scale.">
  </a>
  <figcaption>
    <h3 class="exhibit-title">At primary custody, only Wisconsin and Hawaii order more than Massachusetts does at equal time.</h3>
    <p class="exhibit-deck">The same worked example as the two rankings above, with Massachusetts computed under Box 1 and every other jurisdiction computed with the children primarily with the lower earner.</p>
    <p class="exhibit-notes">Massachusetts's own primary-custody order, $4,714, is marked for scale and isn't part of the ranked comparison.</p>
    <p class="exhibit-source">Source: <code>model/charts/fig10_ma_shared_vs_primary.py</code> ·
      <a href="/figures/working/fig10_ma_shared_vs_primary.csv">data (CSV)</a></p>
  </figcaption>
</figure>

<details markdown="1">
<summary>Method: the full combined table, Massachusetts equal-time vs. every jurisdiction's primary-custody order</summary>

<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable data table: Massachusetts equal-time order vs. every other jurisdiction's primary-custody order">
<table class="exhibit-table">
  <caption>Massachusetts's equal-time order against every other jurisdiction's primary-custody order: full data behind Exhibit E17</caption>
  <thead>
    <tr><th scope="col">Rank</th><th scope="col">Jurisdiction</th><th scope="col">Custody basis</th><th scope="col">Monthly order</th></tr>
  </thead>
  <tbody>
    <tr><td>1</td><td>Hawaii</td><td>primary</td><td class="numeric">$5,860.00</td></tr>
    <tr class="is-reader-state"><td>&mdash;</td><td>Massachusetts<span class="visually-hidden">, this page&rsquo;s worked example</span></td><td>primary (for scale, not ranked)</td><td class="numeric">$4,714.22</td></tr>
    <tr><td>2</td><td>Wisconsin</td><td>primary</td><td class="numeric">$4,491.71</td></tr>
    <tr class="is-reader-state"><td>3</td><td>Massachusetts<span class="visually-hidden">, this page&rsquo;s worked example</span></td><td>equal</td><td class="numeric">$4,388.48</td></tr>
    <tr><td>4</td><td>New York</td><td>primary</td><td class="numeric">$4,168.48</td></tr>
    <tr><td>5</td><td>Delaware</td><td>primary</td><td class="numeric">$3,990.73</td></tr>
    <tr><td>6</td><td>Kansas</td><td>primary</td><td class="numeric">$3,938.71</td></tr>
    <tr><td>7</td><td>New Hampshire</td><td>primary</td><td class="numeric">$3,828.23</td></tr>
    <tr><td>8</td><td>Texas</td><td>primary</td><td class="numeric">$3,510.00</td></tr>
    <tr><td>9</td><td>California</td><td>primary</td><td class="numeric">$3,466.95</td></tr>
    <tr><td>10</td><td>Alaska</td><td>primary</td><td class="numeric">$3,462.88</td></tr>
    <tr><td>11</td><td>District of Columbia</td><td>primary</td><td class="numeric">$3,461.72</td></tr>
    <tr><td>12</td><td>Maryland</td><td>primary</td><td class="numeric">$3,295.11</td></tr>
    <tr><td>13</td><td>Louisiana</td><td>primary</td><td class="numeric">$3,269.06</td></tr>
    <tr><td>14</td><td>North Dakota</td><td>primary</td><td class="numeric">$3,217.00</td></tr>
    <tr><td>15</td><td>Colorado</td><td>primary</td><td class="numeric">$3,190.97</td></tr>
    <tr><td>16</td><td>Missouri</td><td>primary</td><td class="numeric">$3,139.00</td></tr>
    <tr><td>17</td><td>Illinois</td><td>primary</td><td class="numeric">$3,131.27</td></tr>
    <tr><td>18</td><td>Pennsylvania</td><td>primary</td><td class="numeric">$3,129.50</td></tr>
    <tr><td>19</td><td>Montana</td><td>primary</td><td class="numeric">$3,127.72</td></tr>
    <tr><td>20</td><td>Rhode Island</td><td>primary</td><td class="numeric">$3,123.22</td></tr>
    <tr><td>21</td><td>Connecticut</td><td>primary</td><td class="numeric">$3,112.20</td></tr>
    <tr><td>22</td><td>North Carolina</td><td>primary</td><td class="numeric">$3,034.98</td></tr>
    <tr><td>23</td><td>Iowa</td><td>primary</td><td class="numeric">$3,018.16</td></tr>
    <tr><td>24</td><td>New Jersey</td><td>primary</td><td class="numeric">$3,015.02</td></tr>
    <tr><td>25</td><td>South Dakota</td><td>primary</td><td class="numeric">$2,973.49</td></tr>
    <tr><td>26</td><td>Washington</td><td>primary</td><td class="numeric">$2,941.38</td></tr>
    <tr><td>27</td><td>Maine</td><td>primary</td><td class="numeric">$2,899.02</td></tr>
    <tr><td>28</td><td>Alabama</td><td>primary</td><td class="numeric">$2,836.00</td></tr>
    <tr><td>29</td><td>Michigan</td><td>primary</td><td class="numeric">$2,817.36</td></tr>
    <tr><td>30</td><td>New Mexico</td><td>primary</td><td class="numeric">$2,795.32</td></tr>
    <tr><td>31</td><td>Wyoming</td><td>primary</td><td class="numeric">$2,789.92</td></tr>
    <tr><td>32</td><td>Virginia</td><td>primary</td><td class="numeric">$2,672.09</td></tr>
    <tr><td>33</td><td>South Carolina</td><td>primary</td><td class="numeric">$2,669.21</td></tr>
    <tr><td>34</td><td>West Virginia</td><td>primary</td><td class="numeric">$2,619.45</td></tr>
    <tr><td>35</td><td>Mississippi</td><td>primary</td><td class="numeric">$2,609.85</td></tr>
    <tr><td>36</td><td>Vermont</td><td>primary</td><td class="numeric">$2,594.42</td></tr>
    <tr><td>37</td><td>Florida</td><td>primary</td><td class="numeric">$2,581.22</td></tr>
    <tr><td>38</td><td>Ohio</td><td>primary</td><td class="numeric">$2,553.74</td></tr>
    <tr><td>39</td><td>Idaho</td><td>primary</td><td class="numeric">$2,549.85</td></tr>
    <tr><td>40</td><td>Indiana</td><td>primary</td><td class="numeric">$2,548.03</td></tr>
    <tr><td>41</td><td>Georgia</td><td>primary</td><td class="numeric">$2,524.03</td></tr>
    <tr><td>42</td><td>Nebraska</td><td>primary</td><td class="numeric">$2,510.02</td></tr>
    <tr><td>43</td><td>Nevada</td><td>primary</td><td class="numeric">$2,485.00</td></tr>
    <tr><td>44</td><td>Arizona</td><td>primary</td><td class="numeric">$2,390.73</td></tr>
    <tr><td>45</td><td>Arkansas</td><td>primary</td><td class="numeric">$2,348.00</td></tr>
    <tr><td>46</td><td>Utah</td><td>primary</td><td class="numeric">$2,311.00</td></tr>
    <tr><td>47</td><td>Minnesota</td><td>primary</td><td class="numeric">$2,271.10</td></tr>
    <tr><td>48</td><td>Oklahoma</td><td>primary</td><td class="numeric">$2,109.46</td></tr>
    <tr><td>49</td><td>Tennessee</td><td>primary</td><td class="numeric">$2,031.17</td></tr>
    <tr><td>50</td><td>Kentucky</td><td>primary</td><td class="numeric">$1,871.67</td></tr>
    <tr><td>51</td><td>Oregon</td><td>primary</td><td class="numeric">$1,771.64</td></tr>
  </tbody>
</table>
</div>

</details>

</section>

<section id="gross-net" markdown="1">

## While two task forces declined to move to net income, three economic reviews since have reported the amounts running above the benchmarks

Every ranking above uses each jurisdiction's own income basis, gross or net as its guidelines define
it, because that's how each state actually calculates its order. The ceiling table above states the
basis for jurisdictions with a stated combined-income cap; the two jurisdictions that outrank
Massachusetts in the comparison above are noted where that claim is made. Massachusetts uses gross
throughout, and whether gross is the right basis is a live, unresolved question inside its own
review process.

{% include figure.html
   id="e27"
   img="/figures/exhibits/E27-gross-vs-net-deferred-1-of-5-cycles.png"
   alt="Timeline of seven Massachusetts child support guidelines reviews from 2002 to 2025, marking the five whose own report or economic review declined to move from gross to net income."
   title="Five reviews have taken up gross versus net. None changed it."
   deck="Massachusetts guidelines reviews since 2002. Filled: the cycle's own report or economic review declines the change."
   notes="Each filled year carries a verbatim quote from that cycle's own document, with page numbers in the source file. The 2002 and 2006 reviews say nothing on the question."
   source_script="model/charts/fig11_deferral_timeline.py"
   csv_href="/figures/working/fig11_deferral_timeline.csv" %}

The 2008 Report of the Child Support Guidelines Task Force records that <q>there was little support on the Task Force for basing orders on net income, although this was suggested and discussed.</q> The 2012 Report goes further and names the source of the request: <q>a recurrent comment from noncustodial parents was the suggestion to base the Guidelines on net income instead of gross. The Task Force declines to recommend this change. The Task Force reasons that the current practice of utilizing the combined gross income of the parties remains the simplest option.</q> Simplicity is the reason given. Neither report states a finding that a gross basis measures the burden correctly.

The three economic reviews since then were commissioned by the Commonwealth and reported something else again. The 2017 review found the Massachusetts amounts for one child <q>have been higher than all of the benchmarks in at least the last two quadrennial reviews in 2008-2009 and 2012-2013</q>, and running 37 and 63 percent above the USDA national estimates at middle and high incomes. The 2021 review found the same pattern at 34 and 58 percent. The 2025 review records that gross versus net was discussed <q>again in this review, as prior task forces have done</q>, with no change recommended <q>at this time</q>. The analysis was done. The amounts stayed.

</section>

<section id="caveats" markdown="1">

## Every figure here is one family at one set of incomes, and the ranking holds for that family only

<p class="caveat">One worked example is not a distribution, and Massachusetts is not first at every
pair of incomes. At $100,000 and $60,000, for example, New York, New Hampshire and Texas all order more
at equal time. Nothing here says what a two-child family, or a family with claimed child care, would
see in any of these fifty-one jurisdictions.</p>

<p class="caveat">Nothing here says Massachusetts's amounts are wrong. The Commonwealth's own
consultant's stated reason for them is cost of living, and the comparison above finds it does not explain the ranking. What
this page does show, at the one worked example tested: an arrangement giving each parent equal time is
priced by Massachusetts's Worksheet at a level most other jurisdictions reserve for one parent having
the children the great majority of the time.</p>

</section>

<section id="check" markdown="1">

<div class="check-yourself">
<h2>Check it yourself</h2>
<p>The rankings come from these files. Each state's amount is computed by a module checked against that state's official calculator or worksheet.</p>
<ul>
  <li><strong><a href="/the-data/">The data</a></strong></li>
  <li><strong><a href="/data/fifty-state/engine-51-2026-11-29.json"><code>engine-51-2026-11-29.json</code></a></strong>
    The fifty-one monthly orders on this page.</li>
  <li><strong><code>model/states/</code></strong>
    The engine that computes them: one module per jurisdiction, each citing the guideline text it
    implements (Massachusetts: <a href="/model/states/ma.py"><code>ma.py</code></a>; every state is
    <code>/model/states/&lt;two-letter code&gt;.py</code>).
    <a href="/model/compare.py"><code>model/compare.py</code></a> reruns the ranking at any incomes.</li>
  <li><strong><a href="/data/fifty-state/tier-50-2026-09-05.json"><code>tier-50-2026-09-05.json</code></a></strong>
    The earlier fifty-jurisdiction record, kept for reference.</li>
  <li><strong><a href="/data/fifty-state/credit-at-122-2026-09-05.json"><code>credit-at-122-2026-09-05.json</code></a></strong></li>
  <li><strong><a href="/data/fifty-state/ceilings-2026-09-06.json"><code>ceilings-2026-09-06.json</code></a></strong></li>
  <li><strong><a href="/data/deferrals-gross-vs-net.json"><code>deferrals-gross-vs-net.json</code></a></strong>
    The gross-vs-net deferral timeline's own source, grepped from <code>data/extracted/*.flow.txt</code>.</li>
</ul>
</div>

</section>

<div class="comparison-embed" markdown="0">
    <section id="comparison">
      <h2>All fifty-one jurisdictions, both custody arrangements</h2>
      <p>One worked example (three children, $201,000 and $29,640 a year); Massachusetts pinned at
      the top. &dagger; New York exceeds its $193,000 schedule; the rate above that is discretionary.</p>

      <p class="jurisdiction-readout" id="jurisdiction-readout" aria-live="polite">Massachusetts:
      $4,388/mo equal parenting (rank 1 of 51), $4,714/mo primary custody (rank 2 of 51).</p>

      <div class="table-tools">
        <div class="table-finder">
          <label for="jurisdiction-finder">Jump to a jurisdiction</label>
          <select id="jurisdiction-finder" data-jurisdiction-finder
                  data-finder-table="fifty-table" data-finder-readout="jurisdiction-readout">
            <option value="alabama">Alabama</option>
            <option value="alaska">Alaska</option>
            <option value="arizona">Arizona</option>
            <option value="arkansas">Arkansas</option>
            <option value="california">California</option>
            <option value="colorado">Colorado</option>
            <option value="connecticut">Connecticut</option>
            <option value="delaware">Delaware</option>
            <option value="district of columbia">District of Columbia</option>
            <option value="florida">Florida</option>
            <option value="georgia">Georgia</option>
            <option value="hawaii">Hawaii</option>
            <option value="idaho">Idaho</option>
            <option value="illinois">Illinois</option>
            <option value="indiana">Indiana</option>
            <option value="iowa">Iowa</option>
            <option value="kansas">Kansas</option>
            <option value="kentucky">Kentucky</option>
            <option value="louisiana">Louisiana</option>
            <option value="maine">Maine</option>
            <option value="maryland">Maryland</option>
            <option value="massachusetts" selected>Massachusetts</option>
            <option value="michigan">Michigan</option>
            <option value="minnesota">Minnesota</option>
            <option value="mississippi">Mississippi</option>
            <option value="missouri">Missouri</option>
            <option value="montana">Montana</option>
            <option value="nebraska">Nebraska</option>
            <option value="nevada">Nevada</option>
            <option value="new hampshire">New Hampshire</option>
            <option value="new jersey">New Jersey</option>
            <option value="new mexico">New Mexico</option>
            <option value="new york">New York</option>
            <option value="north carolina">North Carolina</option>
            <option value="north dakota">North Dakota</option>
            <option value="ohio">Ohio</option>
            <option value="oklahoma">Oklahoma</option>
            <option value="oregon">Oregon</option>
            <option value="pennsylvania">Pennsylvania</option>
            <option value="rhode island">Rhode Island</option>
            <option value="south carolina">South Carolina</option>
            <option value="south dakota">South Dakota</option>
            <option value="tennessee">Tennessee</option>
            <option value="texas">Texas</option>
            <option value="utah">Utah</option>
            <option value="vermont">Vermont</option>
            <option value="virginia">Virginia</option>
            <option value="washington">Washington</option>
            <option value="west virginia">West Virginia</option>
            <option value="wisconsin">Wisconsin</option>
            <option value="wyoming">Wyoming</option>
          </select>
        </div>

        <div class="table-filter">
          <label for="jurisdiction-filter">Filter by jurisdiction</label>
          <input type="text" id="jurisdiction-filter" data-table-filter="fifty-table" aria-controls="fifty-table">
        </div>
      </div>

      <div class="exhibit-table-wrap">
        <table class="exhibit-table" id="fifty-table" data-sortable>
          <thead>
            <tr>
              <th><button data-sort-key="state" aria-sort="none">Jurisdiction</button></th>
              <th class="numeric"><button data-sort-key="s1" data-sort-type="number" aria-sort="descending">Order at equal parenting time</button></th>
              <th class="numeric"><button data-sort-key="s2" data-sort-type="number" aria-sort="none">Order at primary custody</button></th>
            </tr>
          </thead>
          <tbody>
      <tr class="is-reader-state" data-filter-text="massachusetts">
        <td>Massachusetts</td>
        <td class="numeric" data-sort-value="4388.48">$4,388/mo</td>
        <td class="numeric" data-sort-value="4714.22">$4,714/mo</td>
      </tr>
      <tr data-filter-text="new york">
        <td>New York &dagger;</td>
        <td class="numeric" data-sort-value="4168.48">$4,168/mo</td>
        <td class="numeric" data-sort-value="4168.48">$4,168/mo</td>
      </tr>
      <tr data-filter-text="new hampshire">
        <td>New Hampshire</td>
        <td class="numeric" data-sort-value="3828.23">$3,828/mo</td>
        <td class="numeric" data-sort-value="3828.23">$3,828/mo</td>
      </tr>
      <tr data-filter-text="texas">
        <td>Texas</td>
        <td class="numeric" data-sort-value="3510.00">$3,510/mo</td>
        <td class="numeric" data-sort-value="3510.00">$3,510/mo</td>
      </tr>
      <tr data-filter-text="missouri">
        <td>Missouri</td>
        <td class="numeric" data-sort-value="3139.00">$3,139/mo</td>
        <td class="numeric" data-sort-value="3139.00">$3,139/mo</td>
      </tr>
      <tr data-filter-text="connecticut">
        <td>Connecticut</td>
        <td class="numeric" data-sort-value="3112.20">$3,112/mo</td>
        <td class="numeric" data-sort-value="3112.20">$3,112/mo</td>
      </tr>
      <tr data-filter-text="wisconsin">
        <td>Wisconsin</td>
        <td class="numeric" data-sort-value="3105.90">$3,106/mo</td>
        <td class="numeric" data-sort-value="4491.71">$4,492/mo</td>
      </tr>
      <tr data-filter-text="new jersey">
        <td>New Jersey</td>
        <td class="numeric" data-sort-value="3015.02">$3,015/mo</td>
        <td class="numeric" data-sort-value="3015.02">$3,015/mo</td>
      </tr>
      <tr data-filter-text="north dakota">
        <td>North Dakota</td>
        <td class="numeric" data-sort-value="2950.00">$2,950/mo</td>
        <td class="numeric" data-sort-value="3217.00">$3,217/mo</td>
      </tr>
      <tr data-filter-text="washington">
        <td>Washington</td>
        <td class="numeric" data-sort-value="2941.38">$2,941/mo</td>
        <td class="numeric" data-sort-value="2941.38">$2,941/mo</td>
      </tr>
      <tr data-filter-text="maine">
        <td>Maine</td>
        <td class="numeric" data-sort-value="2899.02">$2,899/mo</td>
        <td class="numeric" data-sort-value="2899.02">$2,899/mo</td>
      </tr>
      <tr data-filter-text="hawaii">
        <td>Hawaii</td>
        <td class="numeric" data-sort-value="2865.00">$2,865/mo</td>
        <td class="numeric" data-sort-value="5860.00">$5,860/mo</td>
      </tr>
      <tr data-filter-text="colorado">
        <td>Colorado</td>
        <td class="numeric" data-sort-value="2753.00">$2,753/mo</td>
        <td class="numeric" data-sort-value="3190.97">$3,191/mo</td>
      </tr>
      <tr data-filter-text="rhode island">
        <td>Rhode Island</td>
        <td class="numeric" data-sort-value="2684.45">$2,684/mo</td>
        <td class="numeric" data-sort-value="3123.22">$3,123/mo</td>
      </tr>
      <tr data-filter-text="ohio">
        <td>Ohio</td>
        <td class="numeric" data-sort-value="2553.74">$2,554/mo</td>
        <td class="numeric" data-sort-value="2553.74">$2,554/mo</td>
      </tr>
      <tr data-filter-text="california">
        <td>California</td>
        <td class="numeric" data-sort-value="2459.18">$2,459/mo</td>
        <td class="numeric" data-sort-value="3466.95">$3,467/mo</td>
      </tr>
      <tr data-filter-text="pennsylvania">
        <td>Pennsylvania</td>
        <td class="numeric" data-sort-value="2409.90">$2,410/mo</td>
        <td class="numeric" data-sort-value="3129.50">$3,130/mo</td>
      </tr>
      <tr data-filter-text="kansas">
        <td>Kansas</td>
        <td class="numeric" data-sort-value="2397.31">$2,397/mo</td>
        <td class="numeric" data-sort-value="3938.71">$3,939/mo</td>
      </tr>
      <tr data-filter-text="alaska">
        <td>Alaska</td>
        <td class="numeric" data-sort-value="2367.95">$2,368/mo</td>
        <td class="numeric" data-sort-value="3462.88">$3,463/mo</td>
      </tr>
      <tr data-filter-text="maryland">
        <td>Maryland</td>
        <td class="numeric" data-sort-value="2309.54">$2,310/mo</td>
        <td class="numeric" data-sort-value="3295.11">$3,295/mo</td>
      </tr>
      <tr data-filter-text="indiana">
        <td>Indiana</td>
        <td class="numeric" data-sort-value="2283.25">$2,283/mo</td>
        <td class="numeric" data-sort-value="2548.03">$2,548/mo</td>
      </tr>
      <tr data-filter-text="delaware">
        <td>Delaware</td>
        <td class="numeric" data-sort-value="2281.35">$2,281/mo</td>
        <td class="numeric" data-sort-value="3990.73">$3,991/mo</td>
      </tr>
      <tr data-filter-text="district of columbia">
        <td>District of Columbia</td>
        <td class="numeric" data-sort-value="2244.61">$2,245/mo</td>
        <td class="numeric" data-sort-value="3461.72">$3,462/mo</td>
      </tr>
      <tr data-filter-text="louisiana">
        <td>Louisiana</td>
        <td class="numeric" data-sort-value="2126.55">$2,127/mo</td>
        <td class="numeric" data-sort-value="3269.06">$3,269/mo</td>
      </tr>
      <tr data-filter-text="mississippi">
        <td>Mississippi</td>
        <td class="numeric" data-sort-value="2110.76">$2,111/mo</td>
        <td class="numeric" data-sort-value="2609.85">$2,610/mo</td>
      </tr>
      <tr data-filter-text="arkansas">
        <td>Arkansas</td>
        <td class="numeric" data-sort-value="2016.00">$2,016/mo</td>
        <td class="numeric" data-sort-value="2348.00">$2,348/mo</td>
      </tr>
      <tr data-filter-text="north carolina">
        <td>North Carolina</td>
        <td class="numeric" data-sort-value="1983.80">$1,984/mo</td>
        <td class="numeric" data-sort-value="3034.98">$3,035/mo</td>
      </tr>
      <tr data-filter-text="illinois">
        <td>Illinois</td>
        <td class="numeric" data-sort-value="1974.82">$1,975/mo</td>
        <td class="numeric" data-sort-value="3131.27">$3,131/mo</td>
      </tr>
      <tr data-filter-text="wyoming">
        <td>Wyoming</td>
        <td class="numeric" data-sort-value="1896.36">$1,896/mo</td>
        <td class="numeric" data-sort-value="2789.92">$2,790/mo</td>
      </tr>
      <tr data-filter-text="virginia">
        <td>Virginia</td>
        <td class="numeric" data-sort-value="1878.74">$1,879/mo</td>
        <td class="numeric" data-sort-value="2672.09">$2,672/mo</td>
      </tr>
      <tr data-filter-text="iowa">
        <td>Iowa</td>
        <td class="numeric" data-sort-value="1878.27">$1,878/mo</td>
        <td class="numeric" data-sort-value="3018.16">$3,018/mo</td>
      </tr>
      <tr data-filter-text="south dakota">
        <td>South Dakota</td>
        <td class="numeric" data-sort-value="1875.99">$1,876/mo</td>
        <td class="numeric" data-sort-value="2973.49">$2,973/mo</td>
      </tr>
      <tr data-filter-text="alabama">
        <td>Alabama</td>
        <td class="numeric" data-sort-value="1846.00">$1,846/mo</td>
        <td class="numeric" data-sort-value="2836.00">$2,836/mo</td>
      </tr>
      <tr data-filter-text="nevada">
        <td>Nevada</td>
        <td class="numeric" data-sort-value="1842.80">$1,843/mo</td>
        <td class="numeric" data-sort-value="2485.00">$2,485/mo</td>
      </tr>
      <tr data-filter-text="tennessee">
        <td>Tennessee</td>
        <td class="numeric" data-sort-value="1832.55">$1,833/mo</td>
        <td class="numeric" data-sort-value="2031.17">$2,031/mo</td>
      </tr>
      <tr data-filter-text="south carolina">
        <td>South Carolina</td>
        <td class="numeric" data-sort-value="1832.22">$1,832/mo</td>
        <td class="numeric" data-sort-value="2669.21">$2,669/mo</td>
      </tr>
      <tr data-filter-text="west virginia">
        <td>West Virginia</td>
        <td class="numeric" data-sort-value="1824.89">$1,825/mo</td>
        <td class="numeric" data-sort-value="2619.45">$2,619/mo</td>
      </tr>
      <tr data-filter-text="new mexico">
        <td>New Mexico</td>
        <td class="numeric" data-sort-value="1823.64">$1,824/mo</td>
        <td class="numeric" data-sort-value="2795.32">$2,795/mo</td>
      </tr>
      <tr data-filter-text="idaho">
        <td>Idaho</td>
        <td class="numeric" data-sort-value="1794.22">$1,794/mo</td>
        <td class="numeric" data-sort-value="2549.85">$2,550/mo</td>
      </tr>
      <tr data-filter-text="florida">
        <td>Florida</td>
        <td class="numeric" data-sort-value="1774.03">$1,774/mo</td>
        <td class="numeric" data-sort-value="2581.22">$2,581/mo</td>
      </tr>
      <tr data-filter-text="vermont">
        <td>Vermont</td>
        <td class="numeric" data-sort-value="1686.42">$1,686/mo</td>
        <td class="numeric" data-sort-value="2594.42">$2,594/mo</td>
      </tr>
      <tr data-filter-text="nebraska">
        <td>Nebraska</td>
        <td class="numeric" data-sort-value="1553.49">$1,553/mo</td>
        <td class="numeric" data-sort-value="2510.02">$2,510/mo</td>
      </tr>
      <tr data-filter-text="montana">
        <td>Montana</td>
        <td class="numeric" data-sort-value="1524.62">$1,525/mo</td>
        <td class="numeric" data-sort-value="3127.72">$3,128/mo</td>
      </tr>
      <tr data-filter-text="michigan">
        <td>Michigan</td>
        <td class="numeric" data-sort-value="1435.36">$1,435/mo</td>
        <td class="numeric" data-sort-value="2817.36">$2,817/mo</td>
      </tr>
      <tr data-filter-text="arizona">
        <td>Arizona</td>
        <td class="numeric" data-sort-value="1410.03">$1,410/mo</td>
        <td class="numeric" data-sort-value="2390.73">$2,391/mo</td>
      </tr>
      <tr data-filter-text="oklahoma">
        <td>Oklahoma</td>
        <td class="numeric" data-sort-value="1385.10">$1,385/mo</td>
        <td class="numeric" data-sort-value="2109.46">$2,109/mo</td>
      </tr>
      <tr data-filter-text="georgia">
        <td>Georgia</td>
        <td class="numeric" data-sort-value="1351.11">$1,351/mo</td>
        <td class="numeric" data-sort-value="2524.03">$2,524/mo</td>
      </tr>
      <tr data-filter-text="minnesota">
        <td>Minnesota</td>
        <td class="numeric" data-sort-value="1174.51">$1,175/mo</td>
        <td class="numeric" data-sort-value="2271.10">$2,271/mo</td>
      </tr>
      <tr data-filter-text="kentucky">
        <td>Kentucky</td>
        <td class="numeric" data-sort-value="1087.79">$1,088/mo</td>
        <td class="numeric" data-sort-value="1871.67">$1,872/mo</td>
      </tr>
      <tr data-filter-text="oregon">
        <td>Oregon</td>
        <td class="numeric" data-sort-value="1071.55">$1,072/mo</td>
        <td class="numeric" data-sort-value="1771.64">$1,772/mo</td>
      </tr>
      <tr data-filter-text="utah">
        <td>Utah</td>
        <td class="numeric" data-sort-value="1036.65">$1,037/mo</td>
        <td class="numeric" data-sort-value="2311.00">$2,311/mo</td>
      </tr>
          </tbody>
        </table>
      </div>
      <p class="tool-method">Data: <a href="/figures/working/fig5_states.csv"><code>fig5_states.csv</code></a>,
      New York's cap from <a href="/figures/working/fig9_schedule_ceilings.csv"><code>fig9_schedule_ceilings.csv</code></a>
      &middot; <a href="/findings/fifty-one-jurisdictions/">full method</a>.</p>
    </section>
</div>

</div>
</div>
