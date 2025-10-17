"""Perception utilities (vision, model inference).

Avoid hard imports of optional dependencies at package import time.
"""

try:  # optional on environments without OpenCV
    from .camera import Camera  # type: ignore
except Exception:  # pragma: no cover
    Camera = None  # type: ignore

__all__ = ["Camera"]
