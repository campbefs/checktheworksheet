---
layout: page
title: Sign the petition
description: >-
  Sign the petition asking Massachusetts and the federal government to correct the child support
  guidelines now.
permalink: /petition/
seo_title: "Petition to Fix Massachusetts Child Support"
seo_description: "Sign the petition asking Massachusetts and the federal government to correct the child support guidelines, with relief for parents already under an order."
last_modified_at: 2026-12-27
---

# Sign the petition to fix the Massachusetts child support guidelines

To the Chief Justice of the Trial Court, the Governor of Massachusetts, the U.S. Department of
Health and Human Services, and Congress.

Massachusetts can order a parent to pay more child support than federal law lets the state take from a paycheck. The state sets the amount on pay before tax and never works out what the parent takes home. Federal rules say an order must be based on the parent's ability to pay, and we do not believe the Massachusetts guidelines meet that standard. No court or federal agency has ruled on it.

This petition was started by a Massachusetts parent who pays child support and works as a data scientist. The numbers come from the state's own worksheet, and the code is public.

Both homes need enough to raise the children. We ask for three changes:

1. **Joint custody.** Credit each parent for the time the children are with them. Eighteen states and the District of Columbia already have a formula that does this.
2. **Take-home pay.** Calculate support, and run the state's hardship test, on pay after tax instead of pay before tax.
3. **Child care.** Split it by what each parent has after the order.

We also ask that every parent whose order was set under these guidelines be allowed to apply for relief now.

{% if site.petition_endpoint != "" %}
<div class="petition-layout" markdown="0">

<aside class="petition-why">
  <h2>Why this matters</h2>
  <ul>
    <li>Take a parent of three who earns $60,000. The other parent earns $30,000 and has the children most of the
      time. With $300 a week in child care, the order is $602 of the $916 a week that parent takes home.
      That is 66 percent, and federal law stops paycheck withholding at 60 percent. The paying parent has $314 a week left.
      The other home, with the three children, has about $783 after paying for child care, before any tax credits.
      <a href="{{ '/findings/federal-law/' | relative_url }}">See the finding &rarr;</a></li>
    <li>When one parent earns most of the money, equal parenting time barely changes the order. For parents earning
      $201,000 and $29,640, Massachusetts orders $4,388 a month at equal time. The median of the other states is about $2,000.
      <a href="{{ '/findings/parenting-time/' | relative_url }}">See the finding &rarr;</a></li>
    <li>The state's hardship test measures pay before tax, so it misses orders that take over 40 percent of
      take-home pay. <a href="{{ '/findings/hardship-test/' | relative_url }}">See the finding &rarr;</a></li>
    <li>Child care is split on each parent's income before the order moves money to the other parent.
      <a href="{{ '/findings/child-care/' | relative_url }}">See the finding &rarr;</a></li>
  </ul>
</aside>

<div class="petition-main">

<p class="form-note petition-count" data-petition-count hidden></p>

<div data-petition-form-wrap>
<form class="petition-form contact-form" data-petition-form action="{{ site.petition_endpoint }}" method="POST">
  <div class="form-field">
    <label for="petition-name">Full name</label>
    <input type="text" id="petition-name" name="name" required autocomplete="name">
  </div>
  <div class="form-field">
    <label for="petition-email">Email</label>
    <input type="email" id="petition-email" name="email" required autocomplete="email">
  </div>
  <div class="form-field">
    <label for="petition-zip">ZIP code</label>
    <input type="text" id="petition-zip" name="zip" required inputmode="numeric"
           pattern="^\d{5}(-\d{4})?$" placeholder="02108" autocomplete="postal-code">
  </div>
  <div class="form-field">
    <label class="form-checkbox" for="petition-updates">
      <input type="checkbox" id="petition-updates" name="updates">
      <span>Email me updates about this petition</span>
    </label>
  </div>
  <input type="hidden" name="source" data-petition-source value="">
  <input type="text" name="_gotcha" class="form-field--honeypot" tabindex="-1" aria-hidden="true" autocomplete="off">
  <p class="petition-form-error" data-petition-error role="alert" hidden></p>
  <div class="form-actions">
    <button type="submit" class="btn">Sign the petition</button>
  </div>
  <p class="form-note">
    Your name, email and ZIP are used to count signatures and to show officials how many signers
    live in Massachusetts. They are never sold or shared for any other purpose. Your name is never
    shown publicly. There is no public list of signers on this site. You get no email unless you
    check the updates box. To remove your signature, write to
    <a href="mailto:checktheworksheet@gmail.com">checktheworksheet@gmail.com</a>.
  </p>
</form>
</div>

<div class="disclosure petition-thankyou" data-petition-thankyou hidden>
  <div class="box">
    <h2>Thank you for signing.</h2>
    <p data-petition-thankyou-message>Your name has been added to the petition.</p>
    <p class="petition-returning" data-petition-returning hidden>
      <button type="button" data-petition-signagain>Sign again from another address</button>
    </p>
    <div class="petition-share" data-petition-share hidden>
      <p>Ask two more Massachusetts parents to sign.</p>
      <button type="button" class="btn" data-petition-share-btn hidden>Share the petition</button>
      <button type="button" class="btn" data-petition-copy-btn hidden>Copy link</button>
      <p class="petition-share-links">
        <a data-petition-email-link href="#">Email it</a>
      </p>
    </div>
  </div>
</div>

</div>
</div>
{% else %}
<div class="disclosure" markdown="0">
  <div class="box">
    <p><strong>Signing opens soon.</strong> The form is not live yet. Write to
    <a href="mailto:checktheworksheet@gmail.com">checktheworksheet@gmail.com</a> with any
    questions in the meantime.</p>
  </div>
</div>
{% endif %}
