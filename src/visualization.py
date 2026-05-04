"""Folium maps - density heatmap and DBSCAN cluster map."""

import os
import folium
from folium.plugins import HeatMap, MarkerCluster

SEV_COLOR = {"Fatal": "red", "Serious": "orange", "Slight": "green"}


def _ensure(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)


def _centre(df):
    return float(df["latitude"].mean()), float(df["longitude"].mean())


def heatmap(df, out_path, sample=50_000):
    """Density heatmap of accident points."""
    if len(df) > sample:
        df = df.sample(sample, random_state=0)
    m = folium.Map(location=_centre(df), zoom_start=5, tiles="cartodbpositron")
    HeatMap(df[["latitude", "longitude"]].values.tolist(),
            radius=9, blur=14, min_opacity=0.4).add_to(m)
    folium.LayerControl().add_to(m)
    _ensure(out_path)
    m.save(out_path)
    return out_path


def cluster_map(df_with_clusters, summary, out_path, top_n=20, sample_points=4_000):
    """Plot the top-N hotspot centroids + a sample of clustered points."""
    pts = df_with_clusters[df_with_clusters["cluster"] != -1].copy()
    if len(pts) > sample_points:
        pts = pts.sample(sample_points, random_state=0)

    m = folium.Map(location=_centre(df_with_clusters), zoom_start=5,
                   tiles="cartodbpositron")

    mc = MarkerCluster(name="Accidents in clusters").add_to(m)
    for _, r in pts.iterrows():
        folium.CircleMarker(
            location=(r["latitude"], r["longitude"]),
            radius=2, weight=0,
            color=SEV_COLOR.get(r["severity"], "blue"),
            fill=True, fill_opacity=0.7,
        ).add_to(mc)

    fg = folium.FeatureGroup(name=f"Top {top_n} hotspots").add_to(m)
    for _, h in summary.head(top_n).iterrows():
        radius = 8 + min(h["accidents"] / 20.0, 30)
        popup = (
            f"<b>Hotspot #{int(h['rank'])}</b><br>"
            f"Region: {h['region']}<br>"
            f"Accidents: {int(h['accidents'])}<br>"
            f"Fatal: {int(h['fatal'])} / Serious: {int(h['serious'])} / Slight: {int(h['slight'])}<br>"
            f"Casualties: {int(h['casualties'])}<br>"
            f"Risk score: {int(h['risk_score'])}<br>"
            f"Peak hour: {int(h['peak_hour'])}:00<br>"
            f"Main weather: {h['weather_top']}<br>"
            f"Main vehicle: {h['main_vehicle']}"
        )
        folium.CircleMarker(
            location=(h["centroid_lat"], h["centroid_lon"]),
            radius=radius,
            color="#b30000", weight=2,
            fill=True, fill_color="#ff3333", fill_opacity=0.55,
            popup=folium.Popup(popup, max_width=320),
            tooltip=f"#{int(h['rank'])} {h['region']} ({int(h['accidents'])})",
        ).add_to(fg)

    folium.LayerControl().add_to(m)
    _ensure(out_path)
    m.save(out_path)
    return out_path
