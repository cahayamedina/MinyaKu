from datetime import datetime, timezone
from typing import Dict, List, Optional

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request

# Penyimpanan memori terintegrasi sebagai fallback/cache apabila tabel setoran di Supabase
# belum memiliki seluruh kolom baru FR-03 (seperti estimated_volume_liters / status string)
_IN_MEMORY_DEPOSITS: List[Dict] = []


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


async def create_resident_submission(
    current_user: dict,
    proof_file_name: str,
    proof_url: Optional[str],
    estimated_volume_liters: Optional[float],
    resident_notes: Optional[str],
) -> Dict:
    now = _now_iso()
    seq = len(_IN_MEMORY_DEPOSITS) + 1
    deposit_id = f"SET-2026-{seq:03d}"

    record: Dict = {
        "id": deposit_id,
        "resident_id": f"DB-{current_user['id']}",
        "resident_name": current_user["nama_lengkap"],
        "rt": current_user.get("rt") or "RT 01",
        "estimated_volume_liters": (
            round(float(estimated_volume_liters), 2)
            if estimated_volume_liters is not None
            else None
        ),
        "volume_liters": 0.0,
        "submitted_at": now,
        "confirmed_at": None,
        "confirmed_by_id": None,
        "confirmed_by_name": None,
        "status": "Menunggu konfirmasi",
        "resident_notes": (resident_notes or "").strip() or None,
        "admin_notes": None,
        "proof_file_name": proof_file_name.strip(),
        "proof_url": proof_url,
    }

    # Upayakan sinkronisasi ke tabel public.setoran di Supabase bila tabel tersedia
    try:
        url = f"{SUPABASE_URL}/rest/v1/setoran"
        supabase_payload = {
            "user_id": current_user["id"],
            "rt": record["rt"],
            "volume_liter": 0.0,
            "bukti_foto": record["proof_file_name"],
            "status": "Menunggu konfirmasi",
            "catatan": record["resident_notes"] or "",
        }
        await supabase_request(
            "POST",
            url,
            headers=supabase_headers(prefer="return=minimal"),
            json=supabase_payload,
        )
    except Exception:
        # Fallback aman ke state aplikasi bila tabel setoran menggunakan skema berbeda
        pass

    _IN_MEMORY_DEPOSITS.insert(0, record)
    return record


async def list_deposits_for_user(
    current_user: dict,
    rt_filter: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Dict]:
    role = current_user["role"]
    user_rt = current_user.get("rt")
    user_id_str = f"DB-{current_user['id']}"

    results: List[Dict] = []
    for item in _IN_MEMORY_DEPOSITS:
        # FR-04 & Aturan Bisnis #15: Pembatasan hak akses data per role di backend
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
    target["volume_liters"] = round(float(actual_volume_liters), 2)
    target["status"] = status_val
    target["confirmed_at"] = now
    target["confirmed_by_id"] = f"DB-{admin_user['id']}"
    target["confirmed_by_name"] = admin_user["nama_lengkap"]
    if admin_notes is not None and admin_notes.strip():
        target["admin_notes"] = admin_notes.strip()
    return target
