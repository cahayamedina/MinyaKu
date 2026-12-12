from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class OilBalanceSummary(BaseModel):
    total_verified_volume_liters: float
    total_handed_over_volume_liters: float
    remaining_recorded_volume_liters: float
    verified_deposits_count: int
    pending_deposits_count: int


class FinanceBalanceOverview(BaseModel):
    total_dana_masuk_rp: int
    total_pengeluaran_rp: int
    total_grocery_expense_rp: int
    saldo_dana_tercatat_rp: int


class GroceryOverviewSummary(BaseModel):
    total_purchase_transactions: int
    total_spent_rp: int
    total_distribution_sessions: int
    total_packages_distributed: int
    total_recipients: int


class RTCollectionBreakdownItem(BaseModel):
    rt: str
    verified_volume_liters: float
    verified_deposits_count: int
    pending_deposits_count: int
    active_residents_count: int
    percentage_of_rw_volume: float


class ReportOverviewResponse(BaseModel):
    oil_balance: OilBalanceSummary
    finance_balance: FinanceBalanceOverview
    grocery_summary: GroceryOverviewSummary
    rt_collection_breakdown: List[RTCollectionBreakdownItem]


class AuditLogItemResponse(BaseModel):
    id: int
    created_at: Optional[datetime] = None
    actor_id: Optional[int] = None
    actor_name: str
    actor_username: Optional[str] = None
    actor_role: str
    action: str
    target_table: Optional[str] = None
    target_id: Optional[str] = None
    reason: Optional[str] = None
    ip_address: Optional[str] = None


class AuditLogListResponse(BaseModel):
    total_count: int
    total_returned: int
    limit: int
    offset: int
    items: List[AuditLogItemResponse]

