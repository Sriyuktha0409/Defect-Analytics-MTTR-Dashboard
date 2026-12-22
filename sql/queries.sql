-- Each block starts with "-- name: <file name>"; run_sql.py exports each result to reports/kpis/<name>.csv

-- name: kpi_overview
SELECT COUNT(*)                                                          AS total_bugs,
       SUM(CASE WHEN is_closed = 0 THEN 1 ELSE 0 END)                    AS open_bugs,
       SUM(is_fixed)                                                     AS fixed_bugs,
       ROUND(AVG(CASE WHEN is_fixed = 1 THEN resolution_days END), 2)    AS mttr_days,
       ROUND(100.0 * SUM(CASE WHEN is_closed = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS closure_rate_pct,
       ROUND(100.0 * SUM(within_sla) / NULLIF(SUM(is_fixed), 0), 2)      AS sla_compliance_pct
FROM bugs;

-- name: monthly_inflow_backlog
WITH opened AS (
    SELECT opened_month AS month, COUNT(*) AS opened FROM bugs GROUP BY opened_month
), closed AS (
    SELECT resolved_month AS month, COUNT(*) AS resolved FROM bugs WHERE is_closed = 1 GROUP BY resolved_month
), months AS (
    SELECT month FROM opened UNION SELECT month FROM closed
)
SELECT m.month,
       COALESCE(o.opened, 0)   AS opened,
       COALESCE(c.resolved, 0) AS resolved,
       SUM(COALESCE(o.opened, 0) - COALESCE(c.resolved, 0)) OVER (ORDER BY m.month) AS backlog_end_of_month
FROM months m
LEFT JOIN opened o ON o.month = m.month
LEFT JOIN closed c ON c.month = m.month
ORDER BY m.month;

-- name: monthly_mttr
SELECT resolved_month AS month,
       COUNT(*)                        AS fixed_bugs,
       ROUND(AVG(resolution_days), 2)  AS mttr_days
FROM bugs
WHERE is_fixed = 1
GROUP BY resolved_month
ORDER BY resolved_month;

-- name: severity_distribution
SELECT severity,
       COUNT(*) AS bugs,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_total
FROM bugs
GROUP BY severity
ORDER BY bugs DESC;

-- name: mttr_by_severity
SELECT severity,
       COUNT(*)                                          AS fixed_bugs,
       ROUND(AVG(resolution_days), 2)                    AS mttr_days,
       MAX(sla_days)                                     AS sla_target_days,
       ROUND(100.0 * SUM(within_sla) / COUNT(*), 2)      AS sla_compliance_pct
FROM bugs
WHERE is_fixed = 1
GROUP BY severity
ORDER BY mttr_days;

-- name: backlog_ageing
SELECT CASE WHEN age_days <= 30  THEN '0-30 days'
            WHEN age_days <= 90  THEN '31-90 days'
            WHEN age_days <= 180 THEN '91-180 days'
            WHEN age_days <= 365 THEN '181-365 days'
            ELSE 'Over 365 days' END AS age_bucket,
       COUNT(*)                       AS open_bugs,
       ROUND(AVG(age_days), 1)        AS avg_age_days
FROM bugs
WHERE is_closed = 0
GROUP BY 1
ORDER BY MIN(age_days);

-- name: component_summary
SELECT component,
       COUNT(*)                                                         AS total_bugs,
       SUM(CASE WHEN is_closed = 0 THEN 1 ELSE 0 END)                   AS open_bugs,
       ROUND(AVG(CASE WHEN is_fixed = 1 THEN resolution_days END), 2)   AS mttr_days,
       SUM(CASE WHEN severity IN ('Critical', 'Major') THEN 1 ELSE 0 END) AS high_severity_bugs,
       ROUND(100.0 * SUM(CASE WHEN severity IN ('Critical', 'Major') THEN 1 ELSE 0 END) / COUNT(*), 2) AS high_severity_pct
FROM bugs
GROUP BY component
ORDER BY total_bugs DESC;
