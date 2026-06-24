"""
app/core/application.py
Factory function untuk membuat dan mengkonfigurasi FastAPI app.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.config import get_settings
from app.core.logger import setup_logger
from app.api.v1.router import api_router
from app.services.model_service import ModelService

logger = setup_logger()
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup: load model ke memory.
    Shutdown: bersihkan resource.
    """
    logger.info("=" * 55)
    logger.info(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"  Environment : {settings.APP_ENV}")
    logger.info(f"  Model path  : {settings.MODEL_PATH}")
    logger.info("=" * 55)

    # Load model saat startup
    model_service = ModelService()
    ok, err = model_service.load()

    if ok:
        logger.success("✅ Model loaded successfully!")
        app.state.model_service = model_service
    else:
        logger.error(f"❌ Failed to load model: {err}")
        app.state.model_service = None
        app.state.model_error   = err

    yield

    # Cleanup saat shutdown
    logger.info("API shutting down...")
    if hasattr(app.state, "model_service") and app.state.model_service:
        app.state.model_service = None


def create_app() -> FastAPI:
    app = FastAPI(
        title       = settings.APP_NAME,
        version     = settings.APP_VERSION,
        description = """
## 🌾 PadiScan API — Deteksi Penyakit Daun Padi

API untuk mendeteksi penyakit daun padi menggunakan model **ResNet-50**
yang telah dilatih dengan 5 kelas:

| Kelas | Nama Indonesia | Keparahan |
|-------|---------------|-----------|
| `Bacterial_Blight` | Hawar Daun Bakteri | Tinggi |
| `Blast` | Blas | Sangat Tinggi |
| `Brown_Spot` | Bercak Coklat | Sedang |
| `Tungro` | Tungro | Sangat Tinggi |
| `Healthy` | Daun Sehat | — |

### Cara Pakai
1. Cek status model di `GET /api/v1/health`
2. Upload gambar ke `POST /api/v1/predict`
3. Terima hasil prediksi dalam format JSON

### Integrasi Laravel
Gunakan `PadiScanService.php` yang disediakan untuk menghubungkan
Laravel dengan API ini.
        """,
        docs_url    = "/docs",
        redoc_url   = "/redoc",
        openapi_url = "/openapi.json",
        lifespan    = lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────
    origins = settings.origins_list
    app.add_middleware(
        CORSMiddleware,
        allow_origins     = origins,
        allow_credentials = True,
        allow_methods     = ["GET", "POST"],
        allow_headers     = ["*"],
    )

    # ── Router ────────────────────────────────────────────────
    app.include_router(api_router, prefix="/api/v1")

    # ── Root redirect ─────────────────────────────────────────
    @app.get("/", include_in_schema=False)
    async def root():
        return JSONResponse({
            "api"    : settings.APP_NAME,
            "version": settings.APP_VERSION,
            "docs"   : "/docs",
            "health" : "/api/v1/health",
        })

    return app
