import random
import re
from datetime import datetime, timezone, timedelta
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Request
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import delete

from backend.app.config.settings import settings
from backend.app.database.session import get_db
from backend.app.models.user import User, UserRole
from backend.app.models.password_reset import PasswordResetToken
from backend.app.models.pending_registration import PendingRegistration
from backend.app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenRefreshRequest,
    TokenRefreshResponse,
    MessageResponse,
    ForgotPasswordRequest,
    VerifyResetCodeRequest,
    VerifyResetCodeResponse,
    ResendResetCodeRequest,
    ResetPasswordOTPRequest,
    ResetPasswordRequest,
    RegistrationInitiateRequest,
    RegistrationVerifyRequest,
    RegistrationStatusResponse
)
from backend.app.auth.jwt import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    create_password_reset_token,
    decode_token
)
from backend.app.auth.deps import get_current_user
from backend.app.services.email_service import EmailService
from backend.app.utils.logger import logger


router = APIRouter()

@router.post("/register/initiate", response_model=MessageResponse)
async def register_initiate(
    body: RegistrationInitiateRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Initiate Email Verification Account Registration.
    Checks dual email uniqueness in users and pending_registrations.
    Enforces password complexity policy and sanitizes spaces/tabs/newlines.
    Sends 6-digit OTP email via Brevo Email API.
    """
    email_str = body.email.strip().lower()
    full_name_str = body.full_name.strip()
    dept_str = (body.department or "Public Awareness").strip()
    role_enum = body.role or UserRole.CAMPAIGN_PERSON

    # Password Sanitization & Policy Validation
    raw_pass = body.password
    if raw_pass != raw_pass.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password cannot contain leading or trailing spaces."
        )
    if "\n" in raw_pass or "\r" in raw_pass or "\t" in raw_pass:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password cannot contain newline or tab characters."
        )
    if len(raw_pass) < 8 or len(raw_pass) > 32:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be between 8 and 32 characters."
        )
    if not re.search(r"[A-Z]", raw_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one uppercase letter."
        )
    if not re.search(r"[a-z]", raw_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one lowercase letter."
        )
    if not re.search(r"[0-9]", raw_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one numeric digit."
        )
    if not re.search(r"[^A-Za-z0-9]", raw_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one special character."
        )

    # Automatic Purge of Expired Pending Registrations
    now_utc = datetime.utcnow()
    await db.execute(delete(PendingRegistration).where(PendingRegistration.expires_at < now_utc))
    await db.commit()

    # DUAL CHECK 1: Is email already registered in users table?
    user_stmt = select(User).where(User.email == email_str)
    user_res = await db.execute(user_stmt)
    if user_res.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered. Please sign in."
        )

    # DUAL CHECK 2: Is an active pending registration already in progress?
    pending_stmt = select(PendingRegistration).where(PendingRegistration.email == email_str)
    pending_res = await db.execute(pending_stmt)
    existing_pending = pending_res.scalars().first()

    if existing_pending:
        if existing_pending.blocked_until and existing_pending.blocked_until > now_utc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Verification blocked for 15 minutes due to multiple failed attempts. Please try again later."
            )
        if existing_pending.expires_at > now_utc:
            return MessageResponse(
                message="A verification is already pending for this email."
            )
        else:
            await db.delete(existing_pending)
            await db.commit()

    # Rate Limit Check (max 5 requests per hour)
    one_hour_ago = now_utc - timedelta(hours=1)
    rate_stmt = select(PendingRegistration).where(
        PendingRegistration.email == email_str,
        PendingRegistration.created_at >= one_hour_ago
    )
    rate_res = await db.execute(rate_stmt)
    if len(rate_res.scalars().all()) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many verification requests. Please try again later."
        )

    # Generate 6-Digit OTP and Hash Password & OTP with Bcrypt
    logger.info(f"[REGISTRATION OTP] OTP generation started for email={email_str}")
    code = f"{random.randint(100000, 999999)}"
    otp_hash = get_password_hash(code)
    password_hash = get_password_hash(raw_pass)
    expires_at = now_utc + timedelta(minutes=2)
    logger.info(f"[REGISTRATION OTP] OTP generated successfully for email={email_str}, expires_at={expires_at.isoformat()}")

    new_pending = PendingRegistration(
        email=email_str,
        full_name=full_name_str,
        department=dept_str,
        role=role_enum.value if hasattr(role_enum, 'value') else str(role_enum),
        password_hash=password_hash,
        otp_hash=otp_hash,
        attempt_count=0,
        request_count=1,
        expires_at=expires_at
    )
    db.add(new_pending)
    await db.commit()

    # Send Registration OTP Email via Brevo Email API
    logger.info(f"[REGISTRATION OTP] Sending registration OTP email via Brevo for email={email_str}")
    try:
        EmailService.send_registration_otp_email(
            recipient_email=email_str,
            verification_code=code,
            recipient_name=full_name_str,
            department=dept_str,
            role=role_enum.value if hasattr(role_enum, 'value') else str(role_enum)
        )
        logger.info(f"[REGISTRATION OTP] Registration OTP email delivered to Brevo for email={email_str}")
    except Exception as exc:
        logger.error(f"[REGISTRATION OTP] Failed to send registration OTP email to {email_str}: {exc}")
        try:
            await db.delete(new_pending)
            await db.commit()
        except Exception as cleanup_exc:
            logger.error(f"[REGISTRATION OTP] Failed to clean up pending registration for {email_str}: {cleanup_exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to send verification code. Please try again."
        )

    return MessageResponse(
        message="Verification code sent to your email."
    )


@router.post("/register/verify", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def register_verify(
    body: RegistrationVerifyRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify 6-digit OTP code and create User account.
    Transaction Order: Insert User -> Delete Pending Registration -> Commit Transaction -> Send Welcome Email.
    """
    email_str = body.email.strip().lower()
    code_str = body.code.strip()
    now_utc = datetime.utcnow()

    stmt = select(PendingRegistration).where(PendingRegistration.email == email_str)
    res = await db.execute(stmt)
    pending = res.scalars().first()

    if not pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending registration found for this email."
        )

    if pending.blocked_until and pending.blocked_until > now_utc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification blocked for 15 minutes due to multiple failed attempts."
        )

    if now_utc > pending.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code has expired. Please request a new code."
        )

    if not verify_password(code_str, pending.otp_hash):
        pending.attempt_count += 1
        if pending.attempt_count >= 5:
            pending.blocked_until = now_utc + timedelta(minutes=15)
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum verification attempts exceeded. Verification blocked for 15 minutes."
            )
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code."
        )

    role_val = pending.role
    try:
        role_enum = UserRole(role_val)
    except Exception:
        role_enum = UserRole.CAMPAIGN_PERSON

    new_user = User(
        full_name=pending.full_name,
        email=pending.email,
        hashed_password=pending.password_hash,
        role=role_enum,
        department=pending.department,
        is_active=True
    )
    db.add(new_user)
    await db.delete(pending)
    await db.commit()
    await db.refresh(new_user)

    try:
        EmailService.send_welcome_email(
            recipient_email=new_user.email,
            recipient_name=new_user.full_name,
            department=new_user.department,
            role=new_user.role.value if hasattr(new_user.role, 'value') else str(new_user.role)
        )
    except Exception as exc:
        logger.error(f"Welcome email dispatch failed: {exc}")

    return MessageResponse(
        message="Account created successfully."
    )


