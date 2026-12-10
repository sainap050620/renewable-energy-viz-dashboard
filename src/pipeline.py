"""Real German TSO-level renewable generation and demand data (2019, hourly).

Source: ENTSO-E Transparency Platform actual generation (solar, wind) and actual total load
per control area, as republished by Open Power System Data (OPSD) time series, CC BY 4.0.
https://data.open-power-system-data.org/time_series/

`fetch_raw()` downloads the OPSD file once and stores the 2019 extract in
`data/raw/opsd_tso_2019.csv` (committed, so the app and tests need no network).
`build_renewable_dataset()` turns that extract into the dashboard table.

Timestamps are UTC, so the year has exactly 8,760 hourly rows per zone.
"""
import io
import os
from pathlib import Path

import numpy as np
import pandas as pd

OPSD_URL = "https://data.open-power-system-data.org/time_series/latest/time_series_60min_singleindex.csv"
RAW_PATH = Path(__file__).resolve().parent.parent / "data" / "raw" / "opsd_tso_2019.csv"
YEAR = "2019"

# zone -> (load column, solar column, wind columns that add up to total wind)
_PREFIX = {"TenneT": "DE_tennet", "50Hertz": "DE_50hertz", "Amprion": "DE_amprion", "TransnetBW": "DE_transnetbw"}
_WIND = {  # use the aggregate column where OPSD has one, else onshore (Amprion/TransnetBW have no offshore)
    "TenneT": "wind_generation_actual", "50Hertz": "wind_generation_actual",
    "Amprion": "wind_onshore_generation_actual", "TransnetBW": "wind_onshore_generation_actual",
}
CURTAILMENT_THRESHOLD = 1.15  # modelled, see build_renewable_dataset
CURTAILMENT_SHARE = 0.4


def _columns(zone: str) -> dict[str, str]:
    p = _PREFIX[zone]
    return {
        "grid_demand_mw": f"{p}_load_actual_entsoe_transparency",
        "solar_mw": f"{p}_solar_generation_actual",
        "wind_mw": f"{p}_{_WIND[zone]}",
    }


def fetch_raw() -> Path:
    """Download the OPSD time series and keep only the 2019 columns this project uses."""
    import requests

    resp = requests.get(OPSD_URL, timeout=600)
    resp.raise_for_status()
    wanted = ["utc_timestamp"] + [c for z in _PREFIX for c in _columns(z).values()]
    df = pd.read_csv(io.BytesIO(resp.content), usecols=wanted, parse_dates=["utc_timestamp"], index_col="utc_timestamp")
    df = df.loc[YEAR]
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_PATH)
    print(f"Saved {len(df)} rows -> {RAW_PATH}")
    return RAW_PATH


def build_renewable_dataset(save: bool = True) -> pd.DataFrame:
    """Build the hourly per-zone table from the committed OPSD extract.

    Measured (real): solar_mw, wind_mw, grid_demand_mw.
    Derived: total_renewable_mw, residual_load_mw, renewable_share_pct.
    Modelled: curtailment_mw. Actual curtailment (Einspeisemanagement) is not in the OPSD
    series, so it is estimated as 40 % of renewable feed-in above 115 % of the zone's demand.
    """
    if not RAW_PATH.exists():
        fetch_raw()
    raw = pd.read_csv(RAW_PATH, parse_dates=["utc_timestamp"], index_col="utc_timestamp")
    timestamps = raw.index.tz_localize(None) if raw.index.tz is None else raw.index.tz_convert(None)

    frames = []
    for zone in _PREFIX:
        cols = _columns(zone)
        solar = raw[cols["solar_mw"]].to_numpy().clip(min=0)
        wind = raw[cols["wind_mw"]].to_numpy().clip(min=0)
        demand = raw[cols["grid_demand_mw"]].to_numpy()
        total = solar + wind
        curtail = np.where(total > demand * CURTAILMENT_THRESHOLD,
                           (total - demand * CURTAILMENT_THRESHOLD) * CURTAILMENT_SHARE, 0)
        frames.append(pd.DataFrame({
            "timestamp": timestamps,
            "tso_zone": zone,
            "solar_mw": solar.round(1),
            "wind_mw": wind.round(1),
            "total_renewable_mw": total.round(1),
            "grid_demand_mw": demand.round(1),
            "curtailment_mw": curtail.round(1),
            "residual_load_mw": np.maximum(0, demand - (total - curtail)).round(1),
            "renewable_share_pct": np.minimum(100.0, total / demand * 100).round(2),
        }))
    full_df = pd.concat(frames, ignore_index=True)
    if save:
        os.makedirs("data", exist_ok=True)
        full_df.to_parquet("data/renewable_energy_timeseries.parquet", index=False)
        print("Dataset built successfully: data/renewable_energy_timeseries.parquet")
    return full_df


if __name__ == "__main__":
    if "--refresh" in os.sys.argv:
        fetch_raw()
    build_renewable_dataset()
