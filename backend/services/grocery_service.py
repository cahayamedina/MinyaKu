from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from fastapi import HTTPException

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request
from schemas.grocery_schema import (
    CreateGroceryDistributionRequest,
    CreateGroceryPurchaseRequest,
    GroceryDistributionListResponse,
    GroceryDistributionResponse,
    GroceryDistributionSummary,
    GroceryPurchaseItemResponse,
    GroceryPurchaseListResponse,
    GroceryPurchaseResponse,
    GroceryPurchaseSummary,
    LatestUnitPriceItem,
    PackageCompositionItemSchema,
)
from services.handover_service import _fetch_user_names_map, sanitize_proof_path


def _generate_record_id(prefix: str) -> str:
    date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
    random_part = uuid.uuid4().hex[:6].upper()
    return f"{prefix}-{date_part}-{random_part}"


def _normalize_purchase_items(raw_items: Any) -> List[GroceryPurchaseItemResponse]:
    if not isinstance(raw_items, list):
        return []
    normalized: List[GroceryPurchaseItemResponse] = []
    for raw in raw_items:
        if not isinstance(raw, dict):
            continue
        quantity = float(raw.get("quantity", 0) or 0)
        unit_price_rp = int(raw.get("unit_price_rp", 0) or 0)
        total_price_rp = int(raw.get("total_price_rp") or round(quantity * unit_price_rp))
        normalized.append(
            GroceryPurchaseItemResponse(
                item_name=str(raw.get("item_name", "")).strip(),
                quantity=quantity,
                unit=str(raw.get("unit", "")).strip(),
                unit_price_rp=unit_price_rp,
                total_price_rp=total_price_rp,
            )
        )
    return normalized


def _normalize_composition_snapshot(raw_snapshot: Any) -> List[PackageCompositionItemSchema]:
    if not isinstance(raw_snapshot, list):
        return []
    normalized: List[PackageCompositionItemSchema] = []
    for raw in raw_snapshot:
        if not isinstance(raw, dict):
            continue
        qty = float(raw.get("quantity_per_package", 0) or 0)
        if qty <= 0:
            continue
        normalized.append(
            PackageCompositionItemSchema(
                item_name=str(raw.get("item_name", "")).strip(),
                quantity_per_package=qty,
                unit=str(raw.get("unit", "")).strip(),
            )
        )
    return normalized


def _map_purchase_row(
    row: Dict[str, Any], users_map: Dict[int, str]
) -> GroceryPurchaseResponse:
    recorded_by_id = row.get("recorded_by_id")
    recorded_by_name = (
        users_map.get(recorded_by_id, f"User #{recorded_by_id}")
        if recorded_by_id
        else "Sistem"
    )
    return GroceryPurchaseResponse(
        id=str(row["id"]),
        purchase_date=row["purchase_date"],
        supplier_name=str(row.get("supplier_name", "")),
        items=_normalize_purchase_items(row.get("items", [])),
        total_transaction_rp=int(row.get("total_transaction_rp", 0) or 0),
        received_confirmed=bool(row.get("received_confirmed", False)),
        proof_path=row.get("proof_path"),
        notes=row.get("notes"),
        recorded_by_id=recorded_by_id,
        recorded_by_name=recorded_by_name,
        created_at=row.get("created_at"),
    )


def _map_distribution_row(
    row: Dict[str, Any], users_map: Dict[int, str]
) -> GroceryDistributionResponse:
    recorded_by_id = row.get("recorded_by_id")
    recorded_by_name = (
        users_map.get(recorded_by_id, f"User #{recorded_by_id}")
        if recorded_by_id
        else "Sistem"
    )
    return GroceryDistributionResponse(
        id=str(row["id"]),
        distribution_date=row["distribution_date"],
        location=str(row.get("location", "")),
        package_count=int(row.get("package_count", 0) or 0),
        recipient_count=int(row.get("recipient_count", 0) or 0),
        recipient_note=str(row.get("recipient_note", "")),
        composition_snapshot=_normalize_composition_snapshot(
            row.get("composition_snapshot", [])
        ),
        proof_path=row.get("proof_path"),
        notes=row.get("notes"),
        recorded_by_id=recorded_by_id,
        recorded_by_name=recorded_by_name,
        created_at=row.get("created_at"),
    )