@router.post("/register/resend-code", response_model=MessageResponse)
async def register_resend_code(
    body: ResendResetCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Resend a NEW 6-digit OTP code for registration and restart the 2-minute timer.
    """
    email_str = body.email.strip().lower()
    now_utc = datetime.utcnow()

    stmt = select(PendingRegistration).where(PendingRegistration.email == email_str)
    res = await db.execute(stmt)
    pending = res.scalars().first()

    if not pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending registration found for this email."
        )

    if pending.blocked_until and pending.blocked_until > now_utc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification blocked for 15 minutes due to multiple failed attempts."
        )

    logger.info(f"[REGISTRATION OTP RESEND] OTP generation started for email={email_str}")
    code = f"{random.randint(100000, 999999)}"
    otp_hash = get_password_hash(code)
    expires_at = now_utc + timedelta(minutes=2)
    logger.info(f"[REGISTRATION OTP RESEND] OTP generated successfully for email={email_str}, expires_at={expires_at.isoformat()}")

    pending.otp_hash = otp_hash
    pending.attempt_count = 0
    pending.expires_at = expires_at
    pending.updated_at = now_utc
    await db.commit()

    logger.info(f"[REGISTRATION OTP RESEND] Sending registration OTP email via Brevo for email={email_str}")
    try:
        EmailService.send_registration_otp_email(
            recipient_email=email_str,
            verification_code=code,
            recipient_name=pending.full_name,
            department=pending.department,
            role=pending.role
        )
        logger.info(f"[REGISTRATION OTP RESEND] Registration OTP email delivered to Brevo for email={email_str}")
    except Exception as exc:
        logger.error(f"[REGISTRATION OTP RESEND] Failed to resend registration OTP email to {email_str}: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to send verification code. Please try again."
        )

    return MessageResponse(
        message="Verification code sent to your email."
    )


@router.get("/register/status", response_model=RegistrationStatusResponse)
async def register_status(
    email: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Check if a pending registration exists for email and return remaining timer seconds.
    """
    email_str = email.strip().lower()
    now_utc = datetime.utcnow()

    stmt = select(PendingRegistration).where(PendingRegistration.email == email_str)
    res = await db.execute(stmt)
    pending = res.scalars().first()

    if pending and pending.expires_at > now_utc and (not pending.blocked_until or pending.blocked_until <= now_utc):
        rem = int((pending.expires_at - now_utc).total_seconds())
        return RegistrationStatusResponse(
            pending=True,
            expires_at=pending.expires_at.isoformat(),
            remaining_seconds=max(0, rem)
        )

    return RegistrationStatusResponse(pending=False)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_in: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Direct user registration endpoint fallback.
    """
    stmt = select(User).where(User.email == user_in.email)
    res = await db.execute(stmt)
    if res.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A user with this email address is already registered."
        )

    new_user = User(
        full_name=user_in.full_name,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        role=user_in.role or UserRole.CAMPAIGN_PERSON,
        department=user_in.department or "Public Awareness",
        is_active=True
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.post(
    "/login",
    response_model=Token,
    openapi_extra={
        "requestBody": {
            "content": {
                "application/json": {
                    "schema": {
                        "$ref": "#/components/schemas/UserLogin"
                    }
                },
                "application/x-www-form-urlencoded": {
                    "schema": {
                        "type": "object",
                        "properties": {
                            "username": {"type": "string", "title": "Username / Email"},
                            "password": {"type": "string", "title": "Password"}
                        },
                        "required": ["username", "password"]
                    }
                }
            },
            "required": True
        }
    }
)
async def login(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user credentials and issue JWT Access and Refresh Tokens.
    Supports BOTH:
    1. application/json: {"email": "...", "password": "..."} (used by Frontend React app)
    2. application/x-www-form-urlencoded: username=...&password=... (used by Swagger OAuth2 Authorize)
    """
    email = ""
    password = ""
    requested_role = ""

    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        try:
            body = await request.json()
            email = body.get("email") or body.get("username", "")
            password = body.get("password", "")
            requested_role = body.get("role", "")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON payload provided."
            )
    elif "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        try:
            form_data = await request.form()
            email = form_data.get("username") or form_data.get("email", "")
            password = form_data.get("password", "")
            requested_role = form_data.get("role", "")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid form data provided."
            )
    else:
        # Fallback inspection for clients sending unspecified or generic headers
        try:
            body = await request.json()
            email = body.get("email") or body.get("username", "")
            password = body.get("password", "")
            requested_role = body.get("role", "")
        except Exception:
            try:
                form_data = await request.form()
                email = form_data.get("username") or form_data.get("email", "")
                password = form_data.get("password", "")
                requested_role = form_data.get("role", "")
            except Exception:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Unsupported media type. Send application/json or application/x-www-form-urlencoded."
                )

    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both email/username and password must be provided."
        )

    user = None
    try:
        stmt = select(User).where(User.email == email)
        res = await db.execute(stmt)
        user = res.scalars().first()
    except Exception:
        user = None

    # Verify password against database hash
    if not user or not verify_password(password, user.hashed_password):
        # Demo admin fallback for initial evaluation / testing
        if (email in ("admin@infosys.com", "admin@test.com")) and (password in ("admin123", "Admin@123")):
            if requested_role and requested_role != UserRole.ADMIN.value:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Selected role does not match your account role."
                )
            admin_user = UserResponse(
                id=UUID("11111111-1111-1111-1111-111111111111"),
                email=email,
                full_name="Infosys Platform Administrator",
                role=UserRole.ADMIN,
                department="Public Awareness",
                is_active=True,
                created_at=datetime.now(timezone.utc)
            )
            access_token = create_access_token(
                subject="11111111-1111-1111-1111-111111111111",
                role=UserRole.ADMIN.value
            )
            refresh_token = create_refresh_token(
                subject="11111111-1111-1111-1111-111111111111"
            )
            return Token(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer",
                user=admin_user
            )

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User account is inactive."
        )

    if requested_role and user.role.value != requested_role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Selected role does not match your account role."
        )

    access_token = create_access_token(subject=user.id, role=user.role.value)
    refresh_token = create_refresh_token(subject=user.id)

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=user
    )

