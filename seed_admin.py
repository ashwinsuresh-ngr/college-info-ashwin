import os
from dotenv import load_dotenv
from pymongo import MongoClient
from auth_utils import hash_password

load_dotenv()

client = MongoClient(os.environ["MONGO_URI"])
db = client[os.environ["DB_NAME"]]

admin_username = os.environ.get("ADMIN_USERNAME", "admin")
admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")

existing = db["users"].find_one({"username": admin_username})
if existing:
    print(f"Admin user '{admin_username}' already exists")
else:
    db["users"].insert_one({
        "username": admin_username,
        "email": None,
        "password": hash_password(admin_password),
        "role": "admin",
        "favorites": [],
    })
    print(f"Admin user '{admin_username}' created successfully")
