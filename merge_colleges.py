"""
Merge colleges_tamilnadu.csv, colleges_hyderabad.csv, colleges_karnataka.csv
into colleges_all.csv with unified schema:
  college_name, location, ranking, contact_info, linkedin, website_link,
  graduated_students, placed_students, students_working_abroad, state
"""
import csv

OUTPUT_FILE = "colleges_all.csv"

FIELDS = [
    "state", "ranking", "college_name", "location",
    "contact_info", "linkedin", "website_link",
    "graduated_students", "placed_students", "students_working_abroad",
]

rows = []
rank_counter = 1

# Tamil Nadu
with open("colleges_tamilnadu.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append({
            "state": "Tamil Nadu",
            "ranking": rank_counter,
            "college_name": r["college_name"],
            "location": r["place"],
            "contact_info": r.get("email", ""),
            "linkedin": r.get("linkedin", ""),
            "website_link": r.get("website", ""),
            "graduated_students": r.get("graduated", ""),
            "placed_students": r.get("placed", ""),
            "students_working_abroad": "",
        })
        rank_counter += 1

# Telangana (Hyderabad)
with open("colleges_hyderabad.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append({
            "state": "Telangana",
            "ranking": rank_counter,
            "college_name": r["college_name"],
            "location": r["location"],
            "contact_info": r.get("email", ""),
            "linkedin": r.get("linkedin", ""),
            "website_link": r.get("website", ""),
            "graduated_students": r.get("total_students", ""),
            "placed_students": r.get("students_placed", ""),
            "students_working_abroad": r.get("working_abroad", ""),
        })
        rank_counter += 1

# Karnataka
with open("colleges_karnataka.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append({
            "state": "Karnataka",
            "ranking": rank_counter,
            "college_name": r["college_name"],
            "location": r["location"],
            "contact_info": r.get("email", ""),
            "linkedin": r.get("linkedin", ""),
            "website_link": r.get("website", ""),
            "graduated_students": r.get("total_students", ""),
            "placed_students": r.get("students_placed", ""),
            "students_working_abroad": r.get("alumni_working_abroad", ""),
        })
        rank_counter += 1

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)

print(f"Merged {len(rows)} colleges → {OUTPUT_FILE}")
