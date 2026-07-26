from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware

from tensorflow.keras.models import load_model
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

import cv2
import numpy as np
import os

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------
# Load Model
# --------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "real_fake_detector.keras"
)

print(f"Loading model from: {MODEL_PATH}")
print(f"Model exists: {os.path.exists(MODEL_PATH)}")

model = load_model(MODEL_PATH)

# --------------------------------
# Prediction Function
# --------------------------------
def predict_image(image):

    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    image = cv2.resize(
        image,
        (128, 128)
    )

    image = preprocess_input(
        image.astype(np.float32)
    )

    image = np.expand_dims(
        image,
        axis=0
    )

    score = float(
        model.predict(
            image,
            verbose=0
        )[0][0]
    )

    prediction = (
        "REAL"
        if score >= 0.5
        else "FAKE"
    )

    confidence = round(
        max(score, 1 - score) * 100,
        2
    )

    return prediction, confidence, score


# --------------------------------
# Prediction Endpoint
# --------------------------------
@app.post("/predict")
async def predict(
    file: UploadFile = File(...)
):

    contents = await file.read()

    nparr = np.frombuffer(
        contents,
        np.uint8
    )

    image = cv2.imdecode(
        nparr,
        cv2.IMREAD_COLOR
    )

    if image is None:
        return {
            "error": "Invalid image"
        }

    prediction, confidence, score = predict_image(
        image
    )

    return {
        "prediction": prediction,
        "confidence": confidence,
        "raw_score": round(score, 6),
        "real_probability": round(score * 100, 2),
        "fake_probability": round((1 - score) * 100, 2)
    }


# --------------------------------
# Health Check
# --------------------------------
@app.get("/")
def root():
    return {
        "message": "Deepfake Detection API Running"
    }