"""Minimal vision utilities: preprocessing and an optional TFLite-based classifier.

Design goals:
- Keep preprocessing pure and testable (no device needed).
- Make TFLite optional: if unavailable, gracefully return empty results.
"""
from __future__ import annotations

from typing import List, Tuple, Optional

import numpy as np

try:  # optional at runtime
    import cv2  # type: ignore
except Exception:  # pragma: no cover
    cv2 = None  # type: ignore

from .tflite_model import TFLiteModel


def load_labels(labels_path: str) -> List[str]:
    """Load label file as a list of strings.

    Accepts simple formats with one label per line. Empty lines are ignored.
    """
    try:
        with open(labels_path, "r", encoding="utf-8") as f:
            return [ln.strip() for ln in f if ln.strip()]
    except Exception:
        return []


def preprocess(
    bgr_image: np.ndarray,
    size: Tuple[int, int] = (224, 224),
    normalize: bool = True,
) -> np.ndarray:
    """Convert a BGR image to NHWC float32 tensor.

    - Resize to `size` (width, height)
    - Convert BGR->RGB
    - Scale to [0,1] if normalize=True; otherwise keep original 0..255 then cast
    - Returns shape (1, H, W, 3) float32
    """
    if cv2 is None:  # pragma: no cover - ensures explicit runtime error only when used
        raise RuntimeError("OpenCV not installed; preprocessing requires opencv-python-headless")
    w, h = int(size[0]), int(size[1])
    img = cv2.resize(bgr_image, (w, h))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img.astype(np.float32)
    if normalize:
        img /= 255.0
    img = np.expand_dims(img, axis=0)  # NHWC
    return img


class ImageClassifier:
    """Tiny wrapper around an optional TFLite model.

    If the model/interpreter is unavailable, `predict` returns [].
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        input_size: Tuple[int, int] = (224, 224),
        labels: Optional[List[str]] = None,
        labels_path: Optional[str] = None,
    ):
        self.input_size = input_size
        self.model = TFLiteModel(model_path) if model_path else None
        # optional label mapping
        if labels is not None:
            self.labels = list(labels)
        elif labels_path:
            self.labels = load_labels(labels_path)
        else:
            self.labels = []

    def predict(self, bgr_image: np.ndarray, topk: int = 1) -> List[Tuple[int, float]]:
        if self.model is None or self.model.interpreter is None:
            return []
        try:
            x = preprocess(bgr_image, size=self.input_size, normalize=True)
            interp = self.model.interpreter
            inputs = interp.get_input_details()
            outputs = interp.get_output_details()
            interp.set_tensor(inputs[0]["index"], x)
            interp.invoke()
            y = interp.get_tensor(outputs[0]["index"])  # assume first output is logits/probs
            y = np.squeeze(y)
            if y.ndim == 0:
                y = np.array([float(y)], dtype=np.float32)
            # top-k indices
            idx = np.argsort(-y)[: max(1, int(topk))]
            return [(int(i), float(y[i])) for i in idx]
        except Exception:
            # On any failure (shape mismatch, model absent), fallback to empty
            return []

    def predict_labeled(
        self, bgr_image: np.ndarray, topk: int = 1
    ) -> List[Tuple[str, float]]:
        """Predict with optional label mapping.

        If labels are provided/loaded, map indices to the corresponding label; otherwise
        fallback to f"class_{idx}" names.
        """
        preds = self.predict(bgr_image, topk=topk)
        out: List[Tuple[str, float]] = []
        for idx, score in preds:
            if 0 <= idx < len(self.labels):
                name = self.labels[idx]
            else:
                name = f"class_{idx}"
            out.append((name, score))
        return out
