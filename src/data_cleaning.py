"""Load + clean the STATS19-style accident, vehicle and casualty CSVs."""

import os
import pandas as pd
import numpy as np

from . import codes


# Columns we actually care about from AccidentsBig.csv. Reading a subset
# saves a few hundred MB of RAM on the full 1M-row file.
_ACC_COLS = [
    "Accident_Index", "longitude", "latitude",
    "Accident_Severity", "Number_of_Vehicles", "Number_of_Casualties",
    "Day_of_Week", "Time", "Date",
    "Speed_limit", "Road_Type", "Junction_Detail",
    "Light_Conditions", "Weather_Conditions", "Road_Surface_Conditions",
    "Urban_or_Rural_Area",
]

_VEH_COLS = [
    "Accident_Index", "Vehicle_Type",
    "Sex_of_Driver", "Age_of_Driver",
]

_CAS_COLS = [
    "Accident_Index", "Casualty_Severity",
    "Sex_of_Casualty", "Age_of_Casualty",
]


def load_accidents(path, nrows=None):
    df = pd.read_csv(path, usecols=_ACC_COLS, nrows=nrows, low_memory=False)
    return _clean_accidents(df)


def load_vehicles(path, nrows=None):
    df = pd.read_csv(path, usecols=_VEH_COLS, nrows=nrows, low_memory=False)
    df["Vehicle_Label"] = codes.decode(df["Vehicle_Type"], codes.VEHICLE_TYPE)
    df["Driver_Sex"] = codes.decode(df["Sex_of_Driver"], codes.SEX_OF_DRIVER)
    # Negative ages are STATS19's "missing"
    df.loc[df["Age_of_Driver"] < 0, "Age_of_Driver"] = np.nan
    return df


def load_casualties(path, nrows=None):
    df = pd.read_csv(path, usecols=_CAS_COLS, nrows=nrows, low_memory=False)
    df["Casualty_Sev_Label"] = codes.decode(df["Casualty_Severity"], codes.SEVERITY)
    df.loc[df["Age_of_Casualty"] < 0, "Age_of_Casualty"] = np.nan
    return df


def _clean_accidents(df):
    df = df.drop_duplicates(subset="Accident_Index", keep="first")

    # Date is dd-mm-yyyy in the source file.
    df["date"] = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
    df = df.dropna(subset=["date", "latitude", "longitude"])

    # Time -> hour. A handful of rows have NaN times; drop just the hour.
    df["hour"] = pd.to_datetime(df["Time"], format="%H:%M", errors="coerce").dt.hour
    df["hour"] = df["hour"].fillna(-1).astype(int)

    df["month"] = df["date"].dt.month
    df["year"] = df["date"].dt.year

    # Decode the integer codes into something a human can read on a chart.
    df["severity"] = codes.decode(df["Accident_Severity"], codes.SEVERITY)
    df["day_of_week"] = codes.decode(df["Day_of_Week"], codes.DAY_OF_WEEK)
    df["weather"] = codes.decode(df["Weather_Conditions"], codes.WEATHER)
    df["road_surface"] = codes.decode(df["Road_Surface_Conditions"], codes.ROAD_SURFACE)
    df["light"] = codes.decode(df["Light_Conditions"], codes.LIGHT)
    df["road_type"] = codes.decode(df["Road_Type"], codes.ROAD_TYPE)
    df["junction"] = codes.decode(df["Junction_Detail"], codes.JUNCTION_DETAIL)
    df["area_type"] = codes.decode(df["Urban_or_Rural_Area"], codes.URBAN_RURAL)

    # Rough region label from the latitude band. The dataset is India-wide,
    # so this gives us a free city/region split for reports.
    df["region"] = _region_from_latlon(df["latitude"], df["longitude"])

    df = df.rename(columns={
        "Number_of_Vehicles": "n_vehicles",
        "Number_of_Casualties": "n_casualties",
        "Speed_limit": "speed_limit",
    })

    keep = [
        "Accident_Index", "date", "year", "month", "hour", "day_of_week",
        "latitude", "longitude", "region",
        "severity", "weather", "road_surface", "light", "road_type",
        "junction", "area_type", "speed_limit",
        "n_vehicles", "n_casualties",
    ]
    return df[keep].reset_index(drop=True)


