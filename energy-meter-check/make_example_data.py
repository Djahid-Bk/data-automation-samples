"""Make example meter data and bills for a made-up building. No real customer data."""
import numpy as np, pandas as pd
rng = np.random.default_rng(7)
t = pd.date_range("2025-01-01", "2026-01-01", freq="15min", inclusive="left")
h = t.hour + t.minute / 60
work = np.clip(np.minimum(h - 6, 19 - h), 0, 2) / 2 * np.where(t.day_of_week < 5, 1, .35)
season = 1 + .35 * np.exp(-((t.day_of_year - 205) / 45) ** 2) + .12 * np.exp(-((t.day_of_year - 15) / 30) ** 2)
kwh = (9 + 34 * work) * season + rng.normal(0, .8, len(t))
clean = pd.DataFrame({"timestamp": t, "kwh": kwh.round(2)})
# monthly bills come from the true usage; two of them carry a planted mistake
b = clean.groupby(clean.timestamp.dt.to_period("M")).kwh.agg(["sum", "max"])
bills = pd.DataFrame({"start": b.index.start_time.date, "end": b.index.end_time.date,
                      "billed_kwh": b["sum"].round(0).astype(int), "billed_peak_kw": (b["max"] * 4).round(1)})
bills = bills.reset_index(drop=True)
bills.loc[4, "billed_kwh"] = int(bills.loc[4, "billed_kwh"] * 1.18)
bills.loc[9, "billed_peak_kw"] = round(bills.loc[9, "billed_peak_kw"] + 42, 1)
raw = clean.copy()
raw.loc[(t >= "2025-03-11 08:00") & (t < "2025-03-11 09:15"), "kwh"] = np.nan   # short gap
raw = raw[~((t >= "2025-06-14") & (t < "2025-06-16 12:00"))]                     # long gap
raw.loc[raw.timestamp == "2025-08-05 14:30", "kwh"] = 4120.0                     # meter spike
raw.loc[raw.timestamp == "2025-11-02 03:15", "kwh"] = -6.0                       # negative reading
raw = pd.concat([raw, raw[(raw.timestamp >= "2025-09-09 10:00") & (raw.timestamp < "2025-09-09 13:00")]])
raw.to_csv("meter_readings.csv", index=False)
bills.to_csv("utility_bills.csv", index=False)
print(len(raw), "readings and", len(bills), "bills saved")
