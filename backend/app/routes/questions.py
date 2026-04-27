# backend/app/routes/questions.py

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app.models.question import Question
from app.extensions import mongo

bp = Blueprint("questions", __name__)


# ===================== HELPERS =====================

def _get_recruiter():
    user_id = get_jwt_identity()

    if not ObjectId.is_valid(user_id):
        return None

    user = mongo.db.users.find_one({"_id": ObjectId(user_id)})

    if not user or user.get("role") != "recruiter":
        return None

    return user


# ===================== GET QUESTIONS =====================

@bp.route("/job/<job_id>", methods=["GET"])
def list_for_job(job_id):

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    qs = Question.get_for_job(job_id)

    return jsonify(qs), 200


# ===================== CREATE QUESTION =====================

@bp.route("", methods=["POST"])
@jwt_required()
def create_question():

    user = _get_recruiter()
    if not user:
        return jsonify({"msg": "Unauthorized"}), 403

    data = request.get_json() or {}

    job_id = data.get("job_id")
    text = data.get("text")
    order = data.get("order", 0)

    # 🔥 New metadata support
    metadata = {
        "type": data.get("type", "behavioral"),
        "difficulty": data.get("difficulty", "medium"),
        "keywords": data.get("keywords", [])
    }

    if not job_id or not text:
        return jsonify({"msg": "job_id and text required"}), 400

    if not ObjectId.is_valid(job_id):
        return jsonify({"msg": "Invalid job ID"}), 400

    # ownership check
    job = mongo.db.jobs.find_one({"_id": ObjectId(job_id)})

    if not job or str(job["recruiter_id"]) != str(user["_id"]):
        return jsonify({"msg": "Forbidden"}), 403

    question = Question.create(job_id, text, order, metadata)

    return jsonify({
        "msg": "Question created",
        "question": question
    }), 201