# Approximate bounding boxes for major Indian metro regions. Anything that
# falls outside of all of them is bucketed as "Other India".
_REGIONS = [
    # name,             lat_min, lat_max, lon_min, lon_max
    ("Delhi NCR",       28.30, 28.95, 76.80, 77.55),
    ("Mumbai",          18.85, 19.30, 72.75, 73.10),
    ("Bengaluru",       12.80, 13.20, 77.45, 77.80),
    ("Chennai",         12.85, 13.25, 80.10, 80.35),
    ("Hyderabad",       17.20, 17.55, 78.30, 78.65),
    ("Kolkata",         22.40, 22.80, 88.20, 88.50),
    ("Pune",            18.40, 18.70, 73.75, 74.00),
    ("Ahmedabad",       22.95, 23.15, 72.45, 72.70),
    ("Jaipur",          26.80, 27.00, 75.70, 75.95),
    ("Andhra/Telangana",13.50, 18.00, 77.00, 81.00),
    ("North India",     27.50, 32.00, 74.00, 80.00),
    ("West India",      18.00, 24.00, 72.00, 76.00),
    ("South India",      8.00, 13.50, 75.00, 80.00),
    ("East India",      20.00, 27.00, 84.00, 92.00),
]


def _region_from_latlon(lat, lon):
    out = pd.Series(["Other India"] * len(lat), index=lat.index, dtype=object)
    for name, la, lz, lo, lz2 in _REGIONS:
        mask = lat.between(la, lz) & lon.between(lo, lz2)
        # Don't overwrite a more specific match made earlier in the list.
        out.loc[mask & (out == "Other India")] = name
    return out


def join_all(acc, veh, cas):
    """Add per-accident vehicle / casualty aggregates onto the accident frame."""
    veh_agg = (
        veh.groupby("Accident_Index")
           .agg(
                vehicles_listed=("Vehicle_Type", "size"),
                main_vehicle=("Vehicle_Label", lambda s: s.mode().iat[0] if len(s.mode()) else "Unknown"),
                drivers_male=("Driver_Sex", lambda s: (s == "Male").sum()),
                drivers_female=("Driver_Sex", lambda s: (s == "Female").sum()),
                avg_driver_age=("Age_of_Driver", "mean"),
           )
           .reset_index()
    )
    cas_agg = (
        cas.groupby("Accident_Index")
           .agg(
                casualties_listed=("Casualty_Severity", "size"),
                fatal_casualties=("Casualty_Severity", lambda s: (s == 1).sum()),
                avg_casualty_age=("Age_of_Casualty", "mean"),
           )
           .reset_index()
    )
    out = acc.merge(veh_agg, on="Accident_Index", how="left")
    out = out.merge(cas_agg, on="Accident_Index", how="left")
    out["main_vehicle"] = out["main_vehicle"].fillna("Unknown")
    out["vehicles_listed"] = out["vehicles_listed"].fillna(0).astype(int)
    out["casualties_listed"] = out["casualties_listed"].fillna(0).astype(int)
    out["fatal_casualties"] = out["fatal_casualties"].fillna(0).astype(int)
    return out


def quick_summary(df):
    return {
        "rows": int(len(df)),
        "date_min": str(df["date"].min().date()),
        "date_max": str(df["date"].max().date()),
        "regions": int(df["region"].nunique()),
        "fatal_pct": round(100 * (df["severity"] == "Fatal").mean(), 2),
        "serious_pct": round(100 * (df["severity"] == "Serious").mean(), 2),
        "slight_pct": round(100 * (df["severity"] == "Slight").mean(), 2),
        "total_casualties": int(df["n_casualties"].sum()),
    }
