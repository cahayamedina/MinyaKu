import calendar
import secrets
import sys
from datetime import date, datetime, timezone
from typing import Dict, List, Optional

from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request
from schemas.finance_schema import CreateFinanceTransactionRequest
from services.handover_service import _fetch_user_names_map, sanitize_proof_path

EXPENSE_CATEGORIES = (
    "Pembelian Sembako",
    "Operasional Penunjang",
    "Koreksi Tercatat",
)


def _log_db_error(context: str, resp_text: str) -> None:
    print(f"[DB ERROR] {context}: {resp_text}", file=sys.stderr)


def _resolve_date_bounds(
    period: Optional[str],
    start_date: Optional[date],
    end_date: Optional[date],
) -> tuple[Optional[str], Optional[str]]:
    if period:
        try:
            year_str, month_str = period.split("-")
            year = int(year_str)
            month = int(month_str)
            last_day = calendar.monthrange(year, month)[1]
            return f"{year:04d}-{month:02d}-01", f"{year:04d}-{month:02d}-{last_day:02d}"
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Format filter periode harus YYYY-MM (contoh: 2026-12).",
            )
    return (
        start_date.isoformat() if start_date else None,
        end_date.isoformat() if end_date else None,
    )


async def _query_finance_rows(
    tx_type: Optional[str] = None,
    category: Optional[str] = None,
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> List[dict]:
    bound_start, bound_end = _resolve_date_bounds(period, start_date, end_date)
    params: Dict[str, str] = {
        "select": "*",
        "order": "transaction_date.desc,created_at.desc",
    }
    if tx_type:
        params["type"] = f"eq.{tx_type}"
    if category:
        params["category"] = f"eq.{category}"

    date_filters: List[str] = []
    if bound_start:
        date_filters.append(f"transaction_date.gte.{bound_start}")
    if bound_end:
        date_filters.append(f"transaction_date.lte.{bound_end}")
    if date_filters:
        params["and"] = f"({','.join(date_filters)})"

    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/dana_program",
        headers=supabase_headers(),
        params=params,
    )
    if resp.status_code != 200:
        _log_db_error("_query_finance_rows", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil data transaksi dana program.",
        )
    return resp.json()


def _build_summary(rows: List[dict]) -> dict:
    income_rows = [r for r in rows if r.get("type") == "DANA_MASUK"]
    expense_rows = [r for r in rows if r.get("type") == "PENGELUARAN"]

    total_in = sum(int(r.get("amount_rp") or 0) for r in income_rows)
    total_out = sum(int(r.get("amount_rp") or 0) for r in expense_rows)
    balance = total_in - total_out

    expense_by_category = []
    for cat in EXPENSE_CATEGORIES:
        cat_rows = [r for r in expense_rows if r.get("category") == cat]
        cat_total = sum(int(r.get("amount_rp") or 0) for r in cat_rows)
        pct = round((cat_total / total_out) * 100) if total_out > 0 else 0
        expense_by_category.append(
            {
                "category": cat,
                "total_rp": cat_total,
                "tx_count": len(cat_rows),
                "percentage": pct,
            }
        )

    return {
        "total_dana_masuk_rp": total_in,
        "total_pengeluaran_rp": total_out,
        "saldo_dana_tercatat_rp": balance,
        "income_transactions_count": len(income_rows),
        "expense_transactions_count": len(expense_rows),
        "expense_by_category": expense_by_category,
        "note": (
            "Saldo dana tercatat dihitung dari transaksi masuk dikurangi pengeluaran "
            "tercatat (bukan keuntungan dan bukan pengganti rekonsiliasi kas/rekening nyata)."
        ),
    }


def _to_finance_response(row: dict, names_map: Dict[int, str]) -> dict:
    rec_id = row.get("recorded_by_id")
    return {
        "id": row["id"],
        "transaction_date": str(row["transaction_date"]),
        "type": row["type"],
        "category": row["category"],
        "amount_rp": int(row.get("amount_rp") or 0),
        "description": row["description"],
        "reference_id": row.get("reference_id"),
        "proof_path": row.get("proof_path"),
        "correction_reason": row.get("correction_reason"),
        "recorded_by_id": rec_id,
        "recorded_by_name": names_map.get(rec_id, "Pengurus RW (Super Admin)"),
        "created_at": str(row["created_at"]),
    }


async def get_finance_summary(
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> dict:
    rows = await _query_finance_rows(
        period=period,
        start_date=start_date,
        end_date=end_date,
    )
    return _build_summary(rows)


async def list_finance_transactions_with_summary(
    tx_type: Optional[str] = None,
    category: Optional[str] = None,
    period: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> dict:
    all_period_rows = await _query_finance_rows(
        period=period,
        start_date=start_date,
        end_date=end_date,
    )
    summary = _build_summary(all_period_rows)

    filtered_rows = all_period_rows
    if tx_type:
        filtered_rows = [r for r in filtered_rows if r.get("type") == tx_type]
    if category:
        filtered_rows = [r for r in filtered_rows if r.get("category") == category]

    names_map = await _fetch_user_names_map()
    items = [_to_finance_response(r, names_map) for r in filtered_rows]
    return {"summary": summary, "items": items}


async def find_finance_transaction_by_id(tx_id: str) -> Optional[dict]:
    resp = await supabase_request(
        "GET",
        f"{SUPABASE_URL}/rest/v1/dana_program",
        headers=supabase_headers(),
        params={"id": f"eq.{tx_id}", "select": "*", "limit": "1"},
    )
    if resp.status_code != 200:
        _log_db_error("find_finance_transaction_by_id", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mencari transaksi dana program.",
        )
    rows = resp.json()
    if not rows:
        return None
    names_map = await _fetch_user_names_map()
    return _to_finance_response(rows[0], names_map)


async def create_finance_transaction_record(
    req: CreateFinanceTransactionRequest,
    current_user: dict,
) -> dict:
    if req.category == "Koreksi Tercatat" and (
        not req.correction_reason or len(req.correction_reason.strip()) < 3
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Alasan koreksi wajib diisi (minimal 3 karakter) untuk kategori 'Koreksi Tercatat' (FR-09).",
        )

    safe_proof = sanitize_proof_path(req.proof_path)
    now = datetime.now(timezone.utc)
    tx_id = f"FIN-{now.year}-{secrets.token_hex(4).upper()}"

    db_payload = {
        "id": tx_id,
        "transaction_date": req.transaction_date.isoformat(),
        "type": req.type,
        "category": req.category,
        "amount_rp": req.amount_rp,
        "description": req.description.strip(),
        "reference_id": req.reference_id.strip() if req.reference_id else None,
        "proof_path": safe_proof,
        "correction_reason": (
            req.correction_reason.strip() if req.correction_reason else None
        ),
        "recorded_by_id": current_user["id"],
    }

    resp = await supabase_request(
        "POST",
        f"{SUPABASE_URL}/rest/v1/dana_program",
        headers=supabase_headers(prefer="return=representation"),
        json=db_payload,
    )
    if resp.status_code not in (200, 201):
        _log_db_error("create_finance_transaction_record", resp.text)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal menyimpan transaksi dana program.",
        )

    created_row = resp.json()[0]
    names_map = {int(current_user["id"]): current_user["nama_lengkap"]}
    return _to_finance_response(created_row, names_map)

