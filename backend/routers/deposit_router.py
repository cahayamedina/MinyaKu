from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from core.security import get_current_user
from schemas.deposit_schema import (
    ConfirmDepositRequest,
    DepositResponse,
    SubmitDepositRequest,
    UpdateDepositStatusAuditRequest,
)
from services.deposit_service import (
    confirm_deposit_by_rt_admin,
    create_resident_submission,
    create_signed_proof_url,
    find_deposit_by_id,
    list_deposits_for_user,
    sanitize_proof_path,
    upload_proof_to_storage,
)

router = APIRouter(prefix="/api/deposits", tags=["Pengajuan & Konfirmasi Setoran (FR-03 & FR-04)"])


@router.get("", response_model=List[DepositResponse])
async def get_deposits(
    rt: Optional[str] = Query(default=None, description="Filter RT (Khusus Super Admin RW)"),
    status_filter: Optional[str] = Query(default=None, alias="status", description="Filter status setoran"),
    current_user: dict = Depends(get_current_user),
):
    """
    FR-04 & Aturan Bisnis #15:
    - Warga hanya melihat riwayat dan status pengajuan/setoran miliknya sendiri.
    - Admin RT hanya melihat pengajuan dan catatan setoran pada RT yang ditugaskan.
    - Super Admin RW dapat melihat seluruh tujuh RT.
    """
    rows = await list_deposits_for_user(
        current_user=current_user,
        rt_filter=rt,
        status_filter=status_filter,
    )
    return [DepositResponse(**r) for r in rows]


@router.post("/upload-proof")
async def upload_deposit_proof(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Mengunggah foto bukti minyak jelantah ke bucket private Supabase Storage ('bukti-setoran').
    Hanya mengizinkan JPG, PNG, WEBP maksimal 2 MB.
    """
    if current_user["role"] != "WARGA":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Pengunggahan foto bukti setoran dilakukan oleh akun Warga (FR-03).",
        )
    content = await file.read()
    return await upload_proof_to_storage(
        current_user=current_user,
        filename=file.filename or "bukti.jpg",
        content_type=file.content_type or "",
        content=content,
    )


@router.get("/{deposit_id}/proof-url")
async def get_deposit_proof_url(
    deposit_id: str,
    current_user: dict = Depends(get_current_user),
):
    """
    Menerbitkan Signed URL sementara (1 jam) untuk foto bukti setoran dengan validasi role & RT.
    """
    target = await find_deposit_by_id(deposit_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Setoran '{deposit_id}' tidak ditemukan.",
        )

    role = current_user["role"]
    if role == "WARGA" and target["resident_id"] != f"DB-{current_user['id']}":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Akses ditolak.")
    if role == "ADMIN_RT" and current_user.get("rt") != target["rt"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Akses ditolak.")

    proof_path = target.get("proof_url")
    if not proof_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Foto bukti pada setoran ini belum tersimpan di Storage.",
        )
    if proof_path.startswith("https://"):
        return {"signed_url": proof_path}
    signed = await create_signed_proof_url(proof_path)
    return {"signed_url": signed}


@router.post("/submit", response_model=DepositResponse, status_code=status.HTTP_201_CREATED)
async def submit_deposit(
    req: SubmitDepositRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-03 (Alur Pengajuan oleh Warga):
    - Hanya akun dengan role WARGA yang mengajukan setoran melalui endpoint ini.
    - Warga wajib mengunggah foto bukti minyak jelantah (proof_file_name).
    - RT otomatis mengikuti RT pada akun warga.
    - Sistem menyimpan pengajuan dengan status 'Menunggu konfirmasi' dan volume resmi 0 L
      sampai dikonfirmasi oleh Admin RT di titik pengumpulan.
    """
    if current_user["role"] != "WARGA":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Pengajuan setoran dengan foto bukti dilakukan oleh akun Warga (FR-03).",
        )

    if not current_user.get("rt"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Akun warga belum dikaitkan dengan wilayah RT.",
        )

    if not req.proof_file_name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Warga wajib mengunggah foto bukti minyak jelantah saat mengajukan setoran.",
        )

    safe_proof_url = sanitize_proof_path(req.proof_url)
    created = await create_resident_submission(
        current_user=current_user,
        proof_file_name=req.proof_file_name,
        proof_url=safe_proof_url,
        estimated_volume_liters=req.estimated_volume_liters,
        resident_notes=req.resident_notes,
    )
    return DepositResponse(**created)


@router.put("/{deposit_id}/confirm", response_model=DepositResponse)
async def confirm_deposit(
    deposit_id: str,
    req: ConfirmDepositRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-03 & Bab 5.2 (Alur Konfirmasi oleh Admin RT):
    - Hanya Admin RT pada RT terkait (atau Super Admin RW) yang berwenang mengonfirmasi setoran.
    - Admin RT hanya memeriksa foto yang diunggah warga dan mengonfirmasi volume aktual (liter)
      serta status ('Terverifikasi' atau 'Perlu diperiksa') tanpa perlu mengunggah foto baru.
    """
    if current_user["role"] not in ("ADMIN_RT", "SUPER_ADMIN_RW"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Hanya Admin RT atau Super Admin RW yang dapat mengonfirmasi setoran.",
        )

    target = await find_deposit_by_id(deposit_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pengajuan setoran '{deposit_id}' tidak ditemukan.",
        )

    if current_user["role"] == "ADMIN_RT" and current_user.get("rt") != target["rt"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Akses ditolak: Anda ditugaskan pada {current_user.get('rt')} dan tidak dapat mengonfirmasi setoran {target['rt']}.",
        )

    if req.status == "Terverifikasi" and req.actual_volume_liters <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Volume aktual dalam liter harus lebih dari 0 untuk memverifikasi setoran.",
        )

    if req.status == "Perlu diperiksa" and (not req.admin_notes or not req.admin_notes.strip()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alasan/catatan wajib diisi apabila menandai setoran sebagai 'Perlu diperiksa' (FR-03).",
        )

    updated = await confirm_deposit_by_rt_admin(
        target=target,
        admin_user=current_user,
        actual_volume_liters=req.actual_volume_liters,
        status_val=req.status,
        admin_notes=req.admin_notes,
    )
    return DepositResponse(**updated)


@router.patch("/{deposit_id}/status", response_model=DepositResponse)
async def update_deposit_status_with_audit(
    deposit_id: str,
    req: UpdateDepositStatusAuditRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-03 & FR-04: Perubahan status atau koreksi setelah verifikasi wajib
    disertai alasan untuk jejak audit.
    """
    if current_user["role"] not in ("ADMIN_RT", "SUPER_ADMIN_RW"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Warga tidak boleh mengubah status verifikasi setoran.",
        )

    target = await find_deposit_by_id(deposit_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catatan setoran '{deposit_id}' tidak ditemukan.",
        )

    if current_user["role"] == "ADMIN_RT" and current_user.get("rt") != target["rt"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Admin RT hanya dapat mengakses data operasional RT yang ditugaskan.",
        )

    next_vol = (
        req.actual_volume_liters
        if req.actual_volume_liters is not None
        else target["volume_liters"]
    )
    updated = await confirm_deposit_by_rt_admin(
        target=target,
        admin_user=current_user,
        actual_volume_liters=next_vol,
        status_val=req.status,
        admin_notes=f"[Koreksi Audit] {req.reason.strip()}",
    )
    return DepositResponse(**updated)
