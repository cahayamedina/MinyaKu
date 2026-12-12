from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

HandoverFundStatus = Literal["Belum Diterima", "Sudah Diterima"]


class HandoverStockSummary(BaseModel):
    total_verified_volume_liters: float = 0.0
    total_handed_over_volume_liters: float = 0.0
    remaining_recorded_volume_liters: float = 0.0


class CreateHandoverRequest(BaseModel):
    """
    FR-08: Pencatatan penyerahan minyak jelantah ke Dinas Kebersihan Kota Bekasi.
    """

    handover_date: date = Field(..., description="Tanggal penyerahan (YYYY-MM-DD)")
    agency_name: str = Field(
        default="Dinas Kebersihan Kota Bekasi",
        min_length=2,
        max_length=150,
    )
    volume_liters: float = Field(
        ...,
        gt=0,
        le=100000,
        description="Volume aktual yang diserahkan dalam liter (> 0)",
    )
    fund_status: HandoverFundStatus = Field(
        default="Belum Diterima",
        description="Status penerimaan dana: 'Belum Diterima' atau 'Sudah Diterima'",
    )
    fund_received_rp: int = Field(
        default=0,
        ge=0,
        description="Nominal dana yang benar-benar diterima (wajib > 0 bila status 'Sudah Diterima')",
    )
    fund_received_date: Optional[date] = Field(
        default=None,
        description="Tanggal dana diterima (opsional; default sama dengan handover_date jika sudah diterima)",
    )
    proof_path: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Path foto bukti dari /api/handovers/upload-proof atau nama berkas berita acara",
    )
    notes: Optional[str] = Field(default=None, max_length=500)
    force_override_stock_warning: bool = Field(
        default=False,
        description="Set true bila Super Admin RW mengonfirmasi override peringatan stok tercatat",
    )


class ConfirmHandoverFundRequest(BaseModel):
    """
    FR-08: Pencatatan penerimaan dana susulan apabila saat minyak diserahkan dana belum diterima.
    """

    fund_received_rp: int = Field(
        ...,
        gt=0,
        description="Nominal dana yang benar-benar diterima dalam Rupiah (> 0)",
    )
    fund_received_date: date = Field(
        ...,
        description="Tanggal dana diterima (YYYY-MM-DD)",
    )
    proof_path: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Path/nama berkas foto bukti penerimaan dana atau transfer",
    )
    notes: Optional[str] = Field(default=None, max_length=500)


class HandoverResponse(BaseModel):
    id: str
    handover_date: str
    agency_name: str
    volume_liters: float
    fund_status: HandoverFundStatus
    fund_received_rp: int
    fund_received_date: Optional[str] = None
    proof_path: Optional[str] = None
    notes: Optional[str] = None
    recorded_by_id: Optional[int] = None
    recorded_by_name: str
    created_at: str


class HandoverListResponse(BaseModel):
    summary: HandoverStockSummary
    items: List[HandoverResponse]

