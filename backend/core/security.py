import hmac
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from core.config import JWT_ALGORITHM, JWT_SECRET_KEY
from services.user_service import fetch_user_by_id

security = HTTPBearer()

_RATE_LIMIT_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


def check_rate_limit(key: str, max_attempts: int = 15, window_seconds: int = 300) -> None:
    """
    Rate limiter sliding-window in-memory per instance proses.
    Catatan production (serverless Vercel): state disimpan di memori container hangat,
    sehingga untuk proteksi lintas-instance skala besar dapat ditingkatkan ke Redis/Upstash.
    """
    now = time.monotonic()
    bucket = _RATE_LIMIT_BUCKETS[key]
    cutoff = now - window_seconds
    while bucket and bucket[0] < cutoff:
        bucket.popleft()
    if len(bucket) >= max_attempts:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Terlalu banyak permintaan dari perangkat Anda. Silakan tunggu beberapa menit.",
        )
    bucket.append(now)


def hash_secret(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_secret(plain: str, stored: str) -> bool:
    if not stored:
        return False
    if stored.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(plain.encode("utf-8"), stored.encode("utf-8"))
        except ValueError:
            return False
    return hmac.compare_digest(plain, stored)


def create_jwt_token(user: dict, scope: str, expires_minutes: int) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user["id"]),
        "username": user["username"],
        "nama_lengkap": user["nama_lengkap"],
        "role": user["role"],
        "rt": user.get("rt"),
        "scope": scope,  # "access" atau "setup_pin"
        "tv": int(user.get("token_version") or 1),
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=expires_minutes)).timestamp()),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_jwt_token(token: str) -> dict:
    try:
        return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi token telah berakhir (expired). Silakan login kembali.",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token JWT tidak valid.",
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    payload = decode_jwt_token(credentials.credentials)
    if payload.get("scope") != "access":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token ini hanya untuk pembuatan PIN awal. Silakan selesaikan pembuatan PIN terlebih dahulu.",
        )
    user = await fetch_user_by_id(int(payload["sub"]))
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Akun pengguna tidak ditemukan.",
        )
    if not user.get("active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akun ini sedang dinonaktifkan oleh Pengurus RW.",
        )
    if int(payload.get("tv", 1)) != int(user.get("token_version") or 1):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesi telah kedaluwarsa karena perubahan keamanan akun. Silakan login kembali.",
        )
    return user
