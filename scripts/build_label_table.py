# Download the KOI cumulative table and write the label table.


import logging
from datetime import date
from pathlib import Path

from exoplanet_cnn.labels import build_label_table, fetch_koi_cumulative

OUT_PATH = Path("data/processed/koi_labels.csv")


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    table = build_label_table(fetch_koi_cumulative())

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT_PATH, index=False)

    labeled = table[table["label"].notna()]
    per_star = labeled.groupby("kepid")["label"].nunique()

    print(f"\nRetrieved: {date.today()}")
    print(f"Saved {len(table)} KOIs to {OUT_PATH}")
    print("\nDisposition counts (all rows):")
    print(table["koi_disposition"].value_counts().to_string())
    print(f"\nLabeled rows: {len(labeled)} across {labeled['kepid'].nunique()} stars")
    print(f"Positive fraction (confirmed / labeled): {labeled['label'].mean():.3f}")
    print(f"Stars with BOTH a confirmed and a false-positive KOI: {(per_star > 1).sum()}")
    print(f"Max KOIs on a single star: {int(table['n_kois_on_star'].max())}")


if __name__ == "__main__":
    main()
