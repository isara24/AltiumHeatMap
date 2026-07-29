import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ---- LOAD CSV (skip metadata row) ----
df = pd.read_csv("AltiumLog.csv", skiprows=1)

# ---- CLEAN COLUMN NAMES ----
df.columns = df.columns.str.strip()

# ---- CONVERT TIME IN ----
df["Time In"] = pd.to_datetime(df["Time In"], errors='coerce')

# ---- CONVERT USAGE TIME TO MINUTES ----
def convert_to_minutes(t):
    if pd.isna(t):
        return 0
    
    t = str(t)
    hours = 0
    minutes = 0

    # Handle "1 Day 13m"
    if "Day" in t:
        parts = t.split("Day")
        hours += int(parts[0].strip()) * 24
        t = parts[1]

    if "h" in t:
        hours += int(t.split("h")[0].strip())
        t = t.split("h")[1]

    if "m" in t:
        minutes += int(t.replace("m", "").strip())

    return hours * 60 + minutes

df["Minutes"] = df["Usage Time"].apply(convert_to_minutes)

# ---- REMOVE DUPLICATES ----
df = df.drop_duplicates()

# ---- GROUP BY DAY ----
df["Date"] = df["Time In"].dt.date
daily = df.groupby("Date")["Minutes"].sum().reset_index()

# ---- CREATE FULL DATE RANGE (fills missing days) ----
daily["Date"] = pd.to_datetime(daily["Date"])
all_days = pd.date_range(start=daily["Date"].min(), end=daily["Date"].max())

full = pd.DataFrame({"Date": all_days})
full = full.merge(daily, on="Date", how="left")

# Fill missing with 0
full["Minutes"] = full["Minutes"].fillna(0)

# ---- CONVERT TO HOURS ----
full["Hours"] = full["Minutes"] / 60

# OPTIONAL: cap extreme values (prevents one day dominating color scale)
full["Hours"] = full["Hours"].clip(upper=10)

# ---- BUILD GITHUB-STYLE GRID ----
full["Week"] = full["Date"].dt.strftime("%U").astype(int)
full["Day"] = full["Date"].dt.weekday

pivot = full.pivot(index="Day", columns="Week", values="Hours")

# ---- PLOT ----
plt.figure(figsize=(18,5))
sns.heatmap(
    pivot,
    cmap="Greens",
    linewidths=0.3,
    linecolor='gray',
    square=True,
    cbar_kws={"label": "Hours"}
)

plt.title("Altium Usage Heatmap (Hours)")
plt.ylabel("")
plt.xlabel("")

plt.yticks(
    [0.5,1.5,2.5,3.5,4.5,5.5,6.5],
    ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
    rotation=0
)

plt.show()