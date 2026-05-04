"""EDA charts. Each function dumps a PNG into out_dir and returns the path."""

import os
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
SEV_ORDER = ["Slight", "Serious", "Fatal"]
SEV_COLOR = {"Slight": "#5cb85c", "Serious": "#f0ad4e", "Fatal": "#d9534f"}


def _save(fig, out_dir, name):
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, name)
    fig.tight_layout()
    fig.savefig(p, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return p


def by_hour(df, out_dir):
    counts = df[df["hour"] >= 0].groupby("hour").size().reindex(range(24), fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4.2))
    sns.barplot(x=counts.index, y=counts.values, color="#3b7dd8", ax=ax)
    ax.set(title="Accidents by Hour of Day", xlabel="Hour", ylabel="Accidents")
    return _save(fig, out_dir, "accidents_by_hour.png")


def by_day(df, out_dir):
    counts = df["day_of_week"].value_counts().reindex(DAY_ORDER, fill_value=0)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    sns.barplot(x=counts.index, y=counts.values,
                hue=counts.index, palette="viridis", legend=False, ax=ax)
    ax.set(title="Accidents by Day of Week", xlabel="", ylabel="Accidents")
    return _save(fig, out_dir, "accidents_by_day.png")


def severity_pie(df, out_dir):
    s = df["severity"].value_counts().reindex(SEV_ORDER, fill_value=0)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie(s.values, labels=s.index, autopct="%1.1f%%",
           colors=[SEV_COLOR[k] for k in s.index],
           startangle=90, wedgeprops={"edgecolor": "white"})
    ax.set_title("Accident Severity Distribution")
    return _save(fig, out_dir, "severity_distribution.png")


def weather_severity(df, out_dir):
    pivot = (df.groupby(["weather", "severity"]).size()
               .unstack(fill_value=0)
               .reindex(columns=SEV_ORDER, fill_value=0))
    pivot["total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("total", ascending=False).head(8).drop(columns="total")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    pivot.plot(kind="bar", stacked=True, ax=ax,
               color=[SEV_COLOR[c] for c in pivot.columns])
    ax.set(title="Weather Conditions vs Severity",
           xlabel="Weather", ylabel="Accidents")
    plt.xticks(rotation=20, ha="right")
    ax.legend(title="Severity")
    return _save(fig, out_dir, "weather_vs_severity.png")


def road_surface(df, out_dir):
    s = df["road_surface"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    sns.barplot(x=s.values, y=s.index,
                hue=s.index, palette="mako", legend=False, ax=ax)
    ax.set(title="Road Surface Conditions", xlabel="Accidents", ylabel="")
    return _save(fig, out_dir, "road_surface.png")


def light_conditions(df, out_dir):
    s = df["light"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    sns.barplot(x=s.values, y=s.index,
                hue=s.index, palette="rocket", legend=False, ax=ax)
    ax.set(title="Light Conditions at Time of Accident",
           xlabel="Accidents", ylabel="")
    return _save(fig, out_dir, "light_conditions.png")


def vehicle_mix(df, out_dir):
    # `main_vehicle` comes from the joined vehicles file.
    s = df["main_vehicle"].value_counts().head(10)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    sns.barplot(x=s.values, y=s.index,
                hue=s.index, palette="flare", legend=False, ax=ax)
    ax.set(title="Most Frequent Vehicle Type per Accident",
           xlabel="Accidents", ylabel="")
    return _save(fig, out_dir, "vehicle_mix.png")


def speed_limit(df, out_dir):
    s = df.groupby("speed_limit").size()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    sns.barplot(x=s.index.astype(str), y=s.values,
                hue=s.index.astype(str), palette="crest", legend=False, ax=ax)
    ax.set(title="Accidents by Speed Limit (mph)",
           xlabel="Speed limit", ylabel="Accidents")
    return _save(fig, out_dir, "speed_limit.png")


def region_severity(df, out_dir):
    pivot = (df.groupby(["region", "severity"]).size()
               .unstack(fill_value=0)
               .reindex(columns=SEV_ORDER, fill_value=0))
    pivot["total"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("total", ascending=False).head(12).drop(columns="total")
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="YlOrRd", ax=ax)
    ax.set(title="Region vs Severity (top 12 regions)",
           xlabel="Severity", ylabel="Region")
    return _save(fig, out_dir, "region_severity_heatmap.png")


def monthly_trend(df, out_dir):
    s = df.set_index("date").resample("MS").size()
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(s.index, s.values, marker="o", color="#c0392b")
    ax.set(title="Monthly Accident Trend", xlabel="Month", ylabel="Accidents")
    fig.autofmt_xdate()
    return _save(fig, out_dir, "monthly_trend.png")


def driver_age(df, out_dir):
    ages = df["avg_driver_age"].dropna()
    if ages.empty:
        return None
    fig, ax = plt.subplots(figsize=(9, 4.2))
    sns.histplot(ages, bins=30, color="#2c7fb8", ax=ax)
    ax.set(title="Average Driver Age per Accident",
           xlabel="Avg driver age", ylabel="Accidents")
    return _save(fig, out_dir, "driver_age.png")


def run_all(df, out_dir):
    plots = {
        "by_hour": by_hour(df, out_dir),
        "by_day": by_day(df, out_dir),
        "severity": severity_pie(df, out_dir),
        "weather": weather_severity(df, out_dir),
        "road_surface": road_surface(df, out_dir),
        "light": light_conditions(df, out_dir),
        "vehicle_mix": vehicle_mix(df, out_dir),
        "speed_limit": speed_limit(df, out_dir),
        "region_severity": region_severity(df, out_dir),
        "monthly_trend": monthly_trend(df, out_dir),
        "driver_age": driver_age(df, out_dir),
    }
    return {k: v for k, v in plots.items() if v is not None}
