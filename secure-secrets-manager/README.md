# Secure Secrets Manager

A small Flask API for storing encrypted secrets, managing metadata, and sharing secrets through one-time expiring links.

## Main Features

- User registration and login
- Password hashing
- JWT authentication
- Store secrets encrypted at rest
- Secret data is saved in encrypted files using `open()`
- List, retrieve, update, and delete secrets
- One-time expiring share links
- Access control: users can only access their own secrets
- Rate limiting
- Basic audit logging without exposing secret values

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Generate a Fernet encryption key:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Create a `.env` file:

```env
SECRET_KEY=change-this-secret
JWT_SECRET_KEY=change-this-jwt-secret
FERNET_KEY=paste-generated-fernet-key-here
SHARE_TOKEN_TTL_MINUTES=15
```

Run the app:

```bash
python app.py
```

## API Examples

### Register

```bash
curl -X POST http://127.0.0.1:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"noy","password":"Password123"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"noy","password":"Password123"}'
```

### Store a Secret

```bash
curl -X POST http://127.0.0.1:5000/secrets \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN_HERE" \
  -d '{"name":"github token","value":"ghp_example","description":"GitHub API token","tags":["api","github"]}'
```

### Get a Secret

```bash
curl -X GET http://127.0.0.1:5000/secrets/1 \
  -H "Authorization: Bearer TOKEN_HERE"
```

### List Secrets

```bash
curl -X GET http://127.0.0.1:5000/secrets \
  -H "Authorization: Bearer TOKEN_HERE"
```

### Update Metadata

```bash
curl -X PUT http://127.0.0.1:5000/secrets/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN_HERE" \
  -d '{"description":"updated description","tags":["updated","api"]}'
```

### Delete Secret

```bash
curl -X DELETE http://127.0.0.1:5000/secrets/1 \
  -H "Authorization: Bearer TOKEN_HERE"
```

### Create Share Link

```bash
curl -X POST http://127.0.0.1:5000/secrets/1/share \
  -H "Authorization: Bearer TOKEN_HERE"
```

### Use Share Link

```bash
curl -X GET http://127.0.0.1:5000/share/TOKEN_FROM_SHARE_URL
```

## Security Notes

- Secret values are encrypted before being written to files.
- Secret values are never written to logs.
- JWT is required for all private secret endpoints.
- Share tokens are stored as SHA-256 hashes, not as raw tokens.
- Share links are one-time use and expire after a configured TTL.
- Rate limiting is enabled on sensitive endpoints.


## Project Note

The database and limiter objects are defined in `extensions.py` so the same instances are used by the Flask app, models, and routes.
