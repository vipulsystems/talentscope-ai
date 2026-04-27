# backend/app/routes/auth_routes.py

from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from bson import ObjectId

from app.models.users import User

bp = Blueprint("auth", __name__)


# ---------------- REGISTER ----------------

@bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password")
    name = data.get("name")
    role = data.get("role", "candidate")

    if not email or not password or not name:
        return jsonify({"msg": "Missing required fields"}), 400

    if role not in ["candidate", "recruiter"]:
        return jsonify({"msg": "Invalid role"}), 400

    if len(password) < 6:
        return jsonify({"msg": "Password must be at least 6 characters"}), 400

    user = User.create_user(
        email=email,
        password=password,
        role=role,
        name=name
    )

    if not user:
        return jsonify({"msg": "User already exists or invalid data"}), 400

    return jsonify({
        "msg": "User registered successfully",
        "user": user
    }), 201


# ---------------- LOGIN ----------------

@bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = (data.get("email") or "").strip().lower()
    password = data.get("password")

    if not email or not password:
        return jsonify({"msg": "Email and password required"}), 400

    user_doc = User.find_by_email(email)

    if not user_doc or not User.verify_password(user_doc, password):
        return jsonify({"msg": "Invalid credentials"}), 401

    token = create_access_token(identity=str(user_doc["_id"]))

    return jsonify({
        "msg": "Login successful",
        "access_token": token,
        "user": User.to_json(user_doc)
    }), 200


# ---------------- CURRENT USER ----------------

@bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    user_id = get_jwt_identity()

    if not ObjectId.is_valid(user_id):
        return jsonify({"msg": "Invalid user"}), 400

    user = User.find_by_id(user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    return jsonify({"user": User.to_json(user)}), 200


# ---------------- UPDATE PROFILE ----------------

@bp.route("/profile", methods=["PUT"])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()

    if not ObjectId.is_valid(user_id):
        return jsonify({"msg": "Invalid user"}), 400

    data = request.get_json() or {}

    # prevent updating restricted fields
    forbidden = {"_id", "email", "password_hash", "role"}
    update_doc = {k: v for k, v in data.items() if k not in forbidden}

    mongo.db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_doc}
    )

    user = User.find_by_id(user_id)

    return jsonify({
        "msg": "Profile updated",
        "user": User.to_json(user)
    }), 200