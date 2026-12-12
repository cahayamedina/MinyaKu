import re
import secrets
import sys
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_fetch_all, supabase_headers, supabase_request
from schemas.handover_schema import (
    ConfirmHandoverFundRequest,
    CreateHandoverRequest,
)


def _log_db_error(context: str, resp_text: str) -> None:
    print(f"[DB ERROR] {context}: {resp_text}", file=sys.stderr)


_SAFE_PLAIN_FILENAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]{0,119}$")


def sanitize_proof_path(
    proof_path: str,
    allowed_prefixes: Tuple[str, ...] = ("DINAS", "FINANCE", "SEMBAKO"),
) -> str:
    cleaned = proof_path.strip()
    lowered = cleaned.lower()
    if (
        not cleaned
        or ".." in cleaned
        or "\\" in cleaned
        or any(ord(ch) < 32 for ch in cleaned)
        or lowered.startswith(("javascript:", "vbscript:", "data:"))
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format bukti tidak valid atau mengandung karakter terlarang.",
        )

    prefix_pattern = "|".join(re.escape(p) for p in allowed_prefixes)
    storage_re = re.compile(
        rf"^({prefix_pattern})/\d{{4}}/\d{{2}}/USR\d+_\d{{8}}_\d{{6}}_\d{{6}}\.(jpg|png|webp)$"
    )
    if storage_re.fullmatch(cleaned):
        return cleaned

    if "/" not in cleaned and _SAFE_PLAIN_FILENAME_RE.fullmatch(cleaned):
        return cleaned

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Format path foto bukti tidak sesuai ketentuan folder penyimpanan yang diizinkan.",
    )


async def get_oil_stock_summary() -> Dict[str, float]:
    """
    Menghitung neraca stok minyak RW sesuai FR-08 & Bab 9.1 PRD:
    - total_verified_volume_liters: penjumlahan setoran berstatus 'Terverifikasi'
    - total_handed_over_volume_liters: penjumlahan penyerahan ke dinas
    - remaining_recorded_volume_liters: selisih stok tercatat
    """
    setoran_rows = await supabase_fetch_all(
        f"{SUPABASE_URL}/rest/v1/setoran",
        params={"status": "eq.Terverifikasi", "select": "volume_liters", "order": "id.asc"},
        error_detail="Gagal membaca catatan volume setoran terverifikasi.",
    )
    handover_rows = await supabase_fetch_all(
        f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
        params={"select": "volume_liters", "order": "id.asc"},
        error_detail="Gagal membaca catatan penyerahan ke dinas.",
    )

    total_verified = round(
        sum(float(r.get("volume_liters") or 0.0) for r in setoran_rows),
        2,
    )
    total_handed_over = round(
        sum(float(r.get("volume_liters") or 0.0) for r in handover_rows),
        2,
    )
    remaining = round(total_verified - total_handed_over, 2)

    return {
        "total_verified_volume_liters": total_verified,
        "total_handed_over_volume_liters": total_handed_over,
        "remaining_recorded_volume_liters": remaining,
    }


async def _fetch_user_names_map() -> Dict[int, str]:
    try:
        rows = await supabase_fetch_all(
            f"{SUPABASE_URL}/rest/v1/users",
            params={"select": "id,nama_lengkap", "order": "id.asc"},
        )
    except HTTPException:
        return {}
    return {int(r["id"]): r["nama_lengkap"] for r in rows}


def _to_handover_response(row: dict, names_map: Dict[int, str]) -> dict:
    rec_id = row.get("recorded_by_id")
    return {
        "id": row["id"],
        "handover_date": str(row["handover_date"]),
        "agency_name": row["agency_name"],
        "volume_liters": float(row.get("volume_liters") or 0.0),
        "fund_status": row["fund_status"],
        "fund_received_rp": int(row.get("fund_received_rp") or 0),
        "fund_received_date": (
            str(row["fund_received_date"]) if row.get("fund_received_date") else None
        ),
        "proof_path": row.get("proof_path"),
        "notes": row.get("notes"),
        "recorded_by_id": rec_id,
        "recorded_by_name": names_map.get(rec_id, "Pengurus RW (Super Admin)"),
        "created_at": str(row["created_at"]),
    }


