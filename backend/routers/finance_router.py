from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status

from core.security import check_rate_limit, get_current_user
from schemas.common_schema import SignedProofUrlResponse, UploadProofResponse
from schemas.finance_schema import (
    CreateFinanceTransactionRequest,
    FinanceCategory,
    FinanceSummaryResponse,
    FinanceTransactionListResponse,
    FinanceTransactionResponse,
    FinanceType,
)
from services.deposit_service import (
    MAX_PROOF_BYTES,
    create_signed_proof_url,
    upload_proof_to_storage,
)
from services.finance_service import (
    create_finance_transaction_record,
    find_finance_transaction_by_id,
    get_finance_summary,
    list_finance_transactions_with_summary,
)
from services.user_service import write_audit_log

router = APIRouter(
    prefix="/api/finance",
    tags=["Dana Program (FR-09)"],
)


def _require_super_admin(current_user: dict) -> None:
    if current_user.get("role") != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Rincian dan pengelolaan transaksi Dana Program hanya untuk Super Admin RW (FR-09).",
        )


def _client_ip(request: Request) -> Optional[str]:
    return request.client.host if request.client else None


@router.get("/summary", response_model=FinanceSummaryResponse)
async def get_program_finance_summary(
    period: Optional[str] = Query(default=None, pattern=r"^\d{4}-\d{2}$", description="Filter bulan YYYY-MM"),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    current_user: dict = Depends(get_current_user),
):
    """
    FR-09 (Transparansi Neraca Dana Program):
    Dapat diakses oleh WARGA, ADMIN_RT, dan SUPER_ADMIN_RW.
    Hanya menampilkan ringkasan agregat (Dana Masuk, Pengeluaran, Saldo Tercatat, dan ringkasan per kategori)
    tanpa rincian transaksi individual.
    """
    return await get_finance_summary(
        period=period,
        start_date=start_date,
        end_date=end_date,
    )


@router.get("/transactions", response_model=FinanceTransactionListResponse)
async def list_program_finance_transactions(
    type: Optional[FinanceType] = Query(default=None),
    category: Optional[FinanceCategory] = Query(default=None),
    period: Optional[str] = Query(default=None, pattern=r"^\d{4}-\d{2}$"),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
    current_user: dict = Depends(get_current_user),
):
    """
    FR-09: Riwayat rincian transaksi Dana Program (Khusus SUPER_ADMIN_RW).
    Role WARGA dan ADMIN_RT ditolak dengan 403 Forbidden.
    """
    _require_super_admin(current_user)
    return await list_finance_transactions_with_summary(
        tx_type=type,
        category=category,
        period=period,
        start_date=start_date,
        end_date=end_date,
    )


@router.post("/upload-proof", response_model=UploadProofResponse)
async def upload_finance_proof(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    """
    Mengunggah foto bukti transaksi dana ke bucket private 'bukti-setoran' folder FINANCE/.
    """
    _require_super_admin(current_user)
    check_rate_limit(f"upload-finance:{current_user['id']}", max_attempts=20, window_seconds=300)
    content = await file.read(MAX_PROOF_BYTES + 1)
    return await upload_proof_to_storage(
        current_user=current_user,
        filename=file.filename or "bukti_dana.jpg",
        content_type=file.content_type or "",
        content=content,
        folder_prefix="FINANCE",
    )


@router.get("/transactions/{tx_id}/proof-url", response_model=SignedProofUrlResponse)
async def get_finance_proof_url(
    tx_id: str,
    current_user: dict = Depends(get_current_user),
):
    """
    Menerbitkan Signed URL sementara (1 jam) untuk foto bukti transaksi dana (Khusus SUPER_ADMIN_RW).
    """
    _require_super_admin(current_user)
    target = await find_finance_transaction_by_id(tx_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaksi dana '{tx_id}' tidak ditemukan.",
        )
    proof_path = target.get("proof_path")
    if not proof_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Bukti transaksi belum tersedia.",
        )
    if not proof_path.startswith(("FINANCE/", "DINAS/", "SEMBAKO/")):
        return {"signed_url": None, "expires_in": None, "proof_file_name": proof_path}
    return {"signed_url": await create_signed_proof_url(proof_path), "expires_in": 3600}


@router.post(
    "/transactions",
    response_model=FinanceTransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_program_finance_transaction(
    req: CreateFinanceTransactionRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    """
    FR-09: Mencatat transaksi manual Dana Masuk, Pengeluaran Operasional, atau Koreksi Tercatat.
    Khusus SUPER_ADMIN_RW. Kategori 'Koreksi Tercatat' wajib menyertakan correction_reason.
    """
    _require_super_admin(current_user)
    created = await create_finance_transaction_record(req, current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action=f"CREATE_FINANCE_{created['type']}",
        target_table="dana_program",
        target_id=created["id"],
        reason=(
            f"{created['category']} Rp {created['amount_rp']} — "
            f"{created.get('correction_reason') or created['description']}"
        ),
        ip_address=_client_ip(request),
    )
    return created

