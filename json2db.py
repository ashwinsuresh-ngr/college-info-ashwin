"""
Ingest colleges_all.csv into MongoDB.

Usage:
    python json2db.py
"""

import os
import csv
from datetime import datetime
from dotenv import load_dotenv
from pymongo import MongoClient
import pymongo

load_dotenv()

client = MongoClient(os.environ["MONGO_URI"])
database = client[os.environ["DB_NAME"]]
COLLECTION_NAME = "colleges"


def parse_int(val):
    try:
        return int(str(val).replace(",", "").strip())
    except (ValueError, TypeError):
        return None


def migrate():
    print("=" * 50)
    print("colleges_all.csv → MongoDB Migration")
    print("=" * 50)

    collection = database[COLLECTION_NAME]
    collection.create_index(
        [("college_name", pymongo.ASCENDING), ("state", pymongo.ASCENDING)],
        unique=True,
    )

    now = datetime.now()
    success = fail = 0

    with open("colleges_all.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            doc = {
                "ranking": parse_int(r["ranking"]),
                "state": r["state"],
                "college_name": r["college_name"],
                "location": r["location"],
                "contact_info": r["contact_info"] or None,
                "linkedin": r["linkedin"] or None,
                "website_link": r["website_link"] or None,
                "graduated_students": parse_int(r["graduated_students"]),
                "placed_students": parse_int(r["placed_students"]),
                "students_working_abroad": parse_int(r["students_working_abroad"]),
                "added_at": now,
                "updated_at": now,
            }
            try:
                collection.insert_one(doc)
                print(f"  ✓ [{r['state']}] {r['college_name']}")
                success += 1
            except pymongo.errors.DuplicateKeyError:
                print(f"  ✗ [{r['state']}] {r['college_name']} (duplicate — skipped)")
                fail += 1

    print(f"\nDone — {success} inserted, {fail} skipped")


if __name__ == "__main__":
    migrate()
