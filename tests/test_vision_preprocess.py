import numpy as np

from perception.vision import preprocess, ImageClassifier


def test_preprocess_shape_and_range(monkeypatch):
    try:
        import cv2  # noqa: F401
    except Exception:
        import pytest
        pytest.skip("opencv not installed")

    # create a dummy BGR image 100x80 using Generator API
    rng = np.random.default_rng(42)
    img = (rng.random((80, 100, 3)) * 255).astype(np.uint8)
    out = preprocess(img, size=(64, 32), normalize=True)
    assert out.shape == (1, 32, 64, 3)
    assert out.dtype == np.float32
    assert 0.0 <= float(out.min()) <= 1.0
    assert 0.0 <= float(out.max()) <= 1.0


def test_classifier_returns_empty_without_model():
    img = np.zeros((32, 32, 3), dtype=np.uint8)
    clf = ImageClassifier(model_path=None)
    preds = clf.predict(img)
    assert preds == []
