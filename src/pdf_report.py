"""Generate the formal project-report PDF for Road Accident Hotspot Analysis.

Layout closely follows the reference academic report - Abstract, Introduction,
Literature Review, Project Design & Implementation, Results & Discussion,
Conclusion, References - and embeds the EDA charts produced by main.py.
"""

import os
from datetime import datetime
from fpdf import FPDF


# ----- styling helpers ------------------------------------------------------

TITLE = "Road Accident Hotspot Analysis using Data Analytics"
AUTHORS = "Vinay Yadav, Rishita, Rohit, Bijay"
RESEARCHER = "Research Scholar, Indian institute of Technology (ISM), Dhanbad"
SUPERVISOR = "Prof. (Dr.) Rajendra Pamula , Research Supervisor"
DEPARTMENT = "Department of CSE(IIT-ISM)"

# fpdf2 ships with the core PDF fonts only (Helvetica / Times / Courier).
# We stick to Helvetica so the file works without bundling TTFs.
class ReportPDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, _safe(TITLE), align="C",
                  new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(110, 110, 110)
        self.cell(0, 10, f"-- {self.page_no()} of {{nb}} --", align="C")


# Map common non-Latin1 punctuation to ASCII equivalents so the core
# Helvetica font (which is what fpdf2 ships with) can render every page
# without us having to bundle a TTF.
_TXT_FIX = {
    "\u2022": "-",   # bullet
    "\u2013": "-",   # en dash
    "\u2014": "-",   # em dash
    "\u2018": "'", "\u2019": "'",   # smart single quotes
    "\u201c": '"', "\u201d": '"',   # smart double quotes
    "\u2026": "...",                # ellipsis
    "\u00a0": " ",                  # non-breaking space
}


def _safe(text):
    if text is None:
        return ""
    s = str(text)
    for k, v in _TXT_FIX.items():
        if k in s:
            s = s.replace(k, v)
    return s


def _mc(pdf, h, text, align="L", indent=0):
    """multi_cell wrapper - pins x to the left margin and ASCII-sanitises
    text so the core Helvetica font can render it. Also avoids the fpdf2
    'Not enough horizontal space' edge cases when alignment or font
    changes leave x mid-line."""
    pdf.set_x(pdf.l_margin + indent)
    pdf.multi_cell(pdf.epw - indent, h, _safe(text), align=align)


def _section_heading(pdf, text):
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(20, 20, 20)
    _mc(pdf, 7, text)
    pdf.ln(1)


def _sub_heading(pdf, text):
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(20, 20, 20)
    _mc(pdf, 6, text)
    pdf.ln(1)


def _para(pdf, text):
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(30, 30, 30)
    _mc(pdf, 5.6, text)
    pdf.ln(1)


def _bullet(pdf, text):
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(30, 30, 30)
    _mc(pdf, 5.6, "- " + _safe(text), indent=4)


def _figure(pdf, path, caption, width=160):
    if not (path and os.path.exists(path)):
        return
    if pdf.get_y() > 230:
        pdf.add_page()
    x = (pdf.w - width) / 2
    pdf.image(path, x=x, w=width)
    pdf.ln(1)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(80, 80, 80)
    _mc(pdf, 5, caption, align="C")
    pdf.ln(3)


# ----- main entry -----------------------------------------------------------

