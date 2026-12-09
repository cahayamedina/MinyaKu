from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status

from core.security import get_current_user, hash_secret
from schemas.user_schema import CreateUserRequest, UserPublicResponse, to_public_user
from services.user_service import (
    fetch_all_users,
    fetch_user_by_username,
    fetch_users_by_rt,
    insert_new_user,
    write_audit_log,
)

router = APIRouter(prefix="/api/users", tags=["Manajemen Akun Pengguna"])


@router.get("", response_model=List[UserPublicResponse])
async def list_users(current_user: dict = Depends(get_current_user)):
    """
    Mengambil daftar akun terdaftar dari tabel public.users di Supabase.
    - SUPER_ADMIN_RW: melihat seluruh akun.
    - ADMIN_RT: hanya melihat akun pada wilayah RT yang ditugaskan.
    - WARGA: ditolak (403 Forbidden).
    """
    role = current_user["role"]
    if role == "SUPER_ADMIN_RW":
        rows = await fetch_all_users()
        return [to_public_user(r) for r in rows]

    if role == "ADMIN_RT":
        user_rt = current_user.get("rt")
        if not user_rt:
            return []
        rows = await fetch_users_by_rt(user_rt)
        return [to_public_user(r) for r in rows]

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Akses ditolak: Anda tidak berwenang melihat daftar akun warga.",
    )


@router.post("", response_model=UserPublicResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    req: CreateUserRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    Hanya SUPER_ADMIN_RW yang dapat mendaftarkan akun Warga / Admin RT baru.
    Akun baru otomatis memiliki is_first_login = True dan pin = None.
    """
    if current_user["role"] != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Hanya Super Admin RW yang dapat menambahkan akun baru.",
        )

    clean_username = req.username.strip().upper()
    existing = await fetch_user_by_username(clean_username)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Username / Nomor Rumah '{clean_username}' sudah terdaftar.",
        )

    new_row = {
        "username": clean_username,
        "password": hash_secret(req.password.strip().lower()),
        "pin": None,
        "is_first_login": True,
        "nama_lengkap": req.nama_lengkap.strip(),
        "role": req.role,
        "rt": req.rt,
        "no_hp": (req.no_hp or "-").strip(),
        "total_liter": 0.0,
        "active": True,
    }
    created = await insert_new_user(new_row)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CREATE_USER",
        target_table="users",
        target_id=str(created["id"]),
        reason=f"Super Admin RW mendaftarkan akun {clean_username} ({req.role} - {req.rt})",
        ip_address=request.client.host if request.client else None,
    )
    return to_public_user(created)
