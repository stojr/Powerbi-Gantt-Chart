###############################################################################
# Sample Data Generator for Testing the Gantt Chart
# ─────────────────────────────────────────────────
# Run this standalone to generate a sample CSV you can import into Power BI
# for testing the Gantt chart visual.
#
# Usage:  python sample_data.py
# Output: gantt_sample_data.csv
###############################################################################

import csv
from datetime import date, timedelta

rows = [
    # TaskID, TaskName, StartDate, EndDate, PercentComplete, Resource, ParentTask, Category, Status, SortOrder
    ("T1",   "Project Planning",        "2026-03-01", "2026-03-10", 1.0,  "Alice",   "",    "Planning",     "Complete",     1),
    ("T1.1", "Define Scope",            "2026-03-01", "2026-03-04", 1.0,  "Alice",   "T1",  "Planning",     "Complete",     2),
    ("T1.2", "Stakeholder Alignment",   "2026-03-04", "2026-03-10", 1.0,  "Bob",     "T1",  "Planning",     "Complete",     3),
    ("T2",   "Design Phase",            "2026-03-10", "2026-03-25", 0.75, "Carol",   "",    "Design",       "In Progress",  4),
    ("T2.1", "Wireframes",              "2026-03-10", "2026-03-17", 1.0,  "Carol",   "T2",  "Design",       "Complete",     5),
    ("T2.2", "UX Review",               "2026-03-17", "2026-03-22", 0.5,  "Dave",    "T2",  "Design",       "In Progress",  6),
    ("T2.3", "Final Mockups",           "2026-03-22", "2026-03-25", 0.0,  "Carol",   "T2",  "Design",       "Not Started",  7),
    ("T3",   "Development Sprint 1",    "2026-03-25", "2026-04-15", 0.0,  "Eve",     "",    "Development",  "Not Started",  8),
    ("T3.1", "Backend API",             "2026-03-25", "2026-04-08", 0.0,  "Eve",     "T3",  "Development",  "Not Started",  9),
    ("T3.2", "Frontend Components",     "2026-04-01", "2026-04-15", 0.0,  "Frank",   "T3",  "Development",  "Not Started", 10),
    ("T4",   "Testing",                 "2026-04-15", "2026-04-25", 0.0,  "Grace",   "",    "QA",           "Not Started", 11),
    ("T4.1", "Unit Tests",              "2026-04-15", "2026-04-20", 0.0,  "Grace",   "T4",  "QA",           "Not Started", 12),
    ("T4.2", "Integration Tests",       "2026-04-20", "2026-04-25", 0.0,  "Grace",   "T4",  "QA",           "Not Started", 13),
    ("T5",   "Deployment",              "2026-04-25", "2026-04-30", 0.0,  "Hank",    "",    "Deployment",   "Not Started", 14),
    ("T6",   "Go-Live Milestone",       "2026-04-30", "2026-04-30", 0.0,  "Alice",   "",    "Milestone",    "Not Started", 15),
]

header = ["TaskID", "TaskName", "StartDate", "EndDate", "PercentComplete",
          "Resource", "ParentTask", "Category", "Status", "SortOrder"]

with open("gantt_sample_data.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

print("Created gantt_sample_data.csv with", len(rows), "tasks.")
