"""
Update nirf_rank field in MongoDB using NIRF 2024 Engineering Rankings.

Source: https://www.nirfindia.org/Rankings/2024/EngineeringRanking.html
        (Top 100 with exact ranks + 101-150 band)

Usage:
    python nirf_update.py
"""

import os
import re
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.environ["MONGO_URI"])
db = client[os.environ["DB_NAME"]]
col = db["colleges"]

# ── NIRF 2024 Engineering Rankings (Top 100, exact ranks) ──────────────────
# Source: nirfindia.org/Rankings/2024/EngineeringRanking.html
NIRF_TOP100 = {
    "Indian Institute of Technology Madras": 1,
    "Indian Institute of Technology Delhi": 2,
    "Indian Institute of Technology Bombay": 3,
    "Indian Institute of Technology Kanpur": 4,
    "Indian Institute of Technology Kharagpur": 5,
    "Indian Institute of Technology Roorkee": 6,
    "Indian Institute of Technology Guwahati": 7,
    "Indian Institute of Technology Hyderabad": 8,
    "National Institute of Technology Tiruchirappalli": 9,
    "Indian Institute of Technology (Banaras Hindu University) Varanasi": 10,
    "Vellore Institute of Technology": 11,
    "Jadavpur University": 12,
    "S.R.M. Institute of Science and Technology": 13,
    "Anna University": 14,
    "Indian Institute of Technology (Indian School of Mines) Dhanbad": 15,
    "Indian Institute of Technology Indore": 16,
    "National Institute of Technology Karnataka, Surathkal": 17,
    "Indian Institute of Technology Gandhinagar": 18,
    "National Institute of Technology Rourkela": 19,
    "Birla Institute of Technology and Science, Pilani": 20,
    "National Institute of Technology Warangal": 21,
    "Indian Institute of Technology Ropar": 22,
    "Amrita Vishwa Vidyapeetham": 23,
    "Jamia Millia Islamia": 24,
    "National Institute of Technology Calicut": 25,
    "Siksha O Anusandhan": 26,
    "Delhi Technological University": 27,
    "Indian Institute of Technology Jodhpur": 28,
    "Thapar Institute of Engineering and Technology": 29,
    "Amity University": 30,
    "Indian Institute of Technology Mandi": 31,
    "Chandigarh University": 32,
    "Aligarh Muslim University": 33,
    "Indian Institute of Technology Patna": 34,
    "Koneru Lakshmaiah Education Foundation University": 35,
    "Kalasalingam Academy of Research and Education": 36,
    "Kalinga Institute of Industrial Technology": 37,
    "Shanmugha Arts Science Technology and Research Academy": 38,
    "Visvesvaraya National Institute of Technology Nagpur": 39,
    "National Institute of Technology Silchar": 40,
    "Institute of Chemical Technology": 41,
    "UPES": 42,
    "Malaviya National Institute of Technology": 43,
    "National Institute of Technology Durgapur": 44,
    "National Institute of Technology Delhi": 45,
    "Sri Sivasubramaniya Nadar College of Engineering": 46,
    "International Institute of Information Technology Hyderabad": 47,
    "Birla Institute of Technology": 48,
    "Indian Institute of Engineering Science and Technology, Shibpur": 49,
    "Lovely Professional University": 50,
    "Indian Institute of Space Science and Technology": 51,
    "Graphic Era University": 52,
    "Saveetha Institute of Medical and Technical Sciences": 53,
    "Indian Institute of Technology Bhubaneswar": 54,
    "National Institute of Technology Patna": 55,
    "Manipal Institute of Technology": 56,
    "Netaji Subhas University of Technology": 57,
    "Dr. B R Ambedkar National Institute of Technology Jalandhar": 58,
    "Sardar Vallabhbhai National Institute of Technology": 59,
    "Motilal Nehru National Institute of Technology": 60,
    "Indian Institute of Technology Tirupati": 61,
    "Indian Institute of Technology Jammu": 62,
    "Defence Institute of Advanced Technology": 63,
    "Manipal University, Jaipur": 64,
    "Indian Institute of Technology Palakkad": 64,
    "Sathyabama Institute of Science and Technology": 66,
    "PSG College of Technology": 67,
    "National Institute of Technology Meghalaya": 68,
    "Visvesvaraya Technological University": 69,
    "University of Hyderabad": 70,
    "National Institute of Technology Raipur": 71,
    "Maulana Azad National Institute of Technology": 72,
    "Indian Institute of Technology Bhilai": 73,
    "International Institute of Information Technology Bangalore": 74,
    "M. S. Ramaiah Institute of Technology": 75,
    "Sant Longowal Institute of Engineering and Technology": 76,
    "COEP Technological University": 77,
    "Banasthali Vidyapith": 78,
    "National Institute of Technology Srinagar": 79,
    "Rajiv Gandhi Institute of Petroleum Technology": 80,
    "National Institute of Technology Kurukshetra": 81,
    "National Institute of Technology Agartala": 82,
    "Sri Krishna College of Engineering and Technology": 83,
    "Madan Mohan Malaviya University of Technology": 84,
    "Indraprastha Institute of Information Technology": 85,
    "Vel Tech Rangarajan Dr. Sagunthala R & D Institute of Science and Technology": 86,
    "Indian Institute of Information Technology Allahabad": 87,
    "Jawaharlal Nehru Technological University": 88,
    "Guru Gobind Singh Indraprastha University": 89,
    "AU College of Engineering": 90,
    "Vignan's Foundation for Science, Technology and Research": 91,
    "Shoolini University of Biotechnology and Management Sciences": 92,
    "Christ University": 93,
    "Chitkara University": 94,
    "Jain University, Bangalore": 95,
    "C.V. Raman Global University, Odisha": 96,
    "National Institute of Technology Puducherry": 97,
    "SR University": 98,
    "R.V. College of Engineering": 99,
    "Siddaganga Institute of Technology": 100,
    # Rank-band 101-150 (no exact rank within band)
    "Coimbatore Institute of Technology": "101-150",
    "Goka Raju Ranga Raju Institute of Engineering & Technology": "101-150",
    "Gokaraju Rangaraju Institute of Engineering and Technology": "101-150",
    "Karunya Institute of Technology and Sciences": "101-150",
    "Kongu Engineering College": "101-150",
    "KPR Institute of Engineering and Technology": "101-150",
    "Mahindra University": "101-150",
    "Mepco Schlenk Engineering College": "101-150",
    "Nitte Meenakshi Institute of Technology": "101-150",
    "PES University": "101-150",
    "Rajalakshmi Engineering College": "101-150",
    "Thiagarajar College of Engineering": "101-150",
    "University College of Engineering": "101-150",
    "BITS Pilani Hyderabad": "101-150",
    "Birla Institute of Technology and Science Hyderabad": "101-150",
    "CBIT": "101-150",
    "Chaitanya Bharathi Institute of Technology": "101-150",
}

