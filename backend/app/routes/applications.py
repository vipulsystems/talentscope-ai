# backend/app/routes/applications.py

from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from bson import ObjectId
import os

from app.extensions import mongo
from app.models.application import Application

bp = Blueprint("applications", __name__)


# ===================== HELPERS =====================

def _get_user_id():
    identity = get_jwt_identity()
    if isinstance(identity, dict):
        return identity.get("user_id") or identity.get("id") or identity.get("sub")
    return identity


def _serialize_application(doc):
    return {
        "id": str(doc["_id"]),
        "job_id": str(doc["job_id"]),
        "job_title": doc.get("job_title"),
        "status": doc.get("status", "pending"),
        "feedback": doc.get("feedback"),
        "applied_at": doc.get("applied_at").isoformat() if doc.get("applied_at") else None,
        "resume_filename": doc.get("resume_filename"),
        "resume_match": doc.get("resume_match", {})
    }


# ===================== APPLY =====================

@bp.route("", methods=["POST"])
@jwt_required()
def apply_to_job():
    candidate_id = _get_user_id()

    if not candidate_id:
        return jsonify({"msg": "Unauthorized"}), 401

    job_id = request.form.get("jobId")
    resume = request.files.get("resume")

    if not job_id or not resume:
        return jsonify({"msg": "jobId and resume are required"}), 400

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    # ✅ Instance-based upload folder (production standard)
    upload_folder = os.path.join(current_app.instance_path, "uploads/resumes")

    application = Application.apply(candidate_id, job_id, resume, upload_folder)

    if not application:
        return jsonify({"msg": "Job not found"}), 404

    return jsonify({
        "msg": "Application submitted successfully",
        "application": application
    }), 201


# ===================== CANDIDATE VIEW =====================

@bp.route("/candidate", methods=["GET"])
@jwt_required()
def get_candidate_applications():
    candidate_id = _get_user_id()

    if not candidate_id or not ObjectId.is_valid(candidate_id):
        return jsonify({"msg": "Unauthorized"}), 401

    pipeline = [
        {"$match": {"candidate_id": ObjectId(candidate_id)}},
        {
            "$lookup": {
                "from": "jobs",
                "localField": "job_id",
                "foreignField": "_id",
                "as": "job"
            }
        },
        {"$unwind": "$job"},
        {
            "$project": {
                "_id": 1,
                "job_id": 1,
                "status": 1,
                "feedback": 1,
                "applied_at": 1,
                "resume_filename": 1,
                "resume_match": 1,
                "job_title": "$job.title"
            }
        },
        {"$sort": {"applied_at": -1}}
    ]

    apps = list(mongo.db.applications.aggregate(pipeline))

    return jsonify([_serialize_application(a) for a in apps]), 200


# ===================== RECRUITER VIEW =====================

@bp.route("/job/<job_id>", methods=["GET"])
@jwt_required()
def get_applications_for_job(job_id):

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    pipeline = [
        {"$match": {"job_id": ObjectId(job_id)}},
        {
            "$lookup": {
                "from": "users",
                "localField": "candidate_id",
                "foreignField": "_id",
                "as": "candidate"
            }
        },
        {"$unwind": "$candidate"},
        {
            "$project": {
                "_id": 1,
                "status": 1,
                "applied_at": 1,
                "resume_match": 1,
                "candidate_name": "$candidate.name",
                "candidate_email": "$candidate.email"
            }
        },
        {"$sort": {"applied_at": -1}}
    ]

    apps = list(mongo.db.applications.aggregate(pipeline))

    return jsonify([
        {
            "id": str(a["_id"]),
            "candidate_name": a.get("candidate_name"),
            "candidate_email": a.get("candidate_email"),
            "status": a.get("status"),
            "applied_at": a.get("applied_at").isoformat() if a.get("applied_at") else None,
            "resume_match": a.get("resume_match", {})
        }
        for a in apps
    ]), 200


# ===================== STATUS UPDATE =====================

@bp.route("/<application_id>/status", methods=["PUT"])
@jwt_required()
def update_application_status(application_id):

    if not ObjectId.is_valid(application_id):
        return jsonify({"msg": "Invalid application ID"}), 400

    data = request.get_json() or {}
    status = data.get("status")

    if not status:
        return jsonify({"msg": "status is required"}), 422

    updated = Application.update_status(application_id, status)

    if not updated:
        return jsonify({"msg": "Application not found"}), 404

    return jsonify({
        "msg": "Status updated",
        "application": {
            "id": str(updated["_id"]),
            "status": updated["status"]
        }
    }), 200


# ===================== RESUME DOWNLOAD =====================

@bp.route("/resumes/<filename>", methods=["GET"])
@jwt_required()
def download_resume(filename):

    filename = secure_filename(filename)

    upload_dir = os.path.join(current_app.instance_path, "uploads/resumes")

    try:
        return send_from_directory(upload_dir, filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({"msg": "Resume not found"}), 404