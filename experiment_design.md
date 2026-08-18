# Measuring the tip-prompt ban: a natural experiment, not an A/B test

## Why this document isn't called "A/B test design"

The other two simulated projects in this portfolio (fintech, quick commerce) run real randomized A/B tests —
a coin flip decides which group each user lands in, which is the gold standard for a clean causal estimate.
This project can't do that, because the thing being measured is a real regulatory ban that applied to the
entire market on the same day. Nobody gets randomized out of a national policy change. That's a genuinely
different situation from the other two experiments, and it deserves different methodology, not the same
z-test dressed up differently.

## What this actually is: a difference-in-differences design

Instead of a randomized control group, this uses **surge level as a natural control**. The reasoning:

- The tip-jump mechanism only mattered when driver supply was tight (high surge) — there was no reason to pay
  extra for faster matching when plenty of drivers were already available.
- So low-surge trips should be largely unaffected by the ban, regardless of what else might be going on in the
  market around the same time (seasonality, a slow month, anything else).
- High-surge trips, by contrast, should show a real drop in assignment rate if the tip mechanism was actually
  doing something — and no drop if it wasn't.

Comparing the pre/post change in high-surge trips against the pre/post change in low-surge trips is a
difference-in-differences (DiD) design. The low-surge group is the placebo/control; the high-surge group is
the treatment group, in the sense that it's the group where the ban should actually bite.

## Results

| Surge level | Pre-ban assignment rate | Post-ban assignment rate | Change |
|---|---:|---:|---:|
| Low (<1.3x) | 68.78% | 69.42% | +0.64pp (not significant, p=0.25) |
| Mid (1.3–1.6x) | 79.51% | 73.07% | -6.44pp |
| High (≥1.6x) | 83.47% | 78.50% | -4.97pp |

**Formal DiD regression** (`assigned ~ post_ban * high_surge`, comparing only the low and high surge groups,
robust standard errors):

- `post_ban` main effect: +0.65pp, p=0.254 — no detectable change where the mechanism shouldn't apply
- `high_surge` main effect: +14.7pp, p<0.001 — high surge trips get assigned more often generally, expected
- **`post_ban : high_surge` interaction (the causal estimate): -5.62pp, p<0.001** — this is the number that
  matters. It's the ban's effect on high-surge trips, net of whatever's happening to low-surge trips at the
  same time.

Wait time moves the same direction: high-surge wait time rose from 9.84 to 10.45 minutes post-ban (Welch's
t-test, t=22.3, p<0.001), while low-surge wait time was flat (6.98 vs. 6.97 minutes).

## Why the low-surge placebo result matters

This is the part I'd defend hardest in an interview. A pre/post comparison on its own is weak evidence —
lots of things could explain assignment rates being different in May-July versus December-April that have
nothing to do with the tip ban (weather, a competitor's pricing change, whatever). What makes this more
convincing is that the effect is exactly where the mechanism predicts it should be, and exactly absent where
it predicts it shouldn't be. If low-surge trips had also dropped 5-6 points, that would be a sign something
else was going on in the market and the whole analysis would need to be treated with a lot more suspicion.

## What would make this stronger

- **Geographic variation.** If different cities or platforms had different historical rates of tip-prompt
  usage before the ban, comparing across those would give a second, independent source of variation to check
  the result against — the current analysis relies entirely on the surge-level placebo.
- **A longer pre-period.** Eight months total, split roughly 5 pre / 3 post here — a real analysis would want
  more pre-period data to rule out the high-surge pattern being specific to the particular months observed.
- **Driver-side data.** This project treats assignment probability as a black box. A stronger version would
  model actual driver behavior — are drivers less willing to accept high-surge trips post-ban because the
  incentive changed for them too, not just because a rider-side lever disappeared?

## What this doesn't try to answer

Whether the ban was good policy. The government's stated concern — riders effectively being able to buy better
service, which disadvantages riders who can't or won't pay extra — is a legitimate policy question this
analysis doesn't touch. This project measures the operational trade-off (marketplace got somewhat less
efficient in high-demand moments), not whether that trade-off was worth making. Those are different questions,
and conflating them would be overselling what this analysis actually shows.