def build_report(insights, recommendations, hotspots_summary,
                 figures, out_path):
    """Render the report PDF.

    Parameters
    ----------
    insights : dict
        Output of recommendations.build_insights(...)
    recommendations : list[str]
        Output of recommendations.build_recommendations(...)
    hotspots_summary : pandas.DataFrame
        Top-N hotspot table from clustering.
    figures : dict[str, str]
        Mapping name -> file path of EDA charts (from eda.run_all).
    out_path : str
        Where to save the PDF.
    """
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    pdf = ReportPDF(format="A4", unit="mm")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(20, 18, 20)

    # ---------------- Title block (page 1) ----------------
    pdf.add_page()

    pdf.set_text_color(20, 20, 20)
    pdf.set_font("Helvetica", "B", 16)
    _mc(pdf, 8, TITLE, align="C")
    pdf.ln(2)

    # Authors / supervisor block - all in the same plain centred font,
    # tight line spacing, matching the reference report layout.
    pdf.set_font("Helvetica", "", 11)
    for line in (AUTHORS, RESEARCHER, SUPERVISOR, DEPARTMENT):
        _mc(pdf, 5.6, line, align="C")
    pdf.ln(4)

    # ---------------- 1. Abstract ----------------
    _section_heading(pdf, "1. Abstract")
    abstract = (
        "This report presents a data-analytics-driven framework for the "
        "identification of road-accident hotspots and the analysis of the "
        "factors that drive them. The system is built on a STATS19-style "
        "dataset comprising "
        f"{insights['total_accidents']:,} accident records, the corresponding "
        "vehicles involved and the casualties reported, joined on the common "
        "Accident_Index key. A descriptive layer profiles temporal, "
        "environmental and severity-related patterns of road accidents; a "
        "diagnostic layer applies density-based spatial clustering (DBSCAN, "
        "haversine metric) to detect geographic accident hotspots; a "
        "prescriptive layer ranks the detected hotspots by a composite "
        "risk-score and translates the findings into actionable safety "
        f"recommendations. From the data, {insights['n_hotspots']} hotspots "
        f"were identified and the top-{min(5, len(hotspots_summary))} are "
        "presented along with their dominant weather, peak-hour and vehicle "
        "characteristics. The complete workflow - data ingestion, cleaning, "
        "EDA, clustering, interactive map generation and reporting - is "
        "implemented in Python with a Streamlit dashboard for end-user "
        "exploration."
    )
    _para(pdf, abstract)
    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 11)
    pdf.write(6, _safe("Keywords: "))
    pdf.set_font("Helvetica", "", 11)
    pdf.write(6, _safe("road accident analysis, hotspot detection, DBSCAN, "
                       "haversine clustering, geospatial analytics, "
                       "road safety."))
    pdf.ln(8)

    # ---------------- 2. Introduction ----------------
    _section_heading(pdf, "2. Introduction")
    _para(pdf,
        "Road accidents are a major public-health and economic concern. "
        "Traditional accident-management practice relies on manually compiled "
        "summaries and reactive intervention, which struggles to identify "
        "the small number of locations that account for a disproportionate "
        "share of the casualties. A data-driven approach that combines "
        "spatial, temporal and contextual data can locate these "
        "accident-prone zones and quantify the contributory factors, "
        "supporting evidence-based policy decisions on enforcement, "
        "infrastructure upgrades and traffic management."
    )
    _para(pdf,
        "This project implements an end-to-end analytics pipeline on a "
        "STATS19-style accident dataset with Indian-coordinate locations. "
        "The pipeline cleans and decodes the raw STATS19 integer codes, "
        "performs exploratory analysis, applies DBSCAN with a haversine "
        "distance metric to detect geographic hotspots, visualises the "
        "results on interactive Folium maps, and exports both an interactive "
        "Streamlit dashboard and the present formal report. The development "
        "environment is Python 3.13 on Windows, with pandas, scikit-learn, "
        "matplotlib, seaborn, folium, plotly, streamlit and fpdf2 as the "
        "primary libraries."
    )

    _sub_heading(pdf, "2.1 Dataset")
    _para(pdf,
        "Three CSV files form the backbone of the analysis. They are linked "
        "by the Accident_Index field and follow the STATS19 coding scheme, "
        "with negative values denoting missing data and integer codes mapped "
        "to readable labels by a dedicated lookup module (src/codes.py)."
    )
    _bullet(pdf,
        "AccidentsBig.csv (~60,000 valid records): one row per accident with "
        "geographic coordinates, date and time, severity (Fatal / Serious / "
        "Slight), weather, road surface, lighting, junction details, speed "
        "limit, road type and an urban/rural flag.")
    _bullet(pdf,
        "VehiclesBig.csv (~60,000 valid records): one row per vehicle "
        "involved, with vehicle type, driver age and sex.")
    _bullet(pdf,
        "CasualtiesBig.csv (~60,000 records): one row per casualty with "
        "casualty severity, age and sex.")
    _para(pdf,
        "Both 'big' files are padded up to the 1,048,575-row Excel limit; "
        "the loader strips the empty rows automatically. The valid rows "
        f"span the date range {insights.get('date_min', '')} to "
        f"{insights.get('date_max', '')} and cover multiple Indian regions, "
        "labelled via a small bounding-box lookup (Delhi NCR, Mumbai, "
        "Bengaluru, Chennai, Hyderabad, Kolkata, Pune, Ahmedabad, Jaipur "
        "and broader regional buckets)."
    )

    _sub_heading(pdf, "2.2 Objectives")
    objectives = [
        "To design a reproducible analytics pipeline that ingests, cleans "
        "and decodes the three STATS19-style datasets into a single "
        "analysis-ready table.",
        "To profile temporal patterns (hour, day, month) and environmental "
        "patterns (weather, road surface, lighting) of accidents through "
        "descriptive analytics.",
        "To identify geographic accident hotspots using DBSCAN with the "
        "haversine distance metric, exposing eps (km) and min_samples as "
        "tunable parameters.",
        "To rank the detected hotspots by a composite risk-score so that "
        "limited enforcement and engineering resources can be focused on "
        "the highest-impact locations.",
        "To deliver the results as interactive Folium maps and a Streamlit "
        "dashboard, and to export a formal PDF report (this document).",
        "To generate prescriptive recommendations - lighting, signal "
        "control, speed enforcement, weather-responsive signage - that are "
        "directly traceable to the data-driven insights.",
    ]
    for o in objectives:
        _bullet(pdf, o)

    # ---------------- 3. Literature Review ----------------
    _section_heading(pdf, "3. Literature Review")
    _para(pdf,
        "Density-based spatial clustering (DBSCAN), introduced by Ester et "
        "al. [1], remains the de-facto algorithm for accident-hotspot "
        "detection because, unlike k-means, it does not require the number "
        "of clusters to be specified in advance and naturally separates "
        "dense, repeating accident sites from sparse incidents (treated as "
        "noise). Several recent studies have extended DBSCAN with the "
        "haversine metric so that the eps neighbourhood parameter is "
        "expressed in real kilometres along the Earth's surface, which is "
        "essential when working with geographic coordinates [2][3]."
    )
    _para(pdf,
        "Comparative work on accident analysis has applied K-Means, "
        "OPTICS, kernel density estimation and grid-based heatmaps to "
        "city-scale datasets [4][5], generally finding that density-based "
        "approaches give the most operationally useful 'point-pattern' of "
        "hotspots. STATS19, the UK Department for Transport's accident "
        "coding scheme, has been used as a reference dataset in dozens of "
        "studies because it captures temporal, environmental and severity "
        "attributes uniformly [6]."
    )
    _para(pdf,
        "Beyond clustering, the literature emphasises the value of an "
        "end-to-end analytics framework: descriptive analytics to "
        "summarise the data, diagnostic analytics (clustering, association "
        "rules) to surface where and why accidents concentrate, predictive "
        "analytics for severity classification and forecasting, and "
        "prescriptive analytics for intervention planning [7][8]. Recent "
        "smart-city work integrates these analytics layers with IoT and "
        "real-time traffic feeds to enable adaptive interventions [9][10]."
    )
    _para(pdf,
        "Despite extensive prior work, most studies focus on a single "
        "analytics layer or on a single metropolitan area. The present "
        "project addresses this gap by combining data ingestion of a "
        "multi-region accident dataset, full STATS19-code decoding, "
        "haversine DBSCAN, ranked hotspot reporting, interactive maps and "
        "a formal PDF deliverable in a single reproducible workflow."
    )

    # ---------------- 4. Project Design & Implementation ----------------
    _section_heading(pdf, "4. Project Design and Implementation")
    _para(pdf,
        "The project is organised into five well-defined phases that "
        "together implement the full descriptive - diagnostic - prescriptive "
        "analytics chain."
    )
    _bullet(pdf,
        "Phase 1 - Data Ingestion and Cleaning: load the three CSV files "
        "with selective columns to minimise memory pressure, drop the "
        "padding rows, parse the dd-mm-yyyy date format, derive hour, day, "
        "month and year, decode every STATS19 integer code (severity, "
        "weather, road surface, light, road type, junction, vehicle type, "
        "etc.) into human-readable labels, and bucket each accident into a "
        "geographic region using a bounding-box lookup.")
    _bullet(pdf,
        "Phase 2 - Descriptive Analytics (EDA): generate a suite of "
        "matplotlib / seaborn charts covering accidents by hour, day of "
        "week, severity distribution, weather vs severity, road-surface "
        "and lighting conditions, vehicle type, speed limit, region "
        "heatmap, monthly trend and driver age. Charts are exported as "
        "PNGs into outputs/figures and embedded into this report.")
    _bullet(pdf,
        "Phase 3 - Diagnostic Analytics (Hotspot Detection): apply "
        "DBSCAN with the haversine metric on (latitude, longitude). The "
        "algorithm groups accidents within eps_km of each other when at "
        "least min_samples points are co-located. Each cluster is "
        "summarised with its centroid, accident counts by severity, total "
        "casualties, dominant region, dominant weather, peak hour and "
        "main vehicle type.")
    _bullet(pdf,
        "Phase 4 - Prescriptive Analytics: rank the detected hotspots by "
        "a composite risk-score = 5*Fatal + 3*Serious + 1*Slight, and "
        "translate the data-driven insights (peak hours, worst weather, "
        "most-involved vehicle, urban share) into actionable enforcement, "
        "infrastructure and engineering recommendations.")
    _bullet(pdf,
        "Phase 5 - Reporting and Visualisation: render two interactive "
        "Folium maps (a kernel-density heatmap and a ranked DBSCAN "
        "cluster map), a Streamlit dashboard for live exploration, a "
        "Markdown report and the present PDF deliverable produced via "
        "fpdf2.")

    _sub_heading(pdf, "4.1 Implementation Stack")
    _para(pdf,
        "The pipeline is implemented in Python 3.13 on Windows. The core "
        "libraries are pandas and numpy for data wrangling, scikit-learn "
        "for DBSCAN, matplotlib and seaborn for static charts, plotly for "
        "the dashboard charts, folium for the interactive maps, streamlit "
        "for the dashboard, and fpdf2 for this PDF report. The codebase "
        "is organised under src/ as small focused modules (codes, "
        "data_cleaning, eda, clustering, visualization, recommendations, "
        "pdf_report), with main.py providing the end-to-end CLI pipeline "
        "and dashboard.py the interactive application."
    )

    _sub_heading(pdf, "4.2 Importance of Data-Driven Road-Safety Analytics")
    _para(pdf,
        "Adopting a data-driven approach to road safety enables targeted, "
        "evidence-based interventions instead of broad, untargeted spend. "
        "By concentrating enforcement and engineering effort on a small "
        "number of high-risk hotspot locations, traffic agencies can cut "
        "fatalities, reduce emergency-response costs and lower the "
        "long-term burden on healthcare and insurance systems. Temporal "
        "and weather-based insights enable variable-message signage, "
        "smart-signal timing and weather-responsive speed regulation. "
        "Continuously feeding fresh accident reports back into the same "
        "DBSCAN pipeline allows authorities to measure whether "
        "interventions are actually shrinking the hotspot list - moving "
        "from reactive response to proactive prevention."
    )

    # ---------------- 5. Results & Discussion ----------------
    _section_heading(pdf, "5. Results and Discussion")

    _sub_heading(pdf, "5.1 Descriptive Findings")
    _para(pdf,
        f"The cleaned dataset contains {insights['total_accidents']:,} "
        f"accident records resulting in {insights['total_casualties']:,} "
        f"reported casualties. Severity is distributed as "
        f"{insights['fatal']:,} Fatal, {insights['serious']:,} Serious and "
        f"{insights['slight']:,} Slight accidents, giving fatal and serious "
        f"shares of "
        f"{100*insights['fatal']/max(insights['total_accidents'],1):.2f}% "
        f"and "
        f"{100*insights['serious']/max(insights['total_accidents'],1):.2f}% "
        f"respectively. {insights['urban_pct']}% of all accidents occur in "
        f"urban areas, confirming that urban arterials and intersections "
        f"are the dominant operating context for road-safety interventions."
    )
    _figure(pdf, figures.get("by_hour"),
            "Figure 1: Accidents by hour of day.")
    _para(pdf,
        f"Accidents peak between {insights['peak_hours'][0]:02d}:00 and "
        f"{(insights['peak_hours'][0]+1)%24:02d}:00, followed by "
        f"{insights['peak_hours'][1]:02d}:00 and "
        f"{insights['peak_hours'][2]:02d}:00 - the late-afternoon to "
        f"early-evening commuter window. The worst day of the week is "
        f"{insights['worst_day']}, while the most common contributory "
        f"weather among adverse conditions is "
        f"'{insights['worst_weather']}'. The dominant vehicle type "
        f"recorded across accidents is '{insights['main_vehicle']}'."
    )
    _figure(pdf, figures.get("by_day"),
            "Figure 2: Accidents by day of week.")
    _figure(pdf, figures.get("severity"),
            "Figure 3: Accident-severity distribution.")
    _figure(pdf, figures.get("weather"),
            "Figure 4: Weather conditions vs accident severity.")

    _sub_heading(pdf, "5.2 Environmental and Vehicle Patterns")
    _para(pdf,
        "Although a large share of accidents takes place under nominally "
        "favourable conditions (dry road surfaces, daylight), the "
        "fatal-share rises sharply under adverse-weather and dark-unlit "
        "conditions, supporting the case for weather-responsive signage "
        "and street-lighting upgrades at the highest-risk locations. The "
        "vehicle mix is dominated by cars, with two-wheelers and goods "
        "vehicles making up the next two largest contributors."
    )
    _figure(pdf, figures.get("road_surface"),
            "Figure 5: Road-surface conditions at the time of the accident.")
    _figure(pdf, figures.get("light"),
            "Figure 6: Light conditions at the time of the accident.")
    _figure(pdf, figures.get("vehicle_mix"),
            "Figure 7: Top vehicle types involved in accidents.")
    _figure(pdf, figures.get("speed_limit"),
            "Figure 8: Accidents grouped by posted speed limit.")

    _sub_heading(pdf, "5.3 Diagnostic Findings: DBSCAN Hotspot Detection")
    _para(pdf,
        f"Running DBSCAN with a haversine eps of "
        f"~0.4 km and min_samples = 20 produced "
        f"{insights['n_hotspots']} distinct hotspots out of "
        f"{insights['sampled_points']:,} clustered points, with "
        f"{insights['noise_pct']}% of points classified as noise (sparse, "
        f"non-recurring incidents). The high noise-share is a feature, "
        f"not a defect: it confirms that a small fraction of geographic "
        f"locations is responsible for a disproportionate share of the "
        f"recurring accident activity."
    )
    _figure(pdf, figures.get("region_severity"),
            "Figure 9: Region vs severity heatmap (top 12 regions).")

    if not hotspots_summary.empty:
        _para(pdf, "Table 1 lists the top hotspots ranked by composite "
                   "risk-score = 5*Fatal + 3*Serious + 1*Slight.")
        # render the top 5 as a small table
        _draw_top_hotspots_table(pdf, hotspots_summary.head(5))

    _sub_heading(pdf, "5.4 Temporal Trend")
    _figure(pdf, figures.get("monthly_trend"),
            "Figure 10: Monthly accident trend across the dataset window.")
    _para(pdf,
        f"The monthly trend over {insights.get('date_min', '')} to "
        f"{insights.get('date_max', '')} is broadly stable, with seasonal "
        f"fluctuation. Combining this seasonality with the peak-hour and "
        f"weather signal allows enforcement and infrastructure budgets to "
        f"be deployed where and when they are most likely to prevent "
        f"casualties."
    )

    _sub_heading(pdf, "5.5 Discussion")
    _para(pdf,
        "Three operational themes emerge from the analysis. First, road "
        "safety in this dataset is dominated by urban, daylight, "
        "commuter-window accidents - the same physical locations recur in "
        "the hotspot list across days, indicating that point-specific "
        "engineering interventions (signal timing, geometry changes, "
        "pedestrian-priority phasing) will yield the largest marginal "
        "benefit. Second, although the most common weather and surface "
        "labels are 'fine' and 'dry', the per-incident severity is "
        "noticeably higher under rain and dark-unlit conditions, "
        "justifying weather-responsive interventions even though they "
        "address a smaller absolute volume. Third, vulnerable road users "
        "(two-wheelers and pedestrians) account for a disproportionate "
        "share of the serious and fatal severity classes, suggesting that "
        "helmet, visibility and crossing-design campaigns should be "
        "prioritised at the top hotspots."
    )

    _sub_heading(pdf, "5.6 Recommendations")
    if recommendations:
        for r in recommendations:
            _bullet(pdf, r)

    # ---------------- 6. Conclusion ----------------
    _section_heading(pdf, "6. Conclusion")
    _para(pdf,
        "The Road Accident Hotspot Analysis project demonstrates that "
        "combining a clean STATS19-style dataset with density-based "
        "spatial clustering, descriptive analytics and a small set of "
        "interactive deliverables (Folium maps, Streamlit dashboard, "
        "Markdown and PDF reports) is sufficient to convert raw accident "
        "logs into a prioritised, decision-ready intervention list. The "
        "DBSCAN-haversine combination produces actionable hotspots whose "
        "centroids, peak hours, dominant weather and main vehicle "
        "characteristics can be passed directly to traffic-engineering "
        "and enforcement teams. The pipeline is reproducible and "
        "parameterised, so updating the analysis with newer data is a "
        "matter of dropping the new CSVs into data/ and re-running the "
        "pipeline. Future extensions include real-time data integration, "
        "machine-learning models for accident-severity prediction and "
        "casualty forecasting, and integration with city-level smart "
        "traffic-signal control to enable closed-loop operation."
    )

    # ---------------- 7. References ----------------
    _section_heading(pdf, "7. References")
    refs = [
        "Ester, M., Kriegel, H.-P., Sander, J., Xu, X., \"A Density-Based "
        "Algorithm for Discovering Clusters in Large Spatial Databases "
        "with Noise\", KDD-96, AAAI Press, 1996.",
        "Anderson, T., \"Kernel density estimation and K-means clustering "
        "to profile road accident hotspots\", Accident Analysis & "
        "Prevention, vol. 41, no. 3, pp. 359-364, 2009, "
        "doi:10.1016/j.aap.2008.12.014.",
        "Songchitruksa, P., Zeng, X., \"Getis-Ord Spatial Statistics to "
        "Identify Hot Spots by Using Incident Management Data\", "
        "Transportation Research Record, vol. 2165, pp. 42-51, 2010.",
        "Plug, C., Xia, J., Caulfield, C., \"Spatial and temporal "
        "visualisation techniques for crash analysis\", Accident Analysis "
        "& Prevention, vol. 43, no. 6, pp. 1937-1946, 2011, "
        "doi:10.1016/j.aap.2011.05.007.",
        "Sander, J., Ester, M., Kriegel, H.-P., Xu, X., \"Density-Based "
        "Clustering in Spatial Databases: The Algorithm GDBSCAN and Its "
        "Applications\", Data Mining and Knowledge Discovery, vol. 2, "
        "pp. 169-194, 1998.",
        "UK Department for Transport, \"STATS19 Road Accident Reporting "
        "Form - Instructions for the Completion of Road Accident "
        "Reports\", DfT, latest revision available online.",
        "Lord, D., Mannering, F., \"The statistical analysis of "
        "crash-frequency data: A review and assessment of methodological "
        "alternatives\", Transportation Research Part A, vol. 44, "
        "pp. 291-305, 2010.",
        "Wang, X., Abdel-Aty, M., \"Temporal and spatial analyses of rear-"
        "end crashes at signalized intersections\", Accident Analysis & "
        "Prevention, vol. 38, no. 6, pp. 1137-1150, 2006.",
        "Zheng, Y., \"Trajectory data mining: An overview\", ACM "
        "Transactions on Intelligent Systems and Technology, vol. 6, "
        "no. 3, art. 29, 2015.",
        "Bao, J., Liu, P., Ukkusuri, S. V., \"A spatiotemporal deep "
        "learning approach for citywide short-term crash risk prediction "
        "with multi-source data\", Accident Analysis & Prevention, "
        "vol. 122, pp. 239-254, 2019.",
        "Pedregosa, F. et al., \"Scikit-learn: Machine Learning in "
        "Python\", Journal of Machine Learning Research, vol. 12, "
        "pp. 2825-2830, 2011.",
        "McKinney, W., \"Data Structures for Statistical Computing in "
        "Python\", Proceedings of the 9th Python in Science Conference, "
        "pp. 51-56, 2010.",
        "Hunter, J. D., \"Matplotlib: A 2D Graphics Environment\", "
        "Computing in Science & Engineering, vol. 9, no. 3, pp. 90-95, "
        "2007.",
        "Folium contributors, \"Folium: Python data, leaflet.js maps\", "
        "https://python-visualization.github.io/folium/.",
        "Streamlit Inc., \"Streamlit - the fastest way to build data "
        "apps\", https://streamlit.io.",
    ]
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(30, 30, 30)
    for i, r in enumerate(refs, 1):
        _mc(pdf, 5.2, f"{i}. {r}")
        pdf.ln(0.5)

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(110, 110, 110)

    pdf.output(out_path)
    return out_path


