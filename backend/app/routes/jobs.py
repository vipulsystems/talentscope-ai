# backend/app/routes/jobs.py

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app.models.job import Job
from app.extensions import mongo

bp = Blueprint("jobs", __name__)  # ✅ Removed duplicate prefix


# ===================== HELPERS =====================

def _get_recruiter():
    user_id = get_jwt_identity()

    if not ObjectId.is_valid(user_id):
        return None

    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})

    if not user or user.get("role") != "recruiter":
        return None

    return user


# ===================== RECRUITER JOBS =====================

@bp.route("/recruiter", methods=["GET"])
@jwt_required()
def get_recruiter_jobs():

    user = _get_recruiter()
    if not user:
        return jsonify({"msg": "Unauthorized"}), 403

    jobs = mongo.db.jobs.find({"recruiter_id": user["_id"]})

    return jsonify([
        Job.to_json(j) for j in jobs
    ]), 200


# ===================== CREATE JOB =====================

@bp.route("", methods=["POST"])
@jwt_required()
def create_job():

    user = _get_recruiter()
    if not user:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json() or {}

    title = data.get("title")
    description = data.get("description")
    requirements = data.get("requirements", [])

    if not title or not description:
        return jsonify({"msg": "Missing required fields"}), 400

    job = Job.create_job(
        title=title,
        description=description,
        requirements=requirements,
        recruiter_id=str(user["_id"])
    )

    return jsonify({
        "msg": "Job created successfully",
        "job": job
    }), 201


# ===================== GET ALL JOBS =====================

@bp.route("", methods=["GET"])
def get_jobs():

    jobs = mongo.db.jobs.find({"status": "open"})

    return jsonify([
        Job.to_json(j) for j in jobs
    ]), 200


# ===================== GET SINGLE JOB =====================

@bp.route("/<job_id>", methods=["GET"])
def get_job(job_id):

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    job = Job.get_job_by_id(job_id)

    if not job:
        return jsonify({"msg": "Job not found"}), 404

    return jsonify(job), 200


# ===================== UPDATE JOB =====================

@bp.route("/<job_id>", methods=["PUT"])
@jwt_required()
def update_job(job_id):

    user = _get_recruiter()
    if not user:
        return jsonify({"msg": "Unauthorized"}), 403

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    job = Job.get_job_by_id(job_id)

    if not job:
        return jsonify({"msg": "Job not found"}), 404

    if job["recruiter_id"] != str(user["_id"]):
        return jsonify({"msg": "Forbidden"}), 403

    data = request.get_json() or {}

    updated = Job.update_job(job_id, data)

    return jsonify({
        "msg": "Job updated successfully",
        "job": updated
    }), 200


# ===================== DELETE JOB =====================

@bp.route("/<job_id>", methods=["DELETE"])
@jwt_required()
def delete_job(job_id):

    user = _get_recruiter()
    if not user:
        return jsonify({"msg": "Unauthorized"}), 403

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    job = Job.get_job_by_id(job_id)

    if not job:
        return jsonify({"msg": "Job not found"}), 404

    if job["recruiter_id"] != str(user["_id"]):
        return jsonify({"msg": "Forbidden"}), 403

    Job.delete_job(job_id)

    return jsonify({"msg": "Job deleted successfully"}), 200