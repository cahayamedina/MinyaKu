import sys

from fastapi import HTTPException, status

from core.config import SUPABASE_URL
from core.database import supabase_headers, supabase_request

RT_CODES = ["RT 01", "RT 02", "RT 03", "RT 04", "RT 05", "RT 06", "RT 07"]


async def fetch_rt_leaderboard() -> dict:
    """
    Mengambil total liter minyak jelantah per RT dari tabel public.users
    (khusus akun WARGA aktif) dan menyusunnya sebagai leaderboard 7 RT.
    """
    url = f"{SUPABASE_URL}/rest/v1/users"
    params = {
        "role": "eq.WARGA",
        "active": "eq.true",
        "select": "rt,total_liter",
    }
    resp = await supabase_request("GET", url, headers=supabase_headers(), params=params)
    if resp.status_code != 200:
        print(f"[DB ERROR] fetch_rt_leaderboard: {resp.text}", file=sys.stderr)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Gagal mengambil data leaderboard dari database.",
        )

    rows = resp.json()

    buckets = {
        rt: {
            "total_liter": 0.0,
            "warga_berpartisipasi": 0,
            "total_warga": 0,
        }
        for rt in RT_CODES
    }

    for row in rows:
        rt = row.get("rt")
        if rt not in buckets:
            continue
        liter = float(row.get("total_liter") or 0.0)
        buckets[rt]["total_warga"] += 1
        if liter > 0:
            buckets[rt]["warga_berpartisipasi"] += 1
        buckets[rt]["total_liter"] += liter

    total_rw_liter = round(
        sum(entry["total_liter"] for entry in buckets.values()),
        2,
    )

    sorted_rts = sorted(
        buckets.items(),
        key=lambda item: (-item[1]["total_liter"], item[0]),
    )

    items = []
    for idx, (rt, data) in enumerate(sorted_rts, start=1):
        rt_liter = round(data["total_liter"], 2)
        persentase = (
            round((rt_liter / total_rw_liter) * 100, 1)
            if total_rw_liter > 0
            else 0.0
        )
        items.append(
            {
                "rank": idx,
                "rt": rt,
                "total_liter": rt_liter,
                "warga_berpartisipasi": data["warga_berpartisipasi"],
                "total_warga": data["total_warga"],
                "persentase": persentase,
            }
        )

    return {
        "total_rw_liter": total_rw_liter,
        "total_rt": len(items),
        "items": items,
    }

