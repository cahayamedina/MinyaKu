import sys
from datetime import datetime, timezone
from typing import Dict, List, Optional

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request

# Fallback memori apabila SUPABASE_SERVICE_ROLE_KEY belum dikonfigurasi saat transisi RLS
_IN_MEMORY_DEPOSITS: List[Dict] = []


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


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


async def create_resident_submission(
    current_user: dict,
    proof_file_name: str,
    proof_url: Optional[str],
    estimated_volume_liters: Optional[float],
    resident_notes: Optional[str],
) -> Dict:
    now = _now_iso()
    suffix = datetime.now(timezone.utc).strftime("%H%M%S%f")[-6:]
    deposit_id = f"SET-2026-{suffix}"

    est_val = (
        round(float(estimated_volume_liters), 2)
        if estimated_volume_liters is not None
        else None
    )
    notes_clean = (resident_notes or "").strip() or None

    db_payload = {
        "id": deposit_id,
        "resident_id": current_user["id"],
        "resident_name": current_user["nama_lengkap"],
        "rt": current_user.get("rt") or "RT 01",
        "estimated_volume_liters": est_val,
        "volume_liters": 0.0,
        "status": "Menunggu konfirmasi",
        "proof_file_name": proof_file_name.strip(),
        "proof_path": proof_url,
        "resident_notes": notes_clean,
        "submitted_at": now,
    }

    try:
        url = f"{SUPABASE_URL}/rest/v1/setoran"
        resp = await supabase_request(
            "POST",
            url,
            headers=supabase_headers(prefer="return=representation"),
            json=db_payload,
        )
        if resp.status_code in (200, 201):
            return _db_row_to_response(resp.json()[0])
    except Exception as exc:
        print(f"[WARN] create_resident_submission fallback to memory: {exc}", file=sys.stderr)

    record = _db_row_to_response(db_payload)
    _IN_MEMORY_DEPOSITS.insert(0, record)
    return record


async def list_deposits_for_user(
    current_user: dict,
    rt_filter: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Dict]:
    role = current_user["role"]
    user_rt = current_user.get("rt")
    user_id_int = current_user["id"]

    try:
        url = f"{SUPABASE_URL}/rest/v1/setoran"
        params: Dict[str, str] = {"select": "*", "order": "submitted_at.desc"}
        if role == "WARGA":
            params["resident_id"] = f"eq.{user_id_int}"
        elif role == "ADMIN_RT" and user_rt:
            params["rt"] = f"eq.{user_rt}"
        elif role == "SUPER_ADMIN_RW" and rt_filter:
            params["rt"] = f"eq.{rt_filter}"

        if status_filter:
            params["status"] = f"eq.{status_filter}"

        resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
        if resp.status_code == 200:
            return [_db_row_to_response(r) for r in resp.json()]
    except Exception as exc:
        print(f"[WARN] list_deposits_for_user fallback to memory: {exc}", file=sys.stderr)

    user_id_str = f"DB-{user_id_int}"
    results: List[Dict] = []
    for item in _IN_MEMORY_DEPOSITS:
        if role == "WARGA" and item["resident_id"] != user_id_str:
            continue
        if role == "ADMIN_RT" and item["rt"] != user_rt:
            continue
        if role == "SUPER_ADMIN_RW" and rt_filter and item["rt"] != rt_filter:
            continue
        if status_filter and item["status"] != status_filter:
            continue
        results.append(item)
    return results


async def find_deposit_by_id(deposit_id: str) -> Optional[Dict]:
    try:
        url = f"{SUPABASE_URL}/rest/v1/setoran"
        params = {"id": f"eq.{deposit_id}", "select": "*", "limit": "1"}
        resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
        if resp.status_code == 200 and resp.json():
            return _db_row_to_response(resp.json()[0])
    except Exception as exc:
        print(f"[WARN] find_deposit_by_id fallback to memory: {exc}", file=sys.stderr)

    for item in _IN_MEMORY_DEPOSITS:
        if item["id"] == deposit_id:
            return item
    return None


async def confirm_deposit_by_rt_admin(
    target: Dict,
    admin_user: dict,
    actual_volume_liters: float,
    status_val: str,
    admin_notes: Optional[str],
) -> Dict:
    now = _now_iso()
    vol_clean = round(float(actual_volume_liters), 2)
    notes_clean = admin_notes.strip() if admin_notes and admin_notes.strip() else target.get("admin_notes")

    try:
        url = f"{SUPABASE_URL}/rest/v1/setoran"
        params = {"id": f"eq.{target['id']}"}
        patch_body = {
            "volume_liters": vol_clean,
            "status": status_val,
            "confirmed_at": now,
            "confirmed_by_id": admin_user["id"],
            "confirmed_by_name": admin_user["nama_lengkap"],
            "admin_notes": notes_clean,
        }
        resp = await supabase_request(
            "PATCH",
            url,
            headers=supabase_headers(prefer="return=representation"),
            params=params,
            json=patch_body,
        )
        if resp.status_code in (200, 204) and resp.json():
            return _db_row_to_response(resp.json()[0])
    except Exception as exc:
        print(f"[WARN] confirm_deposit_by_rt_admin fallback to memory: {exc}", file=sys.stderr)

    target["volume_liters"] = vol_clean
    target["status"] = status_val
    target["confirmed_at"] = now
    target["confirmed_by_id"] = f"DB-{admin_user['id']}"
    target["confirmed_by_name"] = admin_user["nama_lengkap"]
    target["admin_notes"] = notes_clean
    return target
