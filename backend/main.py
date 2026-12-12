import os
import sys

# Pastikan direktori backend masuk ke sys.path baik dijalankan dari root maupun dari dalam folder backend
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from core.config import ALLOWED_ORIGINS, ENV
from routers.auth_router import router as auth_router
from routers.deposit_router import router as deposit_router
from routers.finance_router import router as finance_router
from routers.grocery_router import router as grocery_router
from routers.handover_router import router as handover_router
from routers.leaderboard_router import router as leaderboard_router
from routers.report_router import router as report_router
from routers.user_router import router as user_router

is_production = ENV == "production"

app = FastAPI(
    title="MinyaKu API",
    description="Backend API Modular (Autentikasi JWT & Manajemen Akun) terhubung ke Supabase",
    version="1.0.0",
    docs_url=None if is_production else "/docs",
    redoc_url=None if is_production else "/redoc",
    openapi_url=None if is_production else "/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "service": "MinyaKu Modular API"}


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "MinyaKu Modular API"}


app.include_router(auth_router)
app.include_router(user_router)
app.include_router(leaderboard_router)
app.include_router(deposit_router)
app.include_router(handover_router)
app.include_router(finance_router)
app.include_router(grocery_router)
app.include_router(report_router)
