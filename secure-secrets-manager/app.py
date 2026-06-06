from flask import Flask, jsonify
from config import Config
from extensions import db, limiter

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    limiter.init_app(app)

    from models.user import User
    from models.secret import Secret
    from models.share_token import ShareToken

    from routes.auth import auth_bp
    from routes.secrets import secrets_bp
    from routes.share import share_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(secrets_bp)
    app.register_blueprint(share_bp)

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(429)
    def rate_limit(_):
        return jsonify({"error": "Too many requests"}), 429

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
