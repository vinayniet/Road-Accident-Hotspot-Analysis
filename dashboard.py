"""Streamlit dashboard for the Road Accident Hotspot Analysis project.

Run:   streamlit run dashboard.py

It reads the cleaned CSV produced by main.py if present, otherwise it
parses the raw three CSVs (slower the first time).
"""

import os
from io import StringIO

import pandas as pd
import plotly.express as px
import streamlit as st

from src import clustering, data_cleaning as dc, recommendations, visualization as viz

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
MAP_DIR = os.path.join(HERE, "outputs", "maps")
os.makedirs(MAP_DIR, exist_ok=True)

CLEAN_FILE = os.path.join(DATA, "accidents_clean.csv")
ACC_FILE = os.path.join(DATA, "AccidentsBig.csv")
VEH_FILE = os.path.join(DATA, "VehiclesBig.csv")
CAS_FILE = os.path.join(DATA, "CasualtiesBig.csv")


st.set_page_config(page_title="Road Accident Hotspot Analysis",
                   page_icon="🚦", layout="wide")


@st.cache_data(show_spinner="Loading dataset...")
def load_data(rows):
    if os.path.exists(CLEAN_FILE):
        df = pd.read_csv(CLEAN_FILE, parse_dates=["date"])
        if rows:
            df = df.head(rows)
        return df

    acc = dc.load_accidents(ACC_FILE, nrows=rows)
    veh = dc.load_vehicles(VEH_FILE, nrows=rows)
    cas = dc.load_casualties(CAS_FILE)
    return dc.join_all(acc, veh, cas)


@st.cache_data(show_spinner="Running DBSCAN...")
def run_clustering(df, eps_km, min_samples, sample):
    h = clustering.detect_hotspots(df, eps_km=eps_km,
                                   min_samples=min_samples, sample=sample)
    # Streamlit's cache can't pickle "df" in a dict cleanly between sessions
    # if it contains complex types; flatten to a tuple of cheap things.
    return h["df"], h["summary"], h["n_clusters"], h["n_noise"], h["n_points"]


# ------------------ sidebar ------------------
st.sidebar.title("Controls")
rows = st.sidebar.number_input("Rows to load (0 = all)", value=200_000,
                               min_value=0, step=50_000)
rows = None if rows == 0 else int(rows)

st.sidebar.markdown("### DBSCAN")
eps_km = st.sidebar.slider("eps (km)", 0.1, 2.0, 0.4, 0.05)
min_samples = st.sidebar.slider("min_samples", 5, 60, 20, 1)
cluster_sample = st.sidebar.slider("Sample for DBSCAN", 10_000, 200_000,
                                   80_000, 10_000)

st.sidebar.markdown("---")
st.sidebar.caption("Data: STATS19-style accidents / vehicles / casualties.")

# ------------------ main ------------------
st.title("🚦 Road Accident Hotspot Analysis")
st.caption("DBSCAN-based hotspot detection on real STATS19 data.")

df = load_data(rows)

# top-row KPIs
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Accidents", f"{len(df):,}")
c2.metric("Casualties", f"{int(df['n_casualties'].sum()):,}")
c3.metric("Fatal", f"{int((df['severity']=='Fatal').sum()):,}")
c4.metric("Regions", df["region"].nunique())
c5.metric("Date range",
          f"{pd.to_datetime(df['date']).min().date()} → "
          f"{pd.to_datetime(df['date']).max().date()}")

# filters
with st.expander("Filters", expanded=False):
    f1, f2, f3, f4 = st.columns(4)
    regions = f1.multiselect("Region", sorted(df["region"].unique()))
    weathers = f2.multiselect("Weather", sorted(df["weather"].unique()))
    severities = f3.multiselect("Severity", ["Fatal", "Serious", "Slight"])
    hours = f4.slider("Hour range", 0, 23, (0, 23))

f = df.copy()
if regions:
    f = f[f["region"].isin(regions)]
if weathers:
    f = f[f["weather"].isin(weathers)]
if severities:
    f = f[f["severity"].isin(severities)]
f = f[(f["hour"] >= hours[0]) & (f["hour"] <= hours[1])]
st.caption(f"Filtered rows: **{len(f):,}** / {len(df):,}")

tab_eda, tab_hot, tab_map, tab_rep, tab_data = st.tabs(
    ["📊 EDA", "🎯 Hotspots", "🗺️ Map", "📝 Report", "📁 Data"]
)

