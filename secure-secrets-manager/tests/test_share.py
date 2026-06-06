from cryptography.fernet import Fernet
from app import create_app

class TestConfig:
    SECRET_KEY = "test"
    JWT_SECRET_KEY = "test-jwt"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FERNET_KEY = Fernet.generate_key().decode()
    SECRETS_DIR = "/tmp/test_secrets_manager_share"
    SHARE_TOKEN_TTL_MINUTES = 15
    TESTING = True

def test_one_time_share_link():
    app = create_app(TestConfig)
    client = app.test_client()

    client.post("/register", json={"username": "noy", "password": "Password123"})
    token = client.post("/login", json={"username": "noy", "password": "Password123"}).get_json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    created = client.post("/secrets", json={"name": "api", "value": "secret-value"}, headers=headers)
    secret_id = created.get_json()["secret"]["id"]

    shared = client.post(f"/secrets/{secret_id}/share", headers=headers)
    assert shared.status_code == 201
    share_url = shared.get_json()["share_url"]

    first = client.get(share_url)
    assert first.status_code == 200
    assert first.get_json()["secret"]["value"] == "secret-value"

    second = client.get(share_url)
    assert second.status_code == 410
