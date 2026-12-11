import re
import secrets
import sys
from datetime import datetime, timezone
from typing import Dict, List, Optional

import httpx
from fastapi import HTTPException, status

from core.config import SUPABASE_KEY, SUPABASE_URL
from core.database import supabase_headers, supabase_request

STORAGE_BUCKET = "bukti-setoran"
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}
MAX_PROOF_BYTES = 2 * 1024 * 1024

DB_UNAVAILABLE_MESSAGE = "Terjadi gangguan saat mengakses layanan database."


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _log_db_error(context: str, resp_text: str) -> None:
    print(f"[DB ERROR] {context}: {resp_text}", file=sys.stderr)


def _db_error(context: str, resp_text: str) -> HTTPException:
    _log_db_error(context, resp_text)
    return HTTPException(
        status_code=status.HTTP_502_BAD_GATEWAY,
        detail=DB_UNAVAILABLE_MESSAGE,
    )


def _db_row_to_response(row: dict) -> Dict:
    return {
        "id": row["id"],
        "resident_id": f"DB-{row['resident_id']}",
        "resident_name": row["resident_name"],
        "rt": row["rt"],
        "estimated_volume_liters": (
            float(row["estimated_volume_liters"])
            if row.get("estimated_volume_liters") is not None
            else None
        ),
        "volume_liters": float(row.get("volume_liters") or 0.0),
        "submitted_at": row["submitted_at"],
        "confirmed_at": row.get("confirmed_at"),
        "confirmed_by_id": (
            f"DB-{row['confirmed_by_id']}" if row.get("confirmed_by_id") else None
        ),
        "confirmed_by_name": row.get("confirmed_by_name"),
        "status": row["status"],
        "resident_notes": row.get("resident_notes"),
        "admin_notes": row.get("admin_notes"),
        "proof_file_name": row["proof_file_name"],
        "proof_url": row.get("proof_path"),
    }


def _proof_path_pattern(user_id: int) -> re.Pattern:
    # Format dibuat oleh upload_proof_to_storage: RT01/2026/12/USR10_20261210_204500_123456.jpg
    return re.compile(
        rf"^RT\d{{2}}/\d{{4}}/\d{{2}}/USR{user_id}_\d{{8}}_\d{{6}}_\d{{6}}\.(jpg|png|webp)$"
    )


def validate_proof_path(proof_path: Optional[str], current_user: dict) -> str:
    """
    Foto bukti wajib berasal dari unggahan milik akun yang sedang mengajukan.
    Mencegah warga mengacu ke berkas milik warga lain (kebocoran lewat signed URL).
    """
    cleaned = (proof_path or "").strip()
    if not cleaned or not _proof_path_pattern(current_user["id"]).match(cleaned):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Foto bukti tidak valid. Unggah foto bukti terlebih dahulu melalui aplikasi.",
        )
    return cleaned


async def create_resident_submission(
    current_user: dict,
    proof_file_name: str,
    proof_path: str,
    estimated_volume_liters: Optional[float],
    resident_notes: Optional[str],
) -> Dict:
    now = datetime.now(timezone.utc)
    deposit_id = f"SET-{now.year}-{secrets.token_hex(4).upper()}"

    est_val = (
        round(float(estimated_volume_liters), 2)
        if estimated_volume_liters is not None
        else None
    )

    db_payload = {
        "id": deposit_id,
        "resident_id": current_user["id"],
        "resident_name": current_user["nama_lengkap"],
        "rt": current_user["rt"],
        "estimated_volume_liters": est_val,
        "volume_liters": 0.0,
        "status": "Menunggu konfirmasi",
        "proof_file_name": proof_file_name.strip(),
        "proof_path": proof_path,
        "resident_notes": (resident_notes or "").strip() or None,
        "submitted_at": now.isoformat(),
    }

    resp = await supabase_request(
        "POST",
        f"{SUPABASE_URL}/rest/v1/setoran",
        headers=supabase_headers(prefer="return=representation"),
        json=db_payload,
    )
    if resp.status_code not in (200, 201):
        raise _db_error("create_resident_submission", resp.text)
    return _db_row_to_response(resp.json()[0])


async def list_deposits_for_user(
    current_user: dict,
    rt_filter: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Dict]:
    role = current_user["role"]
    user_rt = current_user.get("rt")

    params: Dict[str, str] = {"select": "*", "order": "submitted_at.desc"}
    if role == "WARGA":
        params["resident_id"] = f"eq.{current_user['id']}"
    elif role == "ADMIN_RT":
        if not user_rt:
            return []
        params["rt"] = f"eq.{user_rt}"
    elif role == "SUPER_ADMIN_RW" and rt_filter:
        params["rt"] = f"eq.{rt_filter}"

    if status_filter:
        params["status"] = f"eq.{status_filter}"

    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/setoran",
        headers=supabase_headers(),
        params=params,
    )
    if resp.status_code != 200:
        raise _db_error("list_deposits_for_user", resp.text)
    return [_db_row_to_response(r) for r in resp.json()]