# ── Normalise a name for fuzzy matching ───────────────────────────────────
def normalise(name: str) -> str:
    name = name.lower()
    name = re.sub(r"[^a-z0-9 ]", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    # common abbreviation expansions
    replacements = {
        "inst ": "institute ",
        "tech ": "technology ",
        "engg ": "engineering ",
        "eng ": "engineering ",
        "coll ": "college ",
        "univ ": "university ",
        "natl ": "national ",
        "natl": "national",
        "nit ": "national institute of technology ",
        "iit ": "indian institute of technology ",
        "bits ": "birla institute of technology and science ",
        "vit ": "vellore institute of technology ",
        "srm ": "srm institute of science and technology ",
    }
    for k, v in replacements.items():
        name = name.replace(k, v)
    return name


def token_overlap(a: str, b: str) -> float:
    ta = set(normalise(a).split())
    tb = set(normalise(b).split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def find_nirf_rank(college_name: str):
    """Return NIRF rank (int or str band) for a college, or None if not found."""
    best_score = 0.0
    best_rank = None
    for nirf_name, rank in NIRF_TOP100.items():
        score = token_overlap(college_name, nirf_name)
        if score > best_score:
            best_score = score
            best_rank = rank
    # Only accept if overlap is strong enough
    if best_score >= 0.45:
        return best_rank
    return None


def run():
    colleges = list(col.find({}, {"_id": 1, "college_name": 1, "nirf_rank": 1}))
    updated = not_found = already = 0

    for c in colleges:
        name = c.get("college_name", "")
        rank = find_nirf_rank(name)
        if rank is not None:
            col.update_one({"_id": c["_id"]}, {"$set": {"nirf_rank": rank}})
            print(f"  ✓ {name}  →  NIRF #{rank}")
            updated += 1
        else:
            col.update_one({"_id": c["_id"]}, {"$set": {"nirf_rank": None}})
            print(f"  — {name}  (not in NIRF top 150)")
            not_found += 1

    print(f"\nDone — {updated} updated with NIRF rank, {not_found} not in NIRF top 150")


if __name__ == "__main__":
    run()
