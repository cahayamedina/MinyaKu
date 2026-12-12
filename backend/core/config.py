import os
from pathlib import Path
from dotenv import load_dotenv

# Muat file .env baik dari folder backend/ maupun dari root folder proyek MinyaKu/
_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ROOT_DIR = _BACKEND_DIR.parent
load_dotenv(_ROOT_DIR / ".env")
load_dotenv(_BACKEND_DIR / ".env")

SUPABASE_URL = (os.getenv("SUPABASE_URL") or "").strip().rstrip("/")
# Prioritaskan SUPABASE_SERVICE_ROLE_KEY (khusus server) agar aman saat RLS anon ditutup
SUPABASE_KEY = (
    os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    or os.getenv("SUPABASE_KEY")
    or ""
).strip()

JWT_SECRET_KEY = (os.getenv("JWT_SECRET_KEY") or "").strip()
if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "SUPABASE_URL dan SUPABASE_SERVICE_ROLE_KEY/SUPABASE_KEY wajib diatur di environment variable."
    )
if not JWT_SECRET_KEY or JWT_SECRET_KEY == "minyaku-jelantah-berkah-secret-key-2026":
    raise RuntimeError(
        "JWT_SECRET_KEY wajib diatur dengan kunci acak yang kuat di environment variable."
    )

JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "720"))
SETUP_TOKEN_EXPIRE_MINUTES = int(os.getenv("SETUP_TOKEN_EXPIRE_MINUTES", "15"))

ENV = (os.getenv("ENV") or os.getenv("VERCEL_ENV") or "development").strip().lower()
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "https://minya-ku.vercel.app,http://localhost:3000,http://127.0.0.1:3000",
    ).split(",")
    if origin.strip()
]
