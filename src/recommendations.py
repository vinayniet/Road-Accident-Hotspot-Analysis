"""Build a markdown insights report from the cleaned data + hotspots."""

import os
from datetime import datetime


def _peak_hours(df, n=3):
    s = df[df["hour"] >= 0]["hour"].value_counts().head(n)
    return s.index.tolist()


def _worst_weather(df):
    bad = df[df["weather"].isin(["Rain", "Fog/Mist", "Snow",
                                 "Rain + High Winds", "Snow + High Winds"])]
    if bad.empty:
        return df["weather"].value_counts().idxmax()
    return bad["weather"].value_counts().idxmax()


def build_insights(df, hot):
    return {
        "total_accidents": int(len(df)),
        "total_casualties": int(df["n_casualties"].sum()),
        "fatal": int((df["severity"] == "Fatal").sum()),
        "serious": int((df["severity"] == "Serious").sum()),
        "slight": int((df["severity"] == "Slight").sum()),
        "peak_hours": _peak_hours(df),
        "worst_day": df["day_of_week"].value_counts().idxmax(),
        "worst_weather": _worst_weather(df),
        "worst_road": df["road_surface"].value_counts().idxmax(),
        "worst_light": df["light"].value_counts().idxmax(),
        "main_vehicle": df["main_vehicle"].value_counts().idxmax(),
        "top_region": df["region"].value_counts().idxmax(),
        "urban_pct": round(100 * (df["area_type"] == "Urban").mean(), 1),
        "n_hotspots": hot["n_clusters"],
        "noise_pct": round(100 * hot["n_noise"] / max(hot["n_points"], 1), 2),
        "sampled_points": hot["n_points"],
        "top_hotspots": hot["summary"].head(5).to_dict(orient="records") if not hot["summary"].empty else [],
    }


def build_recommendations(ins):
    recs = []
    if ins["peak_hours"]:
        win = ", ".join(f"{h:02d}:00-{(h+1)%24:02d}:00" for h in ins["peak_hours"])
        recs.append(f"Step up patrolling and traffic enforcement during peak hours: {win}.")
    if ins["worst_weather"] in ("Rain", "Fog/Mist", "Snow",
                                "Rain + High Winds"):
        recs.append(
            f"Roll out variable-message signs and lower speed limits when "
            f"'{ins['worst_weather']}' conditions are forecast."
        )
    if ins["worst_road"] in ("Wet/Damp", "Frost/Ice", "Flood", "Mud", "Oil/Diesel"):
        recs.append(
            f"Most accidents occur on '{ins['worst_road']}' surfaces - "
            f"prioritise drainage and surface maintenance on hotspot roads."
        )
    if ins["worst_light"] in ("Dark - No Lighting", "Dark - Unlit", "Dark - Unknown"):
        recs.append("Install / upgrade street lighting at the top hotspot locations - "
                    "a large share of accidents occur in poorly-lit conditions.")
    if ins["main_vehicle"] in ("Motorcycle", "Pedal Cycle"):
        recs.append(
            f"Run targeted helmet & safety-gear campaigns for "
            f"{ins['main_vehicle'].lower()} riders."
        )
    if ins["main_vehicle"] in ("Goods 7.5t+", "Goods 3.5-7.5t", "Bus/Coach"):
        recs.append("Consider time-of-day restrictions on heavy goods vehicles in "
                    "city-centre hotspots during commuter peaks.")
    if ins["urban_pct"] >= 60:
        recs.append("Most accidents are in urban areas - prioritise smart traffic "
                    "signals and pedestrian-priority crossings at the top hotspots.")

    recs.extend([
        "Deploy automatic speed/red-light cameras at the top 5 DBSCAN hotspots.",
        "Feed live accident reports back into this DBSCAN pipeline weekly to "
        "track whether interventions actually shrink the hotspot list.",
    ])
    return recs


def write_report(insights, recs, out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    L = []
    L.append("# Road Accident Hotspot Analysis - Report")
    L.append(f"_Generated: {datetime.now().isoformat(timespec='seconds')}_\n")

    L.append("## Headline Numbers\n")
    L.append(f"- Accidents analysed: **{insights['total_accidents']:,}**")
    L.append(f"- Casualties (reported): **{insights['total_casualties']:,}**")
    L.append(f"- Fatal: **{insights['fatal']:,}** | Serious: **{insights['serious']:,}** "
             f"| Slight: **{insights['slight']:,}**")
    L.append(f"- DBSCAN hotspots: **{insights['n_hotspots']}** "
             f"(from {insights['sampled_points']:,} sampled points, "
             f"noise {insights['noise_pct']}%)\n")

    L.append("## Patterns\n")
    L.append(f"- Peak hours: {insights['peak_hours']}")
    L.append(f"- Worst day: {insights['worst_day']}")
    L.append(f"- Worst weather: {insights['worst_weather']}")
    L.append(f"- Worst road surface: {insights['worst_road']}")
    L.append(f"- Worst light condition: {insights['worst_light']}")
    L.append(f"- Most-involved vehicle: {insights['main_vehicle']}")
    L.append(f"- Top region: {insights['top_region']}")
    L.append(f"- Urban share: {insights['urban_pct']}%\n")

    L.append("## Top 5 Hotspots\n")
    if insights["top_hotspots"]:
        L.append("| # | Region | Accidents | Fatal | Serious | Slight | Risk | "
                 "Peak Hr | Vehicle | Lat | Lon |")
        L.append("|---|--------|-----------|-------|---------|--------|------|"
                 "---------|---------|-----|-----|")
        for h in insights["top_hotspots"]:
            L.append(
                f"| {h['rank']} | {h['region']} | {h['accidents']} | {h['fatal']} | "
                f"{h['serious']} | {h['slight']} | {h['risk_score']} | "
                f"{h['peak_hour']}:00 | {h['main_vehicle']} | "
                f"{h['centroid_lat']:.4f} | {h['centroid_lon']:.4f} |"
            )
    else:
        L.append("_No clusters detected with the current DBSCAN parameters._")
    L.append("")

    L.append("## Recommendations\n")
    for r in recs:
        L.append(f"- {r}")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return out_path
