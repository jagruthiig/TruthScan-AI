# TruthScan AI

[![CI](https://github.com/jagruthiig/TruthScan-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/jagruthiig/TruthScan-AI/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

**TruthScan AI is a full-stack image-classification application that predicts whether an uploaded image belongs to the model's REAL or FAKE class.**

It combines a React + TypeScript interface, a FastAPI inference service, and a trained TensorFlow/Keras model. The repository also includes API tests, CI checks, and a command-line evaluation script for measuring performance on a separately prepared held-out dataset.

> Important: a model prediction or confidence score is not proof of image authenticity. No measured accuracy or benchmark is claimed in this repository because a documented, genuinely held-out evaluation dataset has not yet been reported.

---

# 📖 Overview

Generative image tools make visual provenance harder to assess. This project explores a binary image-classification workflow; it should be treated as an educational detector, not a forensic verification system.


---

# Features

- Upload images directly from the browser
- AI-powered Real vs Fake image classification
- Confidence score calculation
- Prediction probability for both classes
- FastAPI REST API backend
- Responsive React interface
- Configurable CORS allowlist and upload-size limit
- Health endpoint and interactive API documentation
- Automated backend tests and frontend lint/build checks
- Held-out evaluation CLI with classification metrics
- Modular frontend and backend architecture

---

# Technologies Used

## Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- HTML5
- CSS3

### Responsibilities

- User Interface
- Image Upload
- API Communication
- Display Prediction Results
- Display Confidence Scores

---

## Backend

- Python
- FastAPI
- Uvicorn
- FastAPI CORS Middleware

### Responsibilities

- Receive uploaded images
- Validate input
- Image preprocessing
- Load trained TensorFlow model
- Run inference
- Return JSON response

---

## Machine Learning

- TensorFlow
- Keras
- Convolutional Neural Network (CNN)

### Image Processing

- OpenCV
- NumPy
- Pillow
- MobileNetV2 `preprocess_input()`

---

#  System Architecture

```
                User
                  │
                  ▼
        React Frontend (Vite)
                  │
      Upload Image (.jpg/.png)
                  │
                  ▼
      FastAPI REST API (/predict)
                  │
                  ▼
      Image Validation & Decoding
                  │
                  ▼
      OpenCV Image Processing
                  │
                  ▼
      Resize Image (128 × 128)
                  │
                  ▼
 MobileNetV2 preprocess_input()
                  │
                  ▼
 TensorFlow/Keras CNN Model
                  │
                  ▼
 Prediction Score (0–1)
                  │
      ┌───────────┴───────────┐
      ▼                       ▼
    REAL                    FAKE
                  │
                  ▼
 Confidence & Probability
                  │
                  ▼
 JSON Response
                  │
                  ▼
 React Displays Result
```

---

# Model Prediction Pipeline

The prediction process consists of the following steps:

1. User uploads an image.
2. FastAPI receives the uploaded image.
3. OpenCV decodes the image into a NumPy array.
4. The image is converted from BGR to RGB.
5. The image is resized to **128 × 128** pixels.
6. MobileNetV2 preprocessing is applied.
7. The processed image is converted into a batch.
8. The TensorFlow model performs inference.
9. A prediction score between **0 and 1** is generated.
10. The score is interpreted as:
   - Score ≥ 0.5 → **REAL**
   - Score < 0.5 → **FAKE**
11. Confidence scores and probabilities are returned to the frontend.

---

# 📡 REST API

## Health Check

### GET /

Returns the status of the API.

Example Response

```json
{
    "message": "Deepfake Detection API Running"
}
```

---

## Predict Image

### POST /predict

Uploads an image and returns the prediction.

Request Type

```
multipart/form-data
```

Parameter

| Name | Type |
|------|------|
| file | Image |

Example Response

```json
{
  "prediction": "REAL",
  "confidence": 98.42,
  "raw_score": 0.9842,
  "real_probability": 98.42,
  "fake_probability": 1.58
}
```

---

#  Installation

## Clone Repository

```bash
git clone https://github.com/jagruthiig/TruthScan-AI.git
cd TruthScan-AI
```

---

## Backend

Open a terminal at the repository root, then:

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate

pip install -r requirements.txt

uvicorn main:app --reload
```



## Frontend

Open a second terminal at the repository root, then:

```bash
cd frontend

npm install

npm run dev
```

# Backend Requirements

```
fastapi
uvicorn
tensorflow
opencv-python
numpy
python-multipart
pillow
```

---

# 🚀 Future Improvements

- Improve model accuracy using a larger and more diverse dataset.
- Fine-tune the CNN architecture.
- Implement Explainable AI (Grad-CAM) to visualize prediction regions.
- Support multiple image uploads.
- Maintain prediction history.
- Add authentication and user accounts.
- Deploy using cloud platforms such as Render or AWS.
- Extend the system to detect AI-generated videos.



---

# 👨‍💻 Author

**Jagruthi Gadila**

B.Tech – Artificial Intelligence

Passionate about Artificial Intelligence, Machine Learning, Deep Learning, and building practical AI applications.

---

# 📄 License

This project is licensed under the MIT License.

## Configuration and runtime behavior

The backend expects the trained model file at `backend/real_fake_detector.keras`. It is loaded lazily on the first prediction request and cached for later requests. Start the API from the `backend/` directory so the commands below resolve correctly.

## API configuration and safety

The API accepts one image per request and limits uploads to **10 MiB** by default. Invalid image bytes return HTTP 415, empty uploads return HTTP 400, and oversized uploads return HTTP 413.

Configure the API with environment variables before starting Uvicorn:

| Variable | Default | Purpose |
|---|---|---|
| `TRUTHSCAN_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated frontend origins allowed by CORS |
| `MAX_UPLOAD_BYTES` | `10485760` | Maximum accepted upload size in bytes |

For example, in Windows PowerShell:

```powershell
$env:TRUTHSCAN_ALLOWED_ORIGINS = "http://localhost:5173"
$env:MAX_UPLOAD_BYTES = "10485760"
uvicorn main:app --reload
```

The model is loaded lazily on the first prediction request. Use `GET /health` for a lightweight service/model-file check and `GET /docs` for the interactive OpenAPI documentation.

## Tests and quality checks

Run backend API tests from the backend directory:

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

Run frontend checks from the frontend directory:

```bash
npm ci
npm run lint
npm run build
```

The API tests mock model inference and verify the response contract, invalid-image handling, empty uploads, and upload-size enforcement. They do **not** measure classifier accuracy.

## Evaluation note

A prediction confidence score is the model's output-derived score, not proof that an image is authentic. Before making performance claims, evaluate the model on a held-out dataset with documented provenance and report class-wise precision/recall, macro F1, ROC-AUC, a confusion matrix, and the train/test split strategy. The current repository does not publish those measured results.


## Reproducible model evaluation

The repository includes `backend/evaluate.py` for evaluating a trained model against a **held-out** image set. Keep training/validation images out of this evaluation directory. Organize the unseen test images as:

```text
backend/
  dataset/
    test/
      FAKE/
      REAL/
```

Install backend dependencies, then run from the `backend/` directory:

```bash
python evaluate.py --data-dir dataset/test --output reports/test-metrics.json
```

The report includes accuracy, REAL-class precision/recall/F1, ROC-AUC (when both classes are present), a labeled confusion matrix, and a class-wise classification report. The script does not train or modify the model. It reports measurements from the dataset you provide; no accuracy claim is made until you run it on a genuinely held-out, documented test set.
