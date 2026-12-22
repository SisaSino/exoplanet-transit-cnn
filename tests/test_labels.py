import pandas as pd
import pytest

from exoplanet_cnn.labels import build_label_table


def _raw() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "kepid": [1, 1, 2, 3, 4],
            "kepoi_name": ["K1.01", "K1.02", "K2.01", "K3.01", "K4.01"],
            "koi_disposition": [
                "CONFIRMED",
                "FALSE POSITIVE",
                "CANDIDATE",
                "NOT DISPOSITIONED",
                "CONFIRMED",
            ],
            "koi_period": [10.0, 3.0, 5.0, 7.0, -1.0],  # last one is invalid
            "koi_time0bk": [100.0, 101.0, 102.0, 103.0, 104.0],
            "koi_duration": [3.0, 2.0, 4.0, 5.0, 3.0],
        }
    )


def test_labels_are_mapped_correctly():
    out = build_label_table(_raw()).set_index("kepoi_name")
    assert out.loc["K1.01", "label"] == 1
    assert out.loc["K1.02", "label"] == 0
    assert pd.isna(out.loc["K2.01", "label"])  # candidate: unlabeled
    assert pd.isna(out.loc["K3.01", "label"])  # not dispositioned: unlabeled


def test_rows_without_usable_ephemeris_are_dropped():
    out = build_label_table(_raw())
    assert "K4.01" not in set(out["kepoi_name"])


def test_multi_koi_stars_are_counted():
    out = build_label_table(_raw()).set_index("kepoi_name")
    assert out.loc["K1.01", "n_kois_on_star"] == 2
    assert out.loc["K2.01", "n_kois_on_star"] == 1


def test_missing_required_column_raises():
    with pytest.raises(KeyError):
        build_label_table(_raw().drop(columns=["koi_period"]))
