"""Audit archived minute CO near the screened Oslo site-hours.

Usage: python check_oslo_minutes.py SENSEURCITY.zip RESULTS_DIR AUDIT.csv
"""
import concurrent.futures
import sys
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

raw_archive, result_dir, output = map(Path, sys.argv[1:])
output.parent.mkdir(parents=True, exist_ok=True)
hourly = pd.read_csv(result_dir / "data/hourly_assembled.csv", dtype={"device": str}, parse_dates=["hour"])
ref = "Ref.CO_ppm"
qual = hourly.loc[hourly["city"].eq("Oslo") & hourly[ref].gt(2) & hourly["reference_in_this_device_file"]]
jobs = []
for t, group in qual.groupby("hour"):
    ranked = group.sort_values([f"{ref}_minutes", "device"], ascending=[False, True])
    for dev in ranked["device"].head(2):
        jobs.append((t, dev))
def inspect(job):
    dev, dates = job
    with ZipFile(raw_archive) as z, z.open(f"dataset/Oslo_{dev}.csv") as source:
        frame = pd.read_csv(source, usecols=["date","Location.ID",ref], dtype={"date":"string", "Location.ID":"string"})
    frame = frame.loc[frame["Location.ID"].eq("OSL_REF_KVN")].copy()
    frame["minute"] = pd.to_datetime(frame["date"].str.replace(
        r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})T$",r"\1Z", regex=True),
        format="mixed",utc=True,errors="coerce").dt.floor("min")
    frame = frame.drop_duplicates("minute")
    rows=[]
    for hour in dates:
        rows.append(summary(hour, dev, frame))
    return rows
def summary(hour, dev, frame):
    minute = frame.set_index("minute")[ref].sort_index().reindex(pd.date_range(hour, periods=60, freq="min"))
    minute = minute.where(minute.ge(0))
    high = minute.ge(30)
    runs = high.groupby(high.ne(high.shift()).cumsum()).sum()
    neighbors = frame.loc[frame["minute"].between(hour-pd.Timedelta(hours=1), hour+pd.Timedelta(hours=2), inclusive="left")].copy()
    neighbors.loc[neighbors[ref].lt(0), ref] = pd.NA
    context = neighbors.groupby(neighbors["minute"].dt.floor("h"))[ref].mean()
    return dict(hour_utc=hour, device=dev, n_minutes=minute.count(), mean_ppm=minute.mean(),
                median_ppm=minute.median(), maximum_ppm=minute.max(), n_minutes_at_least_30_ppm=high.sum(),
                longest_consecutive_minutes_at_least_30_ppm=runs.max(),
                adjacent_hour_before_mean_ppm=context.get(hour-pd.Timedelta(hours=1)),
                adjacent_hour_after_mean_ppm=context.get(hour+pd.Timedelta(hours=1)))
by_device = {}
for hour, dev in jobs:
    by_device.setdefault(dev,[]).append(hour)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    rows = [row for result in pool.map(inspect, by_device.items()) for row in result]
table = pd.DataFrame(rows).sort_values(["hour_utc","device"])
table.to_csv(output,index=False,float_format="%.8g")
print(table.to_string(index=False))
