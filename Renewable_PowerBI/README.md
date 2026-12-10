# German Renewable Feed-In: Power BI version

A Power BI rebuild of the Streamlit dashboard in this repo, on a star schema
(`fact_generation` + `dim_date`, `dim_zone`) exported by `python -m src.export_powerbi`.
The data is **real** (hourly ENTSO-E values for 2019 via Open Power System Data); only curtailment is modelled.

| Layer | What it contains |
|---|---|
| **Power Query (M)** | One reusable `GetCsv` function, a `DataBaseUrl` parameter, typed columns and a `dq_checks` query |
| **Data model** | Two one-to-many relationships and a marked date table (`dim_date[full_date]`) |
| **DAX** | 17 measures: generation and curtailment, average power, month-over-month, zone share and ranking |
| **Report** | Grid Overview, Curtailment, Zones and Growth, Data Quality |

## Open it

1. Use a current version of Power BI Desktop (tested with 2.160, November 2026, with no preview
   settings changed). An older version may need the Power BI Project (.pbip), TMDL and PBIR preview
   features switched on under File, Options and settings, Options, Preview features.
2. Open `Renewable_Energy.pbip`.
3. A PBIP stores no data, so click **Refresh**. When asked how to connect to
   `raw.githubusercontent.com`, choose **Anonymous**. The default address reads the files on the `main` branch.
   If Power BI then asks for **privacy levels**, choose **Public** (the data is public)
   and click **Save**.
4. To load local files instead: Home, Transform data, Manage parameters, set `DataBaseUrl`
   to the full path of `data\\processed` in your clone.
5. Save as `.pbix` (File, Save as) if you want a single file to share or publish.

If the project will not open, use `fallback/`: create a blank report, paste each query from
`PowerQuery_queries.m` (create `DataBaseUrl` as a text parameter first), set the relationships and
mark `dim_date` as a date table,
then paste the measures from `DAX_measures.dax`.

## Expected figures (no filters)

Renewable generation **165,716 GWh**, curtailed **509 GWh** (loss **0.31%**), average renewable share
**32.9%**, average residual load **9,363 MW**, zone-hours with curtailment **811**.

| TSO zone | Generation GWh | Share of generation | Curtailed GWh | Loss % | Avg renewable share |
|---|---|---|---|---|---|
| TenneT | 76,768 | 46.3% | 60 | 0.08% | 50.8% |
| 50Hertz | 50,407 | 30.4% | 449 | 0.89% | 50.6% |
| Amprion | 29,841 | 18.0% | 0 | 0.00% | 16.0% |
| TransnetBW | 8,700 | 5.2% | 0 | 0.00% | 14.2% |

Curtailment peaks at hour **12** (average **28 MW** per zone-hour). Month-over-month growth is blank for
January 2019 and **-16.0%** for February. All seven data-quality checks should show PASS.

> These figures come from the real 2019 data and were computed with pandas. The Verification
> section and screenshots below predate the switch from synthetic data and have not been re-run
> in Power BI Desktop.

## Verification

Tested in Power BI Desktop 2.160 on Windows: the project opens, refreshes from GitHub, all 17
measures evaluate without errors, every data-quality check passes, and the figures queried from the loaded
model match an independent calculation in pandas. The screenshots below come from that run.

`tests/test_powerbi.py` checks the files' consistency on every CI run; it does not start Power BI.

## Screenshots

**Grid Overview**

![Grid Overview page in Power BI Desktop](../docs/powerbi/1-grid-overview.png)

**Curtailment**

![Curtailment page in Power BI Desktop](../docs/powerbi/2-curtailment.png)

**Zones and Growth**

![Zones and Growth page in Power BI Desktop](../docs/powerbi/3-zones-and-growth.png)

**Data Quality**

![Data Quality page in Power BI Desktop](../docs/powerbi/4-data-quality.png)
