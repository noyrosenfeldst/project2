import os
from cryptography.fernet import Fernet
from app import create_app, db

class TestConfig:
    SECRET_KEY = "test"
    JWT_SECRET_KEY = "test-jwt"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FERNET_KEY = Fernet.generate_key().decode()
    SECRETS_DIR = "/tmp/test_secrets_manager"
    SHARE_TOKEN_TTL_MINUTES = 15
    TESTING = True

def test_register_and_login():
    app = create_app(TestConfig)
    client = app.test_client()

    res = client.post("/register", json={"username": "noy", "password": "Password123"})
    assert res.status_code == 201

    res = client.post("/login", json={"username": "noy", "password": "Password123"})
    assert res.status_code == 200
    assert "token" in res.get_json()