@router.post("/refresh", response_model=TokenRefreshResponse)
async def refresh_token(
    body: TokenRefreshRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Exchange a valid JWT Refresh Token for a new Access Token and Refresh Token pair.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_token(body.refresh_token)
        user_id: str = payload.get("sub")
        token_type: str = payload.get("type")

        if not user_id or token_type != "refresh":
            raise credentials_exception
    except (JWTError, Exception):
        raise credentials_exception

    # Demo admin check
    if str(user_id) == "11111111-1111-1111-1111-111111111111":
        new_access = create_access_token(subject=user_id, role=UserRole.ADMIN.value)
        new_refresh = create_refresh_token(subject=user_id)
        return TokenRefreshResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            token_type="bearer"
        )

    try:
        uuid_obj = UUID(str(user_id))
        stmt = select(User).where(User.id == uuid_obj)
        res = await db.execute(stmt)
        user = res.scalars().first()
    except Exception:
        user = None

    if not user or not user.is_active:
        raise credentials_exception

    new_access = create_access_token(subject=user.id, role=user.role.value)
    new_refresh = create_refresh_token(subject=user.id)

    return TokenRefreshResponse(
        access_token=new_access,
        refresh_token=new_refresh,
        token_type="bearer"
    )

@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: User = Depends(get_current_user)):
    """
    Log out the current authenticated user and terminate session context.
    """
    return MessageResponse(message="Successfully logged out.")

