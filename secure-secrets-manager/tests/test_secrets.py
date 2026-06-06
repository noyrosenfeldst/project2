from cryptography.fernet import Fernet
from app import create_app

class TestConfig:
    SECRET_KEY = "test"
    JWT_SECRET_KEY = "test-jwt"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FERNET_KEY = Fernet.generate_key().decode()
    SECRETS_DIR = "/tmp/test_secrets_manager"
    SHARE_TOKEN_TTL_MINUTES = 15
    TESTING = True

def get_token(client):
    client.post("/register", json={"username": "noy", "password": "Password123"})
    res = client.post("/login", json={"username": "noy", "password": "Password123"})
    return res.get_json()["token"]

def test_secret_flow():
    app = create_app(TestConfig)
    client = app.test_client()
    token = get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post("/secrets", json={
        "name": "github",
        "value": "ghp_secret",
        "description": "GitHub API key",
        "tags": ["dev", "api"]
    }, headers=headers)
    assert res.status_code == 201
    secret_id = res.get_json()["secret"]["id"]

    res = client.get(f"/secrets/{secret_id}", headers=headers)
    assert res.status_code == 200
    assert res.get_json()["secret"]["value"] == "ghp_secret"

    res = client.put(f"/secrets/{secret_id}", json={"description": "updated"}, headers=headers)
    assert res.status_code == 200

    res = client.delete(f"/secrets/{secret_id}", headers=headers)
    assert res.status_code == 200
