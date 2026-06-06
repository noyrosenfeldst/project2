import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-jwt-secret-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'data' / 'app.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FERNET_KEY = os.getenv("FERNET_KEY")
    SECRETS_DIR = os.getenv("SECRETS_DIR", str(BASE_DIR / "data" / "secrets"))
    SHARE_TOKEN_TTL_MINUTES = int(os.getenv("SHARE_TOKEN_TTL_MINUTES", "15"))
