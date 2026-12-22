"""Clean a raw bug-report CSV and derive the fields used by SQL and Power BI.

Usage:
    python src/clean_data.py --input data/raw_bug_reports.csv
Edit COLUMN_MAP below if your dataset uses different column names.
"""
import argparse
import json
from pathlib import Path

import pandas as pd

# raw column name -> standard name. Change the LEFT side to match your dataset.
COLUMN_MAP = {
    "Issue_id": "bug_id",
    "Title": "title",
    "Priority": "priority",
    "Severity": "severity",
    "Component": "component",
    "Status": "status",
    "Resolution": "resolution",
    "Created_time": "created_at",
    "Resolved_time": "resolved_at",
}
CLOSED_STATUSES = {"RESOLVED", "VERIFIED", "CLOSED"}
SEVERITY_MAP = {"CRITICAL": "Critical", "BLOCKER": "Critical", "MAJOR": "Major", "NORMAL": "Normal",
                "MINOR": "Minor", "TRIVIAL": "Trivial", "ENHANCEMENT": "Trivial"}
# Target days to fix per severity (a project assumption; document it in metric_definitions.md)
SLA_DAYS = {"Critical": 7, "Major": 14, "Normal": 30, "Minor": 60, "Trivial": 90, "Unspecified": 30}


def clean(raw: pd.DataFrame, snapshot: pd.Timestamp):
    report = {"rows_in": len(raw)}
    df = raw.rename(columns=COLUMN_MAP)[list(COLUMN_MAP.values())].copy()

    for col in ["title", "priority", "severity", "component", "status", "resolution"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["resolved_at"] = pd.to_datetime(df["resolved_at"], errors="coerce")

    n = len(df)
    df = df.drop_duplicates(subset="bug_id", keep="first")
    report["dropped_duplicate_ids"] = n - len(df)

    n = len(df)
    df = df[df["created_at"].notna()]
    report["dropped_missing_created_time"] = n - len(df)

    df["status"] = df["status"].str.upper()
    df["resolution"] = df["resolution"].str.upper()
    df["is_closed"] = df["status"].isin(CLOSED_STATUSES).astype(int)

    n = len(df)
    df = df[~((df["is_closed"] == 1) & df["resolved_at"].isna())]
    report["dropped_closed_without_resolved_time"] = n - len(df)

    n = len(df)
    df = df[~((df["is_closed"] == 1) & (df["resolved_at"] < df["created_at"]))]
    report["dropped_resolved_before_created"] = n - len(df)

    df.loc[df["is_closed"] == 0, "resolved_at"] = pd.NaT   # open bugs have no resolution time

    df["severity"] = df["severity"].str.upper().map(SEVERITY_MAP).fillna("Unspecified")
    df["component"] = df["component"].replace("", "Unknown")
    df["is_fixed"] = ((df["is_closed"] == 1) & (df["resolution"] == "FIXED")).astype(int)

    df["opened_date"] = df["created_at"].dt.date
    df["resolved_date"] = df["resolved_at"].dt.date
    df["opened_month"] = df["created_at"].dt.strftime("%Y-%m")
    df["resolved_month"] = df["resolved_at"].dt.strftime("%Y-%m")
    df["resolution_days"] = ((df["resolved_at"] - df["created_at"]).dt.total_seconds() / 86400).round(2)
    df["age_days"] = ((snapshot - df["created_at"]).dt.total_seconds() / 86400).round(0)
    df.loc[df["is_closed"] == 1, "age_days"] = pd.NA
    df["sla_days"] = df["severity"].map(SLA_DAYS)
    df["within_sla"] = ((df["resolution_days"] <= df["sla_days"]) & (df["is_fixed"] == 1)).astype(int)
    df.loc[df["is_fixed"] == 0, "within_sla"] = pd.NA

    report["rows_out"] = len(df)
    report["snapshot_date"] = str(snapshot.date())
    return df.sort_values("created_at").reset_index(drop=True), report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/sample_bug_reports.csv")
    ap.add_argument("--output", default="data/bugs_clean.csv")
    ap.add_argument("--snapshot-date", default=None, help="As-of date for ageing; default = latest date in data")
    a = ap.parse_args()

    raw = pd.read_csv(a.input)
    if a.snapshot_date:
        snap = pd.Timestamp(a.snapshot_date)
    else:
        snap = pd.to_datetime(pd.concat([raw[next(k for k, v in COLUMN_MAP.items() if v == "created_at")],
                                         raw[next(k for k, v in COLUMN_MAP.items() if v == "resolved_at")]]),
                              errors="coerce").max().normalize() + pd.Timedelta(days=1)
    df, report = clean(raw, snap)
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(a.output, index=False)
    Path("reports").mkdir(exist_ok=True)
    Path("reports/data_quality_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    print(f"Wrote {a.output}")


if __name__ == "__main__":
    main()