async def list_purchases_with_summary() -> GroceryPurchaseListResponse:
    url = f"{SUPABASE_URL}/rest/v1/pembelian_sembako"
    params = {
        "select": "id,purchase_date,supplier_name,items,total_transaction_rp,received_confirmed,proof_path,notes,recorded_by_id,created_at",
        "order": "purchase_date.desc,created_at.desc",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Gagal mengambil data pembelian sembako."
        )

    rows = resp.json()
    users_map = await _fetch_user_names_map()
    purchases = [_map_purchase_row(row, users_map) for row in rows]

    total_spent_rp = sum(p.total_transaction_rp for p in purchases)
    latest_prices_by_key: Dict[str, LatestUnitPriceItem] = {}
    for purchase in purchases:
        for item in purchase.items:
            key = f"{item.item_name.lower()}::{item.unit.lower()}"
            if key not in latest_prices_by_key:
                latest_prices_by_key[key] = LatestUnitPriceItem(
                    item_name=item.item_name,
                    unit=item.unit,
                    unit_price_rp=item.unit_price_rp,
                    purchase_date=purchase.purchase_date,
                )

    summary = GroceryPurchaseSummary(
        total_transactions=len(purchases),
        total_spent_rp=total_spent_rp,
        latest_unit_prices=list(latest_prices_by_key.values()),
    )
    return GroceryPurchaseListResponse(summary=summary, purchases=purchases)


async def find_purchase_by_id(purchase_id: str) -> Optional[Dict[str, Any]]:
    url = f"{SUPABASE_URL}/rest/v1/pembelian_sembako"
    params = {
        "id": f"eq.{purchase_id}",
        "select": "id,purchase_date,supplier_name,items,total_transaction_rp,received_confirmed,proof_path,notes,recorded_by_id,created_at",
        "limit": "1",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Gagal memeriksa data pembelian sembako."
        )
    rows = resp.json()
    return rows[0] if rows else None


async def create_grocery_purchase_record(
    req: CreateGroceryPurchaseRequest, current_user: Dict[str, Any]
) -> GroceryPurchaseResponse:
    supplier_name = req.supplier_name.strip()
    if not supplier_name:
        raise HTTPException(status_code=400, detail="Nama pemasok/toko wajib diisi.")

    proof_path = sanitize_proof_path(req.proof_path)
    notes = req.notes.strip() if req.notes and req.notes.strip() else None

    computed_items: List[Dict[str, Any]] = []
    total_transaction_rp = 0
    for item in req.items:
        item_name = item.item_name.strip()
        unit = item.unit.strip()
        if not item_name or not unit:
            raise HTTPException(
                status_code=400, detail="Nama barang dan satuan setiap item wajib diisi."
            )
        line_total = round(item.quantity * item.unit_price_rp)
        total_transaction_rp += line_total
        computed_items.append(
            {
                "item_name": item_name,
                "quantity": item.quantity,
                "unit": unit,
                "unit_price_rp": item.unit_price_rp,
                "total_price_rp": line_total,
            }
        )

    purchase_id = _generate_record_id("PMB")
    payload = {
        "id": purchase_id,
        "purchase_date": req.purchase_date.isoformat(),
        "supplier_name": supplier_name,
        "items": computed_items,
        "total_transaction_rp": total_transaction_rp,
        "received_confirmed": req.received_confirmed,
        "proof_path": proof_path,
        "notes": notes,
        "recorded_by_id": current_user["id"],
    }

    url = f"{SUPABASE_URL}/rest/v1/pembelian_sembako"
    resp = await supabase_request(
        "POST",
        url,
        headers=supabase_headers(prefer="return=representation"),
        json=payload,
    )
    if resp.status_code not in (200, 201):
        raise HTTPException(
            status_code=500, detail="Gagal menyimpan data pembelian sembako."
        )
    created_rows = resp.json()
    created_row = created_rows[0] if created_rows else payload

    if total_transaction_rp > 0:
        item_labels = ", ".join(
            f"{i['item_name']} ({i['quantity']:g} {i['unit']})" for i in computed_items
        )
        finance_payload = {
            "id": _generate_record_id("DANA"),
            "transaction_date": req.purchase_date.isoformat(),
            "type": "PENGELUARAN",
            "category": "Pembelian Sembako",
            "amount_rp": total_transaction_rp,
            "description": f"Pembelian sembako di {supplier_name}: {item_labels}",
            "reference_id": purchase_id,
            "proof_path": proof_path,
            "correction_reason": None,
            "recorded_by_id": current_user["id"],
        }
        finance_url = f"{SUPABASE_URL}/rest/v1/dana_program"
        finance_resp = await supabase_request(
            "POST",
            finance_url,
            headers=supabase_headers(prefer="return=minimal"),
            json=finance_payload,
        )
        if finance_resp.status_code not in (200, 201, 204):
            # Kompensasi jika sinkronisasi ke dana_program gagal agar tidak ada catatan yatim
            await supabase_request(
                "DELETE",
                f"{SUPABASE_URL}/rest/v1/pembelian_sembako",
                headers=supabase_headers(),
                params={"id": f"eq.{purchase_id}"},
            )
            raise HTTPException(
                status_code=500,
                detail="Gagal menyinkronkan pengeluaran ke Dana Program. Pembelian dibatalkan.",
            )

    users_map = await _fetch_user_names_map()
    return _map_purchase_row(created_row, users_map)


