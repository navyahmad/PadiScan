"""
app/utils/validators.py
Helper untuk validasi file gambar sebelum inferensi.
"""
import io
import os
from typing import Tuple
from PIL import Image
from fastapi import UploadFile, HTTPException

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MIN_DIMENSION = 32    # pixel minimum
MAX_DIMENSION = 8000  # pixel maksimum


async def validate_image_file(
    file    : UploadFile,
    max_bytes: int,
) -> Tuple[bytes, Image.Image]:
    """
    Validasi file upload:
    1. Ekstensi file
    2. Ukuran file (max_bytes)
    3. Konten file adalah gambar valid
    4. Dimensi gambar tidak terlalu kecil/besar

    Returns:
        (contents: bytes, pil_image: PIL.Image)

    Raises:
        HTTPException jika validasi gagal
    """
    # ── 1. Cek filename & ekstensi ────────────────────────────
    if not file.filename:
        raise HTTPException(status_code=400, detail="Nama file tidak boleh kosong.")

    ext = os.path.splitext(file.filename.lower())[1]
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Format '{ext}' tidak didukung. "
                f"Format yang diterima: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
            ),
        )

    # ── 2. Baca konten & cek ukuran ───────────────────────────
    contents = await file.read()
    if len(contents) == 0:
        raise HTTPException(status_code=400, detail="File kosong.")

    if len(contents) > max_bytes:
        mb = max_bytes / (1024 * 1024)
        raise HTTPException(
            status_code=413,
            detail=f"Ukuran file terlalu besar. Maksimum {mb:.0f} MB.",
        )

    # ── 3. Parse sebagai gambar ───────────────────────────────
    try:
        pil_img = Image.open(io.BytesIO(contents))
        pil_img.verify()               # verifikasi integritas file
        pil_img = Image.open(io.BytesIO(contents))  # buka ulang setelah verify
        pil_img = pil_img.convert("RGB")
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="File bukan gambar yang valid atau gambar rusak.",
        )

    # ── 4. Cek dimensi ────────────────────────────────────────
    w, h = pil_img.size
    if w < MIN_DIMENSION or h < MIN_DIMENSION:
        raise HTTPException(
            status_code=400,
            detail=f"Gambar terlalu kecil ({w}x{h}). Minimum {MIN_DIMENSION}x{MIN_DIMENSION} px.",
        )

    if w > MAX_DIMENSION or h > MAX_DIMENSION:
        raise HTTPException(
            status_code=400,
            detail=f"Gambar terlalu besar ({w}x{h}). Maksimum {MAX_DIMENSION}x{MAX_DIMENSION} px.",
        )

    return contents, pil_img
