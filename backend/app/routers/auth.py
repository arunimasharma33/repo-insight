from __future__ import annotations

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models.db_models import User
from app.models.schemas import (
    AuthUserOut,
    ForgotPasswordRequest,
    LoginRequest,
    MeResponse,
    MessageResponse,
    RegisterRequest,
    ResendOtpRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
from app.services import auth_service
from app.services.auth_service import COOKIE_NAME, AuthError, get_optional_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _set_session_cookie(response: Response, user_id: int) -> None:
    settings = get_settings()
    token = auth_service.create_session_token(user_id)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=settings.JWT_EXPIRE_MINUTES * 60,
        path="/",
    )


def _user_out(user: User) -> AuthUserOut:
    return AuthUserOut(
        id=user.id,
        name=user.name,
        email=user.email,
        avatar_url=user.avatar_url,
        is_verified=user.is_verified,
    )


@router.post("/register", response_model=MessageResponse)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    if "@" not in email or "." not in email.split("@")[-1]:
        raise AuthError(400, "That doesn't look like a valid email address.")

    existing = auth_service.get_user_by_email(db, email)
    if existing and existing.is_verified:
        raise AuthError(409, "An account with this email already exists. Try signing in instead.")

    if existing and not existing.is_verified:
        # Re-registering before verifying: refresh their name/password and resend a code.
        existing.name = payload.name.strip()
        existing.hashed_password = auth_service.hash_password(payload.password)
        db.commit()
        user = existing
    else:
        user = auth_service.create_unverified_user(db, payload.name, email, payload.password)

    code = auth_service.generate_otp(db, email, "verify")
    auth_service.send_otp_email(email, code, "verify")

    return MessageResponse(message=f"We've sent a 6-digit verification code to {email}.")


@router.post("/verify-email", response_model=MeResponse)
async def verify_email(payload: VerifyEmailRequest, response: Response, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    user = auth_service.get_user_by_email(db, email)
    if user is None:
        raise AuthError(404, "No account found for that email.")

    if not auth_service.verify_otp(db, email, "verify", payload.otp.strip()):
        raise AuthError(400, "That code is invalid or has expired. Request a new one and try again.")

    user.is_verified = True
    db.commit()
    db.refresh(user)

    _set_session_cookie(response, user.id)
    return MeResponse(authenticated=True, user=_user_out(user))


@router.post("/resend-otp", response_model=MessageResponse)
async def resend_otp(payload: ResendOtpRequest, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    user = auth_service.get_user_by_email(db, email)
    if user is None:
        # Don't reveal whether the account exists.
        return MessageResponse(message=f"If an account exists for {email}, a new code has been sent.")

    if payload.purpose == "verify" and user.is_verified:
        raise AuthError(400, "This account is already verified — try signing in.")

    code = auth_service.generate_otp(db, email, payload.purpose)
    auth_service.send_otp_email(email, code, payload.purpose)
    return MessageResponse(message=f"A new code has been sent to {email}.")


@router.post("/login", response_model=MeResponse)
async def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    user = auth_service.get_user_by_email(db, email)
    if user is None or not auth_service.verify_password(payload.password, user.hashed_password):
        raise AuthError(401, "Incorrect email or password.")

    if not user.is_verified:
        code = auth_service.generate_otp(db, email, "verify")
        auth_service.send_otp_email(email, code, "verify")
        raise AuthError(403, "Your email isn't verified yet. We've sent you a new verification code.")

    _set_session_cookie(response, user.id)
    return MeResponse(authenticated=True, user=_user_out(user))


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    user = auth_service.get_user_by_email(db, email)
    if user is not None:
        code = auth_service.generate_otp(db, email, "reset")
        auth_service.send_otp_email(email, code, "reset")
    # Same response whether or not the account exists, so we don't leak signups.
    return MessageResponse(message=f"If an account exists for {email}, a reset code has been sent.")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    email = auth_service.normalize_email(payload.email)
    user = auth_service.get_user_by_email(db, email)
    if user is None:
        raise AuthError(404, "No account found for that email.")

    if not auth_service.verify_otp(db, email, "reset", payload.otp.strip()):
        raise AuthError(400, "That code is invalid or has expired. Request a new one and try again.")

    user.hashed_password = auth_service.hash_password(payload.new_password)
    user.is_verified = True
    db.commit()

    return MessageResponse(message="Your password has been reset. You can now sign in.")


@router.get("/me", response_model=MeResponse)
async def me(user: User | None = Depends(get_optional_user)):
    if not user:
        return MeResponse(authenticated=False, user=None)
    return MeResponse(authenticated=True, user=_user_out(user))


@router.post("/logout")
async def logout():
    from fastapi.responses import JSONResponse

    resp = JSONResponse({"ok": True})
    resp.delete_cookie(COOKIE_NAME, path="/")
    return resp