@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get profile information of the currently authenticated user (Protected Route).
    """
    return current_user

@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    body: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Request a 6-digit OTP verification code for password reset.
    Anti-Enumeration: Always returns "If this email exists, a verification code has been sent."
    Rate Limit: Max 5 requests per hour per email.
    """
    email_str = body.email.strip().lower()

    # Rate Limiting Check (max 5 requests per hour)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    rate_stmt = select(PasswordResetToken).where(
        PasswordResetToken.email == email_str,
        PasswordResetToken.created_at >= one_hour_ago
    )
    rate_res = await db.execute(rate_stmt)
    recent_tokens = rate_res.scalars().all()
    if len(recent_tokens) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many verification requests. Please try again later."
        )

    # Anti-Enumeration Email Check
    stmt = select(User).where(User.email == email_str)
    res = await db.execute(stmt)
    user = res.scalars().first()

    if user:
        # Delete previous OTP tokens for user
        await db.execute(delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id))
        await db.commit()

        # Generate 6-digit OTP
        logger.info(f"[PASSWORD RESET OTP] OTP generation started for email={user.email}")
        code = f"{random.randint(100000, 999999)}"
        otp_hash = get_password_hash(code)
        expires_at = datetime.utcnow() + timedelta(minutes=2)
        logger.info(f"[PASSWORD RESET OTP] OTP generated successfully for email={user.email}, expires_at={expires_at.isoformat()}")

        new_token = PasswordResetToken(
            user_id=user.id,
            email=user.email,
            otp_hash=otp_hash,
            verified=False,
            attempt_count=0,
            request_count=len(recent_tokens) + 1,
            expires_at=expires_at
        )
        db.add(new_token)
        await db.commit()

        # Send Email via Brevo Email API
        logger.info(f"[PASSWORD RESET OTP] Sending password reset OTP email via Brevo for email={user.email}")
        try:
            EmailService.send_verification_code_email(
                recipient_email=user.email,
                verification_code=code,
                recipient_name=user.full_name
            )
            logger.info(f"[PASSWORD RESET OTP] Password reset OTP email delivered to Brevo for email={user.email}")
        except Exception as exc:
            logger.error(f"[PASSWORD RESET OTP] Failed to send password reset OTP email to {user.email}: {exc}")
            try:
                await db.delete(new_token)
                await db.commit()
            except Exception as cleanup_exc:
                logger.error(f"[PASSWORD RESET OTP] Failed to clean up reset token for {user.email}: {cleanup_exc}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to send verification code. Please try again."
            )

    return MessageResponse(
        message="If this email exists, a verification code has been sent."
    )


