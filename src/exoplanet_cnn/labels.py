"""Build the KOI label table used throughout the project."""

from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)

# Needed to fetch, fold and label a light curve.
# Missing => hard error.
REQUIRED_COLUMNS = [
    "kepid",  # Kepler Input Catalog star ID (we split on this)
    "kepoi_name",  # KOI name, e.g. K00010.01 (one row per candidate signal)
    "koi_disposition",  # CONFIRMED / FALSE POSITIVE / CANDIDATE / NOT DISPOSITIONED
    "koi_period",  # orbital period, days
    "koi_time0bk",  # first transit epoch, BKJD days
    "koi_duration",  # transit duration, hours
]
# Kept for error analysis ONLY.
OPTIONAL_COLUMNS = [
    "koi_depth",
    "koi_score",
    "koi_pdisposition",
    "koi_fpflag_nt",
    "koi_fpflag_ss",
    "koi_fpflag_co",
    "koi_fpflag_ec",
]

LABEL_MAP = {"CONFIRMED": 1, "FALSE POSITIVE": 0}

"""Download the full KOI cumulative table from the NASA Exoplanet Archive."""


def fetch_koi_cumulative() -> pd.DataFrame:

    from astroquery.ipac.nexsci.nasa_exoplanet_archive import NasaExoplanetArchive

    table = NasaExoplanetArchive.query_criteria(table="cumulative", select="*")
    return table.to_pandas()


"""
Turn the raw archive table into a clean label table.

One row per KOI. `label` is 1 (confirmed planet), 0 (false positive)
or <NA> (candidate / not dispositioned)
<NA> is not used for training.

"""


def build_label_table(raw: pd.DataFrame) -> pd.DataFrame:

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise KeyError(f"Archive table is missing expected columns: {missing}")

    keep = REQUIRED_COLUMNS + [c for c in OPTIONAL_COLUMNS if c in raw.columns]
    df = raw[keep].copy()
    df["kepid"] = df["kepid"].astype("int64")
    df["koi_disposition"] = df["koi_disposition"].astype(str).str.strip()
    logger.info("Rows in archive table: %d", len(df))

    df["label"] = df["koi_disposition"].map(LABEL_MAP).astype("Int64")

    # Without a valid period, epoch and duration we cannot fold the light curve.
    usable = (df["koi_period"] > 0) & df["koi_time0bk"].notna() & (df["koi_duration"] > 0)
    logger.info("Dropping %d rows with no usable transit ephemeris", int((~usable).sum()))
    df = df[usable]

    # Several KOIs can share a star: this is why we split by star, not by row.
    df["n_kois_on_star"] = df.groupby("kepid")["kepoi_name"].transform("count")
    return df.reset_index(drop=True)
