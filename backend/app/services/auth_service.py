from __future__ import annotations

import datetime as dt
import hashlib
import hmac
import logging
import secrets
import smtplib
from email.message import EmailMessage
from typing import Optional

import bcrypt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

import jwt

from app.config import get_settings
from app.db import get_db
from app.models.db_models import EmailOTP, User

logger = logging.getLogger("repo_insight.auth")

COOKIE_NAME = "ri_session"


class AuthError(HTTPException):
    """A user-facing auth error — message is always safe to show as-is."""

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(status_code=status_code, detail=message)


# --- Passwords --------------------------------------------------------------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def normalize_email(email: str) -> str:
    return email.strip().lower()


# --- JWT session tokens -------------------------------------------------

def create_session_token(user_id: int) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user_id),
        "exp": dt.datetime.utcnow() + dt.timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
        "iat": dt.datetime.utcnow(),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")


def decode_session_token(token: str) -> Optional[int]:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        return None


# --- FastAPI dependencies ------------------------------------------------

def get_optional_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    user_id = decode_session_token(token)
    if user_id is None:
        return None
    return db.get(User, user_id)


def get_current_user(user: Optional[User] = Depends(get_optional_user)) -> User:
    if user is None:
        raise AuthError(401, "You need to be signed in to do that.")
    return user


# --- OTP: generate / hash / verify --------------------------------------

def _hash_code(code: str, email: str) -> str:
    settings = get_settings()
    # Salted with the JWT secret so a leaked DB row alone can't be replayed.
    return hmac.new(settings.JWT_SECRET.encode(), f"{email}:{code}".encode(), hashlib.sha256).hexdigest()


def generate_otp(db: Session, email: str, purpose: str) -> str:
    settings = get_settings()
    email = normalize_email(email)

    # Invalidate any previous outstanding codes for this email + purpose.
    db.query(EmailOTP).filter(
        EmailOTP.email == email, EmailOTP.purpose == purpose, EmailOTP.consumed.is_(False)
    ).update({"consumed": True})

    code = "".join(secrets.choice("0123456789") for _ in range(settings.OTP_LENGTH))
    row = EmailOTP(
        email=email,
        purpose=purpose,
        code_hash=_hash_code(code, email),
        expires_at=dt.datetime.utcnow() + dt.timedelta(minutes=settings.OTP_EXPIRE_MINUTES),
    )
    db.add(row)
    db.commit()
    return code


def verify_otp(db: Session, email: str, purpose: str, code: str) -> bool:
    email = normalize_email(email)
    row = (
        db.query(EmailOTP)
        .filter(EmailOTP.email == email, EmailOTP.purpose == purpose, EmailOTP.consumed.is_(False))
        .order_by(EmailOTP.created_at.desc())
        .first()
    )
    if row is None:
        return False
    if row.expires_at < dt.datetime.utcnow():
        return False
    if row.attempts >= 5:
        return False

    row.attempts += 1
    db.commit()

    if not hmac.compare_digest(row.code_hash, _hash_code(code, email)):
        return False

    row.consumed = True
    db.commit()
    return True


# --- Email sending --------------------------------------------------------

def _send_email(to_email: str, subject: str, body: str) -> None:
    settings = get_settings()

    if not settings.smtp_configured:
        # Dev fallback: no SMTP configured, so log the email instead of
        # silently failing. This keeps signup/reset usable out of the box.
        logger.info("SMTP not configured — printing email instead of sending.\nTo: %s\nSubject: %s\n\n%s",
                    to_email, subject, body)
        return

    msg = EmailMessage()
    msg["From"] = settings.EMAIL_FROM
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.send_message(msg)
    except Exception:
        logger.exception("Failed to send email to %s", to_email)
        raise AuthError(503, "We couldn't send the email right now. Please try again in a moment.")


def send_otp_email(email: str, code: str, purpose: str) -> None:
    settings = get_settings()
    if purpose == "verify":
        subject = "Verify your Repo Insight AI account"
        body = (
            f"Your verification code is: {code}\n\n"
            f"It expires in {settings.OTP_EXPIRE_MINUTES} minutes. "
            "If you didn't create an account, you can ignore this email."
        )
    else:
        subject = "Reset your Repo Insight AI password"
        body = (
            f"Your password reset code is: {code}\n\n"
            f"It expires in {settings.OTP_EXPIRE_MINUTES} minutes. "
            "If you didn't request this, you can ignore this email."
        )
    _send_email(email, subject, body)


# --- User lookup / creation ------------------------------------------------

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == normalize_email(email)).first()


def create_unverified_user(db: Session, name: str, email: str, password: str) -> User:
    user = User(
        email=normalize_email(email),
        hashed_password=hash_password(password),
        name=name.strip(),
        is_verified=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
