from datetime import date, datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class GroceryPurchaseItemInput(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=120)
    quantity: float = Field(..., gt=0, le=100_000)
    unit: str = Field(..., min_length=1, max_length=30)
    unit_price_rp: int = Field(..., ge=0, le=1_000_000_000)


class GroceryPurchaseItemResponse(BaseModel):
    item_name: str
    quantity: float
    unit: str
    unit_price_rp: int
    total_price_rp: int


class CreateGroceryPurchaseRequest(BaseModel):
    purchase_date: date
    supplier_name: str = Field(..., min_length=1, max_length=120)
    items: List[GroceryPurchaseItemInput] = Field(..., min_length=1)
    received_confirmed: bool = True
    proof_path: str = Field(..., min_length=5, max_length=255)
    notes: Optional[str] = Field(default=None, max_length=1000)


class GroceryPurchaseResponse(BaseModel):
    id: str
    purchase_date: date
    supplier_name: str
    items: List[GroceryPurchaseItemResponse]
    total_transaction_rp: int
    received_confirmed: bool
    proof_path: Optional[str] = None
    notes: Optional[str] = None
    recorded_by_id: Optional[int] = None
    recorded_by_name: str
    created_at: Optional[datetime] = None


class LatestUnitPriceItem(BaseModel):
    item_name: str
    unit: str
    unit_price_rp: int
    purchase_date: date


class GroceryPurchaseSummary(BaseModel):
    total_transactions: int
    total_spent_rp: int
    latest_unit_prices: List[LatestUnitPriceItem]


class GroceryPurchaseListResponse(BaseModel):
    summary: GroceryPurchaseSummary
    purchases: List[GroceryPurchaseResponse]


class PackageCompositionItemSchema(BaseModel):
    item_name: str = Field(..., min_length=1, max_length=120)
    quantity_per_package: float = Field(..., gt=0, le=10_000)
    unit: str = Field(..., min_length=1, max_length=30)


class CreateGroceryDistributionRequest(BaseModel):
    distribution_date: date
    location: str = Field(..., min_length=1, max_length=150)
    package_count: int = Field(..., gt=0, le=100_000)
    recipient_count: Optional[int] = Field(default=None, gt=0, le=100_000)
    recipient_note: str = Field(..., min_length=1, max_length=500)
    composition_snapshot: List[PackageCompositionItemSchema] = Field(..., min_length=1)
    proof_path: str = Field(..., min_length=5, max_length=255)
    notes: Optional[str] = Field(default=None, max_length=1000)


class GroceryDistributionResponse(BaseModel):
    id: str
    distribution_date: date
    location: str
    package_count: int
    recipient_count: int
    recipient_note: str
    composition_snapshot: List[PackageCompositionItemSchema]
    proof_path: Optional[str] = None
    notes: Optional[str] = None
    recorded_by_id: Optional[int] = None
    recorded_by_name: str
    created_at: Optional[datetime] = None


class GroceryDistributionSummary(BaseModel):
    total_sessions: int
    total_packages_distributed: int
    total_recipients: int


class GroceryDistributionListResponse(BaseModel):
    summary: GroceryDistributionSummary
    distributions: List[GroceryDistributionResponse]