@router.post("/verify-reset-code", response_model=VerifyResetCodeResponse)
async def verify_reset_code(
    body: VerifyResetCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Verify 6-digit OTP code against bcrypt hash and backend expiration.
    """
    email_str = body.email.strip().lower()
    code_str = body.code.strip()

    stmt = select(PasswordResetToken).where(
        PasswordResetToken.email == email_str,
        PasswordResetToken.verified == False
    ).order_by(PasswordResetToken.created_at.desc())
    res = await db.execute(stmt)
    token_record = res.scalars().first()

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code or session."
        )

    # Backend Expiry Check
    if datetime.utcnow() > token_record.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code has expired."
        )

    # Max Attempts Check (max 5 failed attempts)
    if token_record.attempt_count >= 5:
        await db.delete(token_record)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Maximum verification attempts exceeded. Please request a new verification code."
        )

    # Compare code with bcrypt hash
    if not verify_password(code_str, token_record.otp_hash):
        token_record.attempt_count += 1
        if token_record.attempt_count >= 5:
            await db.delete(token_record)
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum verification attempts exceeded. Please request a new verification code."
            )
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code."
        )

    # Mark as verified
    token_record.verified = True
    token_record.updated_at = datetime.utcnow()
    await db.commit()

    return VerifyResetCodeResponse(verified=True)


@router.post("/resend-reset-code", response_model=MessageResponse)
async def resend_reset_code(
    body: ResendResetCodeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Resend a NEW 6-digit OTP verification code and restart the 2-minute timer.
    Anti-Enumeration & Rate Limiting enforced.
    """
    email_str = body.email.strip().lower()

    # Rate Limiting Check (max 5 requests per hour)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    rate_stmt = select(PasswordResetToken).where(
        PasswordResetToken.email == email_str,
        PasswordResetToken.created_at >= one_hour_ago
    )
    rate_res = await db.execute(rate_stmt)
    recent_tokens = rate_res.scalars().all()
    if len(recent_tokens) >= 5:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many verification requests. Please try again later."
        )

    stmt = select(User).where(User.email == email_str)
    res = await db.execute(stmt)
    user = res.scalars().first()

    if user:
        await db.execute(delete(PasswordResetToken).where(PasswordResetToken.user_id == user.id))
        await db.commit()

        logger.info(f"[PASSWORD RESET OTP RESEND] OTP generation started for email={user.email}")
        code = f"{random.randint(100000, 999999)}"
        otp_hash = get_password_hash(code)
        expires_at = datetime.utcnow() + timedelta(minutes=2)
        logger.info(f"[PASSWORD RESET OTP RESEND] OTP generated successfully for email={user.email}, expires_at={expires_at.isoformat()}")

        new_token = PasswordResetToken(
            user_id=user.id,
            email=user.email,
            otp_hash=otp_hash,
            verified=False,
            attempt_count=0,
            request_count=len(recent_tokens) + 1,
            expires_at=expires_at
        )
        db.add(new_token)
        await db.commit()

        logger.info(f"[PASSWORD RESET OTP RESEND] Sending password reset OTP email via Brevo for email={user.email}")
        try:
            EmailService.send_verification_code_email(
                recipient_email=user.email,
                verification_code=code,
                recipient_name=user.full_name
            )
            logger.info(f"[PASSWORD RESET OTP RESEND] Password reset OTP email delivered to Brevo for email={user.email}")
        except Exception as exc:
            logger.error(f"[PASSWORD RESET OTP RESEND] Failed to resend password reset OTP email to {user.email}: {exc}")
            try:
                await db.delete(new_token)
                await db.commit()
            except Exception as cleanup_exc:
                logger.error(f"[PASSWORD RESET OTP RESEND] Failed to clean up reset token for {user.email}: {cleanup_exc}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Unable to send verification code. Please try again."
            )

    return MessageResponse(
        message="If this email exists, a verification code has been sent."
    )


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    body: ResetPasswordOTPRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Reset user password after successful OTP verification.
    Validates password policy (8-32 chars, A-Z, a-z, 0-9, special char) and confirm password match.
    Updates password in Users table, invalidates session, deletes OTP record, and sends confirmation email.
    """
    email_str = body.email.strip().lower()
    new_pass = body.newPassword
    confirm_pass = body.confirmPassword

    if new_pass != confirm_pass:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match."
        )

    # Password Policy Rules
    if len(new_pass) < 8 or len(new_pass) > 32:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be between 8 and 32 characters."
        )
    if not re.search(r"[A-Z]", new_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one uppercase letter."
        )
    if not re.search(r"[a-z]", new_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one lowercase letter."
        )
    if not re.search(r"[0-9]", new_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one numeric digit."
        )
    if not re.search(r"[^A-Za-z0-9]", new_pass):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must contain at least one special character."
        )

    # Verify verified OTP session exists and is unexpired
    stmt = select(PasswordResetToken).where(
        PasswordResetToken.email == email_str,
        PasswordResetToken.verified == True
    ).order_by(PasswordResetToken.updated_at.desc())
    res = await db.execute(stmt)
    token_record = res.scalars().first()

    if not token_record or datetime.utcnow() > token_record.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification session has expired. Please request and verify a new code."
        )

    # Update User Password
    user_stmt = select(User).where(User.id == token_record.user_id)
    user_res = await db.execute(user_stmt)
    user = user_res.scalars().first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User no longer exists."
        )

    user.hashed_password = get_password_hash(new_pass)
    user.reset_token = None
    user.reset_token_expires_at = None
    user.updated_at = datetime.utcnow()

    # OTP Success Cleanup: Delete entire OTP record
    await db.delete(token_record)
    await db.commit()

    # Send Password Changed Confirmation Email (Non-blocking: failure will not rollback password update)
    try:
        EmailService.send_password_changed_email(
            recipient_email=user.email,
            recipient_name=user.full_name
        )
    except Exception as conf_err:
        logger.error(f"Failed to send password changed confirmation email: {conf_err}")

    return MessageResponse(
        message="Password reset successfully."
    )

