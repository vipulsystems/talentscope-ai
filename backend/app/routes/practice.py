# backend/app/routes/practice.py
# backend/app/routes/practice.py

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
import random, uuid, os

from app.extensions import mongo
from app.models.analysis_result import AnalysisResult

bp = Blueprint("practice", __name__)


# ===================== QUESTIONS =====================

@bp.route("/questions", methods=["GET"])
def get_practice_questions():
    questions = list(mongo.db.practice_questions.find())

    return jsonify([
        {
            "_id": str(q["_id"]),
            "text": q.get("text"),
            "category": q.get("category")
        }
        for q in questions
    ]), 200


# ===================== PRACTICE ANALYSIS =====================

@bp.route("/analyze", methods=["POST"])
@jwt_required()
def analyze_practice():

    candidate_id = get_jwt_identity()

    if not ObjectId.is_valid(candidate_id):
        return jsonify({"msg": "Invalid user"}), 400

    video = request.files.get("video")

    interview_id = f"practice-{uuid.uuid4().hex}"

    # ---------- Save video ----------
    video_path = None

    if video:
        upload_dir = os.path.join(current_app.instance_path, "uploads/practice_videos")
        os.makedirs(upload_dir, exist_ok=True)

        ext = os.path.splitext(video.filename)[1]
        filename = f"{interview_id}{ext}"

        video_path = os.path.join(upload_dir, filename)
        video.save(video_path)

    # ---------- Mock Analysis (clearly structured) ----------
    result = {
        "emotion_score": round(random.uniform(0.5, 0.9), 2),
        "speech_score": round(random.uniform(0.5, 0.85), 2),
        "sentiment_score": round(random.uniform(0.5, 0.9), 2),
        "resume_match": {
            "similarity_score": round(random.uniform(40, 80), 2),
            "requirements_matched": ["communication", "confidence"]
        }
    }

    # ---------- Save in one step ----------
    saved = AnalysisResult.create(
        interview_id=interview_id,
        candidate_id=candidate_id,
        emotion_score=result["emotion_score"],
        speech_score=result["speech_score"],
        sentiment_score=result["sentiment_score"],
        resume_match=result["resume_match"]
    )

    # attach metadata cleanly
    mongo.db.analysis_results.update_one(
        {"_id": ObjectId(saved["_id"])},
        {"$set": {
            "is_practice": True,
            "video_path": video_path
        }}
    )

    return jsonify({
        "msg": "Practice analysis completed",
        "data": saved
    }), 200