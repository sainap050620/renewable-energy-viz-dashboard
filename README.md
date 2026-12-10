# 🌬️☀️ German Energiewende: Renewable Feed-In & Curtailment Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://german-renewable-energy.streamlit.app/)  
**Live demo:** https://german-renewable-energy.streamlit.app/

An interactive **Streamlit** dashboard that makes renewable energy integration in the German grid easy to read for non-technical stakeholders: how much wind and solar is produced, how it compares to demand, and when and where feed-in has to be curtailed.

> The data is **real**: one year (2019) of hourly wind, solar and demand values for the four German TSO control areas (TenneT, 50Hertz, Amprion, TransnetBW), from the ENTSO-E Transparency Platform via [Open Power System Data](https://data.open-power-system-data.org/time_series/) (CC BY 4.0). Only curtailment is modelled, see below.

![Streamlit dashboard with KPI cards, monthly generation mix, renewable share by zone and curtailment profile](docs/dashboard.png)

## 📊 What the Dashboard Shows

| View | Question it answers |
|---|---|
| **KPI cards** | Total renewable generation, curtailed volume (and % lost), average renewable share, average residual load |
| **Monthly generation mix** | How do wind and solar complement each other over the seasons, compared to demand? |
| **Renewable share by TSO zone** | Which control areas run on the highest share of renewables? |
| **Hourly curtailment profile** | At which hours of the day does feed-in exceed grid capacity most often? |

A sidebar filter lets you compare any combination of TSO zones.

## 🧮 Where the Data Comes From

`src/pipeline.py` builds the hourly series per TSO zone from `data/raw/opsd_tso_2019.csv`, a committed extract of the OPSD time series (UTC timestamps, 8,760 hours per zone):

- **Solar, wind, demand**: measured values (actual generation and actual total load)
- **Total renewable, residual load, renewable share**: derived from those
- **Curtailment**: **modelled**. Actual curtailment is not in the OPSD data, so it is estimated as 40 % of the renewable feed-in above 115 % of the zone's demand
- Wind uses the zone's total where available; Amprion and TransnetBW have onshore wind only

Re-download the source with `python -m src.pipeline --refresh`.

## 📈 Power BI Version

[`Renewable_PowerBI/`](Renewable_PowerBI/) rebuilds the analysis as a Power BI Project (`.pbip`):

- **Data model:** hourly fact table with date and TSO zone dimensions
- **DAX:** 17 measures covering generation, curtailment, growth and zone ranking
- **Report:** Grid Overview, Curtailment, Zones and Growth, Data Quality

![Grid Overview page of the Power BI report](docs/powerbi/1-grid-overview.png)

Open `Renewable_Energy.pbip` in Power BI Desktop and click **Refresh**. See the
[Power BI guide](Renewable_PowerBI/README.md) for setup, expected figures and all report pages.
The committed CSVs in `data/processed/` can be rebuilt with `python -m src.export_powerbi`.

## 📚 Dataset

| | |
|---|---|
| **Name** | Open Power System Data "Time series" package: actual solar and wind generation and actual total load per German TSO control area, from the ENTSO-E Transparency Platform |
| **Source** | https://data.open-power-system-data.org/time_series/ |
| **Period and grain** | 1 Jan to 31 Dec 2019, hourly (UTC), TenneT, 50Hertz, Amprion, TransnetBW |
| **License** | CC BY 4.0 (credit ENTSO-E and Open Power System Data) |
| **In this repo** | `data/raw/opsd_tso_2019.csv` (the extract) and `data/processed/` (Power BI tables). Curtailment is the only modelled field. |

## 🚀 Quickstart

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

streamlit run app.py
```

On the first start the dataset is built from the committed extract into `data/renewable_energy_timeseries.parquet` (about 35,000 rows).

Or run the dashboard with Docker, then open http://localhost:8501:

```bash
docker build -t renewable-dashboard .
docker run --rm -p 8501:8501 renewable-dashboard
```

## 🧪 Tests

```bash
pip install pytest
python -m pytest tests/
```

GitHub Actions runs the tests on pushes and pull requests to `main`.

## 🛠️ Tech Stack

Python · Pandas · NumPy · Streamlit · Plotly · Parquet (PyArrow) · Power BI (DAX, Power Query) · Docker · pytest

## 📄 License

[MIT](LICENSE)
