"""Check 15-minute meter readings, compare them with utility bills and save one Excel report.

    python check_meter_data.py meter_readings.csv utility_bills.csv
"""
import sys
import pandas as pd
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Font, PatternFill

SHORT_GAP = 8          # fill gaps up to 2 hours; longer gaps are only reported
KWH_LIMIT, KW_LIMIT = 3, 3   # flag bills that differ by more than this many percent


def check(readings, bills):
    d = pd.read_csv(readings, parse_dates=["timestamp"])
    issues = []

    def note(kind, start, end, count, action):
        issues.append([kind, start, end, count, action])

    dup = d.duplicated("timestamp")
    if dup.any():
        x = d[dup].timestamp
        same = d[d.duplicated("timestamp", keep=False)].groupby("timestamp").kwh.nunique().max() <= 1
        note("Repeated readings", x.min(), x.max(), int(dup.sum()),
             "Kept one of each; the copies were identical" if same else "Kept the first; copies DIFFER, please check")
    s = d[~dup].set_index("timestamp").kwh.sort_index()
    s = s.reindex(pd.date_range(s.index.min().normalize(), s.index.max(), freq="15min"))

    for ts, v in s[s < 0].items():
        note("Negative reading", ts, ts, 1, f"Removed {v:g} kWh, then treated as a gap")
    typical = s[s >= 0].groupby([s[s >= 0].index.month, s[s >= 0].index.hour]).median()
    usual = pd.Series([typical.get((i.month, i.hour)) for i in s.index], s.index, dtype=float)
    spike = s > usual * 8
    for ts, v in s[spike].items():
        note("Impossible spike", ts, ts, 1, f"Removed {v:g} kWh, then treated as a gap")
    s = s.mask((s < 0) | spike)

    status = pd.Series("Measured", s.index)
    miss = s.isna()
    for _, g in s[miss].groupby((~miss).cumsum()[miss]):
        short = len(g) <= SHORT_GAP
        status[g.index] = "Estimated" if short else "Missing"
        note("Short gap" if short else "Long gap", g.index[0], g.index[-1], len(g),
             "Filled with a straight line" if short else "LEFT EMPTY. Ask the utility for these readings")
    filled = s.interpolate().where(status != "Missing")

    b = pd.read_csv(bills, parse_dates=["start", "end"])
    rows = []
    for r in b.itertuples():
        # Every reading the bill should have, including times before or after the meter data.
        m = filled.reindex(pd.date_range(r.start.normalize(), r.end.normalize() + pd.Timedelta(days=1), freq="15min", inclusive="left"))
        empty = int(m.isna().sum())
        if empty == len(m):
            rows.append([r.start.date(), r.end.date(), r.billed_kwh, None, None, r.billed_peak_kw, None, None,
                         f"Cannot confirm: {empty} readings missing"])
            continue
        kwh, kw = m.sum(), m.max() * 4
        dk, dp = (r.billed_kwh / kwh - 1) * 100, (r.billed_peak_kw / kw - 1) * 100
        if empty:
            result = f"Cannot confirm: {empty} readings missing"
        else:
            bad = [n for n, v, lim in (("usage", dk, KWH_LIMIT), ("peak", dp, KW_LIMIT)) if abs(v) > lim]
            result = "Check " + " and ".join(bad) if bad else "Matches"
        rows.append([r.start.date(), r.end.date(), r.billed_kwh, round(kwh), round(dk, 1),
                     r.billed_peak_kw, round(kw, 1), round(dp, 1), result])
    bill = pd.DataFrame(rows, columns=["Start", "End", "Billed kWh", "Meter kWh", "Usage difference %",
                                       "Billed peak kW", "Meter peak kW", "Peak difference %", "Result"])
    iss = pd.DataFrame(issues, columns=["Issue", "From", "To", "Readings", "What was done"]).sort_values("From")
    data = pd.DataFrame({"Time": s.index, "kWh": filled.round(3).values, "Average kW": (filled * 4).round(2).values, "Status": status.values})
    k = pd.DataFrame({"h": filled.index.strftime("%H:%M"), "wk": filled.index.day_of_week < 5, "kw": filled.values * 4})
    prof = k.pivot_table(index="h", columns="wk", values="kw").round(1).reindex(columns=[True, False])
    prof.columns = ["Weekday kW", "Weekend kW"]
    return bill, iss, data, prof.rename_axis("Time of day").reset_index()


def save(path, bill, iss, data, prof):
    with pd.ExcelWriter(path, engine="openpyxl", datetime_format="yyyy-mm-dd hh:mm") as w:
        for n, f in (("Bill check", bill), ("Issues found", iss), ("Typical day", prof), ("Clean readings", data)):
            f.to_excel(w, sheet_name=n, index=False)
        for ws in w.book:
            ws.freeze_panes = "A2"
            for c in ws[1]:
                c.font, c.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E5F")
            for i, col in enumerate(ws.iter_cols(max_row=40), 1):
                ws.column_dimensions[ws.cell(1, i).column_letter].width = min(52, max(len(str(c.value or "")) for c in col) + 3)
        ws = w.book["Bill check"]
        for row in ws.iter_rows(min_row=2):
            v = row[-1].value
            row[-1].fill = PatternFill("solid", fgColor="D9F0DD" if v == "Matches" else "FFE3B8")
        ws = w.book["Typical day"]
        ch = LineChart()
        ch.title, ch.height, ch.width = "Average power through the day (kW)", 9, 20
        ch.add_data(Reference(ws, min_col=2, max_col=3, min_row=1, max_row=len(prof) + 1), titles_from_data=True)
        ch.set_categories(Reference(ws, min_col=1, min_row=2, max_row=len(prof) + 1))
        ch.x_axis.delete = ch.y_axis.delete = False
        ch.x_axis.tickLblSkip = 8
        ws.add_chart(ch, "E2")


if __name__ == "__main__":
    a = sys.argv[1:] or ["meter_readings.csv", "utility_bills.csv"]
    out = check(*a[:2])
    save("meter_report.xlsx", *out)
    print(out[0].to_string(index=False), "\n\n", out[1].to_string(index=False), "\n\nSaved meter_report.xlsx")
