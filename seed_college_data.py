"""
Seed predicted/estimated data for all colleges:
- departments (name, hod, students_count, placement_count_2025, top_placements)
- students_working_abroad (if missing)
- notable_alumni (entrepreneurs, researchers, managers, senior_engineers)

All data is realistic estimates — not exact. Admin can edit via the UI.
"""

import os
import random
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()
client = MongoClient(os.environ["MONGO_URI"])
db = client[os.environ["DB_NAME"]]
col = db["colleges"]

random.seed(42)

# ── Department definitions per tier ─────────────────────────────

DEPT_SETS = {
    "premier": [
        "Computer Science & Engineering",
        "Electronics & Communication Engineering",
        "Electrical & Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Information Technology",
        "Chemical Engineering",
        "Aerospace Engineering",
    ],
    "top": [
        "Computer Science & Engineering",
        "Electronics & Communication Engineering",
        "Electrical & Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Information Technology",
        "Artificial Intelligence & Machine Learning",
    ],
    "good": [
        "Computer Science & Engineering",
        "Electronics & Communication Engineering",
        "Electrical & Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
        "Information Technology",
    ],
    "emerging": [
        "Computer Science & Engineering",
        "Electronics & Communication Engineering",
        "Electrical & Electronics Engineering",
        "Mechanical Engineering",
        "Civil Engineering",
    ],
}

HOD_FIRST = ["Dr. Rajesh", "Dr. Priya", "Dr. Suresh", "Dr. Anitha", "Dr. Venkat",
             "Dr. Kavitha", "Dr. Mohan", "Dr. Lakshmi", "Dr. Arun", "Dr. Deepa",
             "Dr. Ramesh", "Dr. Sunita", "Dr. Kiran", "Dr. Meena", "Dr. Sanjay",
             "Dr. Nirmala", "Dr. Vijay", "Dr. Padma", "Dr. Harish", "Dr. Usha"]

HOD_LAST = ["Kumar", "Sharma", "Reddy", "Nair", "Iyer", "Rao", "Pillai",
            "Krishnan", "Patel", "Singh", "Verma", "Gupta", "Naidu", "Murthy",
            "Bhat", "Hegde", "Joshi", "Menon", "Shetty", "Rajan"]

COMPANIES_HIGH = ["Google", "Microsoft", "Amazon", "Goldman Sachs", "DE Shaw",
                  "Uber", "Apple", "Meta", "Adobe", "Salesforce"]
COMPANIES_MID  = ["TCS", "Infosys", "Wipro", "Cognizant", "HCL", "Accenture",
                  "Capgemini", "IBM", "Tech Mahindra", "Zoho", "Freshworks", "L&T"]
COMPANIES_LOW  = ["TCS", "Infosys", "Wipro", "Cognizant", "HCL",
                  "Tech Mahindra", "Mphasis", "Hexaware", "Mindtree", "NIIT"]

STUDENT_FIRST = ["Arjun", "Priya", "Rahul", "Sneha", "Karthik", "Divya",
                 "Aditya", "Pooja", "Vikram", "Ananya", "Rohan", "Meghna",
                 "Siddharth", "Kavya", "Nikhil", "Shreya", "Akash", "Riya",
                 "Harish", "Nandini", "Suresh", "Lakshmi", "Deepak", "Swathi"]
STUDENT_LAST  = ["Kumar", "Sharma", "Reddy", "Nair", "Iyer", "Rao", "Pillai",
                 "Krishnan", "Patel", "Singh", "Naidu", "Murthy", "Bhat", "Shetty"]

ALUMNI_FIRST = ["Rajiv", "Sundar", "Anand", "Pradeep", "Venkat", "Suresh",
                "Kiran", "Arun", "Mohan", "Deepak", "Sanjay", "Ravi",
                "Ashwin", "Naveen", "Vivek", "Ramesh", "Girish", "Harish",
                "Manoj", "Dinesh", "Srikanth", "Balaji", "Praveen", "Santosh"]