async def find_deposit_by_id(deposit_id: str) -> Optional[Dict]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/setoran",
        headers=supabase_headers(),
        params={"id": f"eq.{deposit_id}", "select": "*", "limit": "1"},
    )
    if resp.status_code != 200:
        raise _db_error("find_deposit_by_id", resp.text)
    rows = resp.json()
    return _db_row_to_response(rows[0]) if rows else None


async def confirm_deposit_by_rt_admin(
    target: Dict,
    admin_user: dict,
    actual_volume_liters: float,
    status_val: str,
    admin_notes: Optional[str],
) -> Dict:
    """
    Konfirmasi/koreksi setoran lewat fungsi database `confirm_setoran` yang atomik:
    memperbarui baris setoran sekaligus users.total_liter berdasarkan selisih kontribusi
    terverifikasi, sehingga tidak ada penghitungan ganda saat status dikoreksi.
    """
    resp = await supabase_request(
        "POST",
        f"{SUPABASE_URL}/rest/v1/rpc/confirm_setoran",
        headers=supabase_headers(),
        json={
            "p_id": target["id"],
            "p_volume": round(float(actual_volume_liters), 2),
            "p_status": status_val,
            "p_notes": admin_notes or "",
            "p_admin_id": admin_user["id"],
            "p_admin_name": admin_user["nama_lengkap"],
        },
    )
    if resp.status_code != 200:
        raise _db_error("confirm_deposit_by_rt_admin", resp.text)
    body = resp.json()
    row = body[0] if isinstance(body, list) else body
    return _db_row_to_response(row)


def _detect_image_type(content: bytes) -> Optional[str]:
    if content.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "image/webp"
    return None


async def upload_proof_to_storage(
    current_user: dict,
    filename: str,
    content_type: str,
    content: bytes,
    folder_prefix: Optional[str] = None,
) -> Dict[str, str]:
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format foto bukti harus JPG, PNG, atau WEBP.",
        )
    if len(content) == 0 or len(content) > MAX_PROOF_BYTES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ukuran foto bukti maksimal 2 MB.",
        )
    # Isi berkas harus benar-benar gambar sesuai tipe yang dinyatakan (bukan sekadar header).
    if _detect_image_type(content) != content_type:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Isi berkas tidak sesuai dengan format foto yang dipilih.",
        )

    ext = ALLOWED_IMAGE_TYPES[content_type]
    if folder_prefix:
        clean_prefix = re.sub(r"[^A-Za-z0-9_-]", "", folder_prefix).upper() or "RW"
    else:
        rt_code = re.sub(r"[^A-Za-z0-9]", "", current_user.get("rt") or "")
        if not re.fullmatch(r"RT\d{2}", rt_code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Akun belum dikaitkan dengan wilayah RT.",
            )
        clean_prefix = rt_code
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%d_%H%M%S_%f")
    object_path = f"{clean_prefix}/{now.strftime('%Y/%m')}/USR{current_user['id']}_{stamp}.{ext}"

    upload_url = f"{SUPABASE_URL}/storage/v1/object/{STORAGE_BUCKET}/{object_path}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": content_type,
        "x-upsert": "false",
    }
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.post(upload_url, headers=headers, content=content)
    except Exception as exc:
        print(f"[STORAGE ERROR] upload exception: {exc}", file=sys.stderr)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Layanan penyimpanan foto sedang tidak dapat dijangkau.",
        )
    if resp.status_code not in (200, 201):
        print(f"[STORAGE ERROR] upload_proof_to_storage: {resp.text}", file=sys.stderr)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengunggah foto bukti ke penyimpanan.",
        )

    return {
        "proof_file_name": re.sub(r"[^A-Za-z0-9._-]", "_", filename or f"bukti.{ext}")[:120],
        "proof_path": object_path,
    }


async def create_signed_proof_url(object_path: str, expires_in: int = 3600) -> str:
    sign_url = f"{SUPABASE_URL}/storage/v1/object/sign/{STORAGE_BUCKET}/{object_path}"
    resp = await supabase_request(
        "POST",
        sign_url,
        headers=supabase_headers(),
        json={"expiresIn": expires_in},
    )
    if resp.status_code != 200:
        print(f"[STORAGE ERROR] create_signed_proof_url: {resp.text}", file=sys.stderr)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal membuat tautan akses foto bukti.",
        )
    signed_path = resp.json().get("signedURL") or ""
    if signed_path.startswith("http"):
        return signed_path
    return f"{SUPABASE_URL}/storage/v1{signed_path}"
