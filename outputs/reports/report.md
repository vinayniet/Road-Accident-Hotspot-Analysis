# Road Accident Hotspot Analysis - Report
_Generated: 2026-05-04T10:31:24_

## Headline Numbers

- Accidents analysed: **59,998**
- Casualties (reported): **79,243**
- Fatal: **646** | Serious: **7,377** | Slight: **51,975**
- DBSCAN hotspots: **149** (from 59,998 sampled points, noise 62.86%)

## Patterns

- Peak hours: [17, 16, 15]
- Worst day: Friday
- Worst weather: Rain
- Worst road surface: Dry
- Worst light condition: Daylight
- Most-involved vehicle: Car
- Top region: Other India
- Urban share: 81.5%

## Top 5 Hotspots

| # | Region | Accidents | Fatal | Serious | Slight | Risk | Peak Hr | Vehicle | Lat | Lon |
|---|--------|-----------|-------|---------|--------|------|---------|---------|-----|-----|
| 1 | Other India | 2600 | 32 | 346 | 2222 | 3420 | 15:00 | Car | 26.4588 | 80.3022 |
| 2 | Other India | 2600 | 0 | 276 | 2324 | 3152 | 17:00 | Car | 27.0973 | 93.6217 |
| 3 | South India | 2600 | 0 | 248 | 2352 | 3096 | 15:00 | Car | 8.8804 | 76.6552 |
| 4 | Other India | 2600 | 0 | 236 | 2364 | 3072 | 17:00 | Car | 26.7438 | 94.1989 |
| 5 | East India | 2600 | 0 | 218 | 2382 | 3036 | 17:00 | Car | 25.7778 | 87.4753 |

## Recommendations

- Step up patrolling and traffic enforcement during peak hours: 17:00-18:00, 16:00-17:00, 15:00-16:00.
- Roll out variable-message signs and lower speed limits when 'Rain' conditions are forecast.
- Most accidents are in urban areas - prioritise smart traffic signals and pedestrian-priority crossings at the top hotspots.
- Deploy automatic speed/red-light cameras at the top 5 DBSCAN hotspots.
- Feed live accident reports back into this DBSCAN pipeline weekly to track whether interventions actually shrink the hotspot list.