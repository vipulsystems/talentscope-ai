# backend/app/models/application.py
import os
from datetime import datetime
from bson import ObjectId
from werkzeug.utils import secure_filename
from app.extensions import mongo
from app.utils.resume_parser import extract_resume_text
from app.models.resume_match import match_resume_to_jd
import uuid


class Application:

    @staticmethod
    def apply(candidate_id, job_id, resume_file, upload_folder):
        try:
            job_oid = ObjectId(job_id)
            candidate_oid = ObjectId(candidate_id)
        except Exception:
            return None

        job = mongo.db.jobs.find_one({"_id": job_oid})
        candidate = mongo.db.users.find_one({"_id": candidate_oid})

        if not job or not candidate:
            return None

        # ---------- Save Resume ----------
        ext = os.path.splitext(resume_file.filename)[1]
        filename = f"{uuid.uuid4().hex}{ext}"

        os.makedirs(upload_folder, exist_ok=True)
        resume_path = os.path.join(upload_folder, secure_filename(filename))

        resume_file.save(resume_path)

        # ---------- Extract Resume Text ----------
        resume_text = extract_resume_text(resume_path)

        # ---------- Resume Matching ----------
        resume_match = match_resume_to_jd(
            resume_text,
            job.get("requirements", [])
        )

        # ---------- Store Application ----------
        application = {
            "candidate_id": candidate_oid,
            "job_id": job_oid,
            "status": "pending",
            "applied_at": datetime.utcnow(),
            "resume_filename": filename,
            "resume_match": resume_match,
        }

        res = mongo.db.applications.insert_one(application)

        return {
            "id": str(res.inserted_id),
            "job_id": str(job_oid),
            "status": "pending",
            "resume_match": resume_match,
        }

    @staticmethod
    def get_by_job(job_id):
        jid = ObjectId(job_id)
        docs = mongo.db.applications.find({"job_id": jid})
        return [Application.to_json(d) for d in docs]

    @staticmethod
    def get_by_candidate(candidate_id):
        cid = ObjectId(candidate_id)
        docs = mongo.db.applications.find({"candidate_id": cid})
        return [Application.to_json(d) for d in docs]

    @staticmethod
    def update_status(application_id, status):
        mongo.db.applications.update_one(
            {"_id": ObjectId(application_id)},
            {"$set": {"status": status}}
        )
        return Application.get_by_id(application_id)

    @staticmethod
    def add_feedback(application_id, feedback):
        mongo.db.applications.update_one(
            {"_id": ObjectId(application_id)},
            {"$set": {"feedback": feedback}}
        )
        return Application.get_by_id(application_id)

    @staticmethod
    def get_by_id(application_id):
        doc = mongo.db.applications.find_one(
            {"_id": ObjectId(application_id)}
        )
        return Application.to_json(doc) if doc else None

    @staticmethod
    def get_statistics_for_job(job_id, threshold=60):
        apps = Application.get_by_job(job_id)
        stats = {"total": len(apps), "relevant": 0, "irrelevant": 0}

        for a in apps:
            score = a.get("resume_match", {}).get("similarity_score", 0)
            if score >= threshold:
                stats["relevant"] += 1
            else:
                stats["irrelevant"] += 1

        return stats

    # ---------- helpers ----------

    @staticmethod
    def to_json(doc):
        if not doc:
            return None

        candidate = mongo.db.users.find_one({"_id": doc["candidate_id"]})
        job = mongo.db.jobs.find_one({"_id": doc["job_id"]})

        return {
            "_id": str(doc["_id"]),
            "candidate_id": str(doc["candidate_id"]),
            "job_id": str(doc["job_id"]),
            "job_title": job.get("title") if job else None,
            "candidate_name": candidate.get("name") if candidate else None,
            "candidate_email": candidate.get("email") if candidate else None,
            "resume_match": doc.get("resume_match", {}),
            "resume_filename": doc.get("resume_filename"),
            "status": doc.get("status"),
            "applied_at": doc.get("applied_at").isoformat(),
            "feedback": doc.get("feedback")
        }