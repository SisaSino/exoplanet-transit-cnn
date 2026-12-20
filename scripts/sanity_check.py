"""Sanity check: download one kepler light curve and plot"""

from pathlib import Path

import lightkurve as lk
import matplotlib.pyplot as plt

# Kepler-10; KIC 11904151 with period days 0.837495
TARGET = "KIC 11904151"
PERIOD_DAYS = 0.837495
OUT_PATH = Path("reports/figures/sanity_check_kepler10.png")


def main() -> None:
    print(f"Searching MAST for {TARGET}.")

    # queater 3, long cadence -> a quater is roughly 90 days which keeps the download small and fast
    results = lk.search_lightcurve(
        TARGET, mission="Kepler", author="Kepler", cadence="long", quarter=3
    )
    print(results)

    lc = results[0].download().remove_nans()
    print(
        f"Downloaded {len(lc)} cadences, time span {lc.time.value.min():.1f} "
        f"to {lc.time.value.max():.1f} (BKJD days)"
    )

    # flatten then fold, processing pipeline im using, do detrend then fold on the period
    flat = lc.flatten(window_length=401)  # remove slow instrument trends
    folded = flat.fold(period=PERIOD_DAYS)

    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    lc.plot(ax=axes[0])
    axes[0].set_title(f"{TARGET}: raw light curve (Kepler Q3)")
    folded.scatter(ax=axes[1], s=2, alpha=0.3)
    folded.bin(time_bin_size=0.01).plot(ax=axes[1], color="red", lw=1.5)
    axes[1].set_title(f"Folded on {PERIOD_DAYS} d (red = binned)")
    fig.tight_layout()

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PATH, dpi=150)
    print(f"Saved figure to {OUT_PATH.resolve()}")

    try:
        print(f"lightkurve cache directory: {lk.config.get_cache_dir()}")
    except Exception:
        print("Could not query cache dir; check ~/.lightkurve/cache manually")


if __name__ == "__main__":
    main()
