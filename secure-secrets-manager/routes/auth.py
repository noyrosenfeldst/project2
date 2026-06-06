from flask import Blueprint, request, jsonify
from extensions import db, limiter
from models.user import User
from utils.auth import create_token

auth_bp = Blueprint("auth", __name__)

def valid_password(password: str) -> bool:
    return isinstance(password, str) and len(password) >= 8

@auth_bp.post("/register")
@limiter.limit("5 per minute")
def register():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip().lower()
    password = data.get("password", "")

    if not username or not valid_password(password):
        return jsonify({"error": "Username is required and password must be at least 8 characters"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 409

    user = User(username=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201

@auth_bp.post("/login")
@limiter.limit("10 per minute")
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid username or password"}), 401

    return jsonify({"token": create_token(user.id)}), 200
