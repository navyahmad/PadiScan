"""
app/api/v1/endpoints/predict.py
Endpoint prediksi — single image dan batch.
"""
from fastapi import APIRouter, File, UploadFile, Request, HTTPException
from fastapi.responses import JSONResponse
from loguru import logger
from typing import List

from app.core.config import get_settings
from app.models.schemas import PredictResponse, BatchResponse, BatchItem
from app.models.disease_data import DISEASE_INFO
from app.utils.validators import validate_image_file

router   = APIRouter()
settings = get_settings()


def _get_model_service(request: Request):
    """Ambil model service dari app state, raise 503 jika belum ready."""
    svc = getattr(request.app.state, "model_service", None)
    if svc is None or not svc.is_loaded:
        err = getattr(request.app.state, "model_error", "Model belum termuat.")
        raise HTTPException(status_code=503, detail=f"Model tidak tersedia: {err}")
    return svc


@router.post(
    "/predict",
    response_model=PredictResponse,
    summary="Prediksi Penyakit Daun Padi",
    description="""
Upload satu gambar daun padi dan dapatkan hasil prediksi penyakit.

**Format yang didukung:** JPG, JPEG, PNG, BMP, WEBP

**Ukuran maksimum:** 10 MB

**Response mencakup:**
- Nama kelas prediksi
- Confidence score (0–100%)
- Probabilitas semua kelas
- Informasi lengkap penyakit (gejala, penanganan, pencegahan)
- Waktu inferensi dalam milidetik

**Integrasi Laravel:**
```php
$response = Http::attach('file', $imageContents, $filename)
               ->post('http://127.0.0.1:8000/api/v1/predict');
```
    """,
    responses={
        200: {"description": "Prediksi berhasil"},
        400: {"description": "File tidak valid (format, ukuran, atau konten)"},
        503: {"description": "Model belum siap"},
    },
)
async def predict_single(
    request: Request,
    file   : UploadFile = File(..., description="File gambar daun padi"),
):
    # ── Validasi ──────────────────────────────────────────────
    svc = _get_model_service(request)
    contents, pil_img = await validate_image_file(file, settings.max_upload_bytes)

    # ── Inferensi ─────────────────────────────────────────────
    try:
        result = svc.predict(pil_img)
    except Exception as e:
        logger.error(f"Inference error: {e}")
        raise HTTPException(status_code=500, detail=f"Error saat inferensi: {str(e)}")

    # ── Susun response ────────────────────────────────────────
    pred_cls    = result["predicted_class"]
    disease_inf = DISEASE_INFO.get(pred_cls, {})

    logger.info(
        f"Predict | {file.filename} | "
        f"{pred_cls} ({result['confidence_pct']:.1f}%) | "
        f"{result['inference_time_ms']:.1f}ms"
    )

    return PredictResponse(
        success           = True,
        predicted_class   = pred_cls,
        confidence        = result["confidence"],
        confidence_pct    = result["confidence_pct"],
        probabilities     = result["probabilities"],
        disease_info      = disease_inf,
        image_info        = {
            "filename": file.filename,
            "size_kb" : round(len(contents) / 1024, 2),
            "width"   : pil_img.width,
            "height"  : pil_img.height,
        },
        inference_time_ms = result["inference_time_ms"],
        model             = "ResNet-50",
        n_classes         = svc.n_classes,
    )


@router.post(
    "/predict/batch",
    response_model=BatchResponse,
    summary="Prediksi Batch (Banyak Gambar)",
    description="""
Upload hingga **10 gambar sekaligus** dan dapatkan prediksi untuk semua gambar.

Berguna untuk memproses banyak sampel sekaligus tanpa perlu multiple request.

**Integrasi Laravel:**
```php
$http = Http::timeout(120);
foreach ($files as $file) {
    $http->attach('files', file_get_contents($file->path()), $file->name);
}
$response = $http->post('http://127.0.0.1:8000/api/v1/predict/batch');
```
    """,
)
async def predict_batch(
    request: Request,
    files  : List[UploadFile] = File(..., description="Daftar file gambar (maks. 10)"),
):
    svc = _get_model_service(request)

    if len(files) == 0:
        raise HTTPException(status_code=400, detail="Tidak ada file yang diunggah.")
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maksimum 10 gambar per batch.")

    results = []
    for f in files:
        try:
            contents, pil_img = await validate_image_file(f, settings.max_upload_bytes)
            result    = svc.predict(pil_img)
            pred_cls  = result["predicted_class"]

            results.append(BatchItem(
                filename         = f.filename,
                predicted_class  = pred_cls,
                confidence       = result["confidence"],
                confidence_pct   = result["confidence_pct"],
                disease_info     = DISEASE_INFO.get(pred_cls),
                inference_time_ms= result["inference_time_ms"],
                error            = None,
            ))
            logger.info(
                f"Batch | {f.filename} | "
                f"{pred_cls} ({result['confidence_pct']:.1f}%)"
            )
        except HTTPException as e:
            results.append(BatchItem(filename=f.filename, error=e.detail))
        except Exception as e:
            results.append(BatchItem(filename=f.filename, error=str(e)))

    return BatchResponse(
        success=True,
        total  =len(files),
        results=results,
    )
