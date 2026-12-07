from fastapi import APIRouter, Depends, HTTPException, status

from core.security import get_current_user
from schemas.leaderboard_schema import RTLeaderboardResponse
from services.leaderboard_service import fetch_rt_leaderboard

router = APIRouter(prefix="/api/leaderboard", tags=["Leaderboard RT"])


@router.get("/rt", response_model=RTLeaderboardResponse)
async def get_rt_leaderboard(current_user: dict = Depends(get_current_user)):
    """
    Menampilkan peringkat pengumpulan minyak jelantah per RT (RT 01 s/d RT 07).
    Hanya dapat diakses oleh ADMIN_RT dan SUPER_ADMIN_RW.
    """
    if current_user.get("role") not in ("ADMIN_RT", "SUPER_ADMIN_RW"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Akses ditolak: Leaderboard antar-RT hanya dapat diakses oleh Admin RT dan Super Admin RW.",
        )
    return await fetch_rt_leaderboard()

