from typing import List
from pydantic import BaseModel


class RTLeaderboardItem(BaseModel):
    rank: int
    rt: str
    total_liter: float
    warga_berpartisipasi: int
    total_warga: int
    persentase: float


class RTLeaderboardResponse(BaseModel):
    total_rw_liter: float
    total_rt: int
    items: List[RTLeaderboardItem]

