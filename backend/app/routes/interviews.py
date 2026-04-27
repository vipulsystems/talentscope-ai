# backend/app/routes/interviews.py

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app.extensions import mongo
from app.models.interview import Interview

bp = Blueprint("interviews", __name__)


# ===================== HELPERS =====================

def _get_user_id():
    identity = get_jwt_identity()
    if isinstance(identity, dict):
        return identity.get("user_id") or identity.get("id") or identity.get("sub")
    return identity


def _safe_object_id(value):
    return ObjectId(value) if ObjectId.is_valid(value) else None


# ===================== CANDIDATE INTERVIEWS =====================

@bp.route("/candidate", methods=["GET"])
@jwt_required()
def get_candidate_interviews():
    user_id = _get_user_id()
    candidate_oid = _safe_object_id(user_id)

    if not candidate_oid:
        return jsonify({"msg": "Invalid user identity"}), 401

    pipeline = [
        {"$match": {"candidate_id": candidate_oid}},
        {"$lookup": {"from": "jobs", "localField": "job_id", "foreignField": "_id", "as": "job"}},
        {"$unwind": "$job"},
        {"$lookup": {"from": "analysis_results", "localField": "_id", "foreignField": "interview_id", "as": "analysis"}},
        {
            "$project": {
                "_id": 1,
                "job_id": 1,
                "job_title": "$job.title",
                "candidate_id": 1,
                "recruiter_id": 1,
                "scheduled_at": 1,
                "status": 1,
                "analysis_available": {"$gt": [{"$size": "$analysis"}, 0]}
            }
        },
        {"$sort": {"scheduled_at": -1}}
    ]

    interviews = list(mongo.db.interviews.aggregate(pipeline))

    return jsonify([
        {
            "id": str(i["_id"]),
            "job_id": str(i["job_id"]),
            "job_title": i["job_title"],
            "candidate_id": str(i["candidate_id"]),
            "recruiter_id": str(i["recruiter_id"]),
            "scheduled_at": i["scheduled_at"].isoformat(),
            "status": i.get("status", "scheduled"),
            "analysis_available": i["analysis_available"]
        }
        for i in interviews
    ]), 200


# ===================== RECRUITER INTERVIEWS =====================

@bp.route("/recruiter", methods=["GET"])
@jwt_required()
def get_recruiter_interviews():
    recruiter_oid = _safe_object_id(_get_user_id())

    if not recruiter_oid:
        return jsonify({"msg": "Invalid user identity"}), 401

    user = mongo.db.users.find_one({"_id": recruiter_oid})
    if not user or user.get("role") != "recruiter":
        return jsonify({"msg": "Unauthorized"}), 403

    pipeline = [
        {"$match": {"recruiter_id": recruiter_oid}},
        {"$lookup": {"from": "jobs", "localField": "job_id", "foreignField": "_id", "as": "job"}},
        {"$unwind": "$job"},
        {"$lookup": {"from": "users", "localField": "candidate_id", "foreignField": "_id", "as": "candidate"}},
        {"$unwind": "$candidate"},
        {
            "$project": {
                "_id": 1,
                "job_id": 1,
                "job_title": "$job.title",
                "candidate_id": 1,
                "candidate_name": "$candidate.name",
                "scheduled_at": 1,
                "status": 1
            }
        },
        {"$sort": {"scheduled_at": -1}}
    ]

    interviews = list(mongo.db.interviews.aggregate(pipeline))

    return jsonify([
        {
            "id": str(i["_id"]),
            "job_id": str(i["job_id"]),
            "job_title": i["job_title"],
            "candidate_id": str(i["candidate_id"]),
            "candidate_name": i["candidate_name"],
            "scheduled_at": i["scheduled_at"].isoformat(),
            "status": i.get("status", "scheduled")
        }
        for i in interviews
    ]), 200


# ===================== SCHEDULE =====================

@bp.route("", methods=["POST"])
@jwt_required()
def schedule_interview():
    recruiter_oid = _safe_object_id(_get_user_id())

    if not recruiter_oid:
        return jsonify({"msg": "Invalid user identity"}), 401

    user = mongo.db.users.find_one({"_id": recruiter_oid})
    if not user or user.get("role") != "recruiter":
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json() or {}

    job_id = data.get("job_id")
    candidate_id = data.get("candidate_id")
    scheduled_at = data.get("scheduled_at")

    if not job_id or not candidate_id or not scheduled_at:
        return jsonify({"msg": "Missing required fields"}), 400

    interview = Interview.schedule_interview(
        job_id=job_id,
        candidate_id=candidate_id,
        recruiter_id=str(recruiter_oid),
        scheduled_at=scheduled_at
    )

    return jsonify({
        "msg": "Interview scheduled",
        "interview": interview
    }), 201


# ===================== UPDATE STATUS =====================

@bp.route("/<interview_id>/status", methods=["PUT"])
@jwt_required()
def update_interview_status(interview_id):

    if not ObjectId.is_valid(interview_id):
        return jsonify({"msg": "Invalid interview ID"}), 400

    recruiter_oid = _safe_object_id(_get_user_id())

    user = mongo.db.users.find_one({"_id": recruiter_oid})
    if not user or user.get("role") != "recruiter":
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json() or {}
    status = data.get("status")

    allowed = ["scheduled", "in_progress", "completed", "cancelled"]

    if status not in allowed:
        return jsonify({"msg": "Invalid status"}), 400

    updated = Interview.update_interview(interview_id, {"status": status})

    if not updated:
        return jsonify({"msg": "Interview not found"}), 404

    return jsonify({
        "msg": "Interview updated",
        "interview": updated
    }), 200