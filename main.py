"""End-to-end pipeline for the Road Accident Hotspot Analysis project.

Reads the three CSVs in data/, joins them, runs EDA + DBSCAN, writes
charts, interactive maps and a markdown report under outputs/.

Examples:
    python main.py                              # full run with defaults
    python main.py --rows 200000                # cap the rows we read
    python main.py --eps-km 0.6 --min-samples 25
    python main.py --region "Delhi NCR"         # cluster a single region only
"""

import argparse
import os
import time

from src import (
    clustering,
    data_cleaning as dc,
    eda,
    pdf_report,
    recommendations,
    visualization as viz,
)


HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "outputs")

ACC_FILE = os.path.join(DATA, "AccidentsBig.csv")
VEH_FILE = os.path.join(DATA, "VehiclesBig.csv")
CAS_FILE = os.path.join(DATA, "CasualtiesBig.csv")


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=None,
                   help="Limit number of rows read from each CSV (handy for quick runs).")
    p.add_argument("--eps-km", type=float, default=0.4)
    p.add_argument("--min-samples", type=int, default=20)
    p.add_argument("--cluster-sample", type=int, default=80_000,
                   help="Max points fed to DBSCAN. None to use all.")
    p.add_argument("--region", type=str, default=None,
                   help="Restrict analysis to one region label (e.g. 'Delhi NCR').")
    return p.parse_args()


def main():
    args = parse_args()

    fig_dir = os.path.join(OUT, "figures")
    map_dir = os.path.join(OUT, "maps")
    rep_dir = os.path.join(OUT, "reports")
    for d in (fig_dir, map_dir, rep_dir):
        os.makedirs(d, exist_ok=True)

    print(f"[1/6] Loading accidents from {ACC_FILE}")
    t = time.time()
    acc = dc.load_accidents(ACC_FILE, nrows=args.rows)
    print(f"      {len(acc):,} rows  ({time.time()-t:.1f}s)")

    print(f"[2/6] Loading vehicles & casualties")
    veh = dc.load_vehicles(VEH_FILE, nrows=args.rows)
    cas = dc.load_casualties(CAS_FILE)  # casualties file is small enough to read fully
    print(f"      vehicles: {len(veh):,}, casualties: {len(cas):,}")

    print("[3/6] Joining and summarising")
    df = dc.join_all(acc, veh, cas)
    summary = dc.quick_summary(df)
    print(f"      cleaned rows: {summary['rows']:,}  "
          f"date range: {summary['date_min']} -> {summary['date_max']}  "
          f"regions: {summary['regions']}")
    df.to_csv(os.path.join(DATA, "accidents_clean.csv"), index=False)

    if args.region:
        before = len(df)
        df = df[df["region"] == args.region].reset_index(drop=True)
        print(f"      filtered to region '{args.region}': {len(df):,}/{before:,}")

    print("[4/6] EDA charts -> outputs/figures/")
    figs = eda.run_all(df, fig_dir)
    for name, p in figs.items():
        print(f"      {name:18s} {p}")

    print(f"[5/6] DBSCAN  eps={args.eps_km}km, min_samples={args.min_samples}, "
          f"sample={args.cluster_sample}")
    hot = clustering.detect_hotspots(
        df,
        eps_km=args.eps_km,
        min_samples=args.min_samples,
        sample=args.cluster_sample,
    )
    print(f"      hotspots: {hot['n_clusters']}, noise: {hot['n_noise']:,} "
          f"({100*hot['n_noise']/max(hot['n_points'],1):.1f}%)")
    hot["summary"].to_csv(os.path.join(rep_dir, "hotspots_summary.csv"), index=False)
    hot["df"].to_csv(os.path.join(DATA, "accidents_with_clusters.csv"), index=False)

    print("[6/6] Maps + report")
    heat = viz.heatmap(df, os.path.join(map_dir, "heatmap.html"))
    cmap = viz.cluster_map(hot["df"], hot["summary"],
                           os.path.join(map_dir, "hotspots_map.html"))
    print(f"      heatmap     -> {heat}")
    print(f"      cluster map -> {cmap}")

    insights = recommendations.build_insights(df, hot)
    # Make date range available to the PDF report.
    insights["date_min"] = summary["date_min"]
    insights["date_max"] = summary["date_max"]
    recs = recommendations.build_recommendations(insights)
    rep = recommendations.write_report(insights, recs,
                                       os.path.join(rep_dir, "report.md"))
    print(f"      report (md) -> {rep}")

    pdf_path = os.path.join(rep_dir,
                            "Road_Accident_Hotspot_Analysis_Report.pdf")
    pdf_report.build_report(insights, recs, hot["summary"], figs, pdf_path)
    print(f"      report (pdf)-> {pdf_path}")

    print("\nDone. Open the HTML files in a browser, or run:")
    print("    streamlit run dashboard.py")


if __name__ == "__main__":
    main()
