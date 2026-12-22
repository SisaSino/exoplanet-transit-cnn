# Data notes

## Label table (Kepler KOI cumulative)

- **Source:** NASA Exoplanet Archive, table `cumulative`. Retrieved 2026-12-22, 9,564 rows.
  The archive can change, so numbers may differ if regenerated later.
- **Regenerate:** `python scripts/build_label_table.py` writes `data/processed/koi_labels.csv`
  (git-ignored).
- **Label mapping:** CONFIRMED = 1, FALSE POSITIVE = 0. CANDIDATE rows are kept in the table
  but unlabeled (no ground truth), so they are excluded from training and evaluation.
- **Rows dropped for missing ephemeris:** 0.

### Counts

| Disposition | Rows |
|---|---|
| FALSE POSITIVE | 4,839 |
| CONFIRMED | 2,748 |
| CANDIDATE (unlabeled) | 1,977 |

- Labeled: 7,587 KOIs on 6,641 stars. Positive fraction: 36.2%.
- Max KOIs on one star: 7. Stars with both a confirmed and a false-positive KOI: 47.

### Decisions

1. **Split by star, not by KOI.** Several KOIs share a star, so row-level splits would leak.
2. **Natural prevalence everywhere.** The imbalance is moderate (about 1:1.8), so training uses
   a class-weighted loss and test sets are not resampled.
3. **Prevalence-adjusted precision.** Because real surveys have lower prevalence, results also
   report precision recomputed at lower prevalence from TPR and FPR.
4. **Vetting-derived columns are not inputs.** `koi_score`, `koi_pdisposition` and the
   `koi_fpflag_*` columns come from the vetting process, so they are kept for error analysis only.
