import os
import socket
import sys
from typing import List, Optional

import httpx
from fastapi import HTTPException, status

from core.config import SUPABASE_KEY

# Fallback DNS otomatis ke Cloudflare (1.1.1.1) & Google (8.8.8.8)
# khusus untuk Windows lokal jika DNS ISP mengalami gangguan ([Errno 11001] getaddrinfo failed)
if os.name == "nt":
    try:
        import dns.resolver

        _orig_getaddrinfo = socket.getaddrinfo

        def _resilient_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
            try:
                return _orig_getaddrinfo(host, port, family, type, proto, flags)
            except socket.gaierror:
                try:
                    resolver = dns.resolver.Resolver(configure=False)
                    resolver.nameservers = ["1.1.1.1", "8.8.8.8"]
                    resolver.timeout = 3.0
                    resolver.lifetime = 5.0
                    answers = resolver.resolve(str(host), "A")
                    ip = answers[0].to_text()
                    return _orig_getaddrinfo(ip, port, socket.AF_INET, type, proto, flags)
                except Exception:
                    raise

        socket.getaddrinfo = _resilient_getaddrinfo
    except ImportError:
        pass


def supabase_headers(prefer: Optional[str] = None) -> dict:
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }
    if prefer:
        headers["Prefer"] = prefer
    return headers


async def supabase_request(
    method: str,
    url: str,
    *,
    headers: dict,
    params: Optional[dict] = None,
    json: Optional[dict] = None,
) -> httpx.Response:
    transport = httpx.AsyncHTTPTransport(retries=2)
    try:
        async with httpx.AsyncClient(timeout=15.0, transport=transport) as client:
            return await client.request(
                method,
                url,
                headers=headers,
                params=params,
                json=json,
            )
    except httpx.RequestError as exc:
        print(f"[DB CONNECTION ERROR] {method} {url}: {exc}", file=sys.stderr)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Layanan database sedang tidak dapat dijangkau. Silakan coba beberapa saat lagi.",
        )


async def supabase_fetch_all(
    url: str,
    *,
    params: Optional[dict] = None,
    page_size: int = 1000,
    max_pages: int = 50,
    error_detail: str = "Gagal mengambil data dari layanan database.",
) -> List[dict]:
    """
    Membaca seluruh baris dari endpoint PostgREST Supabase secara bertahap (paginasi
    limit/offset) agar tidak terpotong batas bawaan 1.000 baris pada agregasi.
    Jika jumlah baris < page_size, hanya melakukan 1 kali request HTTP.
    """
    base_params = dict(params or {})
    all_rows: List[dict] = []
    offset = 0

    for _ in range(max_pages):
        page_params = {
            **base_params,
            "limit": str(page_size),
            "offset": str(offset),
        }
        resp = await supabase_request(
            "GET",
            url,
            headers=supabase_headers(),
            params=page_params,
        )
        if resp.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=error_detail,
            )
        batch = resp.json()
        if not isinstance(batch, list):
            break
        all_rows.extend(batch)
        if len(batch) < page_size:
            break
        offset += page_size

    return all_rows

