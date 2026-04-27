# backend/app/models/users.py

from app.extensions import mongo
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId
from datetime import datetime


class User:

    @staticmethod
    def create_user(email, password, role, name):
        # ---------- Validate role ----------
        if role not in ["candidate", "recruiter"]:
            return None

        # ---------- Prevent duplicate email ----------
        existing = mongo.db.users.find_one({"email": email})
        if existing:
            return None

        hashed_pw = generate_password_hash(password)

        user = {
            "email": email,
            "password_hash": hashed_pw,
            "role": role,
            "name": name,

            "company": "",
            "contact": "",
            "avatar": "",

            "created_at": datetime.utcnow()
        }

        result = mongo.db.users.insert_one(user)
        user["_id"] = result.inserted_id

        return User.to_json(user)  # ✅ safe return

    @staticmethod
    def find_by_email(email):
        return mongo.db.users.find_one({"email": email})

    @staticmethod
    def find_by_id(user_id):
        if not ObjectId.is_valid(user_id):
            return None

        return mongo.db.users.find_one({"_id": ObjectId(user_id)})

    @staticmethod
    def verify_password(user_doc, password):
        return check_password_hash(user_doc["password_hash"], password)

    @staticmethod
    def to_json(user_doc):
        """Convert Mongo document to safe JSON"""
        if not user_doc:
            return None

        return {
            "_id": str(user_doc["_id"]),
            "email": user_doc.get("email"),
            "name": user_doc.get("name"),
            "role": user_doc.get("role"),
            "company": user_doc.get("company", ""),
            "contact": user_doc.get("contact", ""),
            "avatar": user_doc.get("avatar", ""),
            "created_at": user_doc.get("created_at").isoformat() if user_doc.get("created_at") else None
        }