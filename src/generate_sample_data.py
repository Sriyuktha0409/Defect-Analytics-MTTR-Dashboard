"""Generate a SYNTHETIC bug-report CSV so the pipeline can be tested end to end.

This is NOT real data. For the resume project, replace it with a real public
bug-report dataset (see README) and run the same pipeline.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 6000
START, END = pd.Timestamp("2021-01-01"), pd.Timestamp("2024-12-31")

components = ["Core", "Networking", "UI", "Database", "Security", "Build", "Docs", "Performance"]
comp_w = [0.22, 0.14, 0.20, 0.10, 0.08, 0.10, 0.06, 0.10]
sev = ["Critical", "Major", "Normal", "Minor", "Trivial"]
sev_w = [0.05, 0.15, 0.55, 0.20, 0.05]
median_days = {"Critical": 3, "Major": 9, "Normal": 25, "Minor": 50, "Trivial": 70}

span = (END - START).days
created = START + pd.to_timedelta(rng.integers(0, span, N), unit="D") + pd.to_timedelta(rng.integers(0, 86400, N), unit="s")
severity = rng.choice(sev, N, p=sev_w)
component = rng.choice(components, N, p=comp_w)
priority = np.array([rng.choice(["P1", "P2", "P3", "P4", "P5"], p=p) for p in
                     [{"Critical": [.6, .3, .1, 0, 0], "Major": [.2, .5, .25, .05, 0],
                       "Normal": [.02, .15, .6, .2, .03], "Minor": [0, .05, .3, .5, .15],
                       "Trivial": [0, 0, .1, .4, .5]}[s] for s in severity]])

ttr = np.array([rng.lognormal(np.log(median_days[s]), 0.9) for s in severity])
resolved = created + pd.to_timedelta(ttr, unit="D")
snapshot = pd.Timestamp("2025-01-01")
open_prob = np.clip(0.04 + 0.5 * (created - START).days / span ** 1.0 * 0.5, 0, 0.5)
is_open = (rng.random(N) < open_prob) | (resolved > snapshot)

status = np.where(is_open, rng.choice(["NEW", "ASSIGNED", "UNCONFIRMED", "REOPENED"], N),
                  rng.choice(["RESOLVED", "VERIFIED", "CLOSED"], N, p=[.6, .25, .15]))
resolution = np.where(is_open, "", rng.choice(["FIXED", "WONTFIX", "DUPLICATE", "INVALID"], N, p=[.68, .08, .14, .10]))
resolved_str = pd.Series(resolved).dt.strftime("%Y-%m-%d %H:%M:%S").where(~is_open, "")

df = pd.DataFrame({
    "Issue_id": np.arange(100001, 100001 + N),
    "Title": [f"Sample defect in {c} module #{i}" for i, c in enumerate(component)],
    "Priority": priority, "Severity": severity, "Component": component,
    "Status": status, "Resolution": resolution,
    "Created_time": pd.Series(created).dt.strftime("%Y-%m-%d %H:%M:%S"),
    "Resolved_time": resolved_str,
})

# --- inject realistic dirt so the cleaning step has work to do ---
idx = rng.choice(N, 60, replace=False)
df.loc[idx[:20], "Severity"] = df.loc[idx[:20], "Severity"].str.lower()
df.loc[idx[20:40], "Severity"] = " " + df.loc[idx[20:40], "Severity"].str.upper() + " "
df.loc[idx[40:50], "Severity"] = ""
df.loc[idx[50:55], "Created_time"] = ""
swap = rng.choice(np.where(~is_open)[0], 15, replace=False)
df.loc[swap, ["Created_time", "Resolved_time"]] = df.loc[swap, ["Resolved_time", "Created_time"]].values
df = pd.concat([df, df.sample(40, random_state=1)], ignore_index=True)   # duplicate ids
df = df.sample(frac=1, random_state=7).reset_index(drop=True)
df.to_csv("data/sample_bug_reports.csv", index=False)
print(f"Wrote data/sample_bug_reports.csv with {len(df)} rows (synthetic)")
