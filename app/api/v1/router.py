"""
app/api/v1/router.py
Kumpulkan semua endpoint v1 ke dalam satu router.
"""
from fastapi import APIRouter
from app.api.v1.endpoints import info, predict

api_router = APIRouter()

# ── Info & Health endpoints ───────────────────────────────────
api_router.include_router(
    info.router,
    tags=["Info & Health"],
)

# ── Prediction endpoints ──────────────────────────────────────
api_router.include_router(
    predict.router,
    tags=["Prediksi"],
)
