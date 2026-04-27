# backend/app/routes/recruiter.py

from flask import Blueprint, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId
import os

from app.extensions import mongo

bp = Blueprint("recruiter", __name__)


# ===================== HELPERS =====================

def _get_recruiter_id():
    user_id = get_jwt_identity()
    return ObjectId(user_id) if ObjectId.is_valid(user_id) else None


# ===================== OVERVIEW =====================

@bp.route("/overview", methods=["GET"])
@jwt_required()
def recruiter_overview():

    recruiter_id = _get_recruiter_id()
    if not recruiter_id:
        return jsonify({"msg": "Invalid user"}), 400

    job_ids = [
        j["_id"] for j in mongo.db.jobs.find({"recruiter_id": recruiter_id})
    ]

    applications_count = mongo.db.applications.count_documents({
        "job_id": {"$in": job_ids}
    })

    shortlisted_count = mongo.db.applications.count_documents({
        "job_id": {"$in": job_ids},
        "status": {"$regex": "^shortlisted$", "$options": "i"}
    })

    interviews_count = mongo.db.interviews.count_documents({
        "recruiter_id": recruiter_id
    })

    return jsonify({
        "jobs": len(job_ids),
        "applications": applications_count,
        "interviews": interviews_count,
        "shortlisted": shortlisted_count
    }), 200


# ===================== RECENT APPLICATIONS =====================

@bp.route("/recent-applications", methods=["GET"])
@jwt_required()
def recruiter_recent_applications():

    recruiter_id = _get_recruiter_id()
    if not recruiter_id:
        return jsonify({"msg": "Invalid user"}), 400

    pipeline = [
        {"$match": {"recruiter_id": recruiter_id}},
        {
            "$lookup": {
                "from": "jobs",
                "localField": "_id",
                "foreignField": "recruiter_id",
                "as": "jobs"
            }
        }
    ]

    jobs = list(mongo.db.jobs.find({"recruiter_id": recruiter_id}))
    job_ids = [j["_id"] for j in jobs]

    apps_pipeline = [
        {"$match": {"job_id": {"$in": job_ids}}},
        {"$sort": {"applied_at": -1}},
        {"$limit": 6},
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
                "status": 1,
                "applied_at": 1,
                "candidate_name": "$candidate.name",
                "job_title": "$job.title"
            }
        }
    ]

    apps = list(mongo.db.applications.aggregate(apps_pipeline))

    return jsonify([
        {
            "_id": str(a["_id"]),
            "candidate_name": a.get("candidate_name"),
            "job_title": a.get("job_title"),
            "status": a.get("status"),
            "applied_at": a.get("applied_at").isoformat() if a.get("applied_at") else None
        }
        for a in apps
    ]), 200


# ===================== VIDEO DOWNLOAD =====================

@bp.route("/download/video/<filename>", methods=["GET"])
@jwt_required()
def download_video(filename):

    upload_dir = os.path.join(current_app.instance_path, "uploads/videos")

    try:
        return send_from_directory(upload_dir, filename, as_attachment=True)
    except FileNotFoundError:
        return jsonify({"msg": "Video not found"}), 404