import csv
from collections import Counter
from pathlib import Path

from bson import decode_file_iter


data_dir = Path(__file__).resolve().parents[1] / "data"
source = data_dir / "issues.bson"
target = data_dir / "apache_bugs.csv"
columns = ["key", "project", "priority", "status", "resolution", "created", "resolutiondate"]

projects = Counter()
fixed_with_dates = 0

with source.open("rb") as bson_file, target.open(
    "w", newline="", encoding="utf-8-sig"
) as csv_file:
    writer = csv.DictWriter(csv_file, fieldnames=columns)
    writer.writeheader()

    for issue in decode_file_iter(bson_file):
        issue_type = (issue.get("issuetype") or {}).get("name")
        if issue_type != "Bug":
            continue

        key = issue["key"]
        project = key.rsplit("-", 1)[0]
        resolution = (issue.get("resolution") or {}).get("name")
        created = issue.get("created")
        resolved = issue.get("resolutiondate")

        writer.writerow({
            "key": key,
            "project": project,
            "priority": (issue.get("priority") or {}).get("name"),
            "status": (issue.get("status") or {}).get("name"),
            "resolution": resolution,
            "created": created,
            "resolutiondate": resolved,
        })

        projects[project] += 1
        if resolution == "Fixed" and created and resolved:
            fixed_with_dates += 1

print("Всего багов:", sum(projects.values()))
print("Проектов с багами:", len(projects))
print("Исправленных багов с обеими датами:", fixed_with_dates)
print("CSV:", target)