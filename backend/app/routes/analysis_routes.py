# backend/app/routes/analysis_routes.py

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
import os, uuid

from app.extensions import mongo
from app.models.analysis_result import AnalysisResult
from app.services.ml.pipeline_manager import PipelineManager

bp = Blueprint("analysis", __name__)

pipeline = PipelineManager()


# ---------------- PERFORM ANALYSIS ----------------

@bp.route("/perform", methods=["POST"])
@jwt_required()
def perform_analysis():
    user_id = get_jwt_identity()

    video_file = request.files.get("video")
    interview_id = request.form.get("interviewId")
    candidate_id = request.form.get("candidateId")

    if not video_file or not interview_id or not candidate_id:
        return jsonify({"msg": "Missing required data"}), 400

    if not ObjectId.is_valid(interview_id) or not ObjectId.is_valid(candidate_id):
        return jsonify({"msg": "Invalid IDs"}), 400

    interview = mongo.db.interviews.find_one({"_id": ObjectId(interview_id)})

    if not interview:
        return jsonify({"msg": "Interview not found"}), 404

    if str(interview["candidate_id"]) != candidate_id:
        return jsonify({"msg": "Unauthorized"}), 403

    job = mongo.db.jobs.find_one({"_id": interview["job_id"]})
    candidate = mongo.db.users.find_one({"_id": ObjectId(candidate_id)})

    if not job or not candidate:
        return jsonify({"msg": "Candidate or Job not found"}), 404

    # ---------- Save video ----------
    upload_folder = os.path.join(current_app.instance_path, "uploads")
    os.makedirs(upload_folder, exist_ok=True)

    ext = os.path.splitext(video_file.filename)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    video_path = os.path.join(upload_folder, filename)

    video_file.save(video_path)

    # ---------- Run Pipeline ----------
    result = pipeline.run_analysis(
        video_path,
        resume_text="",
        jd_requirements=job.get("requirements", [])
    )

    if result["status"] != "success":
        return jsonify({"msg": "Analysis failed"}), 500

    # ---------- Save Analysis ----------
    saved = AnalysisResult.create(
        interview_id=interview_id,
        candidate_id=candidate_id,
        pipeline_result=result["data"]
    )

    return jsonify({
        "msg": "Analysis completed",
        "data": saved
    }), 200


# ---------------- GET RESULTS ----------------

@bp.route("/results/<interview_id>", methods=["GET"])
@jwt_required()
def get_results(interview_id):

    if not ObjectId.is_valid(interview_id):
        return jsonify({"msg": "Invalid interview ID"}), 400

    results = AnalysisResult.get_by_interview(interview_id)

    return jsonify(results), 200


# ---------------- RECRUITER REPORTS ----------------

@bp.route("/reports", methods=["GET"])
@jwt_required()
def get_reports():

    recruiter_id = ObjectId(get_jwt_identity())

    interviews = mongo.db.interviews.find({"recruiter_id": recruiter_id})

    interview_ids = [i["_id"] for i in interviews]

    results = mongo.db.analysis_results.find({
        "interview_id": {"$in": interview_ids}
    })

    reports = []

    for r in results:

        candidate = mongo.db.users.find_one({"_id": r["candidate_id"]})
        interview = mongo.db.interviews.find_one({"_id": r["interview_id"]})
        job = mongo.db.jobs.find_one({"_id": interview["job_id"]}) if interview else None

        overall = r.get("overall_score", 0)

        reports.append({
            "_id": str(r["_id"]),
            "candidate_name": candidate.get("name") if candidate else "Unknown",
            "job_title": job.get("title") if job else "—",

            "emotion": r.get("emotion", {}).get("dominant_emotion"),
            "speech_rate": r.get("speech", {}).get("speech_rate"),
            "sentiment": r.get("sentiment", {}).get("label"),

            "resume_match": r.get("resume", {}).get("similarity_score", 0),

            "overall_score": round(overall * 100, 2),

            "recommendation": "Strong Fit" if overall >= 0.7 else "Needs Review"
        })

    return jsonify(reports), 200