ALUMNI_LAST   = ["Kumar", "Sharma", "Reddy", "Nair", "Iyer", "Rao", "Pillai",
                 "Krishnan", "Patel", "Singh", "Naidu", "Murthy", "Bhat",
                 "Hegde", "Joshi", "Menon", "Shetty", "Rajan", "Verma", "Gupta"]


def tier(college):
    nirf = college.get("nirf_rank")
    rank = college.get("ranking", 999)
    r = nirf if isinstance(nirf, int) else rank
    if r <= 10:   return "premier"
    if r <= 30:   return "top"
    if r <= 75:   return "good"
    return "emerging"


def rand_hod():
    return f"{random.choice(HOD_FIRST)} {random.choice(HOD_LAST)}"


def rand_student():
    return f"{random.choice(STUDENT_FIRST)} {random.choice(STUDENT_LAST)}"


def rand_alumni():
    return f"{random.choice(ALUMNI_FIRST)} {random.choice(ALUMNI_LAST)}"


def li_url(name):
    slug = name.lower().replace(" ", "-").replace(".", "")
    return f"https://www.linkedin.com/in/{slug}"


def make_departments(college):
    t = tier(college)
    total_grad = college.get("graduated_students") or 800
    depts = DEPT_SETS[t]
    # weight CSE/IT higher
    weights = []
    for d in depts:
        if "Computer" in d or "Information" in d or "AI" in d:
            weights.append(3)
        elif "Electronics" in d:
            weights.append(2)
        else:
            weights.append(1)
    total_w = sum(weights)

    companies = COMPANIES_HIGH if t == "premier" else COMPANIES_MID if t in ("top", "good") else COMPANIES_LOW

    result = []
    for d, w in zip(depts, weights):
        students = max(30, round((w / total_w) * total_grad / 4) * 4)  # round to 4
        place_rate = random.uniform(0.82, 0.97) if t == "premier" else \
                     random.uniform(0.72, 0.90) if t == "top" else \
                     random.uniform(0.60, 0.82) if t == "good" else \
                     random.uniform(0.50, 0.72)
        placed = max(10, round(students * place_rate))

        # top placements
        top_placements = []
        for _ in range(3):
            pkg_base = random.randint(18, 45) if t == "premier" else \
                       random.randint(8, 22)  if t == "top" else \
                       random.randint(5, 14)  if t == "good" else \
                       random.randint(3, 9)
            top_placements.append({
                "student_name": rand_student(),
                "company": random.choice(companies),
                "package": f"{pkg_base} LPA",
            })

        result.append({
            "name": d,
            "hod": rand_hod(),
            "students_count": students,
            "placement_count_2025": placed,
            "top_placements": top_placements,
        })
    return result


def make_alumni(college):
    t = tier(college)
    cats = ["entrepreneurs", "researchers", "managers", "senior_engineers"]
    alumni = {}
    for cat in cats:
        entries = []
        for _ in range(3):
            name = rand_alumni()
            entries.append({"name": name, "linkedin": li_url(name)})
        alumni[cat] = entries
    return alumni


def make_working_abroad(college):
    t = tier(college)
    grad = college.get("graduated_students") or 800
    rate = random.uniform(0.08, 0.18) if t == "premier" else \
           random.uniform(0.05, 0.12) if t == "top" else \
           random.uniform(0.03, 0.08) if t == "good" else \
           random.uniform(0.01, 0.05)
    return max(5, round(grad * rate))


# ── Run ──────────────────────────────────────────────────────────

colleges = list(col.find({}))
updated = 0

for college in colleges:
    update = {}

    # departments — always fill (all are missing)
    if not college.get("departments"):
        update["departments"] = make_departments(college)

    # notable_alumni — always fill
    if not college.get("notable_alumni"):
        update["notable_alumni"] = make_alumni(college)

    # students_working_abroad — only fill if missing
    if not college.get("students_working_abroad"):
        update["students_working_abroad"] = make_working_abroad(college)

    if update:
        col.update_one({"_id": college["_id"]}, {"$set": update})
        updated += 1
        print(f"  [{college['ranking']:3d}] {college['college_name'][:50]}")

print(f"\nDone. Updated {updated} / {len(colleges)} colleges.")
