from datetime import datetime, timedelta, timezone
import hashlib
import secrets as py_secrets
from flask import Blueprint, request, jsonify, g, current_app
from extensions import db, limiter
from models.secret import Secret
from models.share_token import ShareToken
from utils.auth import token_required
from utils.encryption import write_encrypted_secret, read_encrypted_secret, delete_secret_file

secrets_bp = Blueprint("secrets", __name__)

def audit(event: str, user_id: int, secret_id=None):
    current_app.logger.info("audit event=%s user_id=%s secret_id=%s", event, user_id, secret_id)

def normalize_tags(tags):
    if isinstance(tags, list):
        return ",".join(str(tag).strip() for tag in tags if str(tag).strip())
    if isinstance(tags, str):
        return tags
    return ""

@secrets_bp.post("/secrets")
@token_required
@limiter.limit("30 per minute")
def create_secret():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    value = data.get("value")
    description = str(data.get("description", "")).strip()
    tags = normalize_tags(data.get("tags", ""))

    if not name or not isinstance(value, str) or value == "":
        return jsonify({"error": "name and value are required"}), 400

    secret = Secret(
        owner_id=g.current_user.id,
        name=name,
        description=description,
        tags=tags,
        file_path="pending",
    )
    db.session.add(secret)
    db.session.commit()

    secret.file_path = write_encrypted_secret(secret.id, value)
    db.session.commit()
    audit("secret_created", g.current_user.id, secret.id)

    return jsonify({"message": "Secret stored", "secret": secret.to_dict()}), 201

@secrets_bp.get("/secrets")
@token_required
def list_secrets():
    secrets = Secret.query.filter_by(owner_id=g.current_user.id).order_by(Secret.created_at.desc()).all()
    return jsonify({"secrets": [secret.to_dict() for secret in secrets]}), 200

@secrets_bp.get("/secrets/<int:secret_id>")
@token_required
@limiter.limit("60 per minute")
def get_secret(secret_id):
    secret = Secret.query.filter_by(id=secret_id, owner_id=g.current_user.id).first()
    if not secret:
        return jsonify({"error": "Secret not found"}), 404

    value = read_encrypted_secret(secret.file_path)
    audit("secret_read", g.current_user.id, secret.id)
    result = secret.to_dict()
    result["value"] = value
    return jsonify({"secret": result}), 200

@secrets_bp.delete("/secrets/<int:secret_id>")
@token_required
def delete_secret(secret_id):
    secret = Secret.query.filter_by(id=secret_id, owner_id=g.current_user.id).first()
    if not secret:
        return jsonify({"error": "Secret not found"}), 404

    delete_secret_file(secret.file_path)
    db.session.delete(secret)
    db.session.commit()
    audit("secret_deleted", g.current_user.id, secret_id)

    return jsonify({"message": "Secret deleted"}), 200

@secrets_bp.put("/secrets/<int:secret_id>")
@token_required
def update_secret_metadata(secret_id):
    secret = Secret.query.filter_by(id=secret_id, owner_id=g.current_user.id).first()
    if not secret:
        return jsonify({"error": "Secret not found"}), 404

    data = request.get_json(silent=True) or {}
    if "name" in data:
        new_name = str(data["name"]).strip()
        if not new_name:
            return jsonify({"error": "name cannot be empty"}), 400
        secret.name = new_name

    if "description" in data:
        secret.description = str(data["description"]).strip()

    if "tags" in data:
        secret.tags = normalize_tags(data["tags"])

    db.session.commit()
    audit("secret_metadata_updated", g.current_user.id, secret.id)

    return jsonify({"message": "Secret updated", "secret": secret.to_dict()}), 200

@secrets_bp.post("/secrets/<int:secret_id>/share")
@token_required
@limiter.limit("20 per minute")
def share_secret(secret_id):
    secret = Secret.query.filter_by(id=secret_id, owner_id=g.current_user.id).first()
    if not secret:
        return jsonify({"error": "Secret not found"}), 404

    raw_token = py_secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
    ttl = current_app.config["SHARE_TOKEN_TTL_MINUTES"]

    share_token = ShareToken(
        token_hash=token_hash,
        secret_id=secret.id,
        owner_id=g.current_user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=ttl),
    )
    db.session.add(share_token)
    db.session.commit()
    audit("share_link_created", g.current_user.id, secret.id)

    return jsonify({
        "share_url": f"/share/{raw_token}",
        "expires_in_minutes": ttl,
        "one_time": True
    }), 201
