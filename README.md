# Road Accident Hotspot Analysis

Identifies accident hotspots from STATS19-style data using DBSCAN, plus EDA,
interactive maps and an auto-generated insights report.
https://www.kaggle.com/datasets/data125661/india-road-accident-dataset

Built around three CSVs that live in `data/`:

| File | Real rows | What it has |
|------|-----------|-------------|
| `AccidentsBig.csv`  | ~60,000 | One row per accident (lat/lon, time, severity, weather, road surface, light, junction...) |
| `VehiclesBig.csv`   | ~60,000 | One row per vehicle involved (vehicle type, driver age/sex...) |
| `CasualtiesBig.csv` | ~60,000 | One row per casualty (severity, age, sex...) |

All three files are linked by `Accident_Index`.

> Both big files happen to be padded to 1,048,575 rows (the Excel row
> limit) - the loader strips the empty rows automatically.

The integer codes in the raw files (e.g. `Weather_Conditions=2`) are the
standard UK STATS19 codes; the project decodes them to human-readable
labels using `src/codes.py`.

---

## Quickstart

```bash
pip install -r requirements.txt

# End-to-end pipeline (charts + maps + report)
python main.py

# Or with a smaller sample for a faster first run
python main.py --rows 200000

# Interactive dashboard
streamlit run dashboard.py
```

Outputs:

```
data/
  accidents_clean.csv             joined + decoded
  accidents_with_clusters.csv     with DBSCAN cluster ids
outputs/
  figures/   ~11 PNG charts (EDA)
  maps/      heatmap.html, hotspots_map.html
  reports/   report.md, hotspots_summary.csv,
             Road_Accident_Hotspot_Analysis_Report.pdf
```

---

## How the pipeline works

1. **Load** - read the three CSVs (`src/data_cleaning.py`), keep only the
   columns we use, decode integer codes to labels via `src/codes.py`,
   parse dates / times.
2. **Join** - aggregate vehicles & casualties per `Accident_Index` and
   join them onto the accident frame (main vehicle, driver age, etc.).
3. **EDA** - 11 matplotlib/seaborn charts (hour, day, severity, weather,
   road surface, light, vehicle, speed limit, region heatmap, monthly
   trend, driver age) into `outputs/figures/`.
4. **DBSCAN** - haversine clustering on (lat, lon). `eps_km` is in real
   kilometres, `min_samples` is the density threshold. The default
   `--cluster-sample 80000` is large enough to cover the entire ~60k-row
   dataset; lower it if you want a faster sub-sample run.
5. **Maps** - Folium heatmap of all accidents and a cluster map with
   ranked centroid markers + popups.
6. **Report** - markdown insights + recommendations and a formal
   academic-style PDF report (Abstract → Introduction → Literature
   Review → Project Design & Implementation → Results & Discussion →
   Conclusion → References) with all EDA charts embedded
   (`Road_Accident_Hotspot_Analysis_Report.pdf`).

---

## CLI flags

```
python main.py --help

  --rows ROWS              cap rows read (handy for quick runs)
  --eps-km EPS_KM          DBSCAN neighbourhood radius in km   (default 0.4)
  --min-samples N          DBSCAN min samples per cluster      (default 20)
  --cluster-sample N       random sample size for DBSCAN       (default 80000)
  --region "Delhi NCR"     restrict everything to one region
```

---

## Project layout

```
.
├── main.py                  CLI pipeline
├── dashboard.py             Streamlit dashboard
├── requirements.txt
├── data/                    AccidentsBig.csv / VehiclesBig.csv / CasualtiesBig.csv
├── outputs/                 figures, maps, reports
└── src/
    ├── codes.py             STATS19 code -> label tables
    ├── data_cleaning.py     load / decode / join the three CSVs
    ├── eda.py               EDA charts
    ├── clustering.py        DBSCAN with haversine metric
    ├── visualization.py     Folium heatmap + cluster map
    ├── recommendations.py   insights + recommendations (markdown)
    └── pdf_report.py        formal academic-style PDF report (fpdf2)
```

## Notes & caveats

* The lat/long values in the supplied dataset fall in the Indian
  bounding box (~lat 8-29, lon 72-94), so the project labels regions as
  "Delhi NCR", "Mumbai", "Bengaluru" etc. via simple lat/lon boxes in
  `data_cleaning._REGIONS`. Anything outside the per-city boxes is
  bucketed as one of the broad regional labels ("South India" etc.).
* Negative integer values in the raw STATS19 columns mean "missing" and
  are mapped to `Unknown` (or `NaN` for ages).
* DBSCAN naturally produces a few large dense corridors (a few thousand
  accidents over a couple of km) plus many small local hotspots (20-50
  accidents within ~400 m). The risk-score ranking
  `5*Fatal + 3*Serious + 1*Slight` is what determines the "Top 5"
  shortlist in the report.
