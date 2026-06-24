"""
app/models/schemas.py
Pydantic schemas untuk request dan response API.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, List


# ── Disease Info Schema ───────────────────────────────────────
class DiseaseInfo(BaseModel):
    nama_id   : str = Field(..., description="Nama penyakit dalam Bahasa Indonesia")
    nama_en   : str = Field(..., description="Nama penyakit dalam Bahasa Inggris")
    patogen   : str = Field(..., description="Nama patogen penyebab")
    keparahan : str = Field(..., description="Tingkat keparahan penyakit")
    gejala    : str = Field(..., description="Gejala yang terlihat pada daun")
    penanganan: str = Field(..., description="Cara penanganan / pengobatan")
    pencegahan: str = Field(..., description="Cara pencegahan")
    kehilangan: str = Field(..., description="Estimasi kehilangan hasil panen")
    is_healthy: bool = Field(..., description="True jika daun sehat")


# ── Image Info Schema ─────────────────────────────────────────
class ImageInfo(BaseModel):
    filename: str = Field(..., description="Nama file gambar")
    size_kb : float = Field(..., description="Ukuran file dalam KB")
    width   : int = Field(..., description="Lebar gambar dalam pixel")
    height  : int = Field(..., description="Tinggi gambar dalam pixel")


# ── Predict Response ──────────────────────────────────────────
class PredictResponse(BaseModel):
    success          : bool  = Field(..., description="Status keberhasilan")
    predicted_class  : str   = Field(..., description="Nama kelas prediksi")
    confidence       : float = Field(..., description="Confidence score (0.0 - 1.0)")
    confidence_pct   : float = Field(..., description="Confidence dalam persen (0-100)")
    probabilities    : Dict[str, float] = Field(..., description="Probabilitas semua kelas")
    disease_info     : DiseaseInfo      = Field(..., description="Informasi lengkap penyakit")
    image_info       : ImageInfo        = Field(..., description="Informasi file gambar")
    inference_time_ms: float = Field(..., description="Waktu inferensi dalam milidetik")
    model            : str   = Field(..., description="Nama model yang digunakan")
    n_classes        : int   = Field(..., description="Jumlah kelas model")

    model_config = {
        "json_schema_extra": {
            "example": {
                "success"         : True,
                "predicted_class" : "Blast",
                "confidence"      : 0.9823,
                "confidence_pct"  : 98.23,
                "probabilities"   : {
                    "Bacterial_Blight": 0.0042,
                    "Blast"           : 0.9823,
                    "Brown_Spot"      : 0.0071,
                    "Tungro"          : 0.0038,
                    "Healthy"         : 0.0026,
                },
                "disease_info": {
                    "nama_id"   : "Blas",
                    "nama_en"   : "Blast",
                    "patogen"   : "Magnaporthe oryzae",
                    "keparahan" : "Sangat Tinggi",
                    "gejala"    : "Bercak belah ketupat abu-abu dengan tepi coklat.",
                    "penanganan": "Fungisida propiconazole atau tricyclazole.",
                    "pencegahan": "Varietas tahan blast (Inpari 13, 32, 42).",
                    "kehilangan": "10-30%",
                    "is_healthy": False,
                },
                "image_info": {
                    "filename": "daun_padi.jpg",
                    "size_kb" : 45.3,
                    "width"   : 300,
                    "height"  : 300,
                },
                "inference_time_ms": 38.5,
                "model"            : "ResNet-50",
                "n_classes"        : 5,
            }
        }
    }


# ── Batch Item Schema ─────────────────────────────────────────
class BatchItem(BaseModel):
    filename        : str
    predicted_class : Optional[str]  = None
    confidence      : Optional[float] = None
    confidence_pct  : Optional[float] = None
    disease_info    : Optional[DiseaseInfo] = None
    inference_time_ms: Optional[float] = None
    error           : Optional[str]  = None


class BatchResponse(BaseModel):
    success: bool
    total  : int
    results: List[BatchItem]


# ── Health Response ───────────────────────────────────────────
class HealthResponse(BaseModel):
    status      : str  = Field(..., description="Status API: healthy | error")
    model_ready : bool = Field(..., description="Apakah model sudah termuat")
    model_name  : str  = Field(..., description="Nama arsitektur model")
    n_classes   : int  = Field(..., description="Jumlah kelas deteksi")
    temperature : float = Field(..., description="Temperature scaling value")
    environment : str  = Field(..., description="Environment: development | production")


# ── Classes Response ──────────────────────────────────────────
class ClassesResponse(BaseModel):
    classes: List[str]
    info   : Dict[str, DiseaseInfo]
