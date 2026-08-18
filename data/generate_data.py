"""
QuickRide is a fictional ride-hailing marketplace (Ola/Uber/Rapido shape) --
riders requesting trips, drivers accepting them, surge pricing, the whole
thing. Same reasoning as the other two simulated projects: no public dataset
gets anywhere near real trip-matching data for an Indian ride-hailing app, so
this is built from scratch with documented assumptions.

The specific thing this project is built around: on 11 August 2026, India's
Ministry of Road Transport and Highways directed Uber, Ola, and Rapido to
remove "pay extra for faster matching" tip prompts from their booking flows
(the government's concern being that it let paying riders effectively jump
the queue for driver acceptance). That's a real event -- see README for the
sourcing. This simulation models a version of that same mechanic and models
it being switched off partway through the simulated timeline, so there's
enough data on both sides of the change to actually analyze it. The real
ban is 5 days old as of when this was built, nowhere near enough real-world
post-period data to study yet -- that's the honest reason this is simulated
rather than pulled from somewhere real.

Run this first: python generate_data.py
"""

import sqlite3
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

rng = np.random.default_rng(11)

N_RIDERS = 15000
N_DRIVERS = 1800
SIM_START = datetime(2025, 12, 1)
SIM_END = datetime(2026, 7, 31)
SIM_DAYS = (SIM_END - SIM_START).days
BAN_DATE = datetime(2026, 5, 1)   # when the tip-prompt mechanic gets switched off in this simulation

CITY_TIERS = ["Tier 1", "Tier 2", "Tier 3"]
CITY_TIER_P = [0.55, 0.30, 0.15]   # ride-hailing is even more metro-concentrated than quick commerce

APP_SOURCES = ["organic", "referral", "paid_ads", "influencer"]
APP_SOURCE_P = [0.32, 0.24, 0.26, 0.18]

TRIP_TYPES = ["bike", "auto", "mini", "sedan"]
TRIP_TYPE_P = [0.30, 0.28, 0.30, 0.12]

VEHICLE_TYPES = ["bike", "auto", "mini", "sedan"]

PEAK_HOURS = set([8, 9, 10, 18, 19, 20, 21])


def make_drivers():
    city_tier = rng.choice(CITY_TIERS, size=N_DRIVERS, p=CITY_TIER_P)
    onboard_offsets = rng.integers(0, SIM_DAYS, size=N_DRIVERS)
    onboard_dates = [(SIM_START + timedelta(days=int(d))).strftime("%Y-%m-%d") for d in onboard_offsets]
    return pd.DataFrame({
        "driver_id": np.arange(1, N_DRIVERS + 1),
        "city_tier": city_tier,
        "onboarding_date": onboard_dates,
        "vehicle_type": rng.choice(VEHICLE_TYPES, size=N_DRIVERS),
    })


def make_riders():
    day_weights = np.linspace(0.7, 1.3, SIM_DAYS)
    day_weights /= day_weights.sum()
    offsets = rng.choice(SIM_DAYS, size=N_RIDERS, p=day_weights)
    signup_dates = [(SIM_START + timedelta(days=int(d))).strftime("%Y-%m-%d") for d in offsets]
    return pd.DataFrame({
        "rider_id": np.arange(1, N_RIDERS + 1),
        "signup_date": signup_dates,
        "city_tier": rng.choice(CITY_TIERS, size=N_RIDERS, p=CITY_TIER_P),
        "app_source": rng.choice(APP_SOURCES, size=N_RIDERS, p=APP_SOURCE_P),
    })


SOURCE_ACTIVATION_LIFT = {"organic": 0.0, "referral": 0.06, "paid_ads": -0.06, "influencer": 0.01}


def make_funnel_events(riders):
    rows = []
    for r in riders.itertuples():
        lift = SOURCE_ACTIVATION_LIFT[r.app_source]
        rows.append((r.rider_id, r.signup_date, "app_opened"))
        p_request = np.clip(0.70 + lift, 0.05, 0.97)
        if rng.random() < p_request:
            rows.append((r.rider_id, r.signup_date, "first_trip_requested"))
            p_complete = np.clip(0.80 + lift * 0.4, 0.05, 0.97)
            if rng.random() < p_complete:
                rows.append((r.rider_id, r.signup_date, "first_trip_completed"))
    return pd.DataFrame(rows, columns=["rider_id", "event_date", "event_type"])