async def list_handovers_with_summary() -> dict:
    summary = await get_oil_stock_summary()
    rows = await supabase_fetch_all(
        f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
        params={"select": "*", "order": "handover_date.desc,created_at.desc"},
        error_detail="Gagal mengambil daftar penyerahan ke dinas.",
    )

    names_map = await _fetch_user_names_map()
    items = [_to_handover_response(r, names_map) for r in rows]
    return {"summary": summary, "items": items}


async def find_handover_by_id(handover_id: str) -> Optional[dict]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
        headers=supabase_headers(),
        params={"id": f"eq.{handover_id}", "select": "*", "limit": "1"},
    )
    if resp.status_code != 200:
        _log_db_error("find_handover_by_id", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mencari data penyerahan dinas.",
        )
    rows = resp.json()
    if not rows:
        return None
    names_map = await _fetch_user_names_map()
    return _to_handover_response(rows[0], names_map)


async def _insert_handover_income_to_dana_program(
    handover_id: str,
    transaction_date: str,
    amount_rp: int,
    volume_liters: float,
    agency_name: str,
    proof_path: str,
    recorded_by_id: int,
    is_follow_up: bool = False,
) -> None:
    fin_id = f"FIN-{datetime.now(timezone.utc).year}-{secrets.token_hex(4).upper()}"
    prefix = "Penerimaan dana susulan atas penyerahan" if is_follow_up else "Penerimaan dana dari penyerahan"
    payload = {
        "id": fin_id,
        "transaction_date": transaction_date,
        "type": "DANA_MASUK",
        "category": "Penerimaan Dinas Kebersihan",
        "amount_rp": amount_rp,
        "description": f"{prefix} {handover_id} ({volume_liters} L) ke {agency_name}",
        "reference_id": handover_id,
        "proof_path": proof_path,
        "recorded_by_id": recorded_by_id,
    }
    resp = await supabase_request(
        "POST",
        f"{SUPABASE_URL}/rest/v1/dana_program",
        headers=supabase_headers(prefer="return=minimal"),
        json=payload,
    )
    if resp.status_code not in (200, 201, 204):
        _log_db_error("_insert_handover_income_to_dana_program", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Penyerahan tercatat, namun gagal menyinkronkan dana masuk ke Dana Program.",
        )


async def create_handover_record(
    req: CreateHandoverRequest,
    current_user: dict,
) -> dict:
    vol_clean = round(float(req.volume_liters), 2)
    safe_proof = sanitize_proof_path(req.proof_path, allowed_prefixes=("DINAS",))

    # FR-08: Validasi stok tersedia kecuali Super Admin mengonfirmasi override peringatan
    summary = await get_oil_stock_summary()
    remaining = summary["remaining_recorded_volume_liters"]
    if vol_clean > remaining and not req.force_override_stock_warning:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                f"Peringatan Stok: Volume penyerahan ({vol_clean} L) melebihi sisa stok "
                f"tercatat ({remaining} L). Kirim ulang dengan force_override_stock_warning=true "
                "jika ingin melanjutkan dengan konfirmasi berwenang."
            ),
        )

    if req.fund_status == "Sudah Diterima" and req.fund_received_rp <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Masukkan nominal dana diterima (> Rp 0) apabila status dana 'Sudah Diterima'.",
        )

    now = datetime.now(timezone.utc)
    handover_id = f"SRH-{now.year}-{secrets.token_hex(4).upper()}"
    fund_rp = req.fund_received_rp if req.fund_status == "Sudah Diterima" else 0
    fund_date = (
        (req.fund_received_date or req.handover_date).isoformat()
        if req.fund_status == "Sudah Diterima"
        else None
    )

    db_payload = {
        "id": handover_id,
        "handover_date": req.handover_date.isoformat(),
        "agency_name": req.agency_name.strip(),
        "volume_liters": vol_clean,
        "fund_status": req.fund_status,
        "fund_received_rp": fund_rp,
        "fund_received_date": fund_date,
        "proof_path": safe_proof,
        "notes": (req.notes or "").strip() or None,
        "recorded_by_id": current_user["id"],
    }

    resp = await supabase_request(
        "POST",
        f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
        headers=supabase_headers(prefer="return=representation"),
        json=db_payload,
    )
    if resp.status_code not in (200, 201):
        _log_db_error("create_handover_record", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal menyimpan catatan penyerahan ke dinas.",
        )

    created_row = resp.json()[0]

    # FR-08 & Bab 9.2: Dana masuk hanya dicatat ke dana_program jika benar-benar sudah diterima
    if req.fund_status == "Sudah Diterima" and fund_rp > 0 and fund_date:
        try:
            await _insert_handover_income_to_dana_program(
                handover_id=handover_id,
                transaction_date=fund_date,
                amount_rp=fund_rp,
                volume_liters=vol_clean,
                agency_name=created_row["agency_name"],
                proof_path=safe_proof,
                recorded_by_id=current_user["id"],
                is_follow_up=False,
            )
        except HTTPException:
            # Kompensasi rollback agar tidak ada catatan penyerahan yatim tanpa dana_program
            await supabase_request(
                "DELETE",
                f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
                headers=supabase_headers(),
                params={"id": f"eq.{handover_id}"},
            )
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Gagal menyinkronkan dana masuk ke Dana Program. Pencatatan penyerahan dibatalkan.",
            )

    names_map = {int(current_user["id"]): current_user["nama_lengkap"]}
    return _to_handover_response(created_row, names_map)


