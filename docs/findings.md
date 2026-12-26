# Delhi Air Intelligence — Findings

## Snapshot used

Latest complete Delhi snapshot checked on 26 December 2026 evening.

## Finding 1: Most of Delhi was Very Poor

Out of 57 valid AQI stations:

- Very Poor: 39 stations, 68.4%
- Poor: 16 stations, 28.1%
- Moderate: 2 stations, 3.5%

Interpretation: Poor air quality was not limited to a few hotspots. Most of Delhi was in the Very Poor category.

## Finding 2: PM2.5 was the main AQI driver

Out of 57 valid stations:

- PM2.5 dominant: 52 stations, average AQI 322
- PM10 dominant: 5 stations, average AQI 231

Interpretation: Fine particulate matter, PM2.5, was the main pollutant driving Delhi AQI in this snapshot.

## Finding 3: Weather correlation was weak in one snapshot

Correlation with AQI:

- Wind speed: -0.107
- Humidity: -0.040
- Temperature: -0.027
- PM2.5 sub-index vs humidity: -0.077

Interpretation: One snapshot does not show a strong weather-AQI relationship. This does not prove weather has no effect. A longer hourly time series is needed to study lagged weather effects properly.

## Finding 4: AQI was stable between 6 PM and 7 PM

Complete Delhi snapshots:

- 26 Dec 2026 6:00 PM: 57 valid stations, average AQI 313, highest 386
- 26 Dec 2026 7:00 PM: 57 valid stations, average AQI 314, highest 386

Interpretation: Delhi average AQI stayed almost unchanged in that hour.

## Data-quality note

Earlier snapshots had only 19 and 11 valid stations because the CPCB API request fetched all-India data with a 1,000-record limit. After adding the Delhi state filter, valid stations increased to 57 of 59. Earlier incomplete snapshots should not be directly compared with complete Delhi snapshots.
