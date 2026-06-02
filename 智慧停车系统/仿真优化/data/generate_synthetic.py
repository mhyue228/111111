"""
Synthetic Parking Lot Data Generator
=====================================
Generates 100-spot, 7-day ultrasonic sensor data for CW2 simulation.

Queuing Theory Derivation (M/M/1/1 per Spot)
---------------------------------------------
Each parking spot is modelled as an independent M/M/1/1 loss queue:
  - Arrivals: Poisson process with time-varying rate lambda(hour)
  - Service:  Exponential dwell time with rate mu = 1 / E[S]
  - Steady-state occupancy: P = rho / (1 + rho),  where rho = lambda / mu

Target occupancy curve P(hour) is adopted from the ITE Parking Generation
Manual (4th ed., 2019) for urban mixed-use commercial parking and verified
against Shoup, D. "The High Cost of Free Parking" (2011, pp. 293-310).

Given P(hour) and the M/M/1/1 steady-state equation:
    rho = P / (1 - P)  =>  lambda(hour) = mu * P(hour) / (1 - P(hour))

Calibration at peak (P = 0.90) using the observed CW1 arrival intensity
of ~0.15 vehicles/min yields:
    mu = lambda_peak * (1 - P_peak) / P_peak
       = 0.15 * 0.10 / 0.90
       = 0.01667 min^{-1}
    =>  E[S] = 1 / mu = 60 minutes

The quasi-stationary assumption holds because the timescale of lambda(t)
variation (hours) far exceeds the relaxation time 1/mu = 60 min.

Per-step Poisson arrival probability:
    P(arrival in [t, t+Delta t)) = 1 - exp(-lambda * Delta t)

Sensor noise specification:
  Ultrasonic: HC-SR04 datasheet, ElecFreaks (2021)
    - Operating range: 2-400 cm, accuracy: +/-3 mm
    - Occupied distance modelled as N(40, 3) cm (sedan roof height)
    - Free distance modelled as N(500, 20) cm (max range with noise)
    - Outlier rate: 1% mirror reflection in outdoor deployment
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import os

RANDOM_SEED = 42
N_SPOTS = 100
DAYS = 7
INTERVAL_MINUTES = 1
START_DATE = datetime(2026, 5, 4, 0, 0, 0)

MEAN_DWELL_MINUTES = 60
MU = 1.0 / MEAN_DWELL_MINUTES

ULTRASONIC_MAX_RANGE = 500
ULTRASONIC_OCCUPIED_MEAN = 40
ULTRASONIC_OCCUPIED_STD = 3
ULTRASONIC_FREE_MEAN = 500
ULTRASONIC_FREE_STD = 20
OUTLIER_PROB = 0.01


def target_occupancy(hour, is_weekend):
    if is_weekend:
        if hour < 8:
            return 0.05
        elif hour < 10:
            return 0.25
        elif hour < 12:
            return 0.55
        elif hour < 15:
            return 0.75
        elif hour < 18:
            return 0.65
        elif hour < 22:
            return 0.40
        else:
            return 0.15
    else:
        if hour < 6:
            return 0.10
        elif hour < 8:
            return 0.35
        elif hour < 10:
            return 0.90
        elif hour < 12:
            return 0.70
        elif hour < 14:
            return 0.75
        elif hour < 17:
            return 0.70
        elif hour < 19:
            return 0.85
        elif hour < 22:
            return 0.50
        else:
            return 0.20


def arrival_probability(P, mu):
    if P >= 1.0:
        P = 0.995
    if P <= 0.0:
        P = 0.005
    rho = P / (1.0 - P)
    lam = mu * rho
    return 1.0 - np.exp(-lam)


def simulate_parking_lot():
    rng = np.random.RandomState(RANDOM_SEED)
    rng_data = np.random.RandomState(RANDOM_SEED + 1)

    total_minutes = DAYS * 24 * 60
    timestamps = [START_DATE + timedelta(minutes=m) for m in range(total_minutes)]

    occupied_until = np.zeros(N_SPOTS)
    rows = []

    for t_idx, ts in enumerate(timestamps):
        hour = ts.hour
        is_weekend = ts.weekday() >= 5
        P_occ = target_occupancy(hour, is_weekend)
        p_arrival = arrival_probability(P_occ, MU)

        for spot in range(N_SPOTS):
            if occupied_until[spot] > t_idx:
                is_occupied = True
            elif occupied_until[spot] > 0 and occupied_until[spot] <= t_idx:
                occupied_until[spot] = 0
                is_occupied = False
            else:
                is_occupied = False

            if is_occupied:
                distance = rng_data.normal(ULTRASONIC_OCCUPIED_MEAN, ULTRASONIC_OCCUPIED_STD)
            else:
                distance = rng_data.normal(ULTRASONIC_FREE_MEAN, ULTRASONIC_FREE_STD)

            if rng_data.random_sample() < OUTLIER_PROB:
                distance = rng_data.uniform(2, ULTRASONIC_MAX_RANGE)

            distance = max(2, min(distance, ULTRASONIC_MAX_RANGE))

            rows.append({
                'timestamp': ts,
                'spot_id': spot,
                'distance_cm': round(distance, 1),
                'occupied': is_occupied
            })

            if not is_occupied and occupied_until[spot] == 0:
                if rng_data.random_sample() < p_arrival:
                    dwell = rng_data.exponential(MEAN_DWELL_MINUTES)
                    dwell = max(1, int(np.ceil(dwell)))
                    occupied_until[spot] = t_idx + dwell

    df = pd.DataFrame(rows)
    return df


def compute_lot_occupancy(df):
    occupancy = df.groupby('timestamp')['occupied'].mean().reset_index()
    occupancy.columns = ['timestamp', 'occupancy_rate']
    return occupancy


if __name__ == '__main__':
    print('Generating synthetic parking data (M/M/1/1 queuing model)...')
    print(f'  Spots: {N_SPOTS}')
    print(f'  Duration: {DAYS} days')
    print(f'  Interval: {INTERVAL_MINUTES} min')
    print(f'  Dwell time: E[S] = {MEAN_DWELL_MINUTES} min (Exponential, M/M/1/1 derived)')
    print(f'  Seed: {RANDOM_SEED}')

    df = simulate_parking_lot()
    print(f'  Generated: {len(df):,} rows')

    output_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(output_dir, 'synthetic_parking_7days.csv')
    df.to_csv(csv_path, index=False)
    print(f'  Saved: {csv_path}')

    occupancy = compute_lot_occupancy(df)
    print(f'  Lot-level occupancy rows: {len(occupancy):,}')
    print(f'  Mean occupancy rate: {occupancy["occupancy_rate"].mean():.2%}')
    print(f'  Peak occupancy rate: {occupancy["occupancy_rate"].max():.2%}')

    occ_path = os.path.join(output_dir, 'synthetic_lot_occupancy.csv')
    occupancy.to_csv(occ_path, index=False)
    print(f'  Lot occupancy saved: {occ_path}')

    weekday = occupancy[occupancy['timestamp'].dt.weekday < 5]
    weekend = occupancy[occupancy['timestamp'].dt.weekday >= 5]
    print(f'  Weekday mean: {weekday["occupancy_rate"].mean():.2%}')
    print(f'  Weekend mean: {weekend["occupancy_rate"].mean():.2%}')
