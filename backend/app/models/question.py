# backend/app/models/question.py

from app.extensions import mongo
from datetime import datetime
from bson import ObjectId


class Question:

    @staticmethod
    def create(job_id, text, order=0, metadata=None):
        doc = {
            "job_id": ObjectId(job_id) if ObjectId.is_valid(job_id) else job_id,
            "text": text,
            "order": order,

            # ---------- Metadata ----------
            "type": metadata.get("type", "behavioral") if metadata else "behavioral",
            "difficulty": metadata.get("difficulty", "medium") if metadata else "medium",
            "keywords": metadata.get("keywords", []) if metadata else [],

            "created_at": datetime.utcnow()
        }

        result = mongo.db.questions.insert_one(doc)
        doc["_id"] = result.inserted_id
        return Question.to_json(doc)

    @staticmethod
    def get_for_job(job_id):
        job_oid = ObjectId(job_id) if ObjectId.is_valid(job_id) else job_id
        docs = mongo.db.questions.find({"job_id": job_oid}).sort("order", 1)
        return [Question.to_json(d) for d in docs]

    @staticmethod
    def get_all():
        docs = mongo.db.questions.find().sort([("job_id", 1), ("order", 1)])
        return [Question.to_json(d) for d in docs]

    @staticmethod
    def update(question_id, data):
        if not ObjectId.is_valid(question_id):
            return None

        mongo.db.questions.update_one(
            {"_id": ObjectId(question_id)},
            {"$set": data}
        )

        return Question.get_by_id(question_id)

    @staticmethod
    def delete(question_id):
        if not ObjectId.is_valid(question_id):
            return False

        mongo.db.questions.delete_one({"_id": ObjectId(question_id)})
        return True

    @staticmethod
    def get_by_id(question_id):
        if not ObjectId.is_valid(question_id):
            return None

        doc = mongo.db.questions.find_one({"_id": ObjectId(question_id)})
        return Question.to_json(doc) if doc else None

    # ---------- helpers ----------

    @staticmethod
    def to_json(doc):
        return {
            "_id": str(doc["_id"]),
            "job_id": str(doc["job_id"]),
            "text": doc.get("text"),
            "order": doc.get("order", 0),

            "type": doc.get("type"),
            "difficulty": doc.get("difficulty"),
            "keywords": doc.get("keywords", []),

            "created_at": doc.get("created_at").isoformat()
        }