# backend/app/models/analysis_result.py
# backend/app/models/analysis_result.py

from app.extensions import mongo
from bson import ObjectId
from datetime import datetime


class AnalysisResult:

    @staticmethod
    def create(
        interview_id,
        candidate_id,
        pipeline_result  # 👈 full pipeline output
    ):
        scores = pipeline_result.get("scores", {})

        doc = {
            "interview_id": ObjectId(interview_id) if ObjectId.is_valid(interview_id) else interview_id,
            "candidate_id": ObjectId(candidate_id) if ObjectId.is_valid(candidate_id) else candidate_id,

            # ---------- Core Scores ----------
            "overall_score": scores.get("overall"),

            "emotion": scores.get("emotion", {}),
            "speech": scores.get("speech", {}),
            "sentiment": scores.get("sentiment", {}),
            "resume": scores.get("resume", {}),

            # ---------- Extracted fields ----------
            "resume_similarity": scores.get("resume", {}).get("similarity_score", 0),

            # ---------- Transcript ----------
            "transcript": pipeline_result.get("transcript", ""),

            "created_at": datetime.utcnow()
        }

        result = mongo.db.analysis_results.insert_one(doc)
        doc["_id"] = result.inserted_id

        return AnalysisResult.to_json(doc)

    @staticmethod
    def get_by_interview(interview_id):
        iid = ObjectId(interview_id) if ObjectId.is_valid(interview_id) else interview_id
        docs = mongo.db.analysis_results.find({"interview_id": iid}).sort("created_at", -1)
        return [AnalysisResult.to_json(d) for d in docs]

    @staticmethod
    def get_by_candidate(candidate_id):
        cid = ObjectId(candidate_id) if ObjectId.is_valid(candidate_id) else candidate_id
        docs = mongo.db.analysis_results.find({"candidate_id": cid}).sort("created_at", -1)
        return [AnalysisResult.to_json(d) for d in docs]

    # ---------- helpers ----------

    @staticmethod
    def to_json(doc):
        if not doc:
            return None

        return {
            "_id": str(doc["_id"]),
            "interview_id": str(doc["interview_id"]),
            "candidate_id": str(doc["candidate_id"]),

            # ---------- Scores ----------
            "overall_score": doc.get("overall_score"),
            "emotion": doc.get("emotion"),
            "speech": doc.get("speech"),
            "sentiment": doc.get("sentiment"),
            "resume": doc.get("resume"),

            "resume_similarity": doc.get("resume_similarity"),

            # ---------- Transcript ----------
            "transcript": doc.get("transcript"),

            "createdAt": doc.get("created_at").isoformat()
        }