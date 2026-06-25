# Infinite Vidya Layout Specification

Canvas Size

1080 x 1350

---

# Design Principles

1. Layout zones are fixed.
2. Footer never moves.
3. Header never moves.
4. Components render inside assigned zones.
5. Components do not calculate global layout.
6. No component should compensate for another component's spacing.
7. Hero illustrations and icons may be image assets.
8. Layout consistency is more important than dynamic flexibility.

---

# Common Header (Content / Results / CTA)

Logo

* Center aligned
* Y = 40
* Width = 320

Slide Number

* Top left
* X = 0
* Y = 0

Dots

* Top right
* X = 960
* Y = 30

Header Zone

* Y = 0 → 120

---

# Common Footer (Content / Results / CTA)

Footer Wave

* PNG asset
* X = 0
* Y = 1040
* Width = 1080

Swipe Arrow

* X = 880
* Y = 1230

Footer Zone

* Y = 1040 → 1350

Rules

* Footer position is fixed.
* Footer never moves based on content height.
* Swipe arrow never moves based on content height.

---

# Slide Type: HOOK

Purpose

* Stop the scroll
* Create curiosity
* Drive swipe

Background

* Dark

Layout Zones

Logo

* Y = 40

Statistics Zone

* Y = 240 → 980

Bottom Callout

* Y = 1080

Footer Art

* Y = 1040

Allowed Components

* logo
* hook_stats
* bottom_callout
* hook_footer

Forbidden Components

* slide_number
* dots
* checklist
* bulletlist
* numbered_list
* icon_grid

Reference Structure

Logo

6 years experience
────────────

40+ applications
────────────

0 callbacks

What was wrong? ↗

Footer Art

---

# Slide Type: CONTENT

Purpose

* Teach
* Educate
* Build belief

Background

* Light

Layout Zones

Header

* Y = 0 → 120

Title Zone

* Y = 160 → 330

Divider Zone

* Y = 360

Content Zone

* Y = 430 → 980

Callout Zone (optional)

* Y = 980 → 1040

Hero Image Zone (optional)

* X = 700 → 1020
* Y = 430 → 760

Footer

* Y = 1040+

Allowed Components

* title
* body_text
* checklist
* bulletlist
* cross_bullet
* icon_grid
* icon_info_card
* numbered_list
* callout_card
* warning_card

Rules

* Divider position is fixed.
* Footer position is fixed.
* Content never pushes footer downward.
* Hero image must stay inside Hero Image Zone.
* Content components stay inside Content Zone.

Reference Structure

Header

Title

Divider

Content

Optional Callout

Footer

---

# Slide Type: RESULTS

Purpose

* Show transformation
* Show proof
* Show outcome

Background

* Light

Layout Zones

Header

* Y = 0 → 120

Before Card

* Y = 180 → 500

Transformation Arrow

* Y = 540

After Card

* Y = 620 → 930

Success Statement

* Y = 960

Footer

* Y = 1040+

Allowed Components

* before_after_card
* success_statement

Rules

* Before section uses negative visual language.
* After section uses positive visual language.
* Large numbers preferred.
* Minimal text.
* Footer remains fixed.

Reference Structure

Before

↓

After

Success Statement

Footer

---

# Slide Type: CTA

Purpose

* Generate comments
* Generate leads
* Drive conversion

Background

* Light

Layout Zones

Header

* Y = 0 → 120

Headline

* Y = 180

Hero Offer Card

* Y = 280 → 650

Benefits List

* Y = 680 → 900

CTA Banner

* Y = 920

Trust Statement

* Y = 1020

Footer

* Y = 1040+

Allowed Components

* cta_card
* checklist
* cta_bar

Rules

* Hero offer card is the dominant visual.
* CTA banner must be highly visible.
* Footer remains fixed.
* Benefits list should not exceed allocated zone.

Reference Structure

Headline

Hero Offer Card

Benefits

CTA Banner

Trust Statement

Footer

---

# Future Assets

Footer Assets

* footer_wave_light.png
* footer_wave_dark.png

Icon Assets

* target.png
* warning.png
* calendar.png
* resume.png
* briefcase.png
* growth.png
* building.png
* star.png

Illustration Assets (AI Generated)

* recruiter
* candidate
* resume review
* software engineer
* hiring manager

These assets are placed into predefined layout zones and are not responsible for layout calculations.
