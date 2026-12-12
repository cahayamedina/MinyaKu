from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status

from core.security import check_rate_limit, get_current_user, hash_secret
from schemas.user_schema import (
    AdminUpdateUserRequest,
    CreateUserRequest,
    UpdateOwnProfileRequest,
    UserPublicResponse,
    to_public_user,
)
from services.user_service import (
    admin_update_user_account,
    fetch_all_users,
    fetch_user_by_username,
    fetch_users_by_rt,
    insert_new_user,
    update_own_profile,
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


@router.patch("/me/profile", response_model=UserPublicResponse)
async def update_my_profile(
    req: UpdateOwnProfileRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    Pembaruan mandiri profil pengguna terautentikasi (Semua Role: WARGA, ADMIN_RT, SUPER_ADMIN_RW).
    Hanya mengizinkan perubahan nama_lengkap, no_hp, dan privacy_show_name.
    """
    client_ip = request.client.host if request.client else "unknown"
    check_rate_limit(
        f"update_own_profile:{current_user['id']}:{client_ip}",
        max_attempts=20,
        window_seconds=300,
    )
    updated, changed_fields = await update_own_profile(
        current_user,
        nama_lengkap=req.nama_lengkap,
        no_hp=req.no_hp,
        privacy_show_name=req.privacy_show_name,
    )
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="UPDATE_OWN_PROFILE",
        target_table="users",
        target_id=str(current_user["id"]),
        reason=f"Pembaruan profil mandiri ({', '.join(changed_fields)})",
        ip_address=request.client.host if request.client else None,
    )
    return to_public_user(updated)


@router.patch("/{user_id}", response_model=UserPublicResponse)
async def update_user_account(
    user_id: int,
    req: AdminUpdateUserRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-13: Hanya SUPER_ADMIN_RW yang dapat memperbarui akun warga / Admin RT,
    mengubah penugasan RT/role, menonaktifkan/mengaktifkan kembali akun (beserta invalidasi JWT),
    atau mereset PIN perdana, dengan alasan wajib untuk audit_logs.
    """
    if current_user["role"] != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Hanya Super Admin RW yang dapat mengubah data atau status akun pengguna.",
        )

    updated, action, audit_reason = await admin_update_user_account(
        user_id,
        nama_lengkap=req.nama_lengkap,
        role=req.role,
        rt=req.rt,
        no_hp=req.no_hp,
        active=req.active,
        reset_first_login=req.reset_first_login,
        initial_password=req.initial_password,
        reason=req.reason,
    )
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action=action,
        target_table="users",
        target_id=str(user_id),
        reason=audit_reason,
        ip_address=request.client.host if request.client else None,
    )
    return to_public_user(updated)
