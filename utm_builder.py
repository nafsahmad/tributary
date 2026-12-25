"""Build clean UTM links from campaigns.csv, and refuse messy ones.

Usage:  python utm_builder.py
Reads:  campaigns.csv (columns: base_url, source, medium, campaign, content)
Writes: utm_links.csv
"""
import csv
import re
from urllib.parse import urlencode

# Your naming rules. Change these lists only after updating your UTM register sheet.
ALLOWED_SOURCES = {"google", "linkedin", "newsletter", "partner", "webinar", "facebook"}
ALLOWED_MEDIUMS = {"cpc", "paid_social", "email", "referral", "organic_social"}
CAMPAIGN_PATTERN = re.compile(r"^\d{4}-\d{2}_[a-z0-9-]+$")  # e.g. 2027-01_payroll-webinar


def problems_with(row):
    """Return a list of rule breaks for one row. An empty list means the row is clean."""
    problems = []
    for field in ("source", "medium", "campaign", "content"):
        value = row[field]
        if value != value.lower():
            problems.append(f"{field} must be lowercase")
        if " " in value:
            problems.append(f"{field} can't contain spaces (use hyphens)")
    if row["source"] not in ALLOWED_SOURCES:
        problems.append(f"source '{row['source']}' isn't in the allowed list")
    if row["medium"] not in ALLOWED_MEDIUMS:
        problems.append(f"medium '{row['medium']}' isn't in the allowed list")
    if not CAMPAIGN_PATTERN.match(row["campaign"]):
        problems.append("campaign must look like 2027-01_topic-name")
    return problems


def build_link(row):
    params = {
        "utm_source": row["source"],
        "utm_medium": row["medium"],
        "utm_campaign": row["campaign"],
    }
    if row["content"]:
        params["utm_content"] = row["content"]
    joiner = "&" if "?" in row["base_url"] else "?"
    return row["base_url"] + joiner + urlencode(params)


def main():
    with open("campaigns.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    output = []
    for row in rows:
        row = {key: (value or "").strip() for key, value in row.items()}
        problems = problems_with(row)
        if problems:
            print(f"NOT BUILT: {row['campaign']} -> {'; '.join(problems)}")
            output.append({**row, "link": "", "status": "; ".join(problems)})
        else:
            output.append({**row, "link": build_link(row), "status": "ok"})
    with open("utm_links.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(output[0].keys()))
        writer.writeheader()
        writer.writerows(output)
    built = sum(1 for row in output if row["status"] == "ok")
    print(f"Built {built} of {len(output)} links. Open utm_links.csv to copy them.")


if __name__ == "__main__":
    main()
