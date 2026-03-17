# Power BI Gantt Chart – Python Visual

A complete, production-ready Gantt chart visual for Power BI using Python scripting. Designed for both Power BI Desktop and Power BI Service compatibility in corporate/locked-down environments.

---

## Table of Contents

1. [Approach Selection: Why Python](#1-approach-selection-why-python)
2. [Data Model & Required Fields](#2-data-model--required-fields)
3. [The Script](#3-the-script)
4. [Desktop Setup Instructions](#4-desktop-setup-instructions)
5. [Service Deployment & Validation](#5-service-deployment--validation)
6. [Troubleshooting](#6-troubleshooting)
7. [Hardening & Fallback Options](#7-hardening--fallback-options)
8. [Optional Enhancements](#8-optional-enhancements)

---

## 1. Approach Selection: Why Python

**Recommendation: Python** (using `matplotlib`)

| Criteria | Python | R |
|---|---|---|
| **Service support** | Supported; matplotlib/pandas/numpy all in the Service sandbox | Supported; ggplot2 available but CRAN package list is narrower |
| **Package stability** | matplotlib is foundational — very unlikely to be removed | ggplot2 stable, but tidyverse dependency chain is heavier |
| **Corporate environment** | Python is more commonly pre-installed; Anaconda distribution expected by Power BI | R requires separate install; less common on locked-down machines |
| **Maintainability** | Wider developer pool; most Power BI admins know Python | Smaller pool of R-literate Power BI developers |
| **Performance** | Comparable for static chart rendering | Comparable |
| **Risk of breakage** | Lower — fewer dependencies (matplotlib + pandas + numpy) | Moderate — ggplot2 pulls in many sub-packages |

**Key decision factors:**
- Power BI Service runs Python scripts with a curated set of packages. `matplotlib`, `pandas`, and `numpy` are always available.
- Python visuals have the same sandbox restrictions as R but enjoy broader corporate adoption.
- For Gantt charts (essentially horizontal bar charts), matplotlib is more than sufficient.

---

## 2. Data Model & Required Fields

### Minimum required columns

| Column | Power BI Data Type | Notes |
|---|---|---|
| `TaskName` | Text | Display label for each bar |
| `StartDate` | Date | Bar start position |
| `EndDate` | Date | Bar end position |

### Optional columns (recommended)

| Column | Power BI Data Type | Notes |
|---|---|---|
| `TaskID` | Text | Unique identifier |
| `PercentComplete` | Decimal Number (0–1) or Whole Number (0–100) | Progress overlay; script auto-normalises |
| `Resource` | Text | Person/team assigned |
| `ParentTask` | Text | Parent TaskID for hierarchy indentation |
| `Category` | Text | Used for legend colouring (highest priority) |
| `Status` | Text | Fallback legend if no Category |
| `SortOrder` | Whole Number | Controls vertical ordering of tasks |

### Data preprocessing

**In Power Query (recommended):**

```powerquery
// Ensure date columns are typed correctly
= Table.TransformColumnTypes(Source, {
    {"StartDate", type date},
    {"EndDate", type date},
    {"PercentComplete", type number},
    {"SortOrder", Int64.Type}
})
```

**The script handles these edge cases automatically:**
- **Missing EndDate** → defaults to StartDate + 1 day (shown as a 1-day bar)
- **Missing StartDate** → defaults to EndDate (zero-width milestone)
- **Negative duration** (EndDate before StartDate) → dates are silently swapped
- **PercentComplete > 1** → assumed to be 0–100 scale, divided by 100
- **Missing SortOrder** → falls back to sorting by StartDate then TaskName

**DAX measure (optional) – Duration in days:**

```dax
DurationDays = DATEDIFF([StartDate], [EndDate], DAY)
```

This is calculated in the script automatically, but a DAX version can be useful for other visuals.

---

## 3. The Script

The complete script is in [`gantt_chart_powerbi.py`](gantt_chart_powerbi.py).

Copy the entire contents of that file and paste it into the Power BI Python script editor.

**Libraries used (all Power BI Service-supported):**
- `matplotlib` — chart rendering
- `pandas` — data manipulation (provided by Power BI runtime)
- `numpy` — numeric operations
- `datetime` — date handling (stdlib)

**Features:**
- Horizontal bars from StartDate to EndDate
- Progress overlay when PercentComplete is provided
- Dashed red "Today" vertical line
- Legend coloured by Category (falls back to Status, then Resource)
- Auto-scaling date axis (daily/weekly/monthly based on range)
- Task name indentation for child tasks (via ParentTask)
- Label truncation for long task names
- Dynamic figure height based on task count

---

## 4. Desktop Setup Instructions

### Step 1: Enable Python scripting

1. Open **Power BI Desktop**
2. Go to **File → Options and settings → Options**
3. In the left panel, select **Python scripting** (under Global)
4. Set the **Python home directory** to your Python installation
   - Recommended: Use Anaconda (`C:\Users\<you>\Anaconda3` or `C:\ProgramData\Anaconda3`)
   - Alternative: Any Python 3.8+ with matplotlib, pandas, numpy installed
5. Click **OK**

### Step 2: Install required packages (if not using Anaconda)

Open a terminal/command prompt and run:

```bash
pip install matplotlib pandas numpy
```

### Step 3: Import your data

1. **Get Data** → choose your source (Excel, CSV, SQL, etc.)
2. Ensure you have at minimum: `TaskName`, `StartDate`, `EndDate`
3. In Power Query Editor, verify column types are correct (Date for dates, Text for names)
4. Click **Close & Apply**

### Step 4: Add the Python visual

1. In the **Visualizations** pane, click the **Py** (Python visual) icon
2. A placeholder visual appears on the canvas — click it
3. You'll see a "Values" well in the Visualizations pane and a Python script editor at the bottom

### Step 5: Add fields to the visual

Drag these columns into the **Values** well of the Python visual:

**Required (in any order):**
- `TaskName`
- `StartDate`
- `EndDate`

**Optional (drag if available):**
- `PercentComplete`
- `Category`
- `Resource`
- `Status`
- `SortOrder`
- `ParentTask`

> **Important:** Only drag the columns you actually have. The script auto-detects which optional columns are present.

### Step 6: Paste and run the script

1. Open `gantt_chart_powerbi.py` and copy the entire contents
2. Paste into the Python script editor pane at the bottom of Power BI Desktop
3. Click the **Run** button (play icon) in the script editor
4. The Gantt chart should render in the visual

### Step 7: Verify interactivity

- Add slicers (e.g., on `Category`, `Resource`, `Status`)
- Filter or slice — the Gantt chart should re-render with the filtered dataset
- Cross-filtering from other visuals should also work

---

## 5. Service Deployment & Validation

### Service sandbox restrictions

| Constraint | Detail |
|---|---|
| **No internet access** | Scripts cannot make HTTP requests, download files, or access external APIs |
| **Package allowlist** | Only pre-installed packages are available (matplotlib, pandas, numpy, seaborn, scikit-learn, etc.) |
| **Execution timeout** | Scripts must complete within **30 seconds** |
| **Row limit** | The `dataset` DataFrame is capped at **150,000 rows** |
| **Output** | Must be a static matplotlib figure; no interactive widgets |
| **File system** | Read-only; cannot write files |
| **No subprocess calls** | `os.system()`, `subprocess`, etc. are blocked |

### Confirming package support

Our script uses only: `matplotlib`, `pandas`, `numpy`, `datetime` (stdlib). All are confirmed available in the Power BI Service Python runtime.

For the current supported package list, see:
[Microsoft Docs – Python packages in Power BI Service](https://learn.microsoft.com/en-us/power-bi/connect-data/service-python-packages-support)

### Publishing to Power BI Service

1. In Power BI Desktop, click **Publish** (Home ribbon)
2. Select your workspace
3. Wait for the upload to complete
4. Open the report in Power BI Service (app.powerbi.com)
5. Navigate to the page with the Gantt chart
6. Verify it renders correctly

### Validation checklist

- [ ] Report opens in Power BI Service without errors
- [ ] Gantt chart visual renders (not showing a grey placeholder or error)
- [ ] Bars display correctly with proper date positions
- [ ] "Today" line appears in the expected position
- [ ] Legend displays (if Category/Status/Resource is included)
- [ ] Progress overlay shows (if PercentComplete is included)
- [ ] Slicers filter the Gantt chart correctly
- [ ] Cross-filtering from other visuals works
- [ ] Performance is acceptable (renders within a few seconds)
- [ ] Scheduled refresh does not break the visual

### Rendering scenarios

| Scenario | Works? | Notes |
|---|---|---|
| Normal Service viewing | Yes | Standard report viewing |
| Workspace app | Yes | Same as normal viewing |
| Embedded (Power BI Embedded) | Yes* | Must use embed tokens with appropriate permissions |
| Publish to Web (public) | **No** | Python/R visuals are **disabled** in publish-to-web for security |
| Email subscription (snapshot) | Yes | Renders as static image |
| Power BI Mobile | Yes | Renders as static image |
| Export to PDF | Yes | Captured as image |
| Export to PowerPoint | Yes | Captured as image |

> *For Power BI Embedded, Python visuals require Pro/PPU licensing and will not render in "publish to web" embed scenarios.

---

## 6. Troubleshooting

### Desktop issues

| Problem | Solution |
|---|---|
| **"Python scripting is not enabled"** | Go to Options → Python scripting and set the Python home directory |
| **"Python home directory not detected"** | Manually browse to your Python/Anaconda installation folder |
| **"ModuleNotFoundError: No module named 'matplotlib'"** | Run `pip install matplotlib` in the Python environment Power BI is configured to use |
| **Script runs but visual is blank** | Ensure you have `plt.show()` at the end of the script |
| **"No numeric data to plot" or similar** | Check that date columns are typed as Date in Power Query, not Text |
| **Visual shows error icon** | Check the script editor for error messages; common cause is a column name mismatch |
| **Very slow rendering** | Reduce row count; the script dynamically sizes the figure, so 500+ tasks will be slow |
| **Dates look wrong (epoch numbers)** | Ensure StartDate/EndDate are Date type in your data model, not numbers |

### Service issues

| Problem | Solution |
|---|---|
| **"Python visuals require a Pro license"** | Python visuals need Pro or PPU; free users cannot view them |
| **Visual shows grey placeholder** | Python visuals may not render on first load; refresh the page |
| **"Script execution timed out"** | Reduce data volume; keep under 500 tasks for reliable rendering |
| **Renders in Desktop but not Service** | Check that all packages used are in the Service allowlist (ours are) |
| **"This visual has been disabled by your admin"** | Tenant admin must enable Python visuals in Admin Portal → Tenant settings |
| **Scheduled refresh breaks visual** | Ensure data source credentials are configured in dataset settings |

### "Works in Desktop but not Service" diagnostic steps

1. **Check tenant settings:** Admin Portal → Tenant settings → Python visuals must be enabled
2. **Check license:** Viewer needs Pro or PPU license
3. **Check packages:** Verify only allowlisted packages are used
4. **Check row count:** Keep dataset under 150,000 rows
5. **Check script timeout:** Simplify script if execution exceeds 30 seconds
6. **Check for file I/O:** Service sandbox blocks file reads/writes
7. **Check for network calls:** Service sandbox blocks all network access
8. **Clear browser cache** and try in an incognito window
9. **Re-publish** the report after testing locally in Desktop

---

## 7. Hardening & Fallback Options

### Option A: Certified AppSource Gantt Visual

If Python visuals are too fragile for your use case, consider a certified custom visual from AppSource.

**Recommended: "Gantt" by MAQ Software or "xViz Gantt Chart"**

| Aspect | Pros | Cons |
|---|---|---|
| Rendering | Native JS rendering, no sandbox issues | Less customisable than code |
| Service support | Full support, no Python/R dependency | Requires IT approval for AppSource visuals |
| Interactivity | Full tooltips, drill-down, cross-filter | May not match exact design requirements |
| Governance | Certified visuals pass Microsoft review | Third-party dependency; license costs for premium features |
| Maintenance | Auto-updates via AppSource | Breaking changes possible on updates |

**Steps to use:**
1. In Power BI Desktop → Visualizations pane → "..." → Get more visuals
2. Search "Gantt" → select a certified visual → Add
3. Configure fields per the visual's documentation

### Option B: Native Power BI SVG Measure Approach

For environments where neither Python nor AppSource visuals are allowed:

```dax
GanttSVG =
VAR _BarColor = "#4472C4"
VAR _Height = 20
VAR _MinDate = MIN(Tasks[StartDate])
VAR _MaxDate = MAX(Tasks[EndDate])
VAR _TotalDays = DATEDIFF(_MinDate, _MaxDate, DAY)
VAR _ChartWidth = 400
VAR _Start = DATEDIFF(_MinDate, [StartDate], DAY)
VAR _Duration = DATEDIFF([StartDate], [EndDate], DAY)
VAR _X = DIVIDE(_Start, _TotalDays) * _ChartWidth
VAR _W = DIVIDE(_Duration, _TotalDays) * _ChartWidth
RETURN
"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='" & _ChartWidth & "' height='" & _Height & "'><rect x='" & _X & "' y='2' width='" & _W & "' height='16' rx='3' fill='" & _BarColor & "'/></svg>"
```

Use this in a Table visual with the Image URL setting enabled. This is limited (no today line, no legend, basic styling) but requires zero external dependencies.

| Aspect | Pros | Cons |
|---|---|---|
| Dependencies | None — pure DAX | Complex DAX for advanced features |
| Service support | 100% native | No interactivity beyond table features |
| Governance | No external code or visuals | Hard to maintain as complexity grows |
| Visual quality | Basic | No legend, limited formatting |

---

## 8. Optional Enhancements

### Hierarchy expand/collapse simulation

Power BI Python visuals don't support interactive expand/collapse. Workaround:

1. Add a slicer on `ParentTask` (include blank for top-level)
2. Or add a `ShowInChart` calculated column:

```dax
ShowInChart = IF(ISBLANK(Tasks[ParentTask]), TRUE, [ExpandSubtasks])
```

Where `ExpandSubtasks` is a What-If parameter (TRUE/FALSE). Filter the Python visual to `ShowInChart = TRUE`.

### Tooltips workaround

Python visuals render as static images — no hover tooltips. Workaround:

- Place a standard Power BI table or matrix below/beside the Gantt with detailed task info
- Use report-page tooltips on other visuals that cross-filter the Gantt data

### Performance optimisations

- **Aggregate before plotting:** If you have 1000+ rows, pre-aggregate in Power Query (e.g., show only parent tasks by default)
- **Limit date range:** Add a date slicer to show only the current quarter/month
- **Reduce columns:** Only drag columns you actually need into the Values well
- **Simplify the script:** Remove the progress overlay section if PercentComplete is not used

### Milestone markers

Tasks where StartDate = EndDate are milestones. To render them as diamonds instead of zero-width bars, add after the main bar loop:

```python
# Inside the for loop, add:
if row["Duration"] == 0:
    ax.scatter(start, i, marker="D", color=bar_colors[i], s=80, zorder=4)
```

### Critical path highlighting

Add a `CriticalPath` (Yes/No) column and modify the bar edge:

```python
if "CriticalPath" in df.columns and str(row.get("CriticalPath")).lower() in ("yes", "true", "1"):
    edgecolor = "#E74C3C"
    linewidth = 2.0
```

---

## Files in this Repository

| File | Purpose |
|---|---|
| `gantt_chart_powerbi.py` | Complete Python script — paste into Power BI Python visual |
| `sample_data.py` | Generates `gantt_sample_data.csv` for testing |
| `README.md` | This documentation |

---

## Quick Start

1. Run `python sample_data.py` to generate test data
2. Import `gantt_sample_data.csv` into Power BI Desktop
3. Add a Python visual
4. Drag `TaskName`, `StartDate`, `EndDate`, `PercentComplete`, `Category`, `SortOrder`, `ParentTask` into Values
5. Paste the contents of `gantt_chart_powerbi.py` into the script editor
6. Click Run
