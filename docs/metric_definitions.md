# Metric Definitions & Methodology

Snapshot date: the day after the latest timestamp in the data (override with `--snapshot-date`). All ageing is measured to this date.

| Metric | Definition | Notes |
|---|---|---|
| Total Bugs | Count of unique bug IDs after cleaning | Duplicate IDs removed |
| Open Bugs | Status not in RESOLVED / VERIFIED / CLOSED | |
| Defect Inflow | Bugs opened in a period (by `created_at`) | Monthly grain |
| Resolved Bugs | Bugs with a closed status and a resolved time | Monthly grain by `resolved_at` |
| Backlog (end of month) | Cumulative opened minus cumulative resolved | Dataset starts at zero backlog, so early months read low |
| Fixed Bugs | Closed with resolution = FIXED | Excludes DUPLICATE, INVALID, WONTFIX |
| **MTTR (days)** | Average of (`resolved_at` - `created_at`) in days, **fixed bugs only** | Duplicates and invalid reports would distort repair time |
| Median TTR | Median of the same population | Less sensitive to long-tail bugs than MTTR |
| Closure Rate % | Closed bugs / total bugs | |
| Open Bug Age | Snapshot date - `created_at`, open bugs only | Bucketed: 0-30, 31-90, 91-180, 181-365, 365+ days |
| High-Severity Share | (Critical + Major) / total bugs | |
| SLA Compliance % | Fixed bugs resolved within the target days for their severity / fixed bugs | Targets below are project assumptions |

## SLA targets (assumed)
Critical 7 days, Major 14, Normal 30, Minor 60, Trivial 90, Unspecified 30. Change `SLA_DAYS` in `src/clean_data.py` to match any real policy.

## Data-cleaning rules (applied in `src/clean_data.py`)
1. Rename columns to the standard schema using `COLUMN_MAP`.
2. Trim whitespace and normalise case for text fields; map severity to Critical / Major / Normal / Minor / Trivial, anything else to `Unspecified`.
3. Parse timestamps; unparseable values become null.
4. Drop duplicate bug IDs (keep first).
5. Drop rows with no created time.
6. Drop closed bugs with no resolved time, and bugs resolved before they were created.
7. Clear resolved time on open bugs.
8. Row counts removed by each rule are written to `reports/data_quality_report.json`.

## Limitations
- Severity and priority are as reported by the source project; their meaning can differ between projects.
- Bugs reopened after resolution are measured by their latest status only.
- MTTR is calendar days, not working days.