async def confirm_handover_fund_received(
    handover_id: str,
    req: ConfirmHandoverFundRequest,
    current_user: dict,
) -> dict:
    existing = await find_handover_by_id(handover_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan penyerahan '{handover_id}' tidak ditemukan.",
        )
    if existing["fund_status"] == "Sudah Diterima":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Dana untuk penyerahan ini sudah tercatat diterima sebelumnya.",
        )

    safe_proof = sanitize_proof_path(req.proof_path, allowed_prefixes=("DINAS",))
    merged_notes = existing.get("notes")
    if req.notes and req.notes.strip():
        merged_notes = (
            f"{merged_notes} | [Dana Susulan] {req.notes.strip()}"
            if merged_notes
            else f"[Dana Susulan] {req.notes.strip()}"
        )

    patch_body = {
        "fund_status": "Sudah Diterima",
        "fund_received_rp": req.fund_received_rp,
        "fund_received_date": req.fund_received_date.isoformat(),
        "proof_path": safe_proof,
        "notes": merged_notes,
    }

    # Conditional PATCH mencegah race condition / double-confirm dana
    resp = await supabase_request(
        "PATCH",
        f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
        headers=supabase_headers(prefer="return=representation"),
        params={"id": f"eq.{handover_id}", "fund_status": "eq.Belum Diterima"},
        json=patch_body,
    )
    if resp.status_code not in (200, 204):
        _log_db_error("confirm_handover_fund_received", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal memperbarui status penerimaan dana penyerahan.",
        )
    updated_rows = resp.json()
    if not updated_rows:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Dana untuk penyerahan ini sudah dikonfirmasi sebelumnya.",
        )

    updated_row = updated_rows[0]
    try:
        await _insert_handover_income_to_dana_program(
            handover_id=handover_id,
            transaction_date=req.fund_received_date.isoformat(),
            amount_rp=req.fund_received_rp,
            volume_liters=float(updated_row["volume_liters"]),
            agency_name=updated_row["agency_name"],
            proof_path=safe_proof,
            recorded_by_id=current_user["id"],
            is_follow_up=True,
        )
    except HTTPException:
        # Kompensasi rollback status penyerahan ke kondisi semula agar dapat di-retry tanpa 409 Conflict
        await supabase_request(
            "PATCH",
            f"{SUPABASE_URL}/rest/v1/penyerahan_dinas",
            headers=supabase_headers(prefer="return=minimal"),
            params={"id": f"eq.{handover_id}"},
            json={
                "fund_status": "Belum Diterima",
                "fund_received_rp": 0,
                "fund_received_date": None,
                "proof_path": existing.get("proof_path"),
                "notes": existing.get("notes"),
            },
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal menyinkronkan dana susulan ke Dana Program. Status penyerahan dikembalikan ke 'Belum Diterima'.",
        )

    names_map = await _fetch_user_names_map()
    return _to_handover_response(updated_row, names_map)

