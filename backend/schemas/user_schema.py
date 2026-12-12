from typing import Optional
from pydantic import BaseModel, Field


class UserPublicResponse(BaseModel):
    id: int
    username: str
    nama_lengkap: str
    role: str
    rt: Optional[str] = None
    no_hp: Optional[str] = None
    is_first_login: bool
    privacy_show_name: bool = True
    total_liter: float = 0.0
    active: bool = True


class LoginRequest(BaseModel):
    username: str = Field(
        ...,
        pattern=r"^[A-Za-z0-9_-]{2,30}$",
        description="Nomor rumah (misal B713) atau ID Admin (alfanumerik, _ atau -)",
    )
    credential: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Nama depan KK (saat login pertama) atau PIN 6 digit",
    )


class LoginResponse(BaseModel):
    ok: bool
    requires_pin_setup: bool
    message: str
    access_token: Optional[str] = None
    setup_token: Optional[str] = None
    token_type: str = "bearer"
    user: UserPublicResponse


class SetupPinRequest(BaseModel):
    new_pin: str = Field(..., pattern=r"^\d{6}$", description="PIN 6 digit angka")
    confirm_pin: str = Field(..., pattern=r"^\d{6}$", description="Konfirmasi PIN 6 digit angka")


class ChangePinRequest(BaseModel):
    current_pin: str = Field(..., min_length=1, max_length=100)
    new_pin: str = Field(..., pattern=r"^\d{6}$", description="PIN baru 6 digit angka")


class CheckUsernameResponse(BaseModel):
    use_pin_pad: bool = False


class CreateUserRequest(BaseModel):
    username: str = Field(
        ...,
        pattern=r"^[A-Za-z0-9_-]{2,30}$",
        description="Nomor rumah tanpa spasi (misal B715) atau ID Admin RT",
    )
    password: str = Field(..., min_length=1, max_length=100, description="Nama depan Kepala Keluarga untuk login pertama")
    nama_lengkap: str = Field(..., min_length=1, max_length=100)
    role: str = Field(default="WARGA", pattern="^(WARGA|ADMIN_RT)$")
    rt: str = Field(..., pattern="^RT 0[1-7]$")
    no_hp: Optional[str] = "-"


class AdminUpdateUserRequest(BaseModel):
    nama_lengkap: Optional[str] = Field(default=None, min_length=1, max_length=100)
    role: Optional[str] = Field(default=None, pattern="^(WARGA|ADMIN_RT)$")
    rt: Optional[str] = Field(default=None, pattern="^RT 0[1-7]$")
    no_hp: Optional[str] = Field(default=None, max_length=30)
    active: Optional[bool] = None
    reset_first_login: Optional[bool] = Field(
        default=None,
        description="Jika True, reset PIN dan wajibkan login pertama ulang serta hanguskan sesi aktif",
    )
    initial_password: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Opsional (wajib bersama reset_first_login=True): perbarui password awal (Nama Depan KK)",
    )
    reason: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Alasan perubahan akun/penugasan untuk jejak audit (FR-13)",
    )


class UpdateOwnProfileRequest(BaseModel):
    nama_lengkap: Optional[str] = Field(default=None, min_length=1, max_length=100)
    no_hp: Optional[str] = Field(default=None, max_length=30)
    privacy_show_name: Optional[bool] = None


def to_public_user(row: dict) -> UserPublicResponse:
    return UserPublicResponse(
        id=row["id"],
        username=row["username"],
        nama_lengkap=row["nama_lengkap"],
        role=row["role"],
        rt=row.get("rt"),
        no_hp=row.get("no_hp"),
        is_first_login=bool(row.get("is_first_login", False)),
        privacy_show_name=bool(row.get("privacy_show_name", True)),
        total_liter=float(row.get("total_liter") or 0.0),
        active=bool(row.get("active", True)),
    )
