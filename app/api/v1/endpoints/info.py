"""
app/api/v1/endpoints/info.py
Endpoint informasi dan health check.
"""
from fastapi import APIRouter, Request
from app.core.config import get_settings
from app.models.schemas import HealthResponse, ClassesResponse
from app.models.disease_data import CLASS_NAMES, DISEASE_INFO

router   = APIRouter()
settings = get_settings()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health Check",
    description="Cek apakah API dan model sudah siap menerima request.",
)
async def health_check(request: Request):
    svc = getattr(request.app.state, "model_service", None)

    if svc and svc.is_loaded:
        return HealthResponse(
            status      = "healthy",
            model_ready = True,
            model_name  = "ResNet-50",
            n_classes   = svc.n_classes,
            temperature = svc.temperature,
            environment = settings.APP_ENV,
        )

    return HealthResponse(
        status      = "error",
        model_ready = False,
        model_name  = "ResNet-50",
        n_classes   = 0,
        temperature = 1.0,
        environment = settings.APP_ENV,
    )


@router.get(
    "/classes",
    response_model=ClassesResponse,
    summary="Daftar Kelas",
    description="Tampilkan semua kelas penyakit beserta informasi lengkapnya.",
)
async def get_classes():
    return ClassesResponse(
        classes=CLASS_NAMES,
        info=DISEASE_INFO,
    )


@router.get(
    "/info",
    summary="Informasi API",
    description="Informasi umum tentang API dan model yang digunakan.",
)
async def api_info(request: Request):
    svc = getattr(request.app.state, "model_service", None)
    return {
        "api"        : settings.APP_NAME,
        "version"    : settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "model"      : {
            "architecture": "ResNet-50",
            "n_classes"   : svc.n_classes if svc else len(CLASS_NAMES),
            "classes"     : svc.class_names if svc else CLASS_NAMES,
            "temperature" : svc.temperature if svc else 1.0,
            "ready"       : svc.is_loaded if svc else False,
        },
        "endpoints": {
            "health" : "/api/v1/health",
            "classes": "/api/v1/classes",
            "predict": "/api/v1/predict",
            "batch"  : "/api/v1/predict/batch",
            "docs"   : "/docs",
            "redoc"  : "/redoc",
        },
    }
