from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

FinanceType = Literal["DANA_MASUK", "PENGELUARAN"]
FinanceCategory = Literal[
    "Penerimaan Dinas Kebersihan",
    "Pembelian Sembako",
    "Operasional Penunjang",
    "Koreksi Tercatat",
]


class ExpenseCategorySummary(BaseModel):
    category: str
    total_rp: int
    tx_count: int
    percentage: int


class FinanceSummaryResponse(BaseModel):
    """
    FR-09 & Aturan Bisnis #12:
    Saldo dana tercatat = total dana masuk - total pengeluaran.
    Saldo bukan label 'keuntungan' dan bukan pengganti rekonsiliasi rekening/kas nyata.
    """

    total_dana_masuk_rp: int = 0
    total_pengeluaran_rp: int = 0
    saldo_dana_tercatat_rp: int = 0
    income_transactions_count: int = 0
    expense_transactions_count: int = 0
    expense_by_category: List[ExpenseCategorySummary] = []
    note: str = (
        "Saldo dana tercatat dihitung dari transaksi masuk dikurangi pengeluaran "
        "tercatat (bukan keuntungan dan bukan pengganti rekonsiliasi kas/rekening nyata)."
    )


class CreateFinanceTransactionRequest(BaseModel):
    transaction_date: date = Field(..., description="Tanggal transaksi (YYYY-MM-DD)")
    type: FinanceType
    category: FinanceCategory
    amount_rp: int = Field(..., gt=0, description="Nominal Rupiah (> 0)")
    description: str = Field(..., min_length=3, max_length=500)
    reference_id: Optional[str] = Field(default=None, max_length=30)
    proof_path: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Path bukti dari /api/finance/upload-proof atau nama berkas bukti",
    )
    correction_reason: Optional[str] = Field(
        default=None,
        max_length=500,
        description="Alasan koreksi (Wajib diisi apabila kategori 'Koreksi Tercatat')",
    )


class FinanceTransactionResponse(BaseModel):
    id: str
    transaction_date: str
    type: FinanceType
    category: FinanceCategory
    amount_rp: int
    description: str
    reference_id: Optional[str] = None
    proof_path: Optional[str] = None
    correction_reason: Optional[str] = None
    recorded_by_id: Optional[int] = None
    recorded_by_name: str
    created_at: str


class FinanceTransactionListResponse(BaseModel):
    summary: FinanceSummaryResponse
    items: List[FinanceTransactionResponse]

