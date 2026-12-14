"""FastAPI inference API for the TruthScan image classifier."""

from functools import lru_cache
import os

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
from tensorflow.keras.models import load_model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "real_fake_detector.keras")
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", 10 * 1024 * 1024))
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "TRUTHSCAN_ALLOWED_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title="TruthScan AI API",
    description="Image authenticity classification using a TensorFlow/Keras model.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


@lru_cache(maxsize=1)
def get_model():
    """Load the trained model once, on the first inference request."""
    if not os.path.isfile(MODEL_PATH):
        raise RuntimeError(f"Model file not found: {MODEL_PATH}")
    return load_model(MODEL_PATH)


def predict_image(image: np.ndarray) -> tuple[str, float, float]:
    """Preprocess a decoded BGR image and return label, confidence, and score."""
    if image is None or image.size == 0:
        raise ValueError("The uploaded file is not a valid image.")

    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    resized_image = cv2.resize(rgb_image, (128, 128))
    processed_image = preprocess_input(resized_image.astype(np.float32))
    batch = np.expand_dims(processed_image, axis=0)

    score = float(get_model().predict(batch, verbose=0)[0][0])
    score = min(max(score, 0.0), 1.0)

    prediction = "REAL" if score >= 0.5 else "FAKE"
    confidence = round(max(score, 1.0 - score) * 100, 2)
    return prediction, confidence, score


@app.get("/")
def root():
    return {"message": "TruthScan AI API is running"}


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model_available": os.path.isfile(MODEL_PATH),
    }


@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """Classify one uploaded image. Files are size-limited before decoding."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required.")

    contents = await file.read(MAX_UPLOAD_BYTES + 1)
    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Image exceeds the {MAX_UPLOAD_BYTES // (1024 * 1024)} MB upload limit.",
        )

    encoded = np.frombuffer(contents, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image is None:
        raise HTTPException(
            status_code=415,
            detail="Unsupported or invalid image. Upload a valid JPEG, PNG, or WebP image.",
        )

    try:
        prediction, confidence, score = predict_image(image)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="The classification model is unavailable.") from exc

    return {
        "prediction": prediction,
        "confidence": confidence,
        "raw_score": round(score, 6),
        "real_probability": round(score * 100, 2),
        "fake_probability": round((1 - score) * 100, 2),
    }
