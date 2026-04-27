# backend/app/models/job.py

# backend/app/models/job.py

from app.extensions import mongo
from bson import ObjectId
from datetime import datetime


class Job:

    @staticmethod
    def create_job(title, description, requirements, recruiter_id, metadata=None):
        job = {
            "title": title,
            "description": description,
            "requirements": Job._normalize_requirements(requirements),

            "recruiter_id": ObjectId(recruiter_id) if ObjectId.is_valid(recruiter_id) else recruiter_id,

            # ---------- Metadata ----------
            "experience_level": metadata.get("experience_level") if metadata else None,
            "location": metadata.get("location") if metadata else None,
            "job_type": metadata.get("job_type") if metadata else None,

            # ---------- Status ----------
            "status": "open",

            "created_at": datetime.utcnow()
        }

        result = mongo.db.jobs.insert_one(job)
        job["_id"] = result.inserted_id
        return Job.to_json(job)

    @staticmethod
    def get_all_jobs():
        docs = mongo.db.jobs.find({"status": "open"}).sort("created_at", -1)
        return [Job.to_json(d) for d in docs]

    @staticmethod
    def get_job_by_id(job_id):
        if not ObjectId.is_valid(job_id):
            return None

        doc = mongo.db.jobs.find_one({"_id": ObjectId(job_id)})
        return Job.to_json(doc) if doc else None

    @staticmethod
    def get_jobs_by_recruiter(recruiter_id):
        rid = ObjectId(recruiter_id) if ObjectId.is_valid(recruiter_id) else recruiter_id
        docs = mongo.db.jobs.find({"recruiter_id": rid}).sort("created_at", -1)
        return [Job.to_json(d) for d in docs]

    @staticmethod
    def update_job(job_id, data):
        if not ObjectId.is_valid(job_id):
            return None

        if "requirements" in data:
            data["requirements"] = Job._normalize_requirements(data["requirements"])

        mongo.db.jobs.update_one(
            {"_id": ObjectId(job_id)},
            {"$set": data}
        )

        return Job.get_job_by_id(job_id)

    @staticmethod
    def close_job(job_id):
        mongo.db.jobs.update_one(
            {"_id": ObjectId(job_id)},
            {"$set": {"status": "closed"}}
        )
        return Job.get_job_by_id(job_id)

    @staticmethod
    def delete_job(job_id):
        mongo.db.jobs.delete_one({"_id": ObjectId(job_id)})
        return True

    # ---------- helpers ----------

    @staticmethod
    def _normalize_requirements(reqs):
        if not reqs:
            return []
        return [r.strip().lower() for r in reqs if isinstance(r, str)]

    @staticmethod
    def to_json(doc):
        if not doc:
            return None

        return {
            "_id": str(doc["_id"]),
            "title": doc.get("title"),
            "description": doc.get("description"),
            "requirements": doc.get("requirements", []),

            "recruiter_id": str(doc.get("recruiter_id")),

            "experience_level": doc.get("experience_level"),
            "location": doc.get("location"),
            "job_type": doc.get("job_type"),

            "status": doc.get("status"),

            "created_at": doc.get("created_at").isoformat()
        }