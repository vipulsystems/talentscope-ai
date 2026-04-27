# backend/app/models/interview.py
# backend/app/models/interview.py

from app.extensions import mongo
from bson import ObjectId
from datetime import datetime


class Interview:

    @staticmethod
    def schedule_interview(job_id, candidate_id, recruiter_id, scheduled_at):
        interview = {
            "job_id": ObjectId(job_id) if ObjectId.is_valid(job_id) else job_id,
            "candidate_id": ObjectId(candidate_id) if ObjectId.is_valid(candidate_id) else candidate_id,
            "recruiter_id": ObjectId(recruiter_id) if ObjectId.is_valid(recruiter_id) else recruiter_id,

            "scheduled_at": Interview._parse_datetime(scheduled_at),

            # ---------- Lifecycle ----------
            "status": "scheduled",

            # ---------- Media ----------
            "video_url": None,
            "duration": None,

            # ---------- Analysis ----------
            "analysis_id": None,

            "created_at": datetime.utcnow()
        }

        result = mongo.db.interviews.insert_one(interview)
        interview["_id"] = result.inserted_id
        return Interview.to_json(interview)

    @staticmethod
    def get_interviews_for_candidate(candidate_id):
        cid = ObjectId(candidate_id) if ObjectId.is_valid(candidate_id) else candidate_id
        docs = mongo.db.interviews.find({"candidate_id": cid}).sort("scheduled_at", -1)
        return [Interview.to_json(d) for d in docs]

    @staticmethod
    def get_interviews_for_recruiter(recruiter_id):
        rid = ObjectId(recruiter_id) if ObjectId.is_valid(recruiter_id) else recruiter_id
        docs = mongo.db.interviews.find({"recruiter_id": rid}).sort("scheduled_at", -1)
        return [Interview.to_json(d) for d in docs]

    @staticmethod
    def get_interview_by_id(interview_id):
        if not ObjectId.is_valid(interview_id):
            return None

        doc = mongo.db.interviews.find_one({"_id": ObjectId(interview_id)})
        return Interview.to_json(doc) if doc else None

    @staticmethod
    def update_interview(interview_id, data):
        if not ObjectId.is_valid(interview_id):
            return None

        if "scheduled_at" in data:
            data["scheduled_at"] = Interview._parse_datetime(data["scheduled_at"])

        mongo.db.interviews.update_one(
            {"_id": ObjectId(interview_id)},
            {"$set": data}
        )

        return Interview.get_interview_by_id(interview_id)

    @staticmethod
    def update_status(interview_id, status):
        """
        Allowed statuses: scheduled, in_progress, completed, cancelled
        """
        mongo.db.interviews.update_one(
            {"_id": ObjectId(interview_id)},
            {"$set": {"status": status}}
        )
        return Interview.get_interview_by_id(interview_id)

    @staticmethod
    def attach_video(interview_id, video_url, duration=None):
        """
        Save recorded interview video info
        """
        mongo.db.interviews.update_one(
            {"_id": ObjectId(interview_id)},
            {
                "$set": {
                    "video_url": video_url,
                    "duration": duration,
                    "status": "completed"
                }
            }
        )
        return Interview.get_interview_by_id(interview_id)

    @staticmethod
    def attach_analysis(interview_id, analysis_id):
        """
        Link ML analysis result
        """
        mongo.db.interviews.update_one(
            {"_id": ObjectId(interview_id)},
            {"$set": {"analysis_id": ObjectId(analysis_id)}}
        )
        return Interview.get_interview_by_id(interview_id)

    @staticmethod
    def delete_interview(interview_id):
        mongo.db.interviews.delete_one({"_id": ObjectId(interview_id)})
        return True

    # ---------- helpers ----------

    @staticmethod
    def _parse_datetime(value):
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(value)
        except Exception:
            return datetime.utcnow()

    @staticmethod
    def to_json(doc):
        if not doc:
            return None

        return {
            "_id": str(doc["_id"]),
            "job_id": str(doc["job_id"]),
            "candidate_id": str(doc["candidate_id"]),
            "recruiter_id": str(doc["recruiter_id"]),
            "scheduled_at": doc["scheduled_at"].isoformat(),
            "status": doc.get("status", "scheduled"),

            "video_url": doc.get("video_url"),
            "duration": doc.get("duration"),
            "analysis_id": str(doc["analysis_id"]) if doc.get("analysis_id") else None,

            "created_at": doc["created_at"].isoformat()
        }