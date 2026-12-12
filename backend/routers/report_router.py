from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from core.security import get_current_user
from schemas.report_schema import AuditLogListResponse, ReportOverviewResponse
from services.report_service import get_rw_report_overview, list_audit_logs

router = APIRouter(
    prefix="/api/reports",
    tags=["Ringkasan Dashboard RW & Audit Log (FR-07 & FR-14)"],
)


def _require_super_admin_rw(current_user: dict) -> None:
    if current_user.get("role") != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Ringkasan laporan tingkat RW dan jejak audit hanya dapat diakses oleh Super Admin RW.",
        )


@router.get("/overview", response_model=ReportOverviewResponse)
async def get_reports_overview(current_user: dict = Depends(get_current_user)):
    """
    FR-07 (Dashboard Super Admin RW):
    Menggabungkan neraca volume minyak jelantah 7 RT (terkumpul vs diserahkan vs sisa),
    neraca dana program (dana masuk, pengeluaran, belanja sembako, saldo tercatat),
    ringkasan pembelian & distribusi paket sembako, serta breakdown pengumpulan per RT.
    """
    _require_super_admin_rw(current_user)
    return await get_rw_report_overview()


@router.get("/audit-logs", response_model=AuditLogListResponse)
async def get_audit_logs(
    action: Optional[str] = Query(default=None, max_length=80, description="Filter nama aksi, misal CREATE_USER"),
    target_table: Optional[str] = Query(default=None, max_length=80, description="Filter tabel target, misal users atau setoran"),
    actor_role: Optional[str] = Query(
        default=None,
        pattern=r"^(WARGA|ADMIN_RT|SUPER_ADMIN_RW)$",
        description="Filter role pelaku aksi",
    ),
    start_date: Optional[date] = Query(default=None, description="Filter tanggal mulai (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(default=None, description="Filter tanggal akhir (YYYY-MM-DD)"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user: dict = Depends(get_current_user),
):
    """
    FR-14 & FR-13 (Jejak Audit):
    Membaca riwayat audit permanen dari public.audit_logs dengan filter aksi, tabel, role, dan tanggal.
    """
    _require_super_admin_rw(current_user)
    return await list_audit_logs(
        action=action,
        target_table=target_table,
        actor_role=actor_role,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset,
    )

