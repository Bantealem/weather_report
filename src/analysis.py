"""Calculations: averages, anomalies, extreme days and correlation (numpy)."""

import numpy as np
import pandas as pd

from src.cleaning import yearly_table

# the old period and the recent period that we compare
BASELINE_START = 1961
BASELINE_END = 1990
RECENT_START = 1996
RECENT_END = 2025

# limits for the extreme days
HOT_DAY_LIMIT = 30      # maximum temperature in °C
HEAVY_RAIN_LIMIT = 20   # rain in mm

MOVING_WINDOW = 10      # years used for the moving average


def period_average(table, column, start, end):
    years = table["year"]
    selected = table.loc[(years >= start) & (years <= end), column]
    return np.mean(selected)


def moving_average(values, window=MOVING_WINDOW):

    values = np.array(values)
    weights = np.ones(window) / window
    averages = np.convolve(values, weights, mode="valid")
    empty = np.full(window - 1, np.nan)
    return np.concatenate([empty, averages])


def temperature_anomalies(yearly):
 
    baseline = period_average(yearly, "temp_mean",
                              BASELINE_START, BASELINE_END)

    anomalies = yearly[["year"]].copy()
    anomalies["anomaly"] = yearly["temp_mean"] - baseline

    return anomalies, baseline


def count_days(df, column, limit):

    extreme = df[df[column] >= limit]
    counts = extreme.groupby("year").size()
    
    all_years = sorted(df["year"].unique())
    counts = counts.reindex(all_years, fill_value=0)

    return pd.DataFrame({"year": all_years, "days": counts.values})


def temperature_change_table(data_by_city):
    old_name = f"Average {BASELINE_START}-{BASELINE_END} (°C)"
    new_name = f"Average {RECENT_START}-{RECENT_END} (°C)"
    rows = []

    for city, df in data_by_city.items():
        yearly = yearly_table(df)
        old = period_average(yearly, "temp_mean",
                             BASELINE_START, BASELINE_END)
        new = period_average(yearly, "temp_mean",
                             RECENT_START, RECENT_END)

        rows.append({
            "City": city,
            old_name: round(old, 2),
            new_name: round(new, 2),
            "Change (°C)": round(new - old, 2),
        })

    return pd.DataFrame(rows)


def city_correlation(data_by_city):
 
    names = list(data_by_city.keys())
    temperatures = []

    for city in names:
        yearly = yearly_table(data_by_city[city])
        temperatures.append(yearly["temp_mean"])

    correlation = np.corrcoef(temperatures)
    return pd.DataFrame(correlation, index=names, columns=names).round(2)