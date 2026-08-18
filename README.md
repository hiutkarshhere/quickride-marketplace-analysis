# QuickRide — marketplace matching, and what a real regulatory ban did to it

QuickRide is a fictional ride-hailing app, modeled on the Ola/Uber/Rapido shape — riders requesting trips,
drivers accepting or not, surge pricing, the works. It's a two-sided marketplace, which none of the other
three projects in this portfolio are, and that's the point of including it.

Tools: Python (pandas, NumPy, seaborn, scipy, statsmodels), SQL (SQLite), Power BI.

## Why this project exists, specifically now

On 11 August 2026, India's Ministry of Road Transport and Highways directed Uber, Ola, and Rapido to stop
showing riders "advance tip" prompts that implied paying extra would get them matched to a driver faster —
official documentation here: [MoRTH directive coverage, Outlook Business](https://www.outlookbusiness.com/industry/govt-cracks-down-on-uber-ola-rapido-tip-to-get-a-ride-faster-prompts-morth).
That's a real, current event, five days old as I'm building this. This project models the same mechanic and
measures what removing it would do to the marketplace.

One honest note on timing: the real ban is far too recent to have real post-period data to analyze yet. So
this is simulated — same approach as the fintech and quick-commerce projects — with the policy change placed
earlier in the simulation's own timeline (May 2026) purely to leave enough data on both sides to actually
study it. The mechanism modeled is the one described in the real directive; the exact dates are shifted for
practical reasons, and I'd rather say that plainly than let it look like real measured data.

## The question

Did the tip prompt actually do anything for the marketplace, or was it just extracting money from riders for
no real benefit? And now that it's gone, where specifically did service get worse — everywhere, or only in
certain conditions?

## Why this isn't a clean A/B test, and what I did instead

A nationwide regulatory ban can't be randomized — it hits everyone on the same day. So there's no control
group in the usual sense. What I used instead: surge level as a natural control. The tip-jump mechanism only
ever mattered when driver supply was tight (high surge) — nobody needed to pay extra for a ride during a
quiet Tuesday afternoon. So low-surge trips act as a placebo group. If the ban's effect is real and not some
other confound (seasonality, a slow month, whatever), low-surge trips should barely move while high-surge
trips move a lot. That's exactly what happened, which is what makes we willing to call this a real effect
rather than noise — though see the limitations section before treating it as bulletproof.

## What I found

**Assignment rates dropped where the tip mechanism actually mattered, and nowhere else.** In high-surge
conditions (surge ≥ 1.6x), driver-assignment rate fell from 83.5% pre-ban to 78.5% post-ban. In low-surge
conditions (surge < 1.3x), it barely moved — 68.8% to 69.4%, not statistically significant (z=-1.14, p=0.25).
The formal difference-in-differences regression puts the causal estimate at **-5.6 percentage points**
(p<0.001, robust standard errors) specifically attributable to high-surge conditions post-ban, above and
beyond anything happening in the low-surge baseline.

**Wait times moved the same way.** In high-surge conditions, average wait time rose from 9.84 to 10.45 minutes
post-ban (t=22.3, p<0.001). Low-surge wait times were essentially flat (6.98 vs. 6.97 minutes).

**I want to be direct about what this finding does and doesn't say.** It does not say the ban was a mistake.
A feature that lets paying riders effectively jump the queue for driver acceptance is a legitimate thing for a
regulator to object to, and the stated rationale — protecting riders who can't or won't pay extra from
worse service — is a real policy goal this analysis has nothing to say about one way or the other. What this
project quantifies is the operational side-effect: exactly where marketplace efficiency changed, and by how
much, which is the information a product team would need to decide whether some other lever (surge-period
driver incentives, a different matching algorithm, whatever) is worth building to compensate.

**The bigger lever, separate from all of this: 25.6% of current trip requests end in "no driver found."**
That's a much bigger chunk of failed trips than either cancellation category (3.7% driver-cancelled, 3.1%
rider-cancelled combined). If I were prioritizing where to spend product effort, raw supply — not the tip
mechanism, not cancellations — is where most of the opportunity is.

**Paid ads keeps showing up as the weak acquisition channel.** 48.9% activation vs. 55–63% for every other
channel. This is the third simulated project in this portfolio where paid acquisition underperforms organic
and referral by a wide margin — a coincidence of how I built the generators, not a real cross-industry
finding, but worth naming since it's the kind of pattern a real analyst would want to sanity-check rather than
assume is a fluke each time.

## Repo layout

```
quickride-marketplace-analysis/
├── README.md
├── data/
│   ├── generate_data.py
│   ├── riders.csv, drivers.csv, events.csv, trips.csv
│   └── quickride_sim.db
├── sql/
│   ├── funnel.sql
│   ├── segmentation.sql
│   ├── ban_impact_analysis.sql
│   └── rider_retention.sql
├── notebooks/
│   └── analysis.ipynb          (fully executed, includes the DiD regression)
├── dashboard/
│   ├── README.md               (Power BI build guide)
│   └── the 3 PNGs generated by the notebook
├── experiment_design.md         (the causal-inference writeup, not a randomized A/B test)
└── requirements.txt
```

## Running it yourself

```bash
pip install -r requirements.txt
cd data && python generate_data.py && cd ..
jupyter notebook notebooks/analysis.ipynb
```

SQL files run against `data/quickride_sim.db` with any SQLite client.

## How the data was built

- 15,000 riders, 1,800 drivers, an 8-month window (Dec 2025–Jul 2026).
- The tip-prompt mechanic is switched off partway through (May 2026 in the simulation) — before that point,
  high-surge trips could get a driver-assignment probability boost if the rider accepted an advance-tip
  prompt; after, that lever doesn't exist.
- Surge multiplier depends on hour-of-day (commute peaks run hotter) and city tier (Tier 1 runs hotter than
  Tier 2/3), plus noise.
- Driver-assignment probability is a function of surge level and, pre-ban, whether a tip was offered — this is
  the whole mechanism the analysis is built to recover.
- All of it lives in `data/generate_data.py` with a fixed seed. Re-running it reproduces these exact numbers.

## Limitations, stated plainly

- This is one simulated policy change with no real control group by construction (see above) — the diff-in-diff
  design partially addresses that using surge as a pseudo-control, but a real analysis would also want to check
  for other confounds around the same time window (a seasonal demand shift, a pricing change, anything else
  the company did in the same period that could move high-surge trips specifically).
- The real MoRTH ban applies to the whole country at once — there's no other state or platform that stayed
  unaffected to use as a true control group. A stronger real-world version of this analysis might look at
  whether platforms or cities had different levels of pre-ban tip-prompt usage, and use that variation for a
  cleaner comparison.
- I haven't modeled the actual policy rationale (fairness/equity for riders who don't pay extra) at all — this
  project only measures the operational side, not whether the trade-off was worth it from a regulatory
  standpoint.

## What I'd look at next

- Model driver-side behavior more directly — right now assignment probability is a black box function of
  surge and tip, not an actual simulated pool of drivers choosing whether to accept. A real investigation would
  want driver-level acceptance patterns, not just an aggregate probability.
- Check whether the assignment-rate gap in high surge closes on its own over time, as the marketplace
  re-equilibrates without the tip lever, versus staying flat.
- Look at whether a narrower, compliant alternative (e.g., dynamic surge multipliers responding faster to
  demand spikes, rather than a rider-paid tip) could close some of the gap without reintroducing pay-to-jump-
  the-queue mechanics.

## About

`Utkarsh Pandey` · Product Analyst candidate · [LinkedIn](https://www.linkedin.com/in/hiutkarshhere/)
