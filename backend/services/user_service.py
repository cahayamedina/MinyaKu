import re
import sys
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import bcrypt
from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request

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
    params = {"select": "*", "order": "id.asc"}
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        _log_db_error("fetch_all_users", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil daftar akun pengguna.",
        )
    return resp.json()


async def fetch_users_by_rt(rt: str) -> List[dict]:
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {
        "rt": f"eq.{rt}",
        "select": "*",
        "order": "id.asc",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        _log_db_error("fetch_users_by_rt", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil daftar akun warga RT.",
        )
    return resp.json()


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