# ------------------ EDA ------------------
with tab_eda:
    a, b = st.columns(2)
    with a:
        h_df = (f[f["hour"] >= 0].groupby("hour").size()
                  .reindex(range(24), fill_value=0).reset_index(name="count"))
        st.plotly_chart(
            px.bar(h_df, x="hour", y="count",
                   title="Accidents by Hour", color="count",
                   color_continuous_scale="Blues"),
            use_container_width=True)

        sev = f["severity"].value_counts().reindex(
            ["Slight", "Serious", "Fatal"], fill_value=0)
        st.plotly_chart(
            px.pie(values=sev.values, names=sev.index,
                   title="Severity Distribution",
                   color=sev.index,
                   color_discrete_map={"Slight": "#5cb85c",
                                       "Serious": "#f0ad4e",
                                       "Fatal": "#d9534f"}),
            use_container_width=True)
    with b:
        order = ["Monday", "Tuesday", "Wednesday", "Thursday",
                 "Friday", "Saturday", "Sunday"]
        d = f["day_of_week"].value_counts().reindex(order, fill_value=0).reset_index()
        d.columns = ["day", "count"]
        st.plotly_chart(
            px.bar(d, x="day", y="count", title="Accidents by Day",
                   color="count", color_continuous_scale="Viridis"),
            use_container_width=True)

        w = f.groupby(["weather", "severity"]).size().reset_index(name="count")
        st.plotly_chart(
            px.bar(w, x="weather", y="count", color="severity", barmode="stack",
                   title="Weather vs Severity",
                   color_discrete_map={"Slight": "#5cb85c",
                                       "Serious": "#f0ad4e",
                                       "Fatal": "#d9534f"}),
            use_container_width=True)

    a, b = st.columns(2)
    with a:
        v = f["main_vehicle"].value_counts().head(10).reset_index()
        v.columns = ["vehicle", "count"]
        st.plotly_chart(
            px.bar(v, x="count", y="vehicle", orientation="h",
                   title="Top Vehicle Types",
                   color="count", color_continuous_scale="Magma"),
            use_container_width=True)
    with b:
        r = f["road_surface"].value_counts().reset_index()
        r.columns = ["road", "count"]
        st.plotly_chart(
            px.bar(r, x="count", y="road", orientation="h",
                   title="Road Surface Conditions",
                   color="count", color_continuous_scale="Mint"),
            use_container_width=True)

# ------------------ Hotspots ------------------
with tab_hot:
    if len(f) < min_samples:
        st.warning("Not enough rows after filtering for DBSCAN.")
    else:
        cdf, summary, nc, nn, npt = run_clustering(f, eps_km, min_samples, cluster_sample)
        a, b, c = st.columns(3)
        a.metric("Hotspots", nc)
        b.metric("Noise points", f"{nn:,}")
        c.metric("Noise %", f"{(100*nn/max(npt,1)):.1f}%")
        if summary.empty:
            st.info("No clusters found. Increase eps or lower min_samples.")
        else:
            st.dataframe(summary, use_container_width=True, hide_index=True)

# ------------------ Map ------------------
with tab_map:
    if f.empty:
        st.warning("No rows to plot.")
    else:
        st.subheader("Density Heatmap")
        hp = os.path.join(MAP_DIR, "heatmap.html")
        viz.heatmap(f, hp)
        with open(hp, encoding="utf-8") as fh:
            st.components.v1.html(fh.read(), height=520)

        st.subheader("DBSCAN Hotspots")
        cdf, summary, *_ = run_clustering(f, eps_km, min_samples, cluster_sample)
        cp = os.path.join(MAP_DIR, "hotspots_map.html")
        viz.cluster_map(cdf, summary, cp)
        with open(cp, encoding="utf-8") as fh:
            st.components.v1.html(fh.read(), height=560)

# ------------------ Report ------------------
with tab_rep:
    cdf, summary, nc, nn, npt = run_clustering(f, eps_km, min_samples, cluster_sample)
    insights = recommendations.build_insights(
        f,
        {"summary": summary, "n_clusters": nc, "n_noise": nn, "n_points": npt},
    )
    recs = recommendations.build_recommendations(insights)

    st.subheader("Insights")
    st.json({k: v for k, v in insights.items() if k != "top_hotspots"}, expanded=False)

    st.subheader("Recommendations")
    for r in recs:
        st.markdown(f"- {r}")

    buf = StringIO()
    buf.write("# Road Accident Hotspot Analysis - Report\n\n")
    for k, v in insights.items():
        if k == "top_hotspots":
            continue
        buf.write(f"- **{k}**: {v}\n")
    buf.write("\n## Recommendations\n")
    for r in recs:
        buf.write(f"- {r}\n")
    st.download_button("Download report (md)", data=buf.getvalue(),
                       file_name="report.md", mime="text/markdown")

# ------------------ Data ------------------
with tab_data:
    st.dataframe(f.head(500), use_container_width=True, hide_index=True)
    st.download_button("Download filtered CSV",
                       data=f.to_csv(index=False).encode(),
                       file_name="accidents_filtered.csv", mime="text/csv")
