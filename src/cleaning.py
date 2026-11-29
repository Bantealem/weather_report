
import pandas as pd

WEATHER_COLUMNS = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "precipitation_sum",
]


SEASONS = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Autumn", 10: "Autumn", 11: "Autumn",
}

SEASON_ORDER = ["Winter", "Spring", "Summer", "Autumn"]


def check_data(df):

    max_below_min = (df["temperature_2m_max"] < df["temperature_2m_min"]).sum()

    mean_outside = (
        (df["temperature_2m_mean"] < df["temperature_2m_min"])
        | (df["temperature_2m_mean"] > df["temperature_2m_max"])
    ).sum()

    negative_rain = (df["precipitation_sum"] < 0).sum()

    return {
        "max below min": int(max_below_min),
        "mean outside min/max": int(mean_outside),
        "negative rain": int(negative_rain),
    }


def clean_data(df):
  
    for column in ["date"] + WEATHER_COLUMNS:
        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates(subset="date")
    df = df.sort_values("date")
    df = df.reset_index(drop=True)
    return df


def add_time_columns(df):
   
    df = df.copy()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["season"] = df["month"].map(SEASONS)
    return df


def prepare_city(df, city):
 
    df = clean_data(df)
    df = add_time_columns(df)
    df["city"] = city
    return df


def yearly_table(df):
  
    table = df.groupby("year").agg(
        temp_mean=("temperature_2m_mean", "mean"),
        rain_total=("precipitation_sum", "sum"),
    )
    return table.reset_index()


def monthly_table(df):
    
    rain = df.groupby(["year", "month"])["precipitation_sum"].sum()
    rain = rain.groupby("month").mean()

    temperature = df.groupby("month")["temperature_2m_mean"].mean()

    table = pd.DataFrame({"temp_mean": temperature, "rain_total": rain})
    return table.reset_index()