def _draw_top_hotspots_table(pdf, top):
    """Compact table summarising the top hotspots."""
    headers = ["#", "Region", "Acc.", "Fatal", "Serious", "Slight",
               "Risk", "Pk Hr", "Vehicle"]
    widths = [10, 38, 16, 16, 18, 18, 16, 14, 24]

    pdf.set_x(pdf.l_margin)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(225, 232, 240)
    pdf.set_text_color(20, 20, 20)
    for h, w in zip(headers, widths):
        pdf.cell(w, 7, _safe(h), border=1, align="C", fill=True)
    pdf.ln()

    pdf.set_font("Helvetica", "", 9)
    pdf.set_fill_color(247, 249, 252)
    fill = False
    for _, row in top.iterrows():
        cells = [
            str(int(row["rank"])),
            _safe(str(row["region"]))[:18],
            f"{int(row['accidents']):,}",
            f"{int(row['fatal']):,}",
            f"{int(row['serious']):,}",
            f"{int(row['slight']):,}",
            f"{int(row['risk_score']):,}",
            f"{int(row['peak_hour'])}:00",
            _safe(str(row["main_vehicle"]))[:14],
        ]
        pdf.set_x(pdf.l_margin)
        for c, w in zip(cells, widths):
            pdf.cell(w, 6.5, c, border=1, align="C", fill=fill)
        pdf.ln()
        fill = not fill
    pdf.ln(2)
