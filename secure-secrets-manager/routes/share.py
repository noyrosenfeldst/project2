from datetime import datetime, timezone
import hashlib
from flask import Blueprint, jsonify, current_app
from extensions import db, limiter
from models.share_token import ShareToken
from utils.encryption import read_encrypted_secret

share_bp = Blueprint("share", __name__)

def audit(event: str, owner_id: int, secret_id=None):
    current_app.logger.info("audit event=%s owner_id=%s secret_id=%s", event, owner_id, secret_id)

@share_bp.get("/share/<token>")
@limiter.limit("10 per minute")
def use_share_token(token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    share_token = ShareToken.query.filter_by(token_hash=token_hash).first()

    if not share_token or share_token.used or share_token.is_expired():
        return jsonify({"error": "Share link is invalid, expired, or already used"}), 410

    secret = share_token.secret
    if not secret:
        return jsonify({"error": "Secret not found"}), 404

    value = read_encrypted_secret(secret.file_path)
    share_token.used = True
    db.session.commit()

    audit("share_link_used", share_token.owner_id, secret.id)

    return jsonify({
        "secret": {
            "name": secret.name,
            "description": secret.description,
            "tags": [tag.strip() for tag in secret.tags.split(",") if tag.strip()],
            "value": value
        }
    }), 200
