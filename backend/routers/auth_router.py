import hmac
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials

from core.config import ACCESS_TOKEN_EXPIRE_MINUTES, SETUP_TOKEN_EXPIRE_MINUTES
from core.security import (
    check_rate_limit,
    create_jwt_token,
    decode_jwt_token,
    get_current_user,
    security,
    verify_secret,
)
from schemas.user_schema import (
    ChangePinRequest,
    CheckUsernameResponse,
    LoginRequest,
    LoginResponse,
    SetupPinRequest,
    UserPublicResponse,
    to_public_user,
)
from services.user_service import (
    USERNAME_REGEX,
    fetch_user_by_id,
    fetch_user_by_username,
    record_failed_login,
    reset_failed_login,
    update_user_pin,
    write_audit_log,
)

router = APIRouter(prefix="/api/auth", tags=["Autentikasi & PIN"])

GENERIC_LOGIN_ERROR = "Nomor Rumah / Username atau kredensial tidak sesuai."


def _parse_locked_until(val: str | None) -> datetime | None:
    if not val:
        return None
    try:
        dt = datetime.fromisoformat(val.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


@router.get("/check-username/{username}", response_model=CheckUsernameResponse)
async def check_username_status(username: str, request: Request):
    """
    Hanya mengembalikan apakah UI perlu menampilkan numpad PIN 6 digit atau tidak,
    tanpa membocorkan nama lengkap, role, RT, atau status aktivasi akun.
    Dilengkapi rate limiting untuk mencegah pemindaian massal (REV-15).
    """
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"check-username:{client_ip}", max_attempts=60, window_seconds=300)
    clean = username.strip()
    if not USERNAME_REGEX.match(clean):
        return CheckUsernameResponse(use_pin_pad=False)

    user = await fetch_user_by_username(clean)
    if not user or not user.get("active", True):
        return CheckUsernameResponse(use_pin_pad=False)

    should_use_pin_pad = (
        not bool(user.get("is_first_login", False))
        and user.get("role") != "SUPER_ADMIN_RW"
    )
    return CheckUsernameResponse(use_pin_pad=should_use_pin_pad)


