FastAPI Auth Email — Setup Guide

Overview

- Minimal FastAPI project with user registration, password hashing, and email verification via token.
- Uses SQLite (`app.db`) locally; tables auto-create on startup.

Quickstart

- Create and activate a virtualenv
  - `python -m venv venv && source venv/bin/activate`
- Install dependencies
  - `pip install -r requirements.txt`
- Create your environment file
  - `cp .env.example .env`
  - Set values in `.env` (see Environment below)
- Run the app
  - `uvicorn main:app --reload`

Environment

Create a `.env` file based on `.env.example` and fill in:

- `APP_NAME` — Project name used in emails.
- `FRONTEND_URL` — Base URL of your frontend (used in verify links), e.g. `http://localhost:5173/`.
- `SECRET_KEY` — Random 32+ char string used for token signing.
- `MAIL_USERNAME` — SMTP username (e.g., Gmail address if using Gmail SMTP).
- `MAIL_PASSWORD` — SMTP password or app password.
- `MAIL_FROM` — From email address displayed to recipients.
- `MAIL_PORT` — SMTP port, e.g., `587`.
- `MAIL_SERVER` — SMTP server, e.g., `smtp.gmail.com`.

To generate a secure secret locally: `python -c "import secrets; print(secrets.token_hex(32))"`

API

- `GET /` — Health check
- `POST /auth/register` — Register a user
  - JSON body: `{ "email": "user@example.com", "password": "secret" }`
  - Response: `{ "message": "User registration successful", "data": { ...user... } }`
- `POST /auth/login` — Log in a verified user
  - Form data (OAuth2): `username` (email), `password`
  - Response: `{ "message": "Login successful" }`
- `GET /auth/confirm-email/{token}` — Confirms the email verification token
  - Response: `{ "message": "Email verification successful" }`

Current State

- Registration, password hashing, and email verification are implemented.
- Configure SMTP in `.env` to enable sending verification emails.

How Email Verification Works

- Registration creates a user with `is_verified=false` and sends a tokenized link to the email address.
- The link points to `${FRONTEND_URL}/auth/confirm-email/{token}` (your frontend) which should in turn call the backend endpoint `GET /auth/confirm-email/{token}`.
- The backend verifies the token and sets `is_verified=true`.

Notes

- Env keys used: `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_FROM`, `MAIL_PORT`, `MAIL_SERVER`, `MAIL_STARTTLS` (or legacy `MAIL_TLS`), `MAIL_SSL_TLS` (or legacy `MAIL_SSL`).
- The code also falls back to `MAIL_USER_NAME` for backwards compatibility with older envs.
- Dependencies added in `requirements.txt`: `fastapi-mail`, `python-dotenv`, `itsdangerous`.

Testing Locally (no email send)

- You can register, then extract the token by generating it manually for a known email using the `auth/token.py` utility in a Python shell. For full flow, configure SMTP in `.env`.

Example curl

- Register: `curl -X POST http://127.0.0.1:8000/auth/register -H 'Content-Type: application/json' -d '{"email":"user@example.com","password":"secret"}'`
- Login (form): `curl -X POST http://127.0.0.1:8000/auth/login -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=user@example.com&password=secret'`

Troubleshooting

- If email fails to send, verify SMTP credentials, server, and port in `.env`.
- For Gmail: enable 2FA and create an App Password, then use it as `MAIL_PASSWORD`.
- If tables aren’t created, ensure the app runs the startup event and that `app.db` is writable.
- This project targets Pydantic v2. There are light fallbacks to keep models working under v1, but for best results use a fresh virtualenv and install exactly from `requirements.txt`.
