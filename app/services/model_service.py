"""
app/services/model_service.py
Service untuk load model PyTorch dan menjalankan inferensi.
"""
import os
import json
import time
from typing import Tuple, Optional, Dict

import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.transforms as transforms
import torchvision.models as models
import numpy as np
from PIL import Image
from loguru import logger

from app.core.config import get_settings
from app.models.disease_data import CLASS_NAMES, DISEASE_INFO

settings = get_settings()

# Transform identik dengan preprocessing saat training
INFERENCE_TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std =[0.229, 0.224, 0.225],
    ),
])


class ModelService:
    """
    Service yang menangani:
    - Load model ResNet-50 dari checkpoint .pth
    - Filter key grad_cam_layer (artifact dari Grad-CAM training)
    - Inferensi gambar dengan temperature scaling
    """

    def __init__(self):
        self._model      : Optional[nn.Module] = None
        self._temperature: float               = 1.0
        self._class_names: list                = CLASS_NAMES
        self._n_classes  : int                 = len(CLASS_NAMES)
        self._meta       : dict                = {}
        self._loaded     : bool                = False

    # ── Public properties ──────────────────────────────────────
    @property
    def is_loaded(self) -> bool:
        return self._loaded and self._model is not None

    @property
    def temperature(self) -> float:
        return self._temperature

    @property
    def n_classes(self) -> int:
        return self._n_classes

    @property
    def class_names(self) -> list:
        return self._class_names

    # ── Build arsitektur ResNet-50 ─────────────────────────────
    @staticmethod
    def _build_resnet50(num_classes: int) -> nn.Module:
        """
        Bangun arsitektur ResNet-50 yang identik dengan saat training.
        Classifier head: nn.Sequential(Dropout(0.3), Linear(2048, num_classes))
        """
        model = models.resnet50(weights=None)
        in_f  = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(p=0.3),
            nn.Linear(in_f, num_classes),
        )
        return model

    # ── Load model ─────────────────────────────────────────────
    def load(self) -> Tuple[bool, Optional[str]]:
        """
        Load model dari checkpoint .pth.
        Return: (success: bool, error_message: Optional[str])
        """
        model_path = settings.MODEL_PATH
        meta_path  = settings.META_PATH

        # Validasi file ada
        if not os.path.exists(model_path):
            err = f"File model tidak ditemukan: '{model_path}'"
            logger.error(err)
            return False, err

        # Validasi file bukan LFS pointer
        file_size = os.path.getsize(model_path)
        if file_size < 1_000_000:
            err = (
                f"File '{model_path}' terlalu kecil ({file_size} bytes). "
                f"Kemungkinan Git LFS pointer, bukan model asli."
            )
            logger.error(err)
            return False, err

        try:
            logger.info(f"Loading checkpoint: {model_path} ({file_size/1e6:.1f} MB)")
            checkpoint = torch.load(model_path, map_location="cpu", weights_only=False)

            # Ambil metadata dari checkpoint
            self._temperature = float(checkpoint.get("temperature", 1.0))
            self._temperature = max(self._temperature, 0.1)   # clamp min 0.1

            self._n_classes   = int(checkpoint.get("n_classes", len(CLASS_NAMES)))
            self._class_names = checkpoint.get("class_names", CLASS_NAMES)

            logger.info(f"  Classes    : {self._class_names}")
            logger.info(f"  N classes  : {self._n_classes}")
            logger.info(f"  Temperature: {self._temperature:.4f}")

            # Build model
            model = self._build_resnet50(self._n_classes)

            # ★ Filter key 'grad_cam_layer.*'
            # Saat training: model.grad_cam_target = model.layer4[-1]
            # PyTorch mendaftarkan ini sebagai sub-module → tersimpan di state_dict
            # Perlu difilter karena arsitektur deploy tidak punya attribute ini
            raw_sd   = checkpoint["state_dict"]
            clean_sd = {
                k: v for k, v in raw_sd.items()
                if not k.startswith("grad_cam_layer.")
            }

            filtered = len(raw_sd) - len(clean_sd)
            if filtered > 0:
                logger.info(f"  Filtered   : {filtered} grad_cam_layer keys")

            # Load state dict
            missing, unexpected = model.load_state_dict(clean_sd, strict=True)
            if missing:
                logger.warning(f"  Missing keys: {missing[:3]}")
            if unexpected:
                logger.warning(f"  Unexpected keys: {unexpected[:3]}")

            model.eval()
            self._model  = model
            self._loaded = True

            # Load metadata JSON
            if os.path.exists(meta_path):
                with open(meta_path, encoding="utf-8") as f:
                    self._meta = json.load(f)
                logger.info(f"  Metadata   : loaded from {meta_path}")

            logger.success("Model loaded and ready for inference!")
            return True, None

        except Exception as e:
            err = f"Error saat load model: {str(e)}"
            logger.exception(err)
            return False, err

    # ── Inferensi ──────────────────────────────────────────────
    def predict(self, pil_image: Image.Image) -> Dict:
        """
        Jalankan inferensi pada gambar PIL.

        Args:
            pil_image: Objek PIL.Image

        Returns:
            dict berisi predicted_class, confidence, probabilities
        """
        if not self.is_loaded:
            raise RuntimeError("Model belum dimuat. Panggil load() terlebih dahulu.")

        # Preprocessing
        tensor = INFERENCE_TRANSFORM(pil_image.convert("RGB")).unsqueeze(0)

        # Inferensi
        t_start = time.perf_counter()
        with torch.no_grad():
            logits = self._model(tensor)          # (1, n_classes)
            scaled = logits / self._temperature   # temperature scaling
            probs  = F.softmax(scaled, dim=1)[0]  # (n_classes,)
        inference_ms = (time.perf_counter() - t_start) * 1000

        # Susun hasil
        probs_np  = probs.numpy()
        pred_idx  = int(np.argmax(probs_np))
        pred_cls  = self._class_names[pred_idx]
        pred_conf = float(probs_np[pred_idx])

        all_probs = {
            cls: round(float(p), 6)
            for cls, p in zip(self._class_names, probs_np)
        }

        return {
            "predicted_class"  : pred_cls,
            "confidence"       : round(pred_conf, 6),
            "confidence_pct"   : round(pred_conf * 100, 2),
            "probabilities"    : all_probs,
            "inference_time_ms": round(inference_ms, 2),
        }
