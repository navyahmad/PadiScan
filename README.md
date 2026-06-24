# PadiScan FastAPI

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-Model-EE4C2C.svg)

API deteksi penyakit daun padi menggunakan **ResNet-50** (5 kelas).
Dirancang untuk diintegrasikan dengan **Laravel 12**.

---

## Struktur Folder

```
padiscan-api/
├── main.py                          ← Entry point (uvicorn main:app)
├── requirements.txt                 ← Dependensi Python
├── .env.example                     ← Template konfigurasi
├── .env                             ← Konfigurasi aktif (buat dari .env.example)
├── resnet50_5class.pth              ← ★ MODEL DI SINI (download dari Drive)
├── model_metadata.json              ← ★ METADATA MODEL
├── logs/                            ← Log file otomatis dibuat
│
├── app/
│   ├── core/
│   │   ├── config.py                ← Settings dari .env
│   │   ├── logger.py                ← Setup loguru
│   │   └── application.py          ← Factory create_app()
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── router.py            ← Gabungkan semua endpoint
│   │       └── endpoints/
│   │           ├── info.py          ← GET /health, /classes, /info
│   │           └── predict.py       ← POST /predict, /predict/batch
│   │
│   ├── models/
│   │   ├── schemas.py               ← Pydantic request/response schemas
│   │   └── disease_data.py          ← Data statis 5 kelas penyakit
│   │
│   ├── services/
│   │   └── model_service.py         ← Load model + inferensi PyTorch
│   │
│   └── utils/
│       └── validators.py            ← Validasi file gambar
│
└── tests/
    └── test_api.py                  ← Unit & integration test
```

---

## Cara Menjalankan

### Prasyarat
Pastikan sistem Anda telah terinstal:
- **Python 3.9** atau lebih baru.
- **pip** (Python package installer).

### 1. Persiapan

```bash
# Clone / download folder padiscan-api
# Masuk ke folder
cd padiscan-api

# Install dependensi
pip install -r requirements.txt

# Salin .env
cp .env.example .env
```

### 2. Letakkan File Model

Download `resnet50_5class.pth` dan `model_metadata.json` dari [Google Drive (Ganti dengan Link Anda)](#),
lalu letakkan langsung di dalam folder `padiscan-api/`:

```
padiscan-api/
├── main.py
├── resnet50_5class.pth      ← di sini
└── model_metadata.json      ← di sini
```

### 3. Jalankan Server

```bash
# Development (auto-reload)
uvicorn main:app --host 0.0.0.0 --port 8001 --reload

# Production
uvicorn main:app --host 0.0.0.0 --port 8001 --workers 2
```

### 4. Verifikasi

```bash
# Cek status
curl http://127.0.0.1:8000/api/v1/health

# Buka dokumentasi interaktif
# http://127.0.0.1:8000/docs
```

---

## Daftar Endpoint

| Method | URL | Deskripsi |
|--------|-----|-----------|
| `GET`  | `/` | Info dasar API |
| `GET`  | `/api/v1/health` | Status model & API |
| `GET`  | `/api/v1/info` | Informasi lengkap API |
| `GET`  | `/api/v1/classes` | Daftar kelas + info penyakit |
| `POST` | `/api/v1/predict` | Prediksi 1 gambar |
| `POST` | `/api/v1/predict/batch` | Prediksi hingga 10 gambar |
| `GET`  | `/docs` | Swagger UI (interaktif) |
| `GET`  | `/redoc` | ReDoc dokumentasi |

---

## Contoh Request & Response

### POST /api/v1/predict

**Request (curl):**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/predict \
  -F "file=@/path/ke/daun_padi.jpg"
```

**Request (PHP/Laravel):**
```php
$response = Http::attach(
    'file',
    file_get_contents($file->getRealPath()),
    $file->getClientOriginalName()
)->post('http://127.0.0.1:8000/api/v1/predict');

$hasil = $response->json();
```

**Response (200 OK):**
```json
{
  "success": true,
  "predicted_class": "Blast",
  "confidence": 0.9823,
  "confidence_pct": 98.23,
  "probabilities": {
    "Bacterial_Blight": 0.0042,
    "Blast": 0.9823,
    "Brown_Spot": 0.0071,
    "Tungro": 0.0038,
    "Healthy": 0.0026
  },
  "disease_info": {
    "nama_id": "Blas",
    "nama_en": "Blast",
    "patogen": "Magnaporthe oryzae",
    "keparahan": "Sangat Tinggi",
    "gejala": "Bercak belah ketupat abu-abu dengan tepi coklat...",
    "penanganan": "Fungisida propiconazole, tricyclazole...",
    "pencegahan": "Varietas tahan blast (Inpari 13, 32, 42)...",
    "kehilangan": "10-30%",
    "is_healthy": false
  },
  "image_info": {
    "filename": "daun_padi.jpg",
    "size_kb": 45.3,
    "width": 300,
    "height": 300
  },
  "inference_time_ms": 38.5,
  "model": "ResNet-50",
  "n_classes": 5
}
```

**Response Error (503):**
```json
{
  "detail": "Model tidak tersedia: File model tidak ditemukan: 'resnet50_5class.pth'"
}
```

---

## Menjalankan Test

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Jalankan semua test
pytest tests/ -v

# Jalankan test tertentu
pytest tests/test_api.py::test_health -v
```

---

## Konfigurasi (.env)

| Key | Default | Keterangan |
|-----|---------|-----------|
| `APP_ENV` | `development` | `development` atau `production` |
| `HOST` | `0.0.0.0` | Host server |
| `PORT` | `8000` | Port server |
| `MODEL_PATH` | `resnet50_5class.pth` | Path ke file model |
| `META_PATH` | `model_metadata.json` | Path ke metadata |
| `MAX_UPLOAD_MB` | `10` | Ukuran maks upload (MB) |
| `ALLOWED_ORIGINS` | `*` | CORS origins (pisah koma untuk multiple) |
| `LOG_LEVEL` | `INFO` | Level log: DEBUG/INFO/WARNING/ERROR |
| `LOG_FILE` | `logs/padiscan.log` | Path file log |

---

## Integrasi Laravel

Tambahkan ke `.env` Laravel:
```
PADISCAN_API_URL=http://127.0.0.1:8000
PADISCAN_TIMEOUT=60
```

Tambahkan ke `config/services.php`:
```php
'padiscan' => [
    'url'     => env('PADISCAN_API_URL', 'http://127.0.0.1:8000'),
    'timeout' => env('PADISCAN_TIMEOUT', 60),
],
```

---

## Kelas yang Didukung

| Kelas | Nama Indonesia | Patogen | Keparahan |
|-------|---------------|---------|-----------|
| `Bacterial_Blight` | Hawar Daun Bakteri | *Xanthomonas oryzae* | Tinggi |
| `Blast` | Blas | *Magnaporthe oryzae* | Sangat Tinggi |
| `Brown_Spot` | Bercak Coklat | *Cochliobolus miyabeanus* | Sedang |
| `Tungro` | Tungro | RTBV + RTSV | Sangat Tinggi |
| `Healthy` | Daun Sehat | — | Tidak ada |

---

## Lisensi

Proyek ini dibuat untuk keperluan kompetisi/portofolio. Hak cipta dilindungi. Jika Anda menggunakan proyek ini sebagai referensi, harap sertakan atribusi yang sesuai.
