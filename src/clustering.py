"""DBSCAN hotspot detection on (lat, lon) using the haversine metric.

Notes:
- The full dataset has ~1M points which is too slow / memory-heavy for a
  single haversine ball-tree, so we sample down by default. Pass a higher
  `sample` (or None) to use more / all points.
- `eps_km` is the real neighbourhood radius in kilometres; haversine in
  scikit-learn expects radians, hence the eps / EARTH_RADIUS_KM dance.
"""

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

EARTH_RADIUS_KM = 6371.0088


def detect_hotspots(df, eps_km=0.4, min_samples=20, sample=80_000, random_state=42):
    if df.empty:
        raise ValueError("dataframe is empty")

    if sample is not None and len(df) > sample:
        work = df.sample(sample, random_state=random_state).copy()
    else:
        work = df.copy()

    coords = np.radians(work[["latitude", "longitude"]].to_numpy())
    eps_rad = eps_km / EARTH_RADIUS_KM

    db = DBSCAN(
        eps=eps_rad,
        min_samples=min_samples,
        algorithm="ball_tree",
        metric="haversine",
        n_jobs=-1,
    )
    work["cluster"] = db.fit_predict(coords)

    summary = _cluster_summary(work)
    n_clusters = int((summary["cluster"] >= 0).sum()) if not summary.empty else 0
    n_noise = int((work["cluster"] == -1).sum())

    return {
        "df": work,
        "summary": summary,
        "eps_km": eps_km,
        "min_samples": min_samples,
        "n_clusters": n_clusters,
        "n_noise": n_noise,
        "n_points": len(work),
    }


def _cluster_summary(df):
    rows = []
    for cid, g in df.groupby("cluster"):
        if cid == -1:
            continue
        sev = g["severity"].value_counts()
        risk = (sev.get("Fatal", 0) * 5
                + sev.get("Serious", 0) * 3
                + sev.get("Slight", 0) * 1)
        rows.append({
            "cluster": int(cid),
            "accidents": len(g),
            "fatal": int(sev.get("Fatal", 0)),
            "serious": int(sev.get("Serious", 0)),
            "slight": int(sev.get("Slight", 0)),
            "casualties": int(g["n_casualties"].sum()),
            "risk_score": int(risk),
            "centroid_lat": float(g["latitude"].mean()),
            "centroid_lon": float(g["longitude"].mean()),
            "region": g["region"].mode().iat[0] if not g["region"].mode().empty else "",
            "weather_top": g["weather"].mode().iat[0] if not g["weather"].mode().empty else "",
            "peak_hour": int(g["hour"].mode().iat[0]) if not g["hour"].mode().empty else -1,
            "main_vehicle": g["main_vehicle"].mode().iat[0] if not g["main_vehicle"].mode().empty else "Unknown",
        })

    if not rows:
        return pd.DataFrame()

    out = pd.DataFrame(rows).sort_values("risk_score", ascending=False).reset_index(drop=True)
    out.insert(0, "rank", out.index + 1)
    return out
