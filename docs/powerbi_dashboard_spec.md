# Power BI Dashboard Build Guide

Power BI Desktop (Windows) is needed to create the `.pbix`. Everything below is what to build.

## 1. Load data
Home > Get Data > Text/CSV > `data/bugs_clean.csv` (or connect to PostgreSQL, table `bugs`). In Power Query set types: `created_at`, `resolved_at` = Date/Time; `opened_date`, `resolved_date` = Date; numeric columns = Decimal/Whole Number. Name the table **bugs**.

## 2. Date table (Modeling > New table)
```DAX
Calendar = CALENDAR(DATE(YEAR(MIN(bugs[opened_date])),1,1), DATE(YEAR(MAX(bugs[opened_date])),12,31))
```
Add columns `Year = YEAR([Date])`, `Month = FORMAT([Date],"YYYY-MM")`, `MonthNo = MONTH([Date])`. Mark as date table. Relationships: `Calendar[Date]` -> `bugs[opened_date]` (active), `Calendar[Date]` -> `bugs[resolved_date]` (inactive).

## 3. Measures
```DAX
Total Bugs = COUNTROWS(bugs)
Open Bugs = CALCULATE(COUNTROWS(bugs), bugs[is_closed] = 0)
Resolved Bugs = CALCULATE(COUNTROWS(bugs), bugs[is_closed] = 1, USERELATIONSHIP(Calendar[Date], bugs[resolved_date]))
Fixed Bugs = CALCULATE(COUNTROWS(bugs), bugs[is_fixed] = 1)
Defect Inflow = COUNTROWS(bugs)
Closure Rate % = DIVIDE(CALCULATE(COUNTROWS(bugs), bugs[is_closed] = 1), [Total Bugs])
MTTR (Days) = CALCULATE(AVERAGE(bugs[resolution_days]), bugs[is_fixed] = 1)
Median TTR (Days) = CALCULATE(MEDIAN(bugs[resolution_days]), bugs[is_fixed] = 1)
Avg Open Age (Days) = CALCULATE(AVERAGE(bugs[age_days]), bugs[is_closed] = 0)
High Severity % = DIVIDE(CALCULATE(COUNTROWS(bugs), bugs[severity] IN {"Critical","Major"}), [Total Bugs])
SLA Compliance % = DIVIDE(CALCULATE(SUM(bugs[within_sla]), bugs[is_fixed] = 1), [Fixed Bugs])
Backlog (End of Month) =
VAR d = MAX('Calendar'[Date])
RETURN COUNTROWS(FILTER(ALLSELECTED(bugs),
    bugs[opened_date] <= d && (ISBLANK(bugs[resolved_date]) || bugs[resolved_date] > d)))
```
For MTTR by resolution month, use `CALCULATE([MTTR (Days)], USERELATIONSHIP(Calendar[Date], bugs[resolved_date]))`.

## 4. Report pages

**Page 1 - Executive Overview**
- Card row (top): Total Bugs, Open Bugs, MTTR (Days), Closure Rate %, SLA Compliance %.
- Line + clustered column: Defect Inflow vs Resolved Bugs by `Calendar[Month]`.
- Line chart: Backlog (End of Month) by month.
- Donut: bug count by `severity`.
- Slicers: Year, Component, Severity.

**Page 2 - Resolution Performance (MTTR)**
- Line chart: MTTR (Days) by month (resolved date).
- Bar chart: MTTR (Days) by `severity` with SLA target as a reference line.
- Clustered bar: SLA Compliance % by severity.
- Table: component, Fixed Bugs, MTTR (Days), Median TTR (Days).

**Page 3 - Backlog & Components**
- Column chart: open bugs by age bucket (0-30 ... 365+). Create the bucket as a calculated column in Power Query or import `reports/kpis/backlog_ageing.csv`.
- Bar chart: Open Bugs by `component`, sorted descending.
- Scatter: x = Total Bugs, y = MTTR (Days), size = High Severity %, one point per component.
- Table: top 10 oldest open bugs (`bug_id`, `component`, `severity`, `age_days`).

## 5. Formatting
Consistent palette (one colour for inflow, one for resolved, red for critical), titles on every visual stating the metric, units in axis titles ("days"), a text box on each page naming the data source and snapshot date. Use the Page 1 cards as a navigation bar with page-navigator buttons.

## 6. Validate before sharing
Totals on Page 1 must match `reports/kpis/kpi_overview.csv`; monthly inflow and MTTR should match `monthly_inflow_backlog.csv` and `monthly_mttr.csv`.
