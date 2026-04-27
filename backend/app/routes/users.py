# backend/app/routes/users.py

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from bson import ObjectId

from app.extensions import mongo
from app.models.users import User

bp = Blueprint("users", __name__)


# ===================== HELPERS =====================

def _get_user():
    user_id = get_jwt_identity()

    if not ObjectId.is_valid(user_id):
        return None

    return mongo.db.users.find_one({"_id": ObjectId(user_id)})


# ===================== GET CANDIDATE PROFILE =====================

@bp.route("/candidate/<candidate_id>", methods=["GET"])
@jwt_required()
def get_candidate_profile(candidate_id):

    user = _get_user()

    if not user or user.get("role") != "recruiter":
        return jsonify({"msg": "Access denied"}), 403

    if not ObjectId.is_valid(candidate_id):
        return jsonify({"msg": "Invalid candidate ID"}), 400

    candidate = User.find_by_id(candidate_id)

    if not candidate or candidate.get("role") != "candidate":
        return jsonify({"msg": "Candidate not found"}), 404

    return jsonify({
        "candidate": User.to_json(candidate)
    }), 200


# ===================== LIST USERS =====================

@bp.route("", methods=["GET"])
@jwt_required()
def list_users():

    user = _get_user()

    if not user or user.get("role") not in ["recruiter", "admin"]:
        return jsonify({"msg": "Access denied"}), 403

    # pagination (optional but important)
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 10))
    skip = (page - 1) * limit

    users = mongo.db.users.find().skip(skip).limit(limit)

    return jsonify({
        "users": [User.to_json(u) for u in users],
        "page": page,
        "limit": limit
    }), 200