def sample_surge(hour, city_tier):
    is_peak = hour in PEAK_HOURS
    base = {"Tier 1": 1.15, "Tier 2": 1.05, "Tier 3": 1.0}[city_tier]
    peak_bump = 0.55 if is_peak else 0.0
    tier_peak_bump = 0.25 if (is_peak and city_tier == "Tier 1") else 0.0
    noise = rng.normal(0, 0.12)
    return float(np.clip(base + peak_bump + tier_peak_bump + noise, 1.0, 2.8))


def simulate_trips(riders, activated_rider_ids):
    activated = riders[riders.rider_id.isin(activated_rider_ids)]
    rows = []
    trip_id = 1

    for r in activated.itertuples():
        signup_dt = datetime.strptime(r.signup_date, "%Y-%m-%d")
        active_days = (SIM_END - signup_dt).days
        if active_days <= 0:
            continue
        # trip demand per rider -- a handful a month is a reasonable ballpark
        n_trips = rng.poisson(active_days / 11)
        n_trips = min(n_trips, 60)

        request_offsets = np.sort(rng.integers(0, active_days, size=n_trips))
        for off in request_offsets:
            request_dt = signup_dt + timedelta(days=int(off))
            hour = int(rng.choice(24, p=_hour_weights()))
            surge = sample_surge(hour, r.city_tier)
            pre_ban = request_dt < BAN_DATE

            tip_prompt_shown = bool(pre_ban and surge >= 1.3 and rng.random() < 0.7)
            tip_offered = bool(tip_prompt_shown and rng.random() < (0.30 + 0.15 * (surge - 1.3)))

            accept_p = 0.68 + (surge - 1.0) * 0.12
            if tip_offered:
                accept_p += 0.22
            accept_p = float(np.clip(accept_p, 0.05, 0.97))
            driver_assigned = rng.random() < accept_p

            if driver_assigned:
                base_wait = 6.5 + (surge - 1.0) * 4.5
                if tip_offered:
                    base_wait -= 2.0
                wait_min = max(1.5, rng.normal(base_wait, 2.2))
                post_assign_roll = rng.random()
                if post_assign_roll < 0.05:
                    status = "cancelled_by_driver"
                elif post_assign_roll < 0.09:
                    status = "cancelled_by_rider"
                else:
                    status = "completed"
            else:
                wait_min = None
                status = "no_driver_found"

            trip_type = rng.choice(TRIP_TYPES, p=TRIP_TYPE_P)

            rows.append((
                trip_id, r.rider_id, request_dt.strftime("%Y-%m-%d %H:00:00"), r.city_tier, trip_type,
                round(surge, 2), int(pre_ban), int(tip_prompt_shown), int(tip_offered),
                int(driver_assigned), round(wait_min, 1) if wait_min is not None else None, status
            ))
            trip_id += 1

    return pd.DataFrame(rows, columns=[
        "trip_id", "rider_id", "request_time", "city_tier", "trip_type", "surge_multiplier",
        "pre_ban", "tip_prompt_shown", "tip_offered", "driver_assigned", "wait_min", "status"
    ])


def _hour_weights():
    # rough all-day demand curve, peaking morning and evening commute windows
    w = np.ones(24)
    for h in PEAK_HOURS:
        w[h] = 3.2
    for h in [23, 0, 1, 2, 3, 4]:
        w[h] = 0.3
    return w / w.sum()


def main():
    drivers = make_drivers()
    riders = make_riders()
    events = make_funnel_events(riders)

    activated_ids = events.loc[events.event_type == "first_trip_completed", "rider_id"].unique()
    trips = simulate_trips(riders, activated_ids)

    drivers.to_csv("drivers.csv", index=False)
    riders.to_csv("riders.csv", index=False)
    events.to_csv("events.csv", index=False)
    trips.to_csv("trips.csv", index=False)

    conn = sqlite3.connect("quickride_sim.db")
    for name, df in [("drivers", drivers), ("riders", riders), ("events", events), ("trips", trips)]:
        df.to_sql(name, conn, if_exists="replace", index=False)
    conn.close()

    print(f"riders: {len(riders):,}  drivers: {len(drivers):,}")
    print(f"activated riders: {len(activated_ids):,} ({len(activated_ids)/len(riders):.1%})")
    print(f"trips: {len(trips):,}")
    print(f"overall driver-assignment rate: {trips.driver_assigned.mean():.1%}")
    print(f"pre-ban trips: {trips.pre_ban.sum():,}  post-ban trips: {(~trips.pre_ban.astype(bool)).sum():,}")
    print("written: drivers.csv, riders.csv, events.csv, trips.csv, quickride_sim.db")


if __name__ == "__main__":
    main()
