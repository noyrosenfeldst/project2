# AI Interaction Log

## 1. My Input

I asked ChatGPT to help me build a Flask Secure Secrets Manager project with encrypted secret storage, user authentication, secret listing, metadata updates, delete support, one-time expiring share links, access control, rate limiting, and documentation.

I also asked for help organizing the project according to the required structure:
- `app.py`
- `config.py`
- `models/`
- `routes/`
- `utils/`
- `tests/`
- `requirements.txt`
- `README.md`

## 2. AI Response

The AI suggested a Flask project structure and helped generate a first working version of the project.

The generated solution included:
- Flask app factory setup
- SQLAlchemy models for users, secrets, and share tokens
- Password hashing with Werkzeug
- JWT authentication
- Fernet encryption for secret values
- Encrypted file storage using Python `open()`
- Protected routes for creating, reading, listing, updating, and deleting secrets
- One-time share token route
- Rate limiting with Flask-Limiter
- Basic pytest tests
- README documentation with setup and API examples

## 3. Modifications Made

After receiving the AI-generated draft, I reviewed the code and made practical adjustments so I could understand and run it:

- Checked that secret values are not stored directly in the database.
- Kept only encrypted secret files in the `data/secrets` folder.
- Made sure share tokens are stored as hashes instead of raw tokens.
- Added simple validation for usernames, passwords, names, and secret values.
- Added tests for authentication, secret management, and one-time share links.
- Wrote setup instructions and curl examples in the README.
- Reviewed the routes to understand the flow before submission.

## 4. What I Learned

I learned how to separate a Flask project into routes, models, and utility files. I also learned why password hashing is different from encryption, why secret values should not be logged, and how one-time share links can be implemented safely by storing only a hash of the token.
