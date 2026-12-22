# Defect Analytics & MTTR Dashboard

A Python, SQL, and Power BI project that turns raw open-source bug-report data into quality metrics a team can act on: defect inflow, severity mix, backlog ageing, SLA compliance, and Mean Time to Resolution (MTTR).

**Tools:** Python (pandas) · SQL (PostgreSQL-compatible) · Power BI

---

## Dataset

- **Source:** <DATASET NAME> (<LINK TO DATASET>)
- **Size:** <ROW COUNT> bug reports, <START YEAR> to <END YEAR>
- **Key fields:** bug ID, component, severity, priority, status, resolution, created time, resolved time

Raw data is not included in this repository. Download it from the link above and save it as `data/raw_bug_reports.csv`.

---

## Dashboard

![Executive Overview](screenshots/overview.png)
![Resolution Performance](screenshots/mttr.png)
![Backlog and Components](screenshots/backlog.png)

| Page | What it shows |
|---|---|
| Executive Overview | Total bugs, open bugs, MTTR, closure rate, SLA compliance; monthly inflow vs resolved; backlog trend; severity mix |
| Resolution Performance | MTTR trend, MTTR and SLA compliance by severity, median time to resolve by component |
| Backlog & Components | Open bugs by age bucket, open bugs by component, oldest open bugs |

---

## How it works

```
Raw bug CSV → clean_data.py → bugs_clean.csv → SQL queries → KPI tables → Power BI dashboard
```

1. **Clean** (`src/clean_data.py`): standardises column names and text, normalises severity, parses dates, removes duplicate IDs and invalid records, and derives resolution days, open-bug age, and SLA flags. It writes a data-quality report showing what was removed.
2. **Aggregate** (`sql/`): SQL queries calculate the KPIs and `src/run_sql.py` exports each result to `reports/kpis/`.
3. **Visualise** (Power BI): the dashboard is built on the cleaned data using the DAX measures in `docs/powerbi_dashboard_spec.md`.

---

## Key metrics

| Metric | Definition |
|---|---|
| Defect inflow | Bugs opened per month |
| Backlog | Cumulative opened minus cumulative resolved |
| MTTR | Average days from created to resolved, for bugs resolved as FIXED |
| Backlog ageing | Open bugs grouped by age: 0-30, 31-90, 91-180, 181-365, 365+ days |
| SLA compliance | Share of fixed bugs resolved within the target days for their severity |
| High-severity share | Critical and Major bugs as a share of all bugs |

Full definitions, cleaning rules, and assumptions are in [`docs/metric_definitions.md`](docs/metric_definitions.md).

---

## Key findings

- <FINDING 1, e.g. which component has the most open bugs>
- <FINDING 2, e.g. how MTTR changed over time>
- <FINDING 3, e.g. which severity misses its SLA most often>

---

## Project structure

```
defect-analytics-dashboard/
├── data/                  # raw and cleaned data
├── docs/
│   ├── metric_definitions.md
│   └── powerbi_dashboard_spec.md
├── reports/
│   ├── data_quality_report.json
│   └── kpis/              # KPI tables exported by the SQL step
├── screenshots/           # dashboard images
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── src/
│   ├── clean_data.py
│   ├── run_sql.py
│   └── generate_sample_data.py
└── requirements.txt
```

---

## Run it

**Requirements:** Python 3.9+ and Power BI Desktop (Windows) for the dashboard.

```bash
git clone https://github.com/Sriyuktha0409/defect-analytics-dashboard.git
cd defect-analytics-dashboard
pip install -r requirements.txt

# 1. Put your dataset at data/raw_bug_reports.csv
#    If its column names differ, edit COLUMN_MAP and CLOSED_STATUSES in src/clean_data.py

# 2. Clean the data
python src/clean_data.py --input data/raw_bug_reports.csv

# 3. Calculate KPIs with SQL (uses SQLite by default)
python src/run_sql.py
```

Then open Power BI Desktop and follow [`docs/powerbi_dashboard_spec.md`](docs/powerbi_dashboard_spec.md).

### Using PostgreSQL

```bash
psql -d your_database -f sql/schema.sql
psql -d your_database -c "\copy bugs FROM 'data/bugs_clean.csv' WITH (FORMAT csv, HEADER true, NULL '')"
psql -d your_database -f sql/queries.sql
```

Power BI can connect directly to the `bugs` table.

### Testing without a dataset

`src/generate_sample_data.py` creates a **synthetic** bug-report file for testing the pipeline. Its numbers are not real findings.

```bash
python src/generate_sample_data.py
python src/clean_data.py
python src/run_sql.py
```

---

## Assumptions and limitations

- SLA targets are assumed (Critical 7 days, Major 14, Normal 30, Minor 60, Trivial 90); change `SLA_DAYS` in `src/clean_data.py` to match any real policy.
- MTTR covers fixed bugs only, because duplicate and invalid reports close quickly and would understate repair time.
- Times are calendar days, not working days.
- Severity labels are set by each project and may not mean the same thing across projects.
- Bugs that were reopened are measured by their latest status.

---

## Author

**Konisa Sai Sriyuktha**: M.Tech CSE, IIT Bhubaneswar
[LinkedIn](https://www.linkedin.com/in/konisa-sai-sriyuktha-580b91243/) · [GitHub](https://github.com/Sriyuktha0409)
