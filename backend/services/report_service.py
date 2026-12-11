import asyncio
import sys
from datetime import date
from typing import Any, Dict, List, Optional

from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request
from schemas.report_schema import (
    AuditLogItemResponse,
    AuditLogListResponse,
    FinanceBalanceOverview,
    GroceryOverviewSummary,
    OilBalanceSummary,
    ReportOverviewResponse,
    RTCollectionBreakdownItem,
)
from services.finance_service import get_finance_summary
from services.grocery_service import (
    list_distributions_with_summary,
    list_purchases_with_summary,
)
from services.handover_service import get_oil_stock_summary
from services.leaderboard_service import RT_CODES


def _log_db_error(context: str, resp_text: str) -> None:
    print(f"[DB ERROR] {context}: {resp_text}", file=sys.stderr)


async def _fetch_setoran_breakdown_rows() -> List[Dict[str, Any]]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/setoran",
        headers=supabase_headers(),
        params={"select": "rt,status,volume_liters"},
    )
    if resp.status_code != 200:
        _log_db_error("_fetch_setoran_breakdown_rows", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil rincian data setoran untuk laporan overview.",
        )
    return resp.json()


async def _fetch_active_residents_by_rt() -> Dict[str, int]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/users",
        headers=supabase_headers(),
        params={"role": "eq.WARGA", "active": "eq.true", "select": "rt"},
    )
    counts = {rt: 0 for rt in RT_CODES}
    if resp.status_code != 200:
        return counts
    for row in resp.json():
        rt = row.get("rt")
        if rt in counts:
            counts[rt] += 1
    return counts


async def _fetch_users_meta_map() -> Dict[int, Dict[str, str]]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/users",
        headers=supabase_headers(),
        params={"select": "id,nama_lengkap,username"},
    )
    if resp.status_code != 200:
        return {}
    return {
        int(row["id"]): {
            "nama_lengkap": str(row.get("nama_lengkap") or ""),
            "username": str(row.get("username") or ""),
        }
        for row in resp.json()
    }


async def get_rw_report_overview() -> ReportOverviewResponse:
    (
        oil_stock,
        finance_summary,
        purchases_resp,
        distributions_resp,
        setoran_rows,
        active_residents,
    ) = await asyncio.gather(
        get_oil_stock_summary(),
        get_finance_summary(),
        list_purchases_with_summary(),
        list_distributions_with_summary(),
        _fetch_setoran_breakdown_rows(),
        _fetch_active_residents_by_rt(),
    )

    rt_buckets: Dict[str, Dict[str, Any]] = {
        rt: {
            "verified_volume_liters": 0.0,
            "verified_deposits_count": 0,
            "pending_deposits_count": 0,
        }
        for rt in RT_CODES
    }

    total_verified_count = 0
    total_pending_count = 0
    for row in setoran_rows:
        rt = row.get("rt")
        row_status = str(row.get("status") or "").strip().lower()
        if row_status == "terverifikasi":
            total_verified_count += 1
            if rt in rt_buckets:
                rt_buckets[rt]["verified_deposits_count"] += 1
                rt_buckets[rt]["verified_volume_liters"] += float(
                    row.get("volume_liters") or 0.0
                )
        elif row_status == "menunggu konfirmasi":
            total_pending_count += 1
            if rt in rt_buckets:
                rt_buckets[rt]["pending_deposits_count"] += 1

    total_verified_rw = float(oil_stock["total_verified_volume_liters"])
    rt_breakdown: List[RTCollectionBreakdownItem] = []
    for rt in RT_CODES:
        bucket = rt_buckets[rt]
        rt_vol = round(bucket["verified_volume_liters"], 2)
        pct = round((rt_vol / total_verified_rw) * 100, 1) if total_verified_rw > 0 else 0.0
        rt_breakdown.append(
            RTCollectionBreakdownItem(
                rt=rt,
                verified_volume_liters=rt_vol,
                verified_deposits_count=bucket["verified_deposits_count"],
                pending_deposits_count=bucket["pending_deposits_count"],
                active_residents_count=active_residents.get(rt, 0),
                percentage_of_rw_volume=pct,
            )
        )

    grocery_expense_rp = 0
    for cat in finance_summary.get("expense_by_category", []):
        if cat.get("category") == "Pembelian Sembako":
            grocery_expense_rp = int(cat.get("total_rp") or 0)
            break

    return ReportOverviewResponse(
        oil_balance=OilBalanceSummary(
            total_verified_volume_liters=oil_stock["total_verified_volume_liters"],
            total_handed_over_volume_liters=oil_stock["total_handed_over_volume_liters"],
            remaining_recorded_volume_liters=oil_stock["remaining_recorded_volume_liters"],
            verified_deposits_count=total_verified_count,
            pending_deposits_count=total_pending_count,
        ),
        finance_balance=FinanceBalanceOverview(
            total_dana_masuk_rp=int(finance_summary["total_dana_masuk_rp"]),
            total_pengeluaran_rp=int(finance_summary["total_pengeluaran_rp"]),
            total_grocery_expense_rp=grocery_expense_rp,
            saldo_dana_tercatat_rp=int(finance_summary["saldo_dana_tercatat_rp"]),
        ),
        grocery_summary=GroceryOverviewSummary(
            total_purchase_transactions=purchases_resp.summary.total_transactions,
            total_spent_rp=purchases_resp.summary.total_spent_rp,
            total_distribution_sessions=distributions_resp.summary.total_sessions,
            total_packages_distributed=distributions_resp.summary.total_packages_distributed,
            total_recipients=distributions_resp.summary.total_recipients,
        ),
        rt_collection_breakdown=rt_breakdown,
    )