@router.post("/login", response_model=LoginResponse)
async def login(req: LoginRequest, request: Request):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"login:{client_ip}", max_attempts=20, window_seconds=300)
    user = await fetch_user_by_username(req.username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=GENERIC_LOGIN_ERROR,
        )

    if not user.get("active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun Anda sedang dinonaktifkan oleh Pengurus RW.",
        )

    locked_until = _parse_locked_until(user.get("locked_until"))
    now = datetime.now(timezone.utc)
    if locked_until and locked_until > now:
        remaining_minutes = max(1, int((locked_until - now).total_seconds() // 60) + 1)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Terlalu banyak percobaan login gagal. Coba lagi dalam {remaining_minutes} menit.",
        )

    role = user["role"]
    is_first_login = bool(user.get("is_first_login", False))
    credential_clean = req.credential.strip()

    # 1. Alur Khusus Warga & Relawan (ADMIN_RT) saat Login Pertama Kali
    if role in ("WARGA", "ADMIN_RT") and is_first_login:
        expected_first_password = (user.get("password") or "").strip()
        is_first_match = False
        if expected_first_password.startswith(("$2a$", "$2b$", "$2y$")):
            is_first_match = verify_secret(credential_clean, expected_first_password) or verify_secret(
                credential_clean.lower(), expected_first_password
            )
        else:
            is_first_match = hmac.compare_digest(
                credential_clean.lower(), expected_first_password.lower()
            )

        if not is_first_match:
            attempts = await record_failed_login(user)
            await write_audit_log(
                actor_id=user["id"],
                actor_role=role,
                action="LOGIN_FIRST_FAILED",
                target_table="users",
                target_id=str(user["id"]),
                reason=f"Gagal verifikasi password awal (percobaan ke-{attempts})",
                ip_address=client_ip,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=GENERIC_LOGIN_ERROR,
            )

        await reset_failed_login(user["id"])
        setup_token = create_jwt_token(
            user=user,
            scope="setup_pin",
            expires_minutes=SETUP_TOKEN_EXPIRE_MINUTES,
        )
        return LoginResponse(
            ok=True,
            requires_pin_setup=True,
            message=f"Halo {user['nama_lengkap']}! Karena ini login pertama Anda, silakan buat PIN 6 digit untuk login selanjutnya.",
            setup_token=setup_token,
            user=to_public_user(user),
        )

    # 2. Alur Super Admin RW (tidak menggunakan is_first_login)
    if role == "SUPER_ADMIN_RW":
        valid_pin = (user.get("pin") or "").strip()
        valid_pwd = (user.get("password") or "").strip()
        if not (verify_secret(credential_clean, valid_pin) or verify_secret(credential_clean, valid_pwd)):
            attempts = await record_failed_login(user)
            await write_audit_log(
                actor_id=user["id"],
                actor_role=role,
                action="LOGIN_FAILED",
                target_table="users",
                target_id=str(user["id"]),
                reason=f"Gagal login Super Admin RW (percobaan ke-{attempts})",
                ip_address=client_ip,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=GENERIC_LOGIN_ERROR,
            )
    else:
        # 3. Alur Warga & Relawan yang sudah punya PIN (is_first_login = False)
        valid_pin = (user.get("pin") or "").strip()
        if not valid_pin or not verify_secret(credential_clean, valid_pin):
            attempts = await record_failed_login(user)
            await write_audit_log(
                actor_id=user["id"],
                actor_role=role,
                action="LOGIN_FAILED",
                target_table="users",
                target_id=str(user["id"]),
                reason=f"Salah PIN (percobaan ke-{attempts})",
                ip_address=client_ip,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=GENERIC_LOGIN_ERROR,
            )

    await reset_failed_login(user["id"])
    access_token = create_jwt_token(
        user=user,
        scope="access",
        expires_minutes=ACCESS_TOKEN_EXPIRE_MINUTES,
    )
    return LoginResponse(
        ok=True,
        requires_pin_setup=False,
        message=f"Selamat datang kembali, {user['nama_lengkap']}!",
        access_token=access_token,
        user=to_public_user(user),
    )


@router.post("/setup-pin", response_model=LoginResponse)
async def setup_first_pin(
    req: SetupPinRequest,
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    """
    Endpoint khusus Warga & Admin RT setelah berhasil verifikasi Nama Depan KK
    pada login pertama kali. Menyimpan hash PIN 6 digit baru dan mengubah is_first_login = False.
    """
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(f"setup-pin:{client_ip}", max_attempts=15, window_seconds=300)
    payload = decode_jwt_token(credentials.credentials)
    if payload.get("scope") != "setup_pin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token tidak valid untuk pembuatan PIN perdana.",
        )

    new_pin = req.new_pin.strip()
    confirm_pin = req.confirm_pin.strip()
    if new_pin != confirm_pin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Konfirmasi PIN baru tidak cocok.",
        )

    user_id = int(payload["sub"])
    user = await fetch_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Akun tidak ditemukan.",
        )

    if user["role"] == "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Super Admin RW tidak memerlukan setup PIN perdana.",
        )

    if not user.get("active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun Anda sedang dinonaktifkan oleh Pengurus RW.",
        )

    if int(payload.get("tv", 1)) != int(user.get("token_version") or 1):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token pembuatan PIN sudah tidak berlaku. Silakan login kembali.",
        )

    if not user.get("is_first_login", False):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="PIN perdana untuk akun ini sudah pernah dibuat. Silakan login menggunakan PIN Anda.",
        )

    updated_user = await update_user_pin(user_id, new_pin, user)
    await write_audit_log(
        actor_id=user_id,
        actor_role=user["role"],
        action="SETUP_FIRST_PIN",
        target_table="users",
        target_id=str(user_id),
        reason="Pengguna membuat PIN 6 digit perdana",
        ip_address=request.client.host if request.client else None,
    )

    access_token = create_jwt_token(
        user=updated_user,
        scope="access",
        expires_minutes=ACCESS_TOKEN_EXPIRE_MINUTES,
    )
    return LoginResponse(
        ok=True,
        requires_pin_setup=False,
        message="PIN 6 digit pribadi berhasil disimpan! Selanjutnya Anda cukup login menggunakan PIN ini.",
        access_token=access_token,
        user=to_public_user(updated_user),
    )


@router.get("/me", response_model=UserPublicResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    return to_public_user(current_user)


@router.put("/change-pin")
async def change_pin(
    req: ChangePinRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(
        f"change-pin:{current_user['id']}:{client_ip}",
        max_attempts=10,
        window_seconds=300,
    )

    current_pin = (current_user.get("pin") or "").strip()
    current_pwd = (current_user.get("password") or "").strip()
    candidate = req.current_pin.strip()

    if current_pin:
        is_valid_current = verify_secret(candidate, current_pin)
    elif current_pwd:
        is_valid_current = verify_secret(candidate, current_pwd)
    else:
        is_valid_current = False

    if not is_valid_current:
        await write_audit_log(
            actor_id=current_user["id"],
            actor_role=current_user["role"],
            action="CHANGE_PIN_FAILED",
            target_table="users",
            target_id=str(current_user["id"]),
            reason="Gagal mengganti PIN karena kredensial saat ini tidak sesuai",
            ip_address=client_ip,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="PIN saat ini yang Anda masukkan tidak sesuai.",
        )

    updated_user = await update_user_pin(current_user["id"], req.new_pin.strip(), current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CHANGE_PIN",
        target_table="users",
        target_id=str(current_user["id"]),
        reason="Pengguna mengganti PIN pribadi",
        ip_address=client_ip,
    )
    access_token = create_jwt_token(
        user=updated_user,
        scope="access",
        expires_minutes=ACCESS_TOKEN_EXPIRE_MINUTES,
    )
    return {
        "ok": True,
        "message": "PIN pribadi Anda berhasil diperbarui.",
        "access_token": access_token,
        "token_type": "bearer",
    }
