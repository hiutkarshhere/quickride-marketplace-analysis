# Dashboard

The 3 PNGs here come out of `notebooks/analysis.ipynb` — funnel by source, trip outcomes breakdown, and the
ban-impact-by-surge chart with its DiD regression backing it up. All real, generated from the simulated data.

## Building this in Power BI

Load `riders.csv`, `drivers.csv`, `events.csv`, `trips.csv` from `/data`, relate on `rider_id`.

```dax
Total Riders = DISTINCTCOUNT(riders[rider_id])

Activated Riders =
CALCULATE(
    DISTINCTCOUNT(events[rider_id]),
    events[event_type] = "first_trip_completed"
)

Activation Rate = DIVIDE([Activated Riders], [Total Riders])

Assignment Rate = AVERAGE(trips[driver_assigned])

Avg Wait Time = AVERAGE(trips[wait_min])

High Surge Assignment Rate =
CALCULATE([Assignment Rate], trips[surge_multiplier] >= 1.6)

Pre-Ban High Surge Rate =
CALCULATE([High Surge Assignment Rate], trips[pre_ban] = 1)

Post-Ban High Surge Rate =
CALCULATE([High Surge Assignment Rate], trips[pre_ban] = 0)

Ban Impact (pp) = ([Post-Ban High Surge Rate] - [Pre-Ban High Surge Rate]) * 100
```

## Suggested pages

1. **Marketplace overview** — assignment rate, avg wait, trip outcome split as KPI cards, funnel below.
2. **Ban impact** — assignment rate by surge bucket, pre vs. post, side by side (this is the page that carries
   the project — the DiD regression itself needs to stay in the notebook, Power BI can't fit a regression, but
   the visual pattern it's built to explain should be front and center here).
3. **Segments** — assignment rate and wait time by city tier and trip type.

`[Add your Power BI link here once published]`