async def list_audit_logs(
    *,
    action: Optional[str] = None,
    target_table: Optional[str] = None,
    actor_role: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 100,
    offset: int = 0,
) -> AuditLogListResponse:
    params: Dict[str, str] = {
        "select": "id,created_at,actor_id,actor_role,action,target_table,target_id,reason,ip_address",
        "order": "created_at.desc,id.desc",
        "limit": str(limit),
        "offset": str(offset),
    }

    if action and action.strip():
        params["action"] = f"eq.{action.strip()}"
    if target_table and target_table.strip():
        params["target_table"] = f"eq.{target_table.strip()}"
    if actor_role and actor_role.strip():
        params["actor_role"] = f"eq.{actor_role.strip()}"

    date_filters: List[str] = []
    if start_date:
        date_filters.append(f"created_at.gte.{start_date.isoformat()}T00:00:00Z")
    if end_date:
        date_filters.append(f"created_at.lte.{end_date.isoformat()}T23:59:59.999999Z")
    if date_filters:
        params["and"] = f"({','.join(date_filters)})"

    resp, users_map = await asyncio.gather(
        supabase_request(
            "GET",
            f"{SUPABASE_URL}/rest/v1/audit_logs",
            headers=supabase_headers(),
            params=params,
        ),
        _fetch_users_meta_map(),
    )
    if resp.status_code != 200:
        _log_db_error("list_audit_logs", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil data jejak audit dari database.",
        )

    rows = resp.json()
    items: List[AuditLogItemResponse] = []
    for row in rows:
        actor_id = row.get("actor_id")
        meta = users_map.get(actor_id) if actor_id is not None else None
        actor_name = (
            meta["nama_lengkap"]
            if meta and meta.get("nama_lengkap")
            else (f"User #{actor_id}" if actor_id is not None else "Sistem")
        )
        items.append(
            AuditLogItemResponse(
                id=int(row["id"]),
                created_at=row.get("created_at"),
                actor_id=actor_id,
                actor_name=actor_name,
                actor_username=meta.get("username") if meta else None,
                actor_role=str(row.get("actor_role") or ""),
                action=str(row.get("action") or ""),
                target_table=row.get("target_table"),
                target_id=row.get("target_id"),
                reason=row.get("reason"),
                ip_address=row.get("ip_address"),
            )
        )

    return AuditLogListResponse(
        total_returned=len(items),
        limit=limit,
        offset=offset,
        items=items,
    )

