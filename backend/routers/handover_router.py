from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status

from core.security import check_rate_limit, get_current_user
from schemas.common_schema import SignedProofUrlResponse, UploadProofResponse
from schemas.handover_schema import (
    ConfirmHandoverFundRequest,
    CreateHandoverRequest,
    HandoverListResponse,
    HandoverResponse,
)
from services.deposit_service import (
    MAX_PROOF_BYTES,
    create_signed_proof_url,
    upload_proof_to_storage,
)
from services.handover_service import (
    confirm_handover_fund_received,
    create_handover_record,
    find_handover_by_id,
    list_handovers_with_summary,
)
from services.user_service import write_audit_log

router = APIRouter(
    prefix="/api/handovers",
    tags=["Penyerahan Minyak ke Dinas (FR-08)"],
)


def _require_super_admin(current_user: dict) -> None:
    if current_user.get("role") != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Hanya Super Admin RW yang berwenang mengelola penyerahan minyak ke dinas (FR-08).",
        )


def _client_ip(request: Request) -> Optional[str]:
    return request.client.host if request.client else None


@router.get("", response_model=HandoverListResponse)
async def list_handovers(current_user: dict = Depends(get_current_user)):
    """
    FR-08 & Aturan Bisnis #11:
    Menampilkan ringkasan stok minyak RW (total terverifikasi, total diserahkan, sisa stok)
    beserta riwayat penyerahan ke Dinas Kebersihan Kota Bekasi.
    Khusus Super Admin RW.
    """
    _require_super_admin(current_user)
    return await list_handovers_with_summary()


@router.post("/upload-proof", response_model=UploadProofResponse)
async def upload_handover_proof(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Mengunggah foto berita acara serah terima atau bukti transfer dana ke bucket private
    Supabase Storage ('bukti-setoran' folder DINAS/). Hanya mengizinkan JPG, PNG, WEBP maks 2 MB.
    """
    _require_super_admin(current_user)
    check_rate_limit(f"upload-handover:{current_user['id']}", max_attempts=20, window_seconds=300)
    content = await file.read(MAX_PROOF_BYTES + 1)
    return await upload_proof_to_storage(
        current_user=current_user,
        filename=file.filename or "berita_acara.jpg",
        content_type=file.content_type or "",
        content=content,
        folder_prefix="DINAS",
    )


@router.get("/{handover_id}/proof-url", response_model=SignedProofUrlResponse)
async def get_handover_proof_url(
    handover_id: str,
    current_user: dict = Depends(get_current_user),
):
    """
    Menerbitkan Signed URL sementara (1 jam) untuk foto bukti penyerahan dinas / transfer.
    """
    _require_super_admin(current_user)
    target = await find_handover_by_id(handover_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan penyerahan '{handover_id}' tidak ditemukan.",
        )
    proof_path = target.get("proof_path")
    if not proof_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bukti transaksi belum tersedia pada catatan ini.",
        )
    if not proof_path.startswith("DINAS/"):
        return {"signed_url": None, "expires_in": None, "proof_file_name": proof_path}
    return {"signed_url": await create_signed_proof_url(proof_path), "expires_in": 3600}


@router.post("", response_model=HandoverResponse, status_code=status.HTTP_201_CREATED)
async def create_handover(
    req: CreateHandoverRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-08: Mencatat penyerahan minyak jelantah ke Dinas Kebersihan Kota Bekasi.
    - Jika volume > sisa stok tercatat dan force_override_stock_warning=false -> 409 Conflict.
    - Jika fund_status == 'Sudah Diterima', otomatis mencatat DANA_MASUK ke public.dana_program.
    """
    _require_super_admin(current_user)
    created = await create_handover_record(req, current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CREATE_AGENCY_HANDOVER",
        target_table="penyerahan_dinas",
        target_id=created["id"],
        reason=(
            f"Penyerahan {created['volume_liters']} L ke {created['agency_name']}, "
            f"status dana: {created['fund_status']} (Rp {created['fund_received_rp']})"
        ),
        ip_address=_client_ip(request),
    )
    return created


@router.patch("/{handover_id}/confirm-fund", response_model=HandoverResponse)
async def confirm_handover_fund(
    handover_id: str,
    req: ConfirmHandoverFundRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-08: Mencatat penerimaan dana susulan untuk penyerahan yang sebelumnya berstatus
    'Belum Diterima'. Otomatis memasukkan DANA_MASUK ke public.dana_program (anti double-entry).
    """
    _require_super_admin(current_user)
    updated = await confirm_handover_fund_received(handover_id, req, current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CONFIRM_HANDOVER_FUND",
        target_table="penyerahan_dinas",
        target_id=handover_id,
        reason=f"Penerimaan dana susulan Rp {req.fund_received_rp} pada {req.fund_received_date.isoformat()}",
        ip_address=_client_ip(request),
    )
    return updated