async def list_distributions_with_summary() -> GroceryDistributionListResponse:
    url = f"{SUPABASE_URL}/rest/v1/distribusi_sembako"
    params = {
        "select": "id,distribution_date,location,package_count,recipient_count,recipient_note,composition_snapshot,proof_path,notes,recorded_by_id,created_at",
        "order": "distribution_date.desc,created_at.desc",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Gagal mengambil data distribusi sembako."
        )

    rows = resp.json()
    users_map = await _fetch_user_names_map()
    distributions = [_map_distribution_row(row, users_map) for row in rows]

    summary = GroceryDistributionSummary(
        total_sessions=len(distributions),
        total_packages_distributed=sum(d.package_count for d in distributions),
        total_recipients=sum(d.recipient_count for d in distributions),
    )
    return GroceryDistributionListResponse(summary=summary, distributions=distributions)


async def find_distribution_by_id(distribution_id: str) -> Optional[Dict[str, Any]]:
    url = f"{SUPABASE_URL}/rest/v1/distribusi_sembako"
    params = {
        "id": f"eq.{distribution_id}",
        "select": "id,distribution_date,location,package_count,recipient_count,recipient_note,composition_snapshot,proof_path,notes,recorded_by_id,created_at",
        "limit": "1",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        raise HTTPException(
            status_code=500, detail="Gagal memeriksa data distribusi sembako."
        )
    rows = resp.json()
    return rows[0] if rows else None


async def create_grocery_distribution_record(
    req: CreateGroceryDistributionRequest, current_user: Dict[str, Any]
) -> GroceryDistributionResponse:
    location = req.location.strip()
    recipient_note = req.recipient_note.strip()
    if not location or not recipient_note:
        raise HTTPException(
            status_code=400, detail="Lokasi dan catatan penerima wajib diisi."
        )

    proof_path = sanitize_proof_path(req.proof_path)
    notes = req.notes.strip() if req.notes and req.notes.strip() else None

    snapshot_items: List[Dict[str, Any]] = []
    for item in req.composition_snapshot:
        item_name = item.item_name.strip()
        unit = item.unit.strip()
        if not item_name or not unit:
            raise HTTPException(
                status_code=400,
                detail="Nama barang dan satuan pada snapshot komposisi paket wajib diisi.",
            )
        snapshot_items.append(
            {
                "item_name": item_name,
                "quantity_per_package": item.quantity_per_package,
                "unit": unit,
            }
        )

    # Sesuai Aturan Bisnis #10 dan Bab 9.3 PRD: 1 paket standar per penerima, tanpa pengurangan/validasi stok inventaris.
    recipient_count = (
        req.recipient_count if req.recipient_count is not None else req.package_count
    )
    distribution_id = _generate_record_id("DST")
    payload = {
        "id": distribution_id,
        "distribution_date": req.distribution_date.isoformat(),
        "location": location,
        "package_count": req.package_count,
        "recipient_count": recipient_count,
        "recipient_note": recipient_note,
        "composition_snapshot": snapshot_items,
        "proof_path": proof_path,
        "notes": notes,
        "recorded_by_id": current_user["id"],
    }

    url = f"{SUPABASE_URL}/rest/v1/distribusi_sembako"
    resp = await supabase_request(
        "POST",
        url,
        headers=supabase_headers(prefer="return=representation"),
        json=payload,
    )
    if resp.status_code not in (200, 201):
        raise HTTPException(
            status_code=500, detail="Gagal menyimpan data distribusi sembako."
        )
    created_rows = resp.json()
    created_row = created_rows[0] if created_rows else payload

    users_map = await _fetch_user_names_map()
    return _map_distribution_row(created_row, users_map)

