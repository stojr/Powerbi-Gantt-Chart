###############################################################################
# Power BI Python Visual – Gantt Chart
# ─────────────────────────────────────
# Paste this script into the Power BI Python script editor.
#
# Required fields dragged into the "Values" well:
#   TaskName, StartDate, EndDate
#
# Optional fields (drag if available):
#   PercentComplete, Category, Resource, Status, SortOrder, ParentTask
#
# The Power BI runtime provides a pandas DataFrame called `dataset`
# containing exactly the columns you placed in the Values well.
###############################################################################

import matplotlib
matplotlib.use("Agg")                       # Power BI requires non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ── 1. COPY & CLEAN THE DATAFRAME ──────────────────────────────────────────

df = dataset.copy()

# --- Required columns check ---
required = ["TaskName", "StartDate", "EndDate"]
for col in required:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# --- Date coercion ---
df["StartDate"] = pd.to_datetime(df["StartDate"], errors="coerce")
df["EndDate"]   = pd.to_datetime(df["EndDate"],   errors="coerce")

# Drop rows where both dates are missing
df = df.dropna(subset=["StartDate", "EndDate"], how="all")

# If EndDate is missing, default to StartDate + 1 day
df["EndDate"] = df["EndDate"].fillna(df["StartDate"] + timedelta(days=1))
# If StartDate is missing, default to EndDate (zero-length milestone)
df["StartDate"] = df["StartDate"].fillna(df["EndDate"])

# Fix negative durations (swap dates)
mask = df["EndDate"] < df["StartDate"]
df.loc[mask, ["StartDate", "EndDate"]] = df.loc[mask, ["EndDate", "StartDate"]].values

# Duration in days (for bar width)
df["Duration"] = (df["EndDate"] - df["StartDate"]).dt.total_seconds() / 86400

# --- Optional: PercentComplete ---
has_pct = "PercentComplete" in df.columns
if has_pct:
    df["PercentComplete"] = pd.to_numeric(df["PercentComplete"], errors="coerce").fillna(0)
    # Normalise to 0-1 range
    if df["PercentComplete"].max() > 1:
        df["PercentComplete"] = df["PercentComplete"] / 100.0
    df["PercentComplete"] = df["PercentComplete"].clip(0, 1)

# --- Optional: SortOrder ---
if "SortOrder" in df.columns:
    df["SortOrder"] = pd.to_numeric(df["SortOrder"], errors="coerce").fillna(9999)
    df = df.sort_values("SortOrder", ascending=True)
else:
    # Default sort: by StartDate then TaskName
    df = df.sort_values(["StartDate", "TaskName"], ascending=[True, True])

df = df.reset_index(drop=True)

# --- Optional: Category / legend column ---
# Precedence: Category > Status > Resource
legend_col = None
for candidate in ["Category", "Status", "Resource"]:
    if candidate in df.columns:
        legend_col = candidate
        break

# --- Optional: ParentTask (indent child tasks) ---
has_parent = "ParentTask" in df.columns

# ── 2. COLOUR MAP ──────────────────────────────────────────────────────────

# Use tab10 for up to 10 categories, tab20 for more
if legend_col:
    categories = df[legend_col].fillna("(Unassigned)").astype(str)
    df["_legend"] = categories
    unique_cats = categories.unique()
    n = len(unique_cats)
    cmap = plt.cm.tab10 if n <= 10 else plt.cm.tab20
    color_map = {cat: cmap(i / max(n - 1, 1)) for i, cat in enumerate(unique_cats)}
    bar_colors = [color_map[c] for c in categories]
else:
    bar_colors = ["#4472C4"] * len(df)
    df["_legend"] = "Task"

# ── 3. PLOT ─────────────────────────────────────────────────────────────────

n_tasks = len(df)
bar_height = 0.6

# Dynamic figure height: ~0.45 inches per task, minimum 4 inches
fig_h = max(4, n_tasks * 0.45 + 1.5)
fig, ax = plt.subplots(figsize=(12, fig_h))

y_positions = range(n_tasks)

for i, (_, row) in enumerate(df.iterrows()):
    start = mdates.date2num(row["StartDate"])
    dur   = row["Duration"]

    # Indent child tasks
    label = str(row["TaskName"])
    if has_parent and pd.notna(row.get("ParentTask")) and str(row.get("ParentTask")).strip():
        label = "    " + label   # visual indent

    # Main bar
    ax.barh(
        y=i,
        width=dur,
        left=start,
        height=bar_height,
        color=bar_colors[i],
        edgecolor="white",
        linewidth=0.5,
        alpha=0.85,
        zorder=2,
    )

    # Progress overlay
    if has_pct and row["PercentComplete"] > 0:
        ax.barh(
            y=i,
            width=dur * row["PercentComplete"],
            left=start,
            height=bar_height,
            color=bar_colors[i],
            edgecolor="none",
            alpha=1.0,
            zorder=3,
        )
        # Percent label inside bar (if bar is wide enough)
        if dur > 0:
            pct_text = f"{row['PercentComplete']:.0%}"
            ax.text(
                start + dur * row["PercentComplete"] / 2,
                i,
                pct_text,
                va="center", ha="center",
                fontsize=7, color="white", fontweight="bold",
                zorder=4,
            )

# ── 4. TODAY LINE ───────────────────────────────────────────────────────────

today = mdates.date2num(datetime.now())
ax.axvline(x=today, color="#E74C3C", linewidth=1.5, linestyle="--", zorder=5, label="Today")
ax.text(
    today, n_tasks - 0.3, " Today",
    fontsize=8, color="#E74C3C", fontweight="bold",
    va="bottom", ha="left", zorder=5,
)

# ── 5. AXIS FORMATTING ─────────────────────────────────────────────────────

# Y-axis: task names
task_labels = df["TaskName"].astype(str).tolist()
if has_parent:
    for idx, (_, row) in enumerate(df.iterrows()):
        if pd.notna(row.get("ParentTask")) and str(row.get("ParentTask")).strip():
            task_labels[idx] = "  \u2514 " + task_labels[idx]

# Truncate long labels
max_label_len = 40
task_labels = [lbl[:max_label_len] + "…" if len(lbl) > max_label_len else lbl for lbl in task_labels]

ax.set_yticks(list(y_positions))
ax.set_yticklabels(task_labels, fontsize=8)
ax.invert_yaxis()                           # first task at top

# X-axis: dates
date_range = (df["EndDate"].max() - df["StartDate"].min()).days
if date_range <= 30:
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=1))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
elif date_range <= 90:
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
elif date_range <= 365:
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
else:
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))

plt.xticks(rotation=45, ha="right", fontsize=8)

# Add a small margin to both sides of the date range
x_min = mdates.date2num(df["StartDate"].min()) - max(1, date_range * 0.02)
x_max = mdates.date2num(df["EndDate"].max())   + max(1, date_range * 0.05)
ax.set_xlim(x_min, x_max)

# Grid
ax.xaxis.grid(True, linestyle=":", alpha=0.4, zorder=0)
ax.set_axisbelow(True)

# ── 6. LEGEND ───────────────────────────────────────────────────────────────

if legend_col:
    handles = [mpatches.Patch(color=color_map[cat], label=cat) for cat in unique_cats]
    ax.legend(
        handles=handles,
        loc="upper right",
        fontsize=7,
        framealpha=0.9,
        title=legend_col,
        title_fontsize=8,
    )

# ── 7. FINAL LAYOUT ────────────────────────────────────────────────────────

ax.set_title("Project Gantt Chart", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("")
plt.tight_layout()
plt.show()
