"""
tests/test_api.py
Unit test dan integration test untuk PadiScan API.

Jalankan: pytest tests/ -v
"""
import io
import pytest
from httpx import AsyncClient, ASGITransport
from PIL import Image

# Import app
import sys
sys.path.insert(0, ".")
from main import app


# ── Helper: buat gambar dummy ─────────────────────────────────
def make_dummy_image(
    width : int = 300,
    height: int = 300,
    color : tuple = (100, 180, 80),
    fmt   : str   = "JPEG",
) -> bytes:
    """Buat gambar solid color sebagai dummy test."""
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf.read()


# ── Fixtures ──────────────────────────────────────────────────
@pytest.fixture
def dummy_jpg():
    return make_dummy_image(color=(80, 160, 60))

@pytest.fixture
def dummy_png():
    return make_dummy_image(fmt="PNG", color=(60, 140, 50))

@pytest.fixture
def tiny_image():
    return make_dummy_image(width=10, height=10)


# ── Test: Root ────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_root():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "api" in data
    assert "docs" in data


# ── Test: Health check ────────────────────────────────────────
@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert "status" in data
    assert "model_ready" in data
    assert "n_classes" in data


# ── Test: Classes ─────────────────────────────────────────────
@pytest.mark.asyncio
async def test_classes():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/classes")
    assert r.status_code == 200
    data = r.json()
    assert "classes" in data
    assert "info" in data
    assert len(data["classes"]) == 5
    assert "Healthy" in data["classes"]


# ── Test: Info ────────────────────────────────────────────────
@pytest.mark.asyncio
async def test_info():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.get("/api/v1/info")
    assert r.status_code == 200
    data = r.json()
    assert "model" in data
    assert "endpoints" in data


# ── Test: Predict — validasi format tidak valid ───────────────
@pytest.mark.asyncio
async def test_predict_invalid_format():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict",
            files={"file": ("test.txt", b"bukan gambar", "text/plain")},
        )
    assert r.status_code == 400
    assert "tidak didukung" in r.json()["detail"].lower() or \
           "tidak valid" in r.json()["detail"].lower()


# ── Test: Predict — file kosong ───────────────────────────────
@pytest.mark.asyncio
async def test_predict_empty_file():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict",
            files={"file": ("empty.jpg", b"", "image/jpeg")},
        )
    assert r.status_code == 400


# ── Test: Predict — gambar terlalu kecil ─────────────────────
@pytest.mark.asyncio
async def test_predict_tiny_image(tiny_image):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict",
            files={"file": ("tiny.jpg", tiny_image, "image/jpeg")},
        )
    assert r.status_code == 400
    assert "kecil" in r.json()["detail"].lower()


# ── Test: Predict — JPG valid (jika model loaded) ─────────────
@pytest.mark.asyncio
async def test_predict_valid_jpg(dummy_jpg):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict",
            files={"file": ("daun.jpg", dummy_jpg, "image/jpeg")},
        )
    # Jika model tidak ada → 503, jika ada → 200
    assert r.status_code in (200, 503)
    if r.status_code == 200:
        data = r.json()
        assert data["success"] is True
        assert data["predicted_class"] in [
            "Bacterial_Blight", "Blast", "Brown_Spot", "Tungro", "Healthy"
        ]
        assert 0.0 <= data["confidence"] <= 1.0
        assert "disease_info" in data
        assert "probabilities" in data
        assert len(data["probabilities"]) == 5


# ── Test: Predict — PNG valid ─────────────────────────────────
@pytest.mark.asyncio
async def test_predict_valid_png(dummy_png):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict",
            files={"file": ("daun.png", dummy_png, "image/png")},
        )
    assert r.status_code in (200, 503)


# ── Test: Batch — 2 gambar ────────────────────────────────────
@pytest.mark.asyncio
async def test_predict_batch(dummy_jpg, dummy_png):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post(
            "/api/v1/predict/batch",
            files=[
                ("files", ("daun1.jpg", dummy_jpg, "image/jpeg")),
                ("files", ("daun2.png", dummy_png, "image/png")),
            ],
        )
    assert r.status_code in (200, 503)
    if r.status_code == 200:
        data = r.json()
        assert data["success"] is True
        assert data["total"] == 2
        assert len(data["results"]) == 2


# ── Test: Batch — melebihi 10 gambar ─────────────────────────
@pytest.mark.asyncio
async def test_predict_batch_too_many(dummy_jpg):
    files = [("files", (f"daun{i}.jpg", dummy_jpg, "image/jpeg")) for i in range(11)]
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        r = await client.post("/api/v1/predict/batch", files=files)
    assert r.status_code == 400
    assert "10" in r.json()["detail"]
