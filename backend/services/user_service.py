import re
import sys
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import bcrypt
from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_fetch_all, supabase_headers, supabase_request

USERNAME_REGEX = re.compile(r"^[A-Za-z0-9_-]{2,30}$")


def _log_db_error(context: str, resp_text: str) -> None:
    print(f"[DB ERROR] {context}: {resp_text}", file=sys.stderr)


async def fetch_user_by_username(username: str) -> Optional[dict]:
    clean = username.strip()
    if not USERNAME_REGEX.match(clean):
        return None
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {
        "username": f"eq.{clean.upper()}",
        "select": "*",
        "limit": "1",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        _log_db_error("fetch_user_by_username", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Terjadi gangguan saat mengakses layanan database.",
        )
    rows = resp.json()
    return rows[0] if rows else None


async def fetch_user_by_id(user_id: int) -> Optional[dict]:
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {
        "id": f"eq.{user_id}",
        "select": "*",
        "limit": "1",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        _log_db_error("fetch_user_by_id", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Terjadi gangguan saat mengakses layanan database.",
        )
    rows = resp.json()
    return rows[0] if rows else None


async def fetch_all_users() -> List[dict]:
    url = f"{SUPABASE_URL}/rest/v1/users"
    return await supabase_fetch_all(
        url,
        params={"select": "*", "order": "id.asc"},
        error_detail="Gagal mengambil daftar akun pengguna.",
    )


async def fetch_users_by_rt(rt: str) -> List[dict]:
    url = f"{SUPABASE_URL}/rest/v1/users"
    return await supabase_fetch_all(
        url,
        params={"rt": f"eq.{rt}", "select": "*", "order": "id.asc"},
        error_detail="Gagal mengambil daftar akun warga RT.",
    )


async def update_user_pin(user_id: int, new_pin: str, fallback_user: dict) -> dict:
    hashed_pin = bcrypt.hashpw(new_pin.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    next_token_version = int(fallback_user.get("token_version") or 1) + 1
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {"id": f"eq.{user_id}"}
    update_body = {
        "pin": hashed_pin,
        "is_first_login": False,
        "failed_login_attempts": 0,
        "locked_until": None,
        "token_version": next_token_version,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    resp = await supabase_request(
        "PATCH",
        url,
        headers=supabase_headers(prefer="return=representation"),
        params=params,
        json=update_body,
    )
    if resp.status_code not in (200, 204):
        _log_db_error("update_user_pin", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal menyimpan PIN ke database.",
        )
    updated_rows = resp.json()
    return updated_rows[0] if updated_rows else {**fallback_user, **update_body}


async def record_failed_login(user: dict) -> int:
    attempts = int(user.get("failed_login_attempts") or 0) + 1
    locked_until = None
    if attempts >= 5:
        locked_until = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {"id": f"eq.{user['id']}"}
    body = {
        "failed_login_attempts": attempts,
        "locked_until": locked_until,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        await supabase_request(
            "PATCH",
            url,
            headers=supabase_headers(prefer="return=minimal"),
            params=params,
            json=body,
        )
    except Exception as exc:
        print(f"[WARN] record_failed_login skipped: {exc}", file=sys.stderr)
    return attempts


async def reset_failed_login(user_id: int) -> None:
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {"id": f"eq.{user_id}"}
    body = {
        "failed_login_attempts": 0,
        "locked_until": None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        await supabase_request(
            "PATCH",
            url,
            headers=supabase_headers(prefer="return=minimal"),
            params=params,
            json=body,
        )
    except Exception as exc:
        print(f"[WARN] reset_failed_login skipped: {exc}", file=sys.stderr)


async def insert_new_user(new_row: dict) -> dict:
    url = f"{SUPABASE_URL}/rest/v1/users"
    resp = await supabase_request(
        "POST",
        url,
        headers=supabase_headers(prefer="return=representation"),
        json=new_row,
    )
    if resp.status_code not in (200, 201):
        _log_db_error("insert_new_user", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal membuat akun baru di database.",
        )
    return resp.json()[0]


async def update_user_fields(user_id: int, update_body: dict, fallback_user: dict) -> dict:
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {"id": f"eq.{user_id}"}
    payload = {
        **update_body,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    resp = await supabase_request(
        "PATCH",
        url,
        headers=supabase_headers(prefer="return=representation"),
        params=params,
        json=payload,
    )
    if resp.status_code not in (200, 204):
        _log_db_error("update_user_fields", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal memperbarui data akun pengguna di database.",
        )
    rows = resp.json() if resp.status_code == 200 else []
    return rows[0] if rows else {**fallback_user, **payload}


async def update_own_profile(
    current_user: dict,
    *,
    nama_lengkap: Optional[str] = None,
    no_hp: Optional[str] = None,
    privacy_show_name: Optional[bool] = None,
) -> tuple[dict, List[str]]:
    update_body: dict = {}
    changed_fields: List[str] = []

    if nama_lengkap is not None:
        clean_name = nama_lengkap.strip()
        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nama lengkap tidak boleh kosong.",
            )
        update_body["nama_lengkap"] = clean_name
        changed_fields.append("nama_lengkap")

    if no_hp is not None:
        update_body["no_hp"] = no_hp.strip() or "-"
        changed_fields.append("no_hp")

    if privacy_show_name is not None:
        update_body["privacy_show_name"] = privacy_show_name
        changed_fields.append("privacy_show_name")

    if not update_body:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimal satu kolom profil (nama_lengkap, no_hp, atau privacy_show_name) wajib diisi.",
        )

    updated = await update_user_fields(current_user["id"], update_body, current_user)
    return updated, changed_fields


async def admin_update_user_account(
    user_id: int,
    *,
    nama_lengkap: Optional[str] = None,
    role: Optional[str] = None,
    rt: Optional[str] = None,
    no_hp: Optional[str] = None,
    active: Optional[bool] = None,
    reset_first_login: Optional[bool] = None,
    initial_password: Optional[str] = None,
    reason: str,
) -> tuple[dict, str, str]:
    clean_reason = reason.strip()
    if len(clean_reason) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alasan perubahan wajib diisi minimal 3 karakter untuk jejak audit.",
        )

    target = await fetch_user_by_id(user_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Akun pengguna tidak ditemukan.",
        )

    if target.get("role") == "SUPER_ADMIN_RW" and (
        role is not None
        or rt is not None
        or active is False
        or reset_first_login is True
        or initial_password is not None
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Akun Super Admin RW tidak dapat diubah role, wilayah RT, direset, atau dinonaktifkan melalui endpoint ini.",
        )

    if initial_password is not None and reset_first_login is not True:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Pembaruan initial_password wajib disertai reset_first_login=true agar pengguna melakukan aktivasi ulang.",
        )

    update_body: dict = {}
    changed_notes: List[str] = []
    revoke_tokens = False

    if nama_lengkap is not None:
        clean_name = nama_lengkap.strip()
        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nama lengkap tidak boleh kosong.",
            )
        update_body["nama_lengkap"] = clean_name
        changed_notes.append(f"nama_lengkap='{clean_name}'")

    if role is not None:
        if role != target.get("role"):
            revoke_tokens = True
        update_body["role"] = role
        changed_notes.append(f"role={role}")

    if rt is not None:
        if rt != target.get("rt"):
            revoke_tokens = True
        update_body["rt"] = rt
        changed_notes.append(f"rt={rt}")

    if no_hp is not None:
        clean_phone = no_hp.strip() or "-"
        update_body["no_hp"] = clean_phone
        changed_notes.append(f"no_hp='{clean_phone}'")

    if active is not None:
        update_body["active"] = active
        if active is False:
            revoke_tokens = True
            changed_notes.append("active=false")
        else:
            update_body["failed_login_attempts"] = 0
            update_body["locked_until"] = None
            changed_notes.append("active=true")

    if reset_first_login is True:
        update_body["pin"] = None
        update_body["is_first_login"] = True
        update_body["failed_login_attempts"] = 0
        update_body["locked_until"] = None
        revoke_tokens = True
        changed_notes.append("reset_first_login=true")
        if initial_password is not None:
            clean_initial = initial_password.strip()
            if not clean_initial:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Password awal (initial_password) tidak boleh kosong.",
                )
            update_body["password"] = bcrypt.hashpw(
                clean_initial.lower().encode("utf-8"), bcrypt.gensalt()
            ).decode("utf-8")
            changed_notes.append("initial_password=[UPDATED]")

    if not changed_notes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Minimal satu perubahan data akun wajib dikirimkan.",
        )

    if revoke_tokens:
        update_body["token_version"] = int(target.get("token_version") or 1) + 1

    action = "UPDATE_USER_ACCOUNT"
    if active is False and target.get("active", True):
        action = "DEACTIVATE_USER"
    elif active is True and not target.get("active", True):
        action = "REACTIVATE_USER"
    elif reset_first_login is True:
        action = "RESET_USER_PIN"

    updated = await update_user_fields(user_id, update_body, target)
    audit_reason = f"[{target['username']}] {', '.join(changed_notes)} — Alasan: {clean_reason}"
    return updated, action, audit_reason


async def write_audit_log(
    actor_id: Optional[int],
    actor_role: str,
    action: str,
    target_table: Optional[str] = None,
    target_id: Optional[str] = None,
    reason: Optional[str] = None,
    ip_address: Optional[str] = None,
) -> None:
    url = f"{SUPABASE_URL}/rest/v1/audit_logs"
    payload = {
        "actor_id": actor_id,
        "actor_role": actor_role,
        "action": action,
        "target_table": target_table,
        "target_id": target_id,
        "reason": reason,
        "ip_address": ip_address,
    }
    try:
        await supabase_request(
            "POST",
            url,
            headers=supabase_headers(prefer="return=minimal"),
            json=payload,
        )
    except Exception as exc:
        print(f"[WARN] write_audit_log skipped: {exc}", file=sys.stderr)
