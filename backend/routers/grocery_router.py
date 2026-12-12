from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile

from core.security import check_rate_limit, get_current_user
from schemas.common_schema import SignedProofUrlResponse, UploadProofResponse
from schemas.grocery_schema import (
    CreateGroceryDistributionRequest,
    CreateGroceryPurchaseRequest,
    GroceryDistributionListResponse,
    GroceryDistributionResponse,
    GroceryPurchaseListResponse,
    GroceryPurchaseResponse,
)
from services.deposit_service import (
    MAX_PROOF_BYTES,
    create_signed_proof_url,
    upload_proof_to_storage,
)
from services.grocery_service import (
    create_grocery_distribution_record,
    create_grocery_purchase_record,
    find_distribution_by_id,
    find_purchase_by_id,
    list_distributions_with_summary,
    list_purchases_with_summary,
)
from services.user_service import write_audit_log

router = APIRouter(
    prefix="/api/groceries",
    tags=["Pembelian & Distribusi Sembako (FR-10 s/d FR-12)"],
)


def _require_super_admin_rw(current_user: dict) -> None:
    if current_user.get("role") != "SUPER_ADMIN_RW":
        raise HTTPException(
            status_code=403,
            detail="Hanya Super Admin RW yang diizinkan mengakses modul pembelian & distribusi sembako.",
        )


@router.post("/upload-proof", response_model=UploadProofResponse)
async def upload_grocery_proof(
    request: Request,
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
):
    _require_super_admin_rw(current_user)
    check_rate_limit(
        f"upload-grocery:{current_user['id']}",
        max_attempts=20,
        window_seconds=300,
    )

    content = await file.read(MAX_PROOF_BYTES + 1)
    return await upload_proof_to_storage(
        current_user=current_user,
        filename=file.filename or "bukti_sembako.jpg",
        content_type=file.content_type or "",
        content=content,
        folder_prefix="SEMBAKO",
    )


@router.get("/purchases", response_model=GroceryPurchaseListResponse)
async def get_grocery_purchases(current_user: dict = Depends(get_current_user)):
    _require_super_admin_rw(current_user)
    return await list_purchases_with_summary()


@router.post("/purchases", response_model=GroceryPurchaseResponse, status_code=201)
async def create_grocery_purchase(
    req: CreateGroceryPurchaseRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    _require_super_admin_rw(current_user)
    created = await create_grocery_purchase_record(req, current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CREATE_GROCERY_PURCHASE",
        target_table="pembelian_sembako",
        target_id=created.id,
        reason=(
            f"Pembelian sembako di {created.supplier_name} senilai Rp {created.total_transaction_rp}"
        ),
        ip_address=request.client.host if request.client else None,
    )
    return created


@router.get("/purchases/{purchase_id}/proof-url", response_model=SignedProofUrlResponse)
async def get_grocery_purchase_proof_url(
    purchase_id: str,
    current_user: dict = Depends(get_current_user),
):
    _require_super_admin_rw(current_user)
    row = await find_purchase_by_id(purchase_id)
    if not row:
        raise HTTPException(
            status_code=404, detail="Data pembelian sembako tidak ditemukan."
        )
    proof_path = row.get("proof_path")
    if not proof_path:
        raise HTTPException(
            status_code=404,
            detail="Nota atau foto bukti pembelian belum diunggah.",
        )
    if not proof_path.startswith("SEMBAKO/"):
        return {"signed_url": None, "expires_in": None, "proof_file_name": proof_path}
    signed_url = await create_signed_proof_url(proof_path, expires_in=3600)
    return {"signed_url": signed_url, "expires_in": 3600}


@router.get("/distributions", response_model=GroceryDistributionListResponse)
async def get_grocery_distributions(current_user: dict = Depends(get_current_user)):
    _require_super_admin_rw(current_user)
    return await list_distributions_with_summary()


@router.post(
    "/distributions", response_model=GroceryDistributionResponse, status_code=201
)
async def create_grocery_distribution(
    req: CreateGroceryDistributionRequest,
    request: Request,
    current_user: dict = Depends(get_current_user),
):
    _require_super_admin_rw(current_user)
    created = await create_grocery_distribution_record(req, current_user)
    await write_audit_log(
        actor_id=current_user["id"],
        actor_role=current_user["role"],
        action="CREATE_GROCERY_DISTRIBUTION",
        target_table="distribusi_sembako",
        target_id=created.id,
        reason=(
            f"Distribusi {created.package_count} paket sembako di {created.location}"
        ),
        ip_address=request.client.host if request.client else None,
    )
    return created


@router.get("/distributions/{distribution_id}/proof-url", response_model=SignedProofUrlResponse)
async def get_grocery_distribution_proof_url(
    distribution_id: str,
    current_user: dict = Depends(get_current_user),
):
    _require_super_admin_rw(current_user)
    row = await find_distribution_by_id(distribution_id)
    if not row:
        raise HTTPException(
            status_code=404, detail="Data distribusi sembako tidak ditemukan."
        )
    proof_path = row.get("proof_path")
    if not proof_path:
        raise HTTPException(
            status_code=404,
            detail="Foto bukti distribusi belum diunggah.",
        )
    if not proof_path.startswith("SEMBAKO/"):
        return {"signed_url": None, "expires_in": None, "proof_file_name": proof_path}
    signed_url = await create_signed_proof_url(proof_path, expires_in=3600)
    return {"signed_url": signed_url, "expires_in": 3600}

