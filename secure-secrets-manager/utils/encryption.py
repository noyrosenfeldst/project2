import os
from pathlib import Path
from cryptography.fernet import Fernet
from flask import current_app

def get_fernet() -> Fernet:
    key = current_app.config.get("FERNET_KEY")
    if not key:
        raise RuntimeError("FERNET_KEY is missing. Generate one with: python -c \"from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())\"")
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_text(plain_text: str) -> bytes:
    return get_fernet().encrypt(plain_text.encode("utf-8"))

def decrypt_text(cipher_text: bytes) -> str:
    return get_fernet().decrypt(cipher_text).decode("utf-8")

def write_encrypted_secret(secret_id: int, plain_text: str) -> str:
    secrets_dir = Path(current_app.config["SECRETS_DIR"])
    secrets_dir.mkdir(parents=True, exist_ok=True)
    file_path = secrets_dir / f"secret_{secret_id}.enc"
    encrypted = encrypt_text(plain_text)

    with open(file_path, "wb") as secret_file:
        secret_file.write(encrypted)

    return str(file_path)

def read_encrypted_secret(file_path: str) -> str:
    with open(file_path, "rb") as secret_file:
        encrypted = secret_file.read()
    return decrypt_text(encrypted)

def delete_secret_file(file_path: str) -> None:
    try:
        os.remove(file_path)
    except FileNotFoundError:
        